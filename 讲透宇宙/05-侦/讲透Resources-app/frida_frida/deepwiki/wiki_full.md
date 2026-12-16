# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [BSDmakefile](BSDmakefile)
- [Makefile](Makefile)
- [README.md](README.md)
- [configure](configure)
- [configure.bat](configure.bat)
- [make.bat](make.bat)
- [tools/ensure-submodules.py](tools/ensure-submodules.py)

</details>



This document describes the high-level architecture of the Frida dynamic instrumentation toolkit, focusing on the modular component structure and inter-component relationships. It covers the Git submodule organization, core libraries, language bindings, and how these components integrate within the larger ecosystem.

For information about building these components from source, see [Building from Source](#2.1). For details about the CI/CD system that orchestrates multi-platform builds, see [CI/CD Pipeline](#4).

## Modular Repository Structure

Frida is architected as a main repository that orchestrates multiple specialized submodules through Git's submodule system. This modular approach enables independent development and release cycles for different components while maintaining integration through a unified build system.

The main repository serves as the integration point and build orchestrator, containing minimal source code itself but coordinating the compilation and distribution of all subcomponents.

### Repository Organization Diagram

```mermaid
graph TB
    MainRepo["frida (main repository)"]
    
    subgraph "Core Libraries"
        FridaGum["frida-gum<br/>Instrumentation engine"]
        FridaCore["frida-core<br/>Core components & services"]
    end
    
    subgraph "Language Bindings"
        FridaPython["frida-python<br/>Python API bindings"]
        FridaNode["frida-node<br/>Node.js API bindings"]
        FridaSwift["frida-swift<br/>Swift API bindings"]
        FridaCLR["frida-clr<br/>.NET/CLR bindings"]
        FridaQML["frida-qml<br/>Qt QML bindings"]
        FridaGo["frida-go<br/>Go language bindings"]
    end
    
    subgraph "Tools & Infrastructure"
        FridaTools["frida-tools<br/>CLI utilities"]
        Releng["releng<br/>Release engineering"]
    end
    
    MainRepo --> FridaGum
    MainRepo --> FridaCore  
    MainRepo --> FridaPython
    MainRepo --> FridaNode
    MainRepo --> FridaSwift
    MainRepo --> FridaCLR
    MainRepo --> FridaQML
    MainRepo --> FridaGo
    MainRepo --> FridaTools
    MainRepo --> Releng
```

Sources: [.gitmodules:1-31]()

## Submodule Component Mapping

The Git submodules are organized in the `subprojects/` directory, with each submodule representing a distinct functional component. The `releng` submodule is located at the repository root and provides release engineering infrastructure.

| Submodule Path | Repository URL | Component Type | Purpose |
|----------------|----------------|----------------|---------|
| `subprojects/frida-gum` | frida/frida-gum.git | Core Library | Low-level instrumentation engine |
| `subprojects/frida-core` | frida/frida-core.git | Core Library | High-level services and APIs |
| `subprojects/frida-python` | frida/frida-python.git | Language Binding | Python API and packaging |
| `subprojects/frida-node` | frida/frida-node.git | Language Binding | Node.js/JavaScript API |
| `subprojects/frida-swift` | frida/frida-swift.git | Language Binding | Swift/iOS native integration |
| `subprojects/frida-clr` | frida/frida-clr.git | Language Binding | .NET/CLR runtime support |
| `subprojects/frida-qml` | frida/frida-qml.git | Language Binding | Qt QML interface |
| `subprojects/frida-go` | frida/frida-go | Language Binding | Go language integration |
| `subprojects/frida-tools` | frida/frida-tools.git | CLI Tools | Command-line utilities |
| `releng` | frida/releng.git | Infrastructure | Build system and release automation |

Sources: [.gitmodules:1-31]()

## Component Dependencies and Relationships

The architecture follows a layered dependency model where core libraries provide foundational services, language bindings expose APIs to different runtime environments, and tools provide end-user interfaces.

### Component Dependency Architecture

```mermaid
graph TD
    subgraph "Foundation Layer"
        FridaGumSrc["frida-gum<br/>(subprojects/frida-gum)"]
        FridaCoreSrc["frida-core<br/>(subprojects/frida-core)"]
    end
    
    subgraph "API Layer"
        PythonBindings["frida-python<br/>(subprojects/frida-python)"]
        NodeBindings["frida-node<br/>(subprojects/frida-node)"]
        SwiftBindings["frida-swift<br/>(subprojects/frida-swift)"]
        CLRBindings["frida-clr<br/>(subprojects/frida-clr)"]
        QMLBindings["frida-qml<br/>(subprojects/frida-qml)"]
        GoBindings["frida-go<br/>(subprojects/frida-go)"]
    end
    
    subgraph "Application Layer"
        CLITools["frida-tools<br/>(subprojects/frida-tools)"]
    end
    
    subgraph "Build Infrastructure"
        RelengSys["releng<br/>(releng/)"]
        MakeSystem["Makefile + make.bat"]
        ConfigSystem["configure + configure.bat"]
    end
    
    FridaGumSrc --> FridaCoreSrc
    
    FridaCoreSrc --> PythonBindings
    FridaCoreSrc --> NodeBindings
    FridaCoreSrc --> SwiftBindings
    FridaCoreSrc --> CLRBindings
    FridaCoreSrc --> QMLBindings
    FridaCoreSrc --> GoBindings
    
    PythonBindings --> CLITools
    
    RelengSys --> MakeSystem
    RelengSys --> ConfigSystem
    MakeSystem --> FridaGumSrc
    MakeSystem --> FridaCoreSrc
    ConfigSystem --> FridaGumSrc
    ConfigSystem --> FridaCoreSrc
```

Sources: [.gitmodules:1-31](), [README.md:22-27]()

## Build System Integration

The main repository provides cross-platform build orchestration through `Makefile` and `make.bat` entry points that delegate to Python-based build logic in the `releng` submodule. This architecture enables consistent builds across Windows, macOS, and Linux while handling platform-specific requirements.

The build system manages submodule dependencies automatically and coordinates compilation of all components into distributable artifacts including development kits, CLI tools, and language-specific packages.

### Build Entry Points

| Platform | Entry Point | Implementation |
|----------|-------------|----------------|
| Unix/Linux/macOS | `make` | Delegates to Python via `Makefile` |
| Windows | `make.bat` | Delegates to Python via batch script |
| Configuration | `./configure` | Python-based configuration system |
| Windows Config | `configure.bat` | Windows configuration wrapper |

The Python-based build logic handles:
- Submodule synchronization and dependency resolution
- Cross-platform compilation orchestration  
- Artifact packaging and distribution preparation
- Development environment setup

Sources: [README.md:22-27](), [README.md:46-51]()

## Distribution Architecture

Frida's modular architecture enables multiple distribution channels optimized for different use cases:

- **Pre-built binaries**: Available through GitHub releases for direct download
- **Package managers**: Python packages via PyPI, Node.js packages via npm
- **Development kits**: Platform-specific SDKs for embedding Frida capabilities
- **Source builds**: Complete source compilation using the unified build system

This distribution model supports both end-users who want ready-to-use tools and developers who need to integrate Frida's instrumentation capabilities into custom applications.

Sources: [README.md:9-18]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)

</details>



This document covers the various methods for installing Frida, including prebuilt binaries through package managers, direct downloads, and building from source. For information about the comprehensive list of supported platforms and architectures, see [Supported Platforms](#1.3). For detailed build instructions and development setup, see [Building from Source](#2.1).

## Installation Methods Overview

Frida provides multiple installation pathways depending on your use case and platform requirements:

```mermaid
flowchart TD
    START["User needs Frida"]
    
    DECISION{"Installation method?"}
    
    PREBUILT["Prebuilt binaries"]
    FROMSOURCE["Build from source"]
    
    PKG_MGR["Package managers"]
    DIRECT_DL["Direct download"]
    
    PIP["pip install frida-tools<br/>pip install frida"]
    NPM["npm install frida"]
    GITHUB["GitHub releases page<br/>Download platform binaries"]
    
    MAKE_BUILD["make"]
    CONFIG_BUILD["./configure<br/>make"]
    
    VERIFY["Installation verification"]
    
    START --> DECISION
    DECISION --> PREBUILT
    DECISION --> FROMSOURCE
    
    PREBUILT --> PKG_MGR
    PREBUILT --> DIRECT_DL
    
    PKG_MGR --> PIP
    PKG_MGR --> NPM
    DIRECT_DL --> GITHUB
    
    FROMSOURCE --> MAKE_BUILD
    FROMSOURCE --> CONFIG_BUILD
    
    PIP --> VERIFY
    NPM --> VERIFY
    GITHUB --> VERIFY
    MAKE_BUILD --> VERIFY
    CONFIG_BUILD --> VERIFY
```

Sources: [README.md:6-61]()

## Prebuilt Binaries Installation

### Package Manager Installation

The recommended approach for most users is installing through package managers, which handles dependencies automatically.

| Component | Package Manager | Command |
|-----------|----------------|---------|
| CLI Tools | pip | `pip install frida-tools` |
| Python Bindings | pip | `pip install frida` |
| Node.js Bindings | npm | `npm install frida` |

For CLI tool functionality, additional Python packages are required:

```bash
pip install colorama prompt-toolkit pygments
```

Sources: [README.md:13-15](), [README.md:34]()

### Direct Binary Downloads

Pre-built binaries for various operating systems are available from the GitHub releases page. This method is useful for:
- Platforms not supported by package managers
- Specific version requirements
- Offline installations

The release artifacts include platform-specific binaries such as `frida-server`, `frida-inject`, and `frida-gadget` libraries.

Sources: [README.md:17-18]()

## Building from Source

### Basic Build Process

The build system provides cross-platform orchestration through make-based entry points:

```mermaid
flowchart TD
    ENTRY_POINTS["Build entry points"]
    
    UNIX_MAKE["make"]
    UNIX_CONFIG["./configure"]
    WIN_MAKE["make.bat"]
    WIN_CONFIG["configure.bat"]
    
    PYTHON_DETECT["Python interpreter detection"]
    SUBMOD_CHECK["tools/ensure-submodules.py"]
    
    BUILD_LOGIC["Python build logic"]
    MESON_MAKE["releng.meson_make.main()"]
    MESON_CONFIG["releng.meson_configure.main()"]
    
    ARTIFACTS["Build artifacts"]
    
    ENTRY_POINTS --> UNIX_MAKE
    ENTRY_POINTS --> UNIX_CONFIG
    ENTRY_POINTS --> WIN_MAKE
    ENTRY_POINTS --> WIN_CONFIG
    
    UNIX_MAKE --> PYTHON_DETECT
    UNIX_CONFIG --> PYTHON_DETECT
    WIN_MAKE --> PYTHON_DETECT
    WIN_CONFIG --> PYTHON_DETECT
    
    PYTHON_DETECT --> SUBMOD_CHECK
    SUBMOD_CHECK --> BUILD_LOGIC
    
    BUILD_LOGIC --> MESON_MAKE
    BUILD_LOGIC --> MESON_CONFIG
    
    MESON_MAKE --> ARTIFACTS
    MESON_CONFIG --> ARTIFACTS
```

Basic build commands:

```bash
# Simple build with defaults
make

# Build with custom configuration
./configure --prefix=/custom/path
make
```

Sources: [README.md:22-27]()

### Apple Platforms Requirements

Building for Apple platforms requires code signing certificates due to system security requirements:

```mermaid
flowchart TD
    CERT_SETUP["Certificate setup required"]
    
    CREATE_CERT["Create trusted code-signing certificate<br/>Use System Keychain"]
    CERT_NAME["Certificate name<br/>e.g., 'frida-cert'"]
    
    ENV_VARS["Environment variables"]
    MACOS_CERT["export MACOS_CERTID=frida-cert"]
    IOS_CERT["export IOS_CERTID=frida-cert"]
    WATCHOS_CERT["export WATCHOS_CERTID=frida-cert"]
    TVOS_CERT["export TVOS_CERTID=frida-cert"]
    
    BUILD_CMD["make"]
    
    TASKGATED["sudo killall taskgated<br/>Restart daemon for certificate acceptance"]
    
    CERT_SETUP --> CREATE_CERT
    CREATE_CERT --> CERT_NAME
    CERT_NAME --> ENV_VARS
    
    ENV_VARS --> MACOS_CERT
    ENV_VARS --> IOS_CERT
    ENV_VARS --> WATCHOS_CERT
    ENV_VARS --> TVOS_CERT
    
    MACOS_CERT --> BUILD_CMD
    BUILD_CMD --> TASKGATED
```

The certificate creation process follows the guide at https://sourceware.org/gdb/wiki/PermissionsDarwin, specifically the sections "Create a certificate in the System Keychain" and "Trust the certificate for code signing".

Sources: [README.md:36-56]()

## Installation Requirements Summary

| Installation Method | Prerequisites | Output |
|-------------------|---------------|---------|
| pip (CLI tools) | Python, pip | `frida`, `frida-trace`, `frida-ps`, etc. |
| pip (Python bindings) | Python, pip | Python API access |
| npm (Node.js bindings) | Node.js, npm | Node.js API access |
| GitHub releases | None | Platform-specific binaries |
| Build from source (basic) | Python, build tools | All components |
| Build from source (Apple) | Python, build tools, code signing cert | All components with Apple platform support |

Sources: [README.md:6-61]()

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This page provides a comprehensive overview of all platforms and architectures supported by Frida. It details the specific variants built in the CI/CD pipeline, including architecture-specific considerations, feature availability, and build configurations.

For information about how to install Frida on these platforms, see [Installation](#1.2). For details on the CI/CD build process that produces these artifacts, see [CI/CD Pipeline](#4).

## Overview

Frida supports a wide range of platforms spanning desktop operating systems, mobile platforms, and embedded/RTOS environments. The build system generates over 40 distinct platform/architecture combinations, each with three primary artifact types: development kits (devkits), runtime components (server, portal, inject, gadget), and language bindings (Python, Node.js, .NET, QML).

```mermaid
graph TB
    subgraph "Desktop Platforms"
        WIN["Windows<br/>x86, x86_64, arm64"]
        MAC["macOS<br/>x86_64, arm64, arm64e"]
        LIN["Linux<br/>x86, x86_64, x86_64-musl,<br/>armhf, armhf-musl, armbe8,<br/>arm64, arm64be, arm64-musl,<br/>mips, mipsel, mips64, mips64el"]
        BSD["FreeBSD<br/>x86_64"]
    end
    
    subgraph "Mobile Platforms"
        IOS["iOS<br/>arm64, arm64e,<br/>x86_64-simulator,<br/>arm64-simulator"]
        AND["Android<br/>x86, x86_64, arm, arm64"]
        WATCH["watchOS<br/>arm64, arm64-simulator"]
        TV["tvOS<br/>arm64, arm64-simulator"]
    end
    
    subgraph "Embedded/RTOS"
        QNX["QNX<br/>armeabi"]
    end
    
    subgraph "Artifact Types"
        DEV["Development Kits<br/>gum, gumjs, core"]
        RUN["Runtime Components<br/>server, portal, inject, gadget"]
        BIND["Language Bindings<br/>Python, Node.js, .NET, QML"]
    end
    
    WIN --> DEV
    WIN --> RUN
    WIN --> BIND
    MAC --> DEV
    MAC --> RUN
    MAC --> BIND
    LIN --> DEV
    LIN --> RUN
    LIN --> BIND
    BSD --> DEV
    BSD --> RUN
    BSD --> BIND
    
    IOS --> DEV
    IOS --> RUN
    AND --> DEV
    AND --> RUN
    WATCH --> DEV
    WATCH --> RUN
    TV --> DEV
    TV --> RUN
    
    QNX --> DEV
    QNX --> RUN
```

**Supported Platform Categories**

Sources: [.github/workflows/ci.yml:447-2065](), [.cirrus.yml:1-102]()

## Desktop Platforms

### Windows

Windows builds support three architectures with comprehensive feature parity. The x86_64 build on Windows 11 ARM includes x86 emulation components for compatibility.

**Architecture Matrix:**

| Architecture | CI Job | Platform Identifier | Notes |
|--------------|--------|---------------------|-------|
| x86 | `frida-windows-intel` | `windows-x86` | 32-bit Intel/AMD |
| x86_64 | `frida-windows-intel` | `windows-x86_64` | 64-bit Intel/AMD |
| arm64 | `frida-windows` | `windows-arm64` | Native ARM64 on Windows 11 ARM |

**Special Features:**
- **x86 Emulation on ARM64**: The arm64 build includes emulated x86_64 helper and agent components to support x86/x86_64 process instrumentation on ARM64 Windows systems [.github/workflows/ci.yml:974-1000]()
- **MinGW CGo Support**: All architectures include MinGW toolchain for Go compilation with CGo [.github/workflows/ci.yml:782-817]()
- **Qt/QML Bindings**: Available only for x86_64 architecture [.github/workflows/ci.yml:796-812]()
- **.NET Bindings**: Available for x86 and x86_64 (not arm64) [.github/workflows/ci.yml:917-933]()

**Available Components:**
- Development kits: `frida-gum-devkit`, `frida-gumjs-devkit`, `frida-core-devkit`
- Runtime: `frida-server.exe`, `frida-portal.exe`, `frida-inject.exe`, `frida-gadget.dll`
- Bindings: Python wheels, Node.js prebuilds (x86_64 and arm64), .NET assemblies (x86 and x86_64), QML (x86_64 only)

Sources: [.github/workflows/ci.yml:760-1082]()

### macOS

macOS builds include support for Intel and Apple Silicon architectures, with arm64e providing pointer authentication support.

**Architecture Matrix:**

| Architecture | CI Job | Platform Identifier | Pointer Auth | Compiler Backend |
|--------------|--------|---------------------|--------------|------------------|
| x86_64 | `frida-macos` | `macos-x86_64` | No | Yes |
| arm64 | `frida-macos` | `macos-arm64` | No | Yes |
| arm64e | `frida-macos` | `macos-arm64e` | Yes | No |

**Special Features:**
- **Universal Binaries**: The `package-apple-universal` job creates universal (fat) binaries combining x86_64 and arm64(e) architectures for `frida-gadget` [.github/workflows/ci.yml:279-445]()
- **Gum-Graft Tool**: Available for x86_64 and arm64 (not arm64e) [.github/workflows/ci.yml:1132-1150]()
- **Qt/QML Bindings**: Available for x86_64 and arm64 (not arm64e) [.github/workflows/ci.yml:1113-1131]()
- **Code Signing**: All artifacts are code-signed with Apple developer certificates [.github/workflows/ci.yml:1097-1105]()

**arm64e Limitations:**
The arm64e architecture variant has reduced feature availability:
- No compiler backend support [.github/workflows/ci.yml:1134]()
- No QML bindings [.github/workflows/ci.yml:1131]()
- No Node.js bindings [.github/workflows/ci.yml:1202-1222]()
- No frida-gadget artifact (combined into universal binary) [.github/workflows/ci.yml:1177-1181]()

Sources: [.github/workflows/ci.yml:1084-1229]()

### Linux

Linux provides the most extensive architecture support, including multiple C library variants (glibc/musl), big-endian architectures, and MIPS variants.

**Architecture Matrix:**

| Architecture | Platform Identifier | C Library | Endianness | Compiler Backend |
|--------------|---------------------|-----------|------------|------------------|
| x86 | `linux-x86` | glibc | Little | Yes |
| x86_64 | `linux-x86_64` | glibc | Little | Yes |
| x86_64-musl | `linux-x86_64-musl` | musl | Little | Yes |
| armhf | `linux-armhf` | glibc | Little | Yes |
| armhf-musl | `linux-armhf-musl` | musl | Little | Yes |
| armbe8 | `linux-armbe8` | glibc | Big | No |
| arm64 | `linux-arm64` | glibc | Little | Yes |
| arm64be | `linux-arm64be` | glibc | Big | No |
| arm64-musl | `linux-arm64-musl` | musl | Little | Yes |
| mips | `linux-mips` | glibc | Big | No |
| mipsel | `linux-mipsel` | glibc | Little | No |
| mips64 | `linux-mips64` | glibc | Big | No |
| mips64el | `linux-mips64el` | glibc | Little | No |

**Build Environment:**
- Uses cross-compilation toolchain containers: `ghcr.io/frida/x-tools-linux-$ARCH:latest` [.github/workflows/ci.yml:1237]()
- QEMU user-mode emulation for non-x86 testing [.github/workflows/ci.yml:1257-1259]()
- Qt/QML bindings available only for x86_64 [.github/workflows/ci.yml:1260-1272]()

**Feature Limitations by Architecture:**
- **No Compiler Backend**: armbe8, arm64be, mips, mipsel, mips64, mips64el [.github/workflows/ci.yml:1287]()
- **No Node.js Bindings**: mips variants, musl variants, armbe8, arm64be [.github/workflows/ci.yml:1381]()

**Python Wheel Compatibility Tags:**
The build system generates Python wheels with appropriate platform tags for different architectures and C library variants [.github/workflows/ci.yml:1336-1373]():
- `manylinux_2_5`, `manylinux1` for x86/x86_64 with glibc
- `manylinux_2_17`, `manylinux2014` for ARM/PPC/s390x
- `musllinux_1_1` for musl-based distributions

Sources: [.github/workflows/ci.yml:1230-1407]()

### FreeBSD

FreeBSD support is provided through Cirrus CI and currently supports a single architecture.

**Architecture Matrix:**

| Architecture | Platform Identifier | Build Environment |
|--------------|---------------------|-------------------|
| x86_64 | `freebsd-x86_64` | FreeBSD 15.0 AMD64 UFS |

**Available Components:**
- Development kits: `frida-gum-devkit`, `frida-gumjs-devkit`, `frida-core-devkit`
- Runtime: `frida-server`, `frida-portal`, `frida-inject`, `frida-gadget.so`
- Bindings: Python wheels, Node.js prebuilds

The FreeBSD build uses native compilation on FreeBSD virtual machines rather than cross-compilation [.cirrus.yml:1-102]().

Sources: [.cirrus.yml:1-102]()

## Mobile Platforms

### iOS

iOS builds support both device and simulator architectures, with special handling for universal binaries combining arm64 and arm64e.

**Architecture Matrix:**

| Architecture | Platform Identifier | Target | Compiler Backend | Available Components |
|--------------|---------------------|--------|------------------|---------------------|
| arm64 | `ios-arm64` | Device | Yes | Devkits only |
| arm64e | `ios-arm64e` | Device | No | All runtime components |
| x86_64-simulator | `ios-x86_64-simulator` | Simulator | Yes | Devkits, gadget |
| arm64-simulator | `ios-arm64-simulator` | Simulator | Yes | Devkits, gadget |

**Universal Binary Assembly:**

The iOS build process creates universal binaries that combine both arm64 and arm64e slices:
1. `frida-server-ios-universal`: Combines separate arm64 and arm64e slices using `releng/mkfatmacho.py` [.github/workflows/ci.yml:209-219]()
2. `frida-agent.dylib`: Universal library code-signed for both architectures [.github/workflows/ci.yml:220-226]()
3. Final iOS assets assembled in `/usr/bin/frida-server` and `/usr/lib/frida/frida-agent.dylib` [.github/workflows/ci.yml:228-231]()

```mermaid
graph LR
    ARM64["arm64 build<br/>frida-ios"]
    ARM64E["arm64e build<br/>frida-ios"]
    
    ARM64 --> SERVER_A64["frida-server<br/>arm64 slice"]
    ARM64E --> SERVER_A64E["frida-server<br/>arm64e slice"]
    
    SERVER_A64 --> LIPO["lipo<br/>thin extraction"]
    SERVER_A64E --> LIPO
    
    LIPO --> SIGN["codesign<br/>preserve entitlements"]
    SIGN --> FAT["mkfatmacho.py<br/>create universal"]
    
    FAT --> FINAL["frida-server-ios-universal<br/>installed to /usr/bin"]
    
    ARM64E --> AGENT["frida-agent.dylib<br/>universal arm64/arm64e"]
    AGENT --> AGENT_SIGN["codesign"]
    AGENT_SIGN --> AGENT_FINAL["installed to<br/>/usr/lib/frida/"]
```

**iOS Universal Binary Creation**

**Component Availability by Architecture:**
- arm64: Devkits only (no runtime components) [.github/workflows/ci.yml:1470-1505]()
- arm64e: Full runtime (server, portal, inject, helper, agent, gadget) [.github/workflows/ci.yml:1470-1505]()
- Simulators: Devkits and gadget only (no server/portal/inject) [.github/workflows/ci.yml:1471-1505]()

**Installation Configuration:**
iOS builds use `--prefix=/usr` and `DESTDIR` for installation, matching iOS system paths [.github/workflows/ci.yml:1443-1454]().

Sources: [.github/workflows/ci.yml:188-236](), [.github/workflows/ci.yml:1409-1505]()

### Android

Android builds use the Android NDK for cross-compilation and support all major architectures.

**Architecture Matrix:**

| Architecture | Platform Identifier | NDK ABI | Compiler Backend |
|--------------|---------------------|---------|------------------|
| x86 | `android-x86` | x86 | Yes |
| x86_64 | `android-x86_64` | x86_64 | Yes |
| arm | `android-arm` | armeabi-v7a | Yes |
| arm64 | `android-arm64` | arm64-v8a | Yes |

**Build Configuration:**
- NDK Version: r25b [.github/workflows/ci.yml:7]()
- NDK Setup: Uses `nttld/setup-ndk@v1` action [.github/workflows/ci.yml:1677-1682]()
- SDK Dependencies: Separate SDK jobs for 32-bit (`sdk-android-32`) and 64-bit (`sdk-android-64`) architectures [.github/workflows/ci.yml:2009-2065]()

**Available Components:**
- Development kits: `frida-gum-devkit`, `frida-gumjs-devkit`, `frida-core-devkit`
- Runtime: `frida-server`, `frida-portal`, `frida-inject`, `frida-gadget.so` (32-bit or 64-bit)

Android builds do not include language bindings; these are installed separately via pip or npm on the host system.

Sources: [.github/workflows/ci.yml:1651-1740]()

### watchOS

watchOS support includes both device and simulator architectures for Apple Watch.

**Architecture Matrix:**

| Architecture | Platform Identifier | Target | Available Components |
|--------------|---------------------|--------|---------------------|
| arm64 | `watchos-arm64` | Device | Devkits, gadget |
| arm64-simulator | `watchos-arm64-simulator` | Simulator | Devkits, gadget |

**Build Configuration:**
- Platform-specific devkits without full runtime components [.github/workflows/ci.yml:1507-1560]()
- Code-signed gadget libraries packaged separately for each architecture [.github/workflows/ci.yml:392-413]()
- Uses `WATCHOS_CERTID` for code signing [.github/workflows/ci.yml:400]()

**Limitations:**
watchOS builds provide only development kits and the gadget library; no server, portal, or inject components are available.

Sources: [.github/workflows/ci.yml:1507-1560](), [.github/workflows/ci.yml:382-413]()

### tvOS

tvOS support targets Apple TV devices and simulators.

**Architecture Matrix:**

| Architecture | Platform Identifier | Target | Available Components |
|--------------|---------------------|--------|---------------------|
| arm64 | `tvos-arm64` | Device | Devkits, server, portal, inject, helper, agent, gadget |
| arm64-simulator | `tvos-arm64-simulator` | Simulator | Devkits, gadget |

**Asset Assembly:**

Like iOS, tvOS requires special asset assembly for code signing and packaging:
1. Download and code-sign `frida-server` and `frida-agent.dylib` [.github/workflows/ci.yml:254-267]()
2. Assemble into `/usr/bin/frida-server` and `/usr/lib/frida/frida-agent.dylib` [.github/workflows/ci.yml:269-272]()
3. Upload as unified `tvos-assets` artifact [.github/workflows/ci.yml:273-277]()

**Build Configuration:**
- Uses `--prefix=/usr` and `DESTDIR` installation [.github/workflows/ci.yml:1589-1599]()
- Assets marked as installed mode with `-Dfrida-core:assets=installed` [.github/workflows/ci.yml:1594]()

Sources: [.github/workflows/ci.yml:238-277](), [.github/workflows/ci.yml:1562-1649]()

## Embedded and RTOS

### QNX

QNX support targets the QNX Neutrino RTOS, commonly used in automotive and embedded systems.

**Architecture Matrix:**

| Architecture | Platform Identifier | QNX Version | Target ABI |
|--------------|---------------------|-------------|------------|
| armeabi | `qnx-armeabi` | 6.5.0 | ARM EABI (ARMv7) |

**Build Environment:**
- Uses specialized QNX toolchain container: `ghcr.io/frida/qnx-tools:latest` [.github/workflows/ci.yml:1745]()
- QNX target sysroot: `$QNX_TARGET/armle-v7` [.github/workflows/ci.yml:1759]()
- Cross-compilation host: `arm-unknown-nto-qnx6.5.0eabi` [.github/workflows/ci.yml:1766]()

**Available Components:**
- Development kits: `frida-gum-devkit`, `frida-gumjs-devkit`, `frida-core-devkit`
- Runtime: `frida-server`, `frida-portal`, `frida-inject`, `frida-gadget.so`

**Limitations:**
- No compiler backend support
- No language bindings
- Limited to ARMv7 EABI architecture

Sources: [.github/workflows/ci.yml:1742-1809]()

## CI/CD Build Jobs

The following diagram maps each supported platform to its corresponding CI/CD job names and dependencies:

```mermaid
graph TB
    subgraph "Toolchain Layer"
        TC_WIN["toolchain-windows<br/>x86, arm64"]
        TC_MAC["toolchain-macos<br/>x86_64, arm64"]
        TC_LIN["toolchain-linux<br/>10 architectures"]
    end
    
    subgraph "SDK Layer"
        SDK_WIN["sdk-windows<br/>x86, x86_64, arm64<br/>md, mdd, mt, mtd"]
        SDK_MAC["sdk-macos<br/>x86_64, arm64, arm64e"]
        SDK_IOS["sdk-ios<br/>arm64, arm64e<br/>simulators"]
        SDK_WATCH["sdk-watchos<br/>arm64, arm64-simulator"]
        SDK_TV["sdk-tvos<br/>arm64, arm64-simulator"]
        SDK_LIN["sdk-linux<br/>14 architectures"]
        SDK_AND32["sdk-android-32<br/>x86, arm"]
        SDK_AND64["sdk-android-64<br/>x86_64, arm64"]
    end
    
    subgraph "Build Layer"
        BUILD_WIN_INTEL["frida-windows-intel<br/>x86, x86_64<br/>GitHub Actions"]
        BUILD_WIN["frida-windows<br/>arm64<br/>Windows 11 ARM"]
        BUILD_MAC["frida-macos<br/>x86_64, arm64, arm64e"]
        BUILD_LIN["frida-linux<br/>13 architectures<br/>Docker containers"]
        BUILD_BSD["freebsd-x86_64<br/>Cirrus CI"]
        BUILD_IOS["frida-ios<br/>4 architectures"]
        BUILD_AND["frida-android<br/>4 architectures"]
        BUILD_WATCH["frida-watchos<br/>2 architectures"]
        BUILD_TV["frida-tvos<br/>2 architectures"]
        BUILD_QNX["frida-qnx<br/>armeabi"]
    end
    
    TC_WIN --> SDK_WIN
    TC_MAC --> SDK_MAC
    TC_MAC --> SDK_IOS
    TC_MAC --> SDK_WATCH
    TC_MAC --> SDK_TV
    TC_LIN --> SDK_LIN
    TC_LIN --> SDK_AND32
    TC_LIN --> SDK_AND64
    
    SDK_WIN --> BUILD_WIN_INTEL
    SDK_WIN --> BUILD_WIN
    SDK_MAC --> BUILD_MAC
    SDK_LIN --> BUILD_LIN
    SDK_LIN --> BUILD_QNX
    SDK_IOS --> BUILD_IOS
    SDK_MAC --> BUILD_IOS
    SDK_AND32 --> BUILD_AND
    SDK_AND64 --> BUILD_AND
    SDK_WATCH --> BUILD_WATCH
    SDK_MAC --> BUILD_WATCH
    SDK_TV --> BUILD_TV
    SDK_MAC --> BUILD_TV
```

**CI/CD Job Dependency Graph**

Sources: [.github/workflows/ci.yml:760-2065](), [.cirrus.yml:1-102]()

## Platform Feature Matrix

The following table summarizes component and feature availability across all supported platforms:

| Platform | Devkits | Server | Portal | Inject | Gadget | Python | Node.js | .NET | QML | Compiler Backend | Notes |
|----------|---------|--------|--------|--------|--------|--------|---------|------|-----|------------------|-------|
| Windows x86 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | ✓ | - | ✓ | |
| Windows x86_64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Full feature support |
| Windows arm64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | ✓ | Includes x86 emulation |
| macOS x86_64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | ✓ | ✓ | Includes gum-graft |
| macOS arm64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | ✓ | ✓ | Includes gum-graft |
| macOS arm64e | ✓ | ✓ | ✓ | ✓ | Universal | ✓ | - | - | - | - | Pointer auth support |
| Linux x86 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | ✓ | |
| Linux x86_64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | ✓ | ✓ | |
| Linux x86_64-musl | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | ✓ | Alpine Linux |
| Linux armhf | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | ✓ | |
| Linux armhf-musl | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | ✓ | |
| Linux armbe8 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | - | Big-endian |
| Linux arm64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | ✓ | |
| Linux arm64be | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | - | Big-endian |
| Linux arm64-musl | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | ✓ | |
| Linux mips* | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | - | 4 MIPS variants |
| FreeBSD x86_64 | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | ✓ | Cirrus CI |
| iOS arm64 | ✓ | - | - | - | - | - | - | - | - | ✓ | Devkits only |
| iOS arm64e | ✓ | Universal | ✓ | ✓ | ✓ | - | - | - | - | - | Combined with arm64 |
| iOS simulator | ✓ | - | - | - | ✓ | - | - | - | - | ✓ | x86_64 and arm64 |
| Android (all) | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | - | ✓ | 4 architectures |
| watchOS (all) | ✓ | - | - | - | ✓ | - | - | - | - | - | Device + simulator |
| tvOS arm64 | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | - | ✓ | Device only |
| tvOS simulator | ✓ | - | - | - | ✓ | - | - | - | - | ✓ | |
| QNX armeabi | ✓ | ✓ | ✓ | ✓ | ✓ | - | - | - | - | - | QNX 6.5.0 |

Sources: [.github/workflows/ci.yml:447-1809](), [.cirrus.yml:53-101]()

## Platform-Specific Build Configurations

### Windows Platform Configurations

Windows builds support four different C runtime configurations, specified via the `-md`, `-mdd`, `-mt`, `-mtd` suffixes:

| Configuration | Runtime | Debug | SDK Job Matrix |
|---------------|---------|-------|----------------|
| `-md` | Multithreaded DLL | No | `windows-$ARCH-md` |
| `-mdd` | Multithreaded DLL | Yes | `windows-$ARCH-mdd` |
| `-mt` | Multithreaded Static | No | `windows-$ARCH-mt` |
| `-mtd` | Multithreaded Static | Yes | `windows-$ARCH-mtd` |

The SDK build matrix creates all combinations: 3 architectures × 4 configurations = 12 SDK variants [.github/workflows/ci.yml:1830-1849]().

### Linux Toolchain Containers

Linux cross-compilation uses Docker containers with pre-built toolchains:

```mermaid
graph LR
    REPO["ghcr.io/frida"]
    
    REPO --> X86["x-tools-linux-x86"]
    REPO --> X64["x-tools-linux-x86_64"]
    REPO --> X64M["x-tools-linux-x86_64-musl"]
    REPO --> ARMHF["x-tools-linux-armhf"]
    REPO --> ARMHF_M["x-tools-linux-armhf-musl"]
    REPO --> ARMBE["x-tools-linux-armbe8"]
    REPO --> ARM64["x-tools-linux-arm64"]
    REPO --> ARM64BE["x-tools-linux-arm64be"]
    REPO --> ARM64M["x-tools-linux-arm64-musl"]
    REPO --> MIPS["x-tools-linux-mips<br/>mipsel, mips64, mips64el"]
    REPO --> QNX["qnx-tools"]
    
    X86 --> BUILD_X86["frida-linux<br/>x86 build"]
    X64 --> BUILD_X64["frida-linux<br/>x86_64 build"]
    ARM64 --> BUILD_ARM64["frida-linux<br/>arm64 build"]
    QNX --> BUILD_QNX["frida-qnx<br/>armeabi build"]
```

**Linux Cross-Compilation Container Architecture**

Each container includes:
- Cross-compilation toolchain for target architecture
- Target sysroot at `/opt/x-tools/$XTOOLS_HOST/$XTOOLS_HOST/sysroot`
- QEMU user-mode emulation setup for testing [.github/workflows/ci.yml:1257-1259](), [.github/workflows/ci.yml:2003-2005]()

Sources: [.github/workflows/ci.yml:1237](), [.github/workflows/ci.yml:1968-1989](), [.github/workflows/ci.yml:1745]()

## Runtime Component Distribution

Different platforms generate different runtime components based on their intended use cases:

**Full Runtime Stack (Desktop):**
- Windows, macOS, Linux, FreeBSD
- Components: server, portal, inject, gadget

**Device Runtime (Mobile):**
- iOS arm64e, Android, tvOS arm64, QNX
- Components: server, portal, inject, gadget
- Note: iOS arm64e combines with arm64 for universal binaries

**Development Only (Restricted):**
- iOS arm64, iOS/tvOS simulators, watchOS
- Components: devkits, gadget only
- No standalone server/portal components

**Packaging Jobs:**

The CI workflow includes platform-specific packaging jobs that compress and archive runtime components:

| Package Job | Platforms | Archive Format | Compression |
|-------------|-----------|----------------|-------------|
| `package-windows` | 3 architectures | `.tar.xz`, `.xz` | XZ |
| `package-windows-sfx` | x86, x86_64 | `.exe` | Self-extracting |
| `package-macos` | 3 architectures | `.tar.xz`, `.xz` | XZ |
| `package-linux` | 13 architectures | `.tar.xz`, `.xz` | XZ |
| `package-ios` | 4 architectures | `.tar.xz` | XZ |
| `package-android` | 4 architectures | `.tar.xz`, `.xz` | XZ |
| `package-watchos` | 2 architectures | `.tar.xz` | XZ |
| `package-tvos` | 2 architectures | `.tar.xz` | XZ |
| `package-qnx` | 1 architecture | `.tar.xz`, `.xz` | XZ |
| `package-apple-universal` | macOS, iOS, watchOS, tvOS | `.dylib.xz`, `.dylib.gz` | XZ, gzip |

Sources: [.github/workflows/ci.yml:447-758]()

---

# Page: Development Guide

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

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [BSDmakefile](BSDmakefile)
- [Makefile](Makefile)
- [README.md](README.md)
- [configure](configure)
- [configure.bat](configure.bat)
- [make.bat](make.bat)
- [tools/ensure-submodules.py](tools/ensure-submodules.py)

</details>



This document provides detailed instructions for building Frida from source code. It covers the build process, submodule initialization, platform-specific requirements (particularly Apple code-signing), configure options, and the underlying Meson-based build architecture.

For information about installing prebuilt binaries, see [Installation](#1.2). For details on dependency management with Git submodules and `.wrap` files, see [Dependency Management](#2.2).

## Prerequisites

Building Frida requires the following tools:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Python | 3.x | Build orchestration and Meson backend |
| Git | 2.x | Submodule management |
| Make (or GMake on BSD) | Any recent version | Build entry point |
| C/C++ Compiler | Platform-dependent | Compilation of native components |

Additional platform-specific requirements are documented in the [Platform-Specific Configuration](#platform-specific-configuration) section below.

**Sources:** [README.md:1-63]()

## Build Process Overview

The Frida build system provides a unified interface through platform-specific entry points that abstract the underlying Meson build system. The following diagram illustrates the build process flow:

```mermaid
graph TB
    subgraph "Entry Points"
        UNIX["Unix/Linux/macOS<br/>./configure<br/>make"]
        WIN["Windows<br/>configure.bat<br/>make.bat"]
        BSD["FreeBSD<br/>BSDmakefile → gmake"]
    end
    
    subgraph "Bootstrap Check"
        CHECK{"releng/meson/meson.py<br/>exists?"}
        ENSURE["tools/ensure-submodules.py"]
    end
    
    subgraph "Python Entry Points"
        CONF_PY["releng.meson_configure"]
        MAKE_PY["releng.meson_make"]
    end
    
    subgraph "Build Backend"
        MESON["Meson Build System<br/>(via releng)"]
    end
    
    subgraph "Outputs"
        DEVKIT["Development Kits<br/>frida-gum-devkit<br/>frida-core-devkit"]
        RUNTIME["Runtime Components<br/>frida-server<br/>frida-gadget<br/>frida-inject"]
        BINDINGS["Language Bindings<br/>Python wheels<br/>Node.js prebuilds"]
    end
    
    UNIX --> CHECK
    WIN --> CHECK
    BSD --> UNIX
    
    CHECK -->|"No"| ENSURE
    CHECK -->|"Yes"| CONF_PY
    CHECK -->|"Yes"| MAKE_PY
    
    ENSURE --> CONF_PY
    ENSURE --> MAKE_PY
    
    CONF_PY --> MESON
    MAKE_PY --> MESON
    
    MESON --> DEVKIT
    MESON --> RUNTIME
    MESON --> BINDINGS
```

**Sources:** [Makefile:1-15](), [configure:1-14](), [configure.bat:1-23](), [make.bat:1-24](), [BSDmakefile:1-7]()

## Submodule Initialization

Frida uses Git submodules to manage dependencies on core components and language bindings. The build system automatically initializes required submodules if they are not present.

### Automatic Bootstrap Mechanism

The build entry points check for the presence of `releng/meson/meson.py` and invoke `tools/ensure-submodules.py` if missing:

```mermaid
graph TB
    START["Build Invoked"]
    CHECK{"releng/meson/meson.py<br/>exists?"}
    SCRIPT["tools/ensure-submodules.py"]
    
    subgraph "Submodule Initialization"
        RELENG["1. Initialize releng submodule"]
        RELENG_DEPS["2. Initialize releng dependencies"]
        CORE["3. Initialize frida-gum<br/>and frida-core"]
    end
    
    PROCEED["Continue with Build"]
    
    START --> CHECK
    CHECK -->|"No"| SCRIPT
    CHECK -->|"Yes"| PROCEED
    
    SCRIPT --> RELENG
    RELENG --> RELENG_DEPS
    RELENG_DEPS --> CORE
    CORE --> PROCEED
```

The `ensure-submodules.py` script performs a staged initialization:

1. **releng submodule**: Fetched first as it contains the Meson build system wrapper
2. **releng dependencies**: The releng submodule has its own submodules that are initialized
3. **Core components**: `frida-gum` and `frida-core` are initialized by default

The script uses shallow clones (`--depth 1`) to minimize download time: [tools/ensure-submodules.py:8]()

```python
UPDATE_FLAGS = ["--init", "--depth", "1"]
```

**Sources:** [tools/ensure-submodules.py:1-43](), [Makefile:10-12](), [configure:7](), [configure.bat:14-17](), [make.bat:14-17]()

## Basic Build

### Configuration

The `configure` script initializes the build directory and allows customization of build options:

```bash
./configure [OPTIONS]
```

Common configuration options:

| Option | Description | Example |
|--------|-------------|---------|
| `--prefix=PATH` | Installation directory | `--prefix=/usr/local` |
| `--enable-feature` | Enable optional features | `--enable-database` |
| `--disable-feature` | Disable features | `--disable-symbols` |

The configure script delegates to `releng.meson_configure.main()`: [configure:10-13]()

```python
exec "$PYTHON" \
    -c "import sys; sys.path.insert(0, sys.argv[1]); from releng.meson_configure import main; main()" \
    "$srcroot" \
    "$@"
```

**Platform-specific entry points:**

- **Unix/Linux/macOS**: `./configure` [configure:1-14]()
- **Windows**: `configure.bat` [configure.bat:1-23]()

### Compilation

After configuration, build with:

```bash
make
```

Or on Windows:

```cmd
make.bat
```

The `Makefile` delegates to `releng.meson_make.main()`: [Makefile:3-8]()

```python
@$(PYTHON) \
    -c "import sys; sys.path.insert(0, sys.argv[1]); from releng.meson_make import main; main()" \
    "$(shell pwd)" \
    ./build \
    $(MAKECMDGOALS)
```

The build directory is `./build` by default: [Makefile:7]()

**Sources:** [Makefile:1-15](), [configure:1-14](), [configure.bat:1-23](), [make.bat:1-24](), [README.md:22-27]()

## Platform-Specific Configuration

### Apple Operating Systems (macOS, iOS, watchOS, tvOS)

Building for Apple platforms requires code-signing certificates. Without proper certificates, binaries will fail to execute due to code-signing requirements.

#### Certificate Setup

1. **Check for existing certificates:**

```bash
security find-identity -v -p codesigning
```

Expected output format:
```
1) XXXXX "Apple Development: user@mail.com (XXXXX)"
```

2. **Create certificate if needed:**

If no certificate exists, follow Apple's documentation: https://help.apple.com/xcode/mac/current/#/dev154b28f09

3. **Export certificate identifiers:**

```bash
export MACOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
export IOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
export WATCHOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
export TVOS_CERTID="Apple Development: user@mail.com (XXXXXXXXXX)"
```

4. **Build:**

```bash
make
```

The build system will use these environment variables to sign all binaries for their respective platforms.

**Sources:** [README.md:36-58]()

### Windows

On Windows, use the batch file entry points:

```cmd
configure.bat [OPTIONS]
make.bat
```

The batch files check for Python and invoke the same Python modules as the Unix scripts: [make.bat:19-23](), [configure.bat:19-22]()

### Linux and BSD

**Linux**: Use standard `./configure` and `make` commands.

**FreeBSD**: The `BSDmakefile` automatically delegates to GNU Make:

```makefile
.DEFAULT:
	@gmake ${.MAKEFLAGS} ${.TARGETS}
```

This ensures FreeBSD's Make invokes `gmake` with the same targets: [BSDmakefile:3-4]()

**Sources:** [configure.bat:1-23](), [make.bat:1-24](), [BSDmakefile:1-7]()

## Build Backend Architecture

The following diagram shows how the Makefile-based interface wraps the Meson build system through the `releng` submodule:

```mermaid
graph TB
    subgraph "User Interface Layer"
        MAKE["make / gmake / make.bat"]
        CONFIGURE["./configure / configure.bat"]
    end
    
    subgraph "Python Wrapper Layer"
        MESON_MAKE["releng.meson_make.main()"]
        MESON_CONF["releng.meson_configure.main()"]
    end
    
    subgraph "releng Submodule"
        RELENG_DIR["releng/"]
        MESON_DIR["releng/meson/"]
        MESON_PY["releng/meson/meson.py"]
    end
    
    subgraph "Build Configuration"
        BUILD_DIR["./build/"]
        MESON_BUILD["meson.build files"]
        WRAP_FILES[".wrap files"]
    end
    
    subgraph "Submodules"
        GUM["subprojects/frida-gum"]
        CORE["subprojects/frida-core"]
        PYTHON["subprojects/frida-python"]
        NODE["subprojects/frida-node"]
        OTHERS["subprojects/frida-*"]
    end
    
    CONFIGURE --> MESON_CONF
    MAKE --> MESON_MAKE
    
    MESON_CONF --> RELENG_DIR
    MESON_MAKE --> RELENG_DIR
    
    RELENG_DIR --> MESON_PY
    
    MESON_PY --> BUILD_DIR
    MESON_PY --> MESON_BUILD
    MESON_PY --> WRAP_FILES
    
    MESON_BUILD --> GUM
    MESON_BUILD --> CORE
    MESON_BUILD --> PYTHON
    MESON_BUILD --> NODE
    MESON_BUILD --> OTHERS
```

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `releng` | Git submodule at `releng/` | Contains Meson build system and release engineering tools |
| `releng.meson_configure` | Python module in releng | Wraps Meson configuration |
| `releng.meson_make` | Python module in releng | Wraps Meson build execution |
| `./build` | Build output directory | Default location for build artifacts |

The Python wrapper modules are dynamically imported by modifying `sys.path`: [Makefile:5](), [configure:11]()

```python
sys.path.insert(0, sys.argv[1])
from releng.meson_configure import main
```

**Sources:** [Makefile:1-15](), [configure:1-14](), [.gitmodules:28-30]()

## Build Targets and Artifacts

The build process generates three categories of outputs:

### Development Kits

C/C++ headers and libraries for embedding Frida:

| Artifact | Description |
|----------|-------------|
| `frida-gum-devkit` | Low-level instrumentation library |
| `frida-gumjs-devkit` | JavaScript instrumentation bindings |
| `frida-core-devkit` | High-level Frida API |

### Runtime Components

Deployable binaries for target systems:

| Component | Description |
|-----------|-------------|
| `frida-server` | Target device agent |
| `frida-gadget` | Dynamic library for injection |
| `frida-portal` | Portal service for remote connections |
| `frida-inject` | Process injection utility |

### Language Bindings

Language-specific packages:

| Binding | Output Format |
|---------|---------------|
| Python | `.whl` wheel files |
| Node.js | Prebuild archives |
| Swift | Swift packages |
| .NET | Assemblies |
| QML | QML modules |

**Sources:** [.gitmodules:1-30](), [README.md:1-63]()

## CLI Tools Setup

After building Frida, the CLI tools require additional Python packages:

```bash
pip install colorama prompt-toolkit pygments
```

These packages provide:
- `colorama`: Cross-platform colored terminal output
- `prompt-toolkit`: Interactive command-line interface
- `pygments`: Syntax highlighting

Once installed, the following tools become available:
- `frida`: Interactive REPL
- `frida-ps`: List processes
- `frida-ls-devices`: List connected devices
- `frida-kill`: Kill processes
- `frida-trace`: Dynamic function tracing
- `frida-discover`: Protocol discovery

**Sources:** [README.md:29-34]()

## Common Build Targets

The Makefile accepts standard targets through the `$(MAKECMDGOALS)` variable: [Makefile:8]()

| Target | Description |
|--------|-------------|
| `make` | Build all components (default) |
| `make clean` | Remove build artifacts |
| `make install` | Install to configured prefix |
| `make test` | Run test suite |

Additional targets are defined by the Meson backend in the releng submodule.

**Sources:** [Makefile:1-15]()

## Troubleshooting

### Submodule Initialization Failures

If `ensure-submodules.py` fails, manually initialize submodules:

```bash
git submodule update --init --depth 1 releng
cd releng && git submodule update --init --depth 1 && cd ..
git submodule update --init --depth 1 subprojects/frida-gum
git submodule update --init --depth 1 subprojects/frida-core
```

### Python Version Issues

The build system prefers `python3` but falls back to `python`: [Makefile:1](), [configure:3]()

```bash
PYTHON ?= $(shell which python3 >/dev/null && echo python3 || echo python)
```

Explicitly set the Python interpreter:

```bash
PYTHON=/path/to/python3 make
```

### Apple Code-Signing Errors

Ensure environment variables are set before invoking `make`:

```bash
export MACOS_CERTID="..."
export IOS_CERTID="..."
# ... other certificate IDs
make
```

Missing or incorrect certificate IDs will result in code-signing failures during the build.

**Sources:** [Makefile:1](), [configure:3](), [README.md:36-58](), [tools/ensure-submodules.py:28-34]()

---

# Page: Dependency Management

# Dependency Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/scripts/repo.py](.github/scripts/repo.py)
- [.gitmodules](.gitmodules)
- [BSDmakefile](BSDmakefile)
- [Makefile](Makefile)
- [configure](configure)
- [configure.bat](configure.bat)
- [make.bat](make.bat)
- [tools/ensure-submodules.py](tools/ensure-submodules.py)

</details>



This document explains how Frida manages its dependencies through two complementary mechanisms: Git submodules for repository-level organization and Meson wrap files for precise dependency versioning. The dependency management system ensures that all required components are available before build operations begin and provides automated workflows for updating dependencies across the entire Frida ecosystem.

For information about the overall build process, see [Building from Source](#2.1). For details about the project's modular structure, see [Project Structure](#2.3). For release workflows that utilize these dependency management features, see [Release Process](#4.3).

## Git Submodule Architecture

Frida uses Git submodules to manage its dependencies, with each major component maintained as a separate repository. This modular approach allows independent development and versioning of different Frida components while maintaining a cohesive build system.

### Submodule Configuration

The complete dependency structure is defined in [.gitmodules:1-31](), which specifies the mapping between local submodule paths and their corresponding GitHub repositories.

```mermaid
graph TB
    subgraph "Main Repository"
        MR["frida (main repo)"]
    end
    
    subgraph "Core Dependencies"
        MR --> FG["frida-gum<br/>subprojects/frida-gum"]
        MR --> FC["frida-core<br/>subprojects/frida-core"] 
        MR --> REL["releng<br/>releng/"]
    end
    
    subgraph "Language Bindings"
        MR --> FP["frida-python<br/>subprojects/frida-python"]
        MR --> FN["frida-node<br/>subprojects/frida-node"]
        MR --> FSW["frida-swift<br/>subprojects/frida-swift"]
        MR --> FCLR["frida-clr<br/>subprojects/frida-clr"]
        MR --> FQ["frida-qml<br/>subprojects/frida-qml"]
        MR --> FGO["frida-go<br/>subprojects/frida-go"]
    end
    
    subgraph "Tools"
        MR --> FT["frida-tools<br/>subprojects/frida-tools"]
    end
```

Sources: [.gitmodules:1-31]()

### Component Categories

| Category | Components | Purpose |
|----------|------------|---------|
| **Core Dependencies** | `frida-gum`, `frida-core`, `releng` | Essential instrumentation engine and build system |
| **Language Bindings** | `frida-python`, `frida-node`, `frida-swift`, `frida-clr`, `frida-qml`, `frida-go` | API bindings for different programming languages |
| **Tools** | `frida-tools` | Command-line utilities and scripts |

Sources: [.gitmodules:1-31]()

## Dependency Resolution Process

The dependency resolution system automatically ensures required submodules are present before build operations begin. This process is integrated into all entry points of the build system.

### Build System Integration

```mermaid
graph TD
    subgraph "Entry Points"
        MAKE["make (Makefile)"]
        CONF["configure"]
        WINMAKE["make.bat"]
        WINCONF["configure.bat"]
    end
    
    subgraph "Dependency Check"
        CHECK["Check releng/meson/meson.py exists"]
        ENSURE["tools/ensure-submodules.py"]
    end
    
    subgraph "Build Systems"
        MESONMAKE["releng.meson_make.main()"]
        MESONCONF["releng.meson_configure.main()"]
    end
    
    MAKE --> CHECK
    CONF --> CHECK  
    WINMAKE --> CHECK
    WINCONF --> CHECK
    
    CHECK --> |"Missing"| ENSURE
    CHECK --> |"Present"| MESONMAKE
    CHECK --> |"Present"| MESONCONF
    
    ENSURE --> MESONMAKE
    ENSURE --> MESONCONF
```

Sources: [Makefile:10-12](), [configure:7](), [make.bat:14-17](), [configure.bat:14-17]()

### Dependency Resolution Logic

The `ensure-submodules.py` script implements a two-stage dependency resolution process:

1. **Critical Dependencies**: Always fetches `releng` submodule first, as it contains the build system
2. **Project Dependencies**: Fetches core project dependencies (`frida-gum`, `frida-core`) or user-specified modules

```mermaid
graph TD
    subgraph "ensure-submodules.py Flow"
        START["Script Start"]
        CHECKREL["Check releng/meson/meson.py"]
        FETCHREL["Fetch releng submodule"]
        FETCHRELSUB["Fetch releng sub-submodules"]
        CHECKARGS["Parse arguments"]
        DEFAULT["Default: frida-gum, frida-core"]
        CHECKCORE["Check each core dependency"]
        FETCHCORE["Fetch missing dependencies"]
        END["Script Complete"]
    end
    
    START --> CHECKREL
    CHECKREL --> |"Missing"| FETCHREL
    CHECKREL --> |"Present"| CHECKARGS
    FETCHREL --> FETCHRELSUB
    FETCHRELSUB --> CHECKARGS
    CHECKARGS --> |"No args"| DEFAULT
    CHECKARGS --> |"With args"| CHECKCORE
    DEFAULT --> CHECKCORE
    CHECKCORE --> |"Missing"| FETCHCORE
    CHECKCORE --> |"Present"| END
    FETCHCORE --> END
```

Sources: [tools/ensure-submodules.py:11-35]()

## Critical Dependencies

### The `releng` Submodule

The `releng` (release engineering) submodule is the most critical dependency, containing the Meson build system and release management tools. It is always checked and fetched first in the dependency resolution process.

**Detection Logic**: [tools/ensure-submodules.py:19](), [Makefile:11]()
- Checks for existence of `releng/meson/meson.py`
- If missing, triggers immediate fetch with `--init --depth 1` flags

**Nested Dependencies**: The `releng` submodule itself contains sub-submodules that are automatically updated during the fetch process [tools/ensure-submodules.py:22]().

### Core Project Dependencies  

When no specific modules are requested, the system defaults to ensuring two core dependencies are available:

| Dependency | Path | Purpose |
|------------|------|---------|
| `frida-gum` | `subprojects/frida-gum` | Core instrumentation engine |
| `frida-core` | `subprojects/frida-core` | Core Frida components and APIs |

**Default Behavior**: [tools/ensure-submodules.py:13-14]()
```python
names = ["frida-gum", "frida-core"]
```

### Dependency Verification

The system verifies submodule presence by checking for the existence of `meson.build` files in each submodule directory [tools/ensure-submodules.py:25]():

```python
if not (SOURCE_ROOT / relpath / "meson.build").exists():
```

This approach ensures that submodules are not only cloned but also contain the expected build configuration files.

Sources: [tools/ensure-submodules.py:18-27](), [Makefile:11](), [configure:7](), [make.bat:14-17](), [configure.bat:14-17]()

## Submodule Update Strategy

The dependency management system uses a shallow clone strategy optimized for build environments:

**Update Flags**: [tools/ensure-submodules.py:8]()
- `--init`: Initialize submodules that haven't been initialized
- `--depth 1`: Perform shallow clone with minimal history

This approach minimizes network traffic and storage requirements while ensuring all necessary code is available for builds.

Sources: [tools/ensure-submodules.py:8-27]()

---

# Page: Project Structure

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.gitmodules](.gitmodules)

</details>



This page outlines the procedures and standards for contributing to the Frida project. It covers the development workflow, code standards, and the pull request process. For information about building Frida from source, see [Building from Source](#2.1). For details on dependency management, see [Dependency Management](#2.2).

## Table of Contents

- [Development Environment Setup](#development-environment-setup)
- [Contribution Workflow](#contribution-workflow)
- [Code Standards](#code-standards)
- [Pull Request Process](#pull-request-process)
- [Continuous Integration](#continuous-integration)
- [Platform-Specific Guidelines](#platform-specific-guidelines)

## Development Environment Setup

Before contributing to Frida, ensure you have the necessary development environment set up. Frida supports multiple platforms and architectures, which requires specific setup procedures.

### Prerequisites

- Git
- Python 3
- Compiler toolchain appropriate for your target platform
- Meson build system (automatically downloaded by the build scripts)

### Cloning the Repository

```bash
git clone https://github.com/frida/frida.git
cd frida
```

### Initializing Submodules

Frida uses Git submodules for its components. The repository provides a helper script to initialize required submodules:

```bash
python tools/ensure-submodules.py
```

For specific components, you can specify them as arguments:

```bash
python tools/ensure-submodules.py frida-core frida-python
```

Sources: [tools/ensure-submodules.py:1-42]()

### Configuring the Build

Frida provides platform-specific configuration scripts:

- Unix-like systems: `./configure`
- Windows: `configure.bat`

These scripts support various options to customize the build:

```bash
./configure --help  # View available options
```

Common configuration options include:

- `--prefix=PATH`: Installation directory
- `--enable-shared`: Build shared libraries
- `--enable-static`: Build static libraries
- `--enable-maintainer-mode`: Enable maintainer mode

Sources: [configure:1-14](), [configure.bat:1-23]()

## Contribution Workflow

```mermaid
flowchart TD
    subgraph "Development Process"
        Clone["Clone Repository"] --> Submodules["Initialize Submodules"]
        Submodules --> Branch["Create Feature Branch"]
        Branch --> Develop["Make Changes"]
        Develop --> Build["Build and Test Locally"]
        Build --> PR["Create Pull Request"]
    end
    
    subgraph "Review Process"
        PR --> CIBuild["CI Builds and Tests"]
        CIBuild --> Review["Code Review"]
        Review --> |"Changes Requested"| Develop
        Review --> |"Approved"| Merge["Merge to Main"]
    end
    
    subgraph "Release Process"
        Merge --> Tag["Create Release Tag"]
        Tag --> Release["Automated Release Build"]
        Release --> Publish["Publish Packages"]
    end
```

### Step 1: Fork and Clone

1. Fork the Frida repository on GitHub
2. Clone your fork locally
3. Set the original repository as the upstream remote:
   ```bash
   git remote add upstream https://github.com/frida/frida.git
   ```

### Step 2: Create a Branch

Create a feature branch with a descriptive name:

```bash
git checkout -b feature/your-feature-name
```

### Step 3: Make Changes

Make your changes following the code standards described below.

### Step 4: Build and Test

Build and test your changes locally:

```bash
# On Unix-like systems
./configure
make

# On Windows
configure.bat
make.bat
```

Sources: [Makefile:1-14](), [make.bat:1-24]()

### Step 5: Commit Changes

Make small, focused commits with clear messages:

```bash
git commit -m "component: brief description of changes"
```

The commit message format should be:
- Start with the component name followed by a colon
- Use present tense (e.g., "add" not "added")
- Be concise but descriptive

### Step 6: Submit a Pull Request

1. Push your branch to your fork
2. Create a pull request against the main branch of the Frida repository
3. Provide a clear description of the changes and the problem they solve

## Code Standards

Frida maintains consistent code quality through adherence to specific standards.

### General Guidelines

- Write clear, readable code with consistent indentation
- Use descriptive variable and function names
- Add comments for complex logic
- Keep functions focused on a single responsibility
- Avoid platform-specific code when possible, or provide cross-platform alternatives

### Language-Specific Standards

Frida is composed of multiple components written in different languages. Each language has its own specific standards:

```mermaid
graph LR
    subgraph "Code Standards"
        C["C/C++ Code"]
        Python["Python Code"]
        JavaScript["JavaScript Code"]
        TypeScript["TypeScript Code"]
    end
    
    C --> C_Standards["- 2 spaces indentation
- Unix-style line endings
- K&R brace style
- Clear error handling"]
    
    Python --> Python_Standards["- PEP 8 compliant
- Type hints when possible
- Docstrings for public APIs"]
    
    JavaScript --> JS_Standards["- 2 spaces indentation
- ES6+ features
- JSDoc comments"]
    
    TypeScript --> TS_Standards["- 2 spaces indentation
- Strong typing
- Interface-based design"]
```

### Documentation

- Document public APIs with clear descriptions, parameters, and return values
- Update relevant documentation when making changes
- Include examples for complex functionality

## Pull Request Process

### PR Requirements

1. **Description**: Clear description of changes and their purpose
2. **Tests**: Include appropriate tests for new functionality
3. **Documentation**: Update documentation as needed
4. **Compatibility**: Ensure changes work across supported platforms
5. **Commit History**: Clean, logical commit history

### Review Process

1. Automated CI checks will run on your PR
2. Maintainers will review the code and provide feedback
3. Address any feedback by making additional commits to your branch
4. Once approved, a maintainer will merge the PR

### After Merging

After your PR is merged:

1. The changes will be included in the next release
2. For significant features, they may be highlighted in release notes

Sources: [.github/workflows/ci.yml:1-147]()

## Continuous Integration

Frida employs a comprehensive CI/CD pipeline to ensure code quality across multiple platforms and architectures.

```mermaid
flowchart TD
    PR["Pull Request"] --> GHActions["GitHub Actions"]
    PR --> Cirrus["Cirrus CI (FreeBSD)"]
    
    subgraph "GitHub Actions Pipeline"
        GHActions --> BuildMatrix["Build Matrix
        - Windows (x86, x86_64)
        - macOS (x86_64, arm64, arm64e)
        - Linux (multiple archs)
        - iOS, Android, etc."]
        
        BuildMatrix --> Tests["Run Tests"]
        Tests --> Results["Report Results"]
    end
    
    subgraph "Cirrus CI Pipeline"
        Cirrus --> FreeBSDBuilds["FreeBSD Builds"]
        FreeBSDBuilds --> FreeBSDTests["FreeBSD Tests"]
    end
    
    Results --> |"Success"| MergeReady["Ready for Merge"]
    Results --> |"Failure"| FixNeeded["Fixes Needed"]
    FreeBSDTests --> |"Success"| MergeReady
    FreeBSDTests --> |"Failure"| FixNeeded
```

### CI Workflow

1. When a PR is created, GitHub Actions and Cirrus CI automatically run builds
2. The CI builds Frida on multiple platforms and architectures
3. Test suites are executed to verify functionality
4. Build artifacts are generated and stored

### Debugging CI Issues

If CI builds fail:

1. Check the build logs for specific errors
2. Test the failing configuration locally if possible
3. Make necessary fixes and push additional commits
4. CI will automatically run on the new commits

Sources: [.github/workflows/ci.yml:12-480](), [.cirrus.yml:1-115]()

## Platform-Specific Guidelines

### Windows

- Ensure changes work on both x86 and x86_64 architectures
- Test with both MinGW and MSVC toolchains
- Use Windows-specific APIs carefully and provide alternatives

### macOS/iOS

- Consider both Intel (x86_64) and Apple Silicon (arm64/arm64e) architectures
- Follow Apple's guidelines for code signing
- Test on physical devices when making iOS-specific changes

### Linux

- Support both glibc and musl libc variants
- Consider various architectures (x86, x86_64, arm, arm64, etc.)
- Ensure compatibility with both desktop and embedded distributions

### FreeBSD

- Test changes on FreeBSD when modifying platform-specific code
- FreeBSD builds are managed through Cirrus CI

### Android

- Test on various Android API levels
- Consider both root and non-root scenarios
- Test on physical devices when possible

Sources: [.github/workflows/ci.yml:481-790](), [.cirrus.yml:1-114]()

## Release Process

Frida follows a structured release process that is largely automated through the CI/CD pipeline. Contributors should understand this process to properly time and coordinate their changes.

### Release Criteria

- Features and fixes are merged into the `main` branch
- When ready for release, a tag is created
- The CI system automatically builds and publishes the release

### Version Numbering

Frida follows semantic versioning (SemVer):
- MAJOR: Incompatible API changes
- MINOR: Backward-compatible functionality
- PATCH: Backward-compatible bug fixes

### Package Publication

When a release tag is pushed, the CI automatically:
1. Builds packages for all supported platforms
2. Publishes to:
   - GitHub Releases
   - PyPI (Python packages)
   - npm (Node.js packages)
   - Debian packages (APT repositories)

Sources: [.github/workflows/ci.yml:13-146]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitmodules](.gitmodules)

</details>



Frida's architecture comprises multiple specialized components that work together to provide dynamic instrumentation capabilities. Each major component is maintained as a separate Git submodule, enabling independent development while ensuring coordinated releases through the main repository's build system.

This page provides an overview of the major component categories:
- **Core Libraries** (page 3.1) - `frida-gum` and `frida-core` provide the fundamental instrumentation engine
- **Language Bindings** (page 3.2) - Language-specific wrappers for Python, Node.js, Swift, .NET, QML, and Go
- **CLI Tools** (page 3.3) - Command-line utilities in the `frida-tools` package
- **Runtime Components** (page 3.4) - `frida-server`, `frida-gadget`, `frida-portal`, and `frida-inject`

## Submodule Organization

Frida is structured as a collection of specialized components, each maintained as separate Git repositories and integrated through Git submodules. This modular design allows independent development and versioning of different functionality areas while maintaining coordinated releases.

## Component Architecture

All Frida components are integrated as Git submodules defined in `.gitmodules`. The submodules are organized in two directories:

| Submodule Path | Repository URL | Component Type |
|----------------|----------------|----------------|
| `subprojects/frida-gum` | `https://github.com/frida/frida-gum.git` | Core Library |
| `subprojects/frida-core` | `https://github.com/frida/frida-core.git` | Core Library |
| `subprojects/frida-python` | `https://github.com/frida/frida-python.git` | Language Binding |
| `subprojects/frida-node` | `https://github.com/frida/frida-node.git` | Language Binding |
| `subprojects/frida-swift` | `https://github.com/frida/frida-swift.git` | Language Binding |
| `subprojects/frida-clr` | `https://github.com/frida/frida-clr.git` | Language Binding |
| `subprojects/frida-qml` | `https://github.com/frida/frida-qml.git` | Language Binding |
| `subprojects/frida-go` | `https://github.com/frida/frida-go` | Language Binding |
| `subprojects/frida-tools` | `https://github.com/frida/frida-tools.git` | CLI Tools |
| `releng/` | `https://github.com/frida/releng.git` | Build Infrastructure |

**Component Dependency Structure**

```mermaid
graph TB
    subgraph "subprojects/"
        FridaGum["frida-gum/<br/>Instrumentation Engine"]
        FridaCore["frida-core/<br/>High-Level Framework"]
        
        FridaPython["frida-python/<br/>Python API"]
        FridaNode["frida-node/<br/>Node.js API"]
        FridaSwift["frida-swift/<br/>Swift API"]
        FridaCLR["frida-clr/<br/>.NET API"]
        FridaQML["frida-qml/<br/>QML Plugin"]
        FridaGo["frida-go/<br/>Go Bindings"]
        
        FridaTools["frida-tools/<br/>CLI Utilities"]
    end
    
    subgraph "releng/"
        Releng["Build System<br/>& Tooling"]
    end
    
    FridaCore --> FridaGum
    FridaPython --> FridaCore
    FridaNode --> FridaCore
    FridaSwift --> FridaCore
    FridaCLR --> FridaCore
    FridaQML --> FridaCore
    FridaGo --> FridaCore
    FridaTools --> FridaPython
```

Sources: [.gitmodules:1-31]()

## Build Artifacts and Output Structure

The Frida build system produces three categories of artifacts for each supported platform:

**Build Artifact Types**

```mermaid
graph LR
    subgraph "Build System"
        Configure["./configure<br/>--enable-*"]
        Make["make"]
        Install["make install"]
    end
    
    subgraph "Output: $FRIDA_PREFIX/"
        Devkits["lib/frida/devkits/<br/>gum/, gumjs/, core/"]
        Runtime["bin/<br/>frida-server<br/>frida-portal<br/>frida-inject"]
        Gadget["lib/frida/<br/>32/frida-gadget.dll<br/>64/frida-gadget.dll<br/>frida-gadget.dylib"]
        Bindings["wheels/*.whl<br/>prebuilds/*.tar.gz<br/>bin/Frida.dll<br/>lib/qml/"]
    end
    
    Configure --> Make
    Make --> Install
    Install --> Devkits
    Install --> Runtime
    Install --> Gadget
    Install --> Bindings
```

**Development Kits (DevKits)**

DevKits provide C/C++ headers and libraries for embedding Frida functionality:

| Artifact Name | Install Path | CI Upload Name | Contents |
|---------------|--------------|----------------|----------|
| Gum DevKit | `$FRIDA_PREFIX/lib/frida/devkits/gum/` | `frida-gum-devkit-{platform}-{arch}` | Headers, static library |
| GumJS DevKit | `$FRIDA_PREFIX/lib/frida/devkits/gumjs/` | `frida-gumjs-devkit-{platform}-{arch}` | Headers, static library |
| Core DevKit | `$FRIDA_PREFIX/lib/frida/devkits/core/` | `frida-core-devkit-{platform}-{arch}` | Headers, static library |

Sources: [.github/workflows/ci.yml:833-846](), [.github/workflows/ci.yml:1140-1160]()

**Runtime Components**

Standalone executables and libraries deployed to target systems:

| Component | Install Path | CI Upload Name | Platform Support |
|-----------|--------------|----------------|------------------|
| `frida-server` | `$FRIDA_PREFIX/bin/frida-server` | `frida-server-{platform}-{arch}` | All platforms |
| `frida-portal` | `$FRIDA_PREFIX/bin/frida-portal` | `frida-portal-{platform}-{arch}` | Desktop, mobile |
| `frida-inject` | `$FRIDA_PREFIX/bin/frida-inject` | `frida-inject-{platform}-{arch}` | Desktop, Android, QNX |
| `frida-gadget` | `$FRIDA_PREFIX/lib/frida/{32,64}/frida-gadget.{dll,dylib,so}` | `frida-gadget-{platform}-{arch}` | All platforms |

Sources: [.github/workflows/ci.yml:848-873](), [.github/workflows/ci.yml:1162-1181]()

**Language Binding Packages**

Platform-specific packages for language integrations:

| Binding | Build Output | Package Format | CI Upload Name |
|---------|--------------|----------------|----------------|
| Python | `$FRIDA_PREFIX/wheels/*.whl` | Python wheel | `frida-python-{platform}-{arch}` |
| Node.js | `$FRIDA_PREFIX/prebuilds/*.tar.gz` | Node-API prebuild | `frida-node-{platform}-{arch}` |
| .NET | `$FRIDA_PREFIX/bin/Frida.dll` | .NET assembly | `frida-clr-{platform}-{arch}` |
| QML | `$FRIDA_PREFIX/lib/qml/` | Qt plugin directory | `frida-qml-{platform}-{arch}` |

Sources: [.github/workflows/ci.yml:874-883](), [.github/workflows/ci.yml:884-916](), [.github/workflows/ci.yml:917-933]()

## Core Libraries (Page 3.1)

The core libraries provide the fundamental instrumentation engine and high-level framework:

**frida-gum** (`subprojects/frida-gum`)

Low-level instrumentation engine implementing code interception, hooking, and memory manipulation. Build artifacts:
- `frida-gum-devkit`: C API headers and libraries for code instrumentation
- `frida-gumjs-devkit`: JavaScript runtime for scripting instrumentation logic
- `gum-graft`: Binary grafting utility (macOS x86_64/arm64 only)

CI artifact names: `frida-gum-devkit-{platform}-{arch}`, `frida-gumjs-devkit-{platform}-{arch}`, `gum-graft-macos-{arch}`

Sources: [.github/workflows/ci.yml:1140-1155](), [.gitmodules:1-3]()

**frida-core** (`subprojects/frida-core`)

High-level framework providing process management, RPC communication, and script execution. Build artifacts:
- `frida-core-devkit`: C API headers and libraries
- `frida-server`: Remote instrumentation server (executable)
- `frida-portal`: Cluster node for distributed instrumentation (executable)
- `frida-inject`: Process injection tool (executable)
- `frida-agent.{dll,dylib,so}`: Injected agent library
- `frida-helper`: Helper process for privilege separation

CI artifact names: `frida-core-devkit-{platform}-{arch}`, `frida-server-{platform}-{arch}`, `frida-portal-{platform}-{arch}`, `frida-inject-{platform}-{arch}`

Sources: [.github/workflows/ci.yml:1156-1175](), [.github/workflows/ci.yml:827-831](), [.gitmodules:4-6]()

**releng** (`releng/`)

Build infrastructure submodule providing:
- Meson build system integration (`releng/meson/`)
- Platform toolchain management (`releng/deps.py`)
- Version coordination (`releng/frida_version.py`)
- Release engineering scripts

Sources: [.gitmodules:28-30](), [.cirrus.yml:53-54]()

## Language Bindings (Page 3.2)

Language bindings wrap `frida-core` functionality in language-specific APIs:

**frida-python** (`subprojects/frida-python`)

Python API providing `import frida` functionality. Build output:
- Extension module: `_frida.pyd` (Windows) or `_frida.abi3.so` (Unix)
- Wheel package: `frida-{version}-{pyver}-{platform}.whl`

The extension module location is determined at build time: `$FRIDA_PREFIX/lib/site-packages/frida/_frida.{pyd,abi3.so}`

CI packaging: [.github/workflows/ci.yml:874-883]()
Distribution: PyPI (production), TestPyPI (development)

Sources: [.github/workflows/ci.yml:106-111](), [.github/workflows/ci.yml:176-182](), [.gitmodules:7-9]()

**frida-node** (`subprojects/frida-node`)

Node.js bindings providing `require('frida')` API. Build output:
- Node-API prebuilds: `{platform}-{arch}.tar.gz`
- Installed to: `$FRIDA_PREFIX/prebuilds/`

Build process versions the package to `$FRIDA_VERSION` and creates platform-specific prebuilds for distribution via npm.

CI artifact names: `frida-node-{platform}-{arch}`

Sources: [.github/workflows/ci.yml:884-916](), [.github/workflows/ci.yml:1052-1082](), [.gitmodules:10-12]()

**frida-clr** (`subprojects/frida-clr`)

.NET bindings producing `Frida.dll` assembly. Supports C#, F#, and other CLR languages.

Build configuration: `--enable-frida-clr --host=windows-{arch}-md`
Output: `$FRIDA_PREFIX/bin/Frida.dll`
Platforms: Windows x86, x86_64 only (ARM64 not supported)

Sources: [.github/workflows/ci.yml:917-933](), [.gitmodules:16-18]()

**frida-qml** (`subprojects/frida-qml`)

Qt Quick/QML plugin for Qt-based applications. Requires Qt 6.7.0+.

Build configuration: `-Dfrida_qml=enabled` (requires Qt installation)
Output directory: `$FRIDA_PREFIX/lib/qml/`
Platforms: Windows x86_64, macOS x86_64, Linux x86_64

Sources: [.github/workflows/ci.yml:934-942](), [.github/workflows/ci.yml:796-801](), [.gitmodules:19-21]()

**frida-swift** (`subprojects/frida-swift`)

Swift Package Manager integration for iOS and macOS development.

Sources: [.gitmodules:13-15]()

**frida-go** (`subprojects/frida-go`)

Go module providing cgo bindings to frida-core. Requires Go toolchain and MinGW on Windows for cgo support.

Go module path verification: `$FRIDA_COMPILER_MOD = subprojects/frida-core/src/compiler/go.mod`

Sources: [.github/workflows/ci.yml:6-7](), [.github/workflows/ci.yml:782-794](), [.gitmodules:25-27]()

## CLI Tools (Page 3.3)

**frida-tools** (`subprojects/frida-tools`)

Command-line utilities built on `frida-python`:
- `frida`: Interactive REPL and script runner
- `frida-ps`: Process enumeration
- `frida-trace`: Function call tracer
- `frida-discover`: API discovery
- Additional instrumentation utilities

Distribution: PyPI package `frida-tools`, Debian repositories (production/development)

The tools are Python scripts that import the `frida` module and provide command-line interfaces for common instrumentation tasks.

Sources: [.github/workflows/ci.yml:112-115](), [.gitmodules:22-24]()

## Runtime Components (Page 3.4)

Runtime components are standalone executables and libraries for target system deployment:

**frida-server**

Remote instrumentation server that listens for client connections and manages instrumentation sessions.

Build locations by platform:
- Windows: `$FRIDA_PREFIX/bin/frida-server.exe`
- Unix-like: `$FRIDA_PREFIX/bin/frida-server`
- iOS/tvOS: `$FRIDA_PREFIX/usr/bin/frida-server`

Enabled via: `--enable-server` configure flag
CI uploads: `frida-server-{platform}-{arch}`

Sources: [.github/workflows/ci.yml:848-851](), [.github/workflows/ci.yml:1162-1165](), [.github/workflows/ci.yml:1308-1312]()

**frida-gadget**

Dynamic library injected into target processes for in-process instrumentation without external server.

Build locations by platform:
- Windows: `$FRIDA_PREFIX/lib/frida/{32,64}/frida-gadget.dll`
- macOS: `$FRIDA_PREFIX/lib/frida/frida-gadget.dylib`
- Linux: `$FRIDA_PREFIX/lib/frida/{32,64}/frida-gadget.so`
- iOS: `$FRIDA_PREFIX/usr/lib/frida/frida-gadget.dylib`

Enabled via: `--enable-gadget` configure flag
Universal binary creation: [.github/workflows/ci.yml:306-324]() (macOS), [.github/workflows/ci.yml:330-352]() (iOS)

Sources: [.github/workflows/ci.yml:862-873](), [.github/workflows/ci.yml:1176-1181]()

**frida-portal**

Cluster node for distributed instrumentation scenarios, enabling multiple Frida instances to coordinate.

Build locations: Same as `frida-server`
Enabled via: `--enable-portal` configure flag
Platforms: Desktop, mobile (not available on simulators)

Sources: [.github/workflows/ci.yml:853-856](), [.github/workflows/ci.yml:1167-1170]()

**frida-inject**

Process injection utility for attaching Frida agent to running processes.

Build locations: Same as `frida-server`
Enabled via: `--enable-inject` configure flag
Platforms: Desktop, Android, QNX, FreeBSD

Sources: [.github/workflows/ci.yml:857-861](), [.github/workflows/ci.yml:1171-1175]()

## Build Output and Installation Structure

**Component Build Output Structure**

When building Frida, components are installed to `$FRIDA_PREFIX` with the following structure:

```
$FRIDA_PREFIX/
├── bin/
│   ├── frida-server          # Remote instrumentation server
│   ├── frida-portal          # Cluster node
│   ├── frida-inject          # Process injection tool
│   └── gum-graft            # Binary grafting utility (macOS)
├── lib/
│   ├── frida/
│   │   ├── devkits/
│   │   │   ├── gum/         # frida-gum C/C++ headers and libraries
│   │   │   ├── gumjs/       # GumJS runtime headers and libraries
│   │   │   └── core/        # frida-core C/C++ headers and libraries
│   │   ├── 32/
│   │   │   └── frida-gadget.dll   # 32-bit gadget (Windows)
│   │   ├── 64/
│   │   │   ├── frida-gadget.dll   # 64-bit gadget (Windows)
│   │   │   └── frida-gadget.so    # 64-bit gadget (Linux/FreeBSD)
│   │   └── frida-gadget.dylib     # Universal gadget (macOS)
│   └── qml/                 # QML plugin modules
└── wheels/                  # Python wheel packages
```

Sources: [.github/workflows/ci.yml:839-852](), [.github/workflows/ci.yml:1146-1188](), [.cirrus.yml:69-88]()

**Component to Repository Mapping**

```mermaid
graph TB
    subgraph FileSystem["File System (subprojects/)"]
        GumDir["frida-gum/"]
        CoreDir["frida-core/"]
        PythonDir["frida-python/"]
        NodeDir["frida-node/"]
        SwiftDir["frida-swift/"]
        CLRDir["frida-clr/"]
        QMLDir["frida-qml/"]
        ToolsDir["frida-tools/"]
        GoDir["frida-go/"]
    end
    
    subgraph GitRepos["Git Repositories"]
        GumRepo["frida/frida-gum"]
        CoreRepo["frida/frida-core"]
        PythonRepo["frida/frida-python"]
        NodeRepo["frida/frida-node"]
        SwiftRepo["frida/frida-swift"]
        CLRRepo["frida/frida-clr"]
        QMLRepo["frida/frida-qml"]
        ToolsRepo["frida/frida-tools"]
        GoRepo["frida/frida-go"]
    end
    
    GumDir -.-> GumRepo
    CoreDir -.-> CoreRepo
    PythonDir -.-> PythonRepo
    NodeDir -.-> NodeRepo
    SwiftDir -.-> SwiftRepo
    CLRDir -.-> CLRRepo
    QMLDir -.-> QMLRepo
    ToolsDir -.-> ToolsRepo
    GoDir -.-> GoRepo
```

Sources: [.gitmodules:1-31]()

## Component Interdependencies

The components follow a layered dependency model where higher-level components build upon lower-level infrastructure:

1. **Foundation Layer**: `frida-gum` provides the core instrumentation primitives
2. **Service Layer**: `frida-core` builds upon `frida-gum` to provide higher-level services
3. **API Layer**: Language bindings integrate with `frida-core` to provide language-specific interfaces
4. **Tool Layer**: `frida-tools` utilizes the Python bindings to provide end-user utilities

The `releng` component operates independently as build infrastructure, providing tools and scripts used across all other components during development and release processes.

Each component maintains its own development lifecycle while participating in coordinated releases managed through the main repository's build system and CI/CD pipeline. This architecture enables independent feature development while ensuring compatibility across the entire ecosystem.

Sources: [.gitmodules:1-31]()

---

# Page: Core Libraries

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitmodules](.gitmodules)

</details>



This document details Frida's core C libraries that provide dynamic instrumentation capabilities. The core consists of two primary submodules (`frida-gum` and `frida-core`) and their JavaScript bridge layer (`frida-gumjs`). These libraries are built into development kits (devkits) that are distributed for embedding Frida into other applications.

For information about the language-specific interfaces that consume these core libraries, see [Language Bindings](#3.2). For runtime components that use these libraries, see [Frida Server and Gadget](#3.4).

## Overview

Frida's core instrumentation capabilities are packaged as three development kits, each serving a distinct purpose:

| Development Kit | Source Repository | Devkit Path | Primary Purpose |
|-----------------|------------------|-------------|-----------------|
| frida-gum-devkit | `subprojects/frida-gum` | `$PREFIX/lib/frida/devkits/gum/` | Low-level C instrumentation engine |
| frida-gumjs-devkit | `subprojects/frida-gum` | `$PREFIX/lib/frida/devkits/gumjs/` | JavaScript bridge for Gum |
| frida-core-devkit | `subprojects/frida-core` | `$PREFIX/lib/frida/devkits/core/` | High-level API and session management |

Each devkit is distributed as a self-contained header and library package for the target platform, allowing applications to embed Frida functionality without requiring the full build environment.

Sources: [.github/workflows/ci.yml:833-846](), [.gitmodules:1-6]()

## Core Library Architecture

The relationship between the core libraries follows a three-layer architecture, with each layer building upon the capabilities of the layer below:

**Core Library Layering**

```mermaid
graph TB
    subgraph "Layer 3: Application Interfaces"
        BINDINGS["Language Bindings<br/>frida-python, frida-node, frida-swift, frida-clr"]
        TOOLS["CLI Tools<br/>frida-tools"]
        EMBED["Embedded Applications<br/>Using devkits"]
    end
    
    subgraph "Layer 2: High-Level Services"
        COREAPI["frida-core<br/>Session management<br/>Communication protocol<br/>Process lifecycle"]
        AGENT["frida-agent.dylib/.so/.dll<br/>Injected into target process"]
    end
    
    subgraph "Layer 1: Instrumentation & Scripting"
        GUMJS["frida-gumjs<br/>JavaScript bridge (V8/QuickJS)<br/>User script runtime"]
        GUM["frida-gum<br/>Code instrumentation<br/>Memory operations<br/>Interceptor, Stalker"]
    end
    
    subgraph "Target Process"
        TARGET["Application Code<br/>System Libraries"]
    end
    
    BINDINGS --> COREAPI
    TOOLS --> COREAPI
    EMBED --> COREAPI
    EMBED --> GUMJS
    EMBED --> GUM
    
    COREAPI --> GUMJS
    COREAPI --> GUM
    AGENT --> GUMJS
    
    GUMJS --> GUM
    
    GUM --> TARGET
```

Sources: [.github/workflows/ci.yml:813-815](), [.gitmodules:1-6]()

## frida-gum: Instrumentation Engine

`frida-gum` is Frida's low-level C instrumentation library that provides the fundamental primitives for code manipulation and runtime introspection. It implements platform-specific instrumentation mechanisms and exposes them through a unified cross-platform API.

### Core Components

The frida-gum library consists of several specialized subsystems:

**frida-gum Component Architecture**

```mermaid
graph TB
    subgraph "frida-gum Core Subsystems"
        INTERCEPTOR["Interceptor<br/>Function hooking<br/>Call interception"]
        STALKER["Stalker<br/>Code tracing<br/>Dynamic recompilation"]
        MEMORYACCESS["MemoryAccessMonitor<br/>Memory access tracking"]
        CODEWRITER["CodeWriter/CodeRelocator<br/>Code generation<br/>Instruction relocation"]
        PROCESS["Process API<br/>Module enumeration<br/>Symbol resolution"]
        MEMORY["Memory API<br/>Allocation<br/>Protection"]
        ARCH["Architecture Support<br/>x86/x64/ARM/ARM64/MIPS"]
    end
    
    subgraph "Platform Backends"
        WINDOWS_BACKEND["Windows<br/>PE parsing<br/>SEH handling"]
        DARWIN_BACKEND["Darwin (macOS/iOS)<br/>Mach-O parsing<br/>dyld integration"]
        LINUX_BACKEND["Linux<br/>ELF parsing<br/>ptrace integration"]
        ANDROID_BACKEND["Android<br/>ART/Dalvik<br/>linker integration"]
    end
    
    subgraph "Output: frida-gum-devkit"
        DEVKIT_H["frida-gum.h<br/>Public API header"]
        DEVKIT_LIB["frida-gum-{platform}.a/.lib<br/>Static library"]
    end
    
    INTERCEPTOR --> DEVKIT_H
    STALKER --> DEVKIT_H
    MEMORYACCESS --> DEVKIT_H
    CODEWRITER --> DEVKIT_H
    PROCESS --> DEVKIT_H
    MEMORY --> DEVKIT_H
    
    ARCH --> WINDOWS_BACKEND
    ARCH --> DARWIN_BACKEND
    ARCH --> LINUX_BACKEND
    ARCH --> ANDROID_BACKEND
    
    INTERCEPTOR --> ARCH
    STALKER --> ARCH
    CODEWRITER --> ARCH
```

### Key APIs

The frida-gum-devkit exposes C APIs for direct instrumentation:

- **`Interceptor`**: Function interception API for hooking function calls
- **`Stalker`**: Code tracing engine for following execution flow
- **`MemoryAccessMonitor`**: Monitors memory read/write operations
- **`CodeWriter`** / **`CodeRelocator`**: Low-level code generation and relocation
- **`GumMemory`** APIs: Memory allocation, protection, and manipulation
- **`GumProcess`** / **`GumModule`**: Process and module introspection

### Build Configuration

frida-gum devkit is enabled during build configuration with the Meson option `-Dfrida-gum:devkits=gum`. The build produces a platform-specific static library and header file packaged in the devkit directory.

Sources: [.github/workflows/ci.yml:813](), [.github/workflows/ci.yml:833-836](), [.gitmodules:1-3]()

### Additional Tools

For macOS platforms, frida-gum also includes the `gum-graft` utility, a tool for code grafting operations. This tool is built when the `-Dfrida-gum:graft_tool=enabled` option is specified.

Sources: [.github/workflows/ci.yml:1132](), [.github/workflows/ci.yml:1145-1150]()

## frida-gumjs: JavaScript Bridge

`frida-gumjs` provides a JavaScript binding layer over frida-gum, enabling instrumentation through JavaScript/TypeScript scripts. This layer integrates either the V8 or QuickJS JavaScript engine with the Gum instrumentation primitives.

### Architecture

**frida-gumjs Component Structure**

```mermaid
graph TB
    subgraph "User Space"
        USERSCRIPT["User JavaScript/TypeScript<br/>Instrumentation logic"]
    end
    
    subgraph "frida-gumjs Bridge Layer"
        JSAPI["JavaScript API<br/>Interceptor, Stalker, Memory, etc."]
        JSENGINE["JavaScript Engine<br/>V8 or QuickJS"]
        BRIDGE["Native Binding Layer<br/>JS ↔ C bridge"]
    end
    
    subgraph "frida-gum Native Layer"
        GUMAPI["Gum C API<br/>Native instrumentation"]
    end
    
    subgraph "Output: frida-gumjs-devkit"
        DEVKIT_H_JS["frida-gumjs.h<br/>Public API header"]
        DEVKIT_LIB_JS["frida-gumjs-{platform}.a/.lib<br/>Static library with JS engine"]
    end
    
    USERSCRIPT --> JSAPI
    JSAPI --> JSENGINE
    JSENGINE --> BRIDGE
    BRIDGE --> GUMAPI
    
    JSAPI --> DEVKIT_H_JS
    BRIDGE --> DEVKIT_LIB_JS
```

### JavaScript API Surface

The frida-gumjs-devkit exposes JavaScript APIs that user scripts consume:

- **`Interceptor`**: Function hooking in JavaScript
- **`Stalker`**: Code tracing with JavaScript callbacks
- **`Memory`**: Memory manipulation from JavaScript
- **`Process`** / **`Module`**: Process and module enumeration
- **`NativeFunction`** / **`NativeCallback`**: FFI for calling native code
- **`Instruction`**: Disassembly and instruction parsing

### Build Configuration

The frida-gumjs devkit is built alongside frida-gum when the Meson option `-Dfrida-gum:devkits=gum,gumjs` is specified. The devkit includes the JavaScript engine (V8 or QuickJS) statically linked with the binding layer.

Sources: [.github/workflows/ci.yml:813](), [.github/workflows/ci.yml:837-841]()

## frida-core: High-Level Services

`frida-core` builds upon frida-gum and frida-gumjs to provide session management, process lifecycle operations, and the communication protocol. This library implements the client-server architecture that connects instrumentation clients to target processes.

### Architecture Components

**frida-core Service Architecture**

```mermaid
graph TB
    subgraph "Client Side: frida-core-devkit"
        HOSTAPI["Host Session API<br/>FridaDevice, FridaSession"]
        SCRIPTAPI["Script API<br/>FridaScript, message handling"]
        SPAWNAPI["Process Control API<br/>spawn(), attach(), kill()"]
    end
    
    subgraph "Transport Layer"
        PROTOCOL["Communication Protocol<br/>JSON-RPC over various transports"]
        TRANSPORTS["Transports<br/>TCP, UNIX sockets, USB (usbmux)"]
    end
    
    subgraph "Target Side Components"
        AGENT["frida-agent.{dylib,so,dll}<br/>Injected library with GumJS"]
        HELPER["frida-helper<br/>Privilege separation helper"]
    end
    
    subgraph "Built Executables"
        SERVER["frida-server<br/>System-wide daemon"]
        PORTAL["frida-portal<br/>Portal service"]
        INJECT["frida-inject<br/>Injection utility"]
        GADGET["frida-gadget.{dylib,so,dll}<br/>Embedded instrumentation"]
    end
    
    subgraph "Output: frida-core-devkit"
        DEVKIT_H_CORE["frida-core.h<br/>Public API header"]
        DEVKIT_LIB_CORE["frida-core-{platform}.a/.lib<br/>Static library"]
    end
    
    HOSTAPI --> PROTOCOL
    SCRIPTAPI --> PROTOCOL
    SPAWNAPI --> PROTOCOL
    
    PROTOCOL --> TRANSPORTS
    TRANSPORTS --> AGENT
    
    AGENT --> HELPER
    
    SERVER -.->|"embeds"| HOSTAPI
    PORTAL -.->|"embeds"| HOSTAPI
    INJECT -.->|"uses"| HOSTAPI
    GADGET -.->|"embeds"| AGENT
    
    HOSTAPI --> DEVKIT_H_CORE
    SCRIPTAPI --> DEVKIT_LIB_CORE
```

### Core APIs

The frida-core-devkit exposes C APIs for embedding Frida functionality:

- **`FridaDeviceManager`**: Enumerates available devices (local, USB, remote)
- **`FridaDevice`**: Represents a target device, provides `spawn()`, `attach()`, `kill()` operations
- **`FridaSession`**: Manages an active instrumentation session
- **`FridaScript`**: Represents a loaded JavaScript script, handles message passing
- **`FridaPortalService`**: Manages portal server for network access
- **Compiler Backend**: Optional Go-based frida-compiler for on-device TypeScript compilation

### Runtime Components

frida-core builds several runtime executables that are distributed separately from the devkit:

| Component | Binary Name | Purpose |
|-----------|-------------|---------|
| Agent | `frida-agent.dylib/.so/.dll` | Library injected into target process, contains GumJS runtime |
| Helper | `frida-helper` | Privilege separation helper for spawn/attach operations |
| Server | `frida-server` | System daemon providing instrumentation services |
| Portal | `frida-portal` | Network portal for remote access |
| Inject | `frida-inject` | Command-line tool for script injection |
| Gadget | `frida-gadget.dylib/.so/.dll` | Standalone library for embedding Frida |

### Build Configuration

The frida-core devkit requires several Meson build options:

- `-Dfrida-core:devkits=core`: Enables core devkit generation
- `-Dfrida-core:compiler_backend=enabled`: Includes the Go-based frida-compiler (disabled on some platforms)
- `-Dfrida-core:assets=installed`: Specifies agent/helper installation location (used for iOS/tvOS)

The build also produces various runtime components controlled by configure flags like `--enable-server`, `--enable-portal`, `--enable-inject`, and `--enable-gadget`.

Sources: [.github/workflows/ci.yml:814-815](), [.github/workflows/ci.yml:842-861](), [.github/workflows/ci.yml:1287](), [.gitmodules:4-6]()

### Platform-Specific Considerations

#### Windows ARM64 Emulation Support

On Windows ARM64, frida-core can utilize x86_64 emulation. The build supports providing pre-built emulated components via Meson options:

- `-Dfrida-core:helper_emulated_modern`: Path to x86_64 frida-helper.exe
- `-Dfrida-core:agent_emulated_modern`: Path to x86_64 frida-agent.dll
- `-Dfrida-core:helper_emulated_legacy`: Path to x86 frida-helper.exe (legacy 32-bit)
- `-Dfrida-core:agent_emulated_legacy`: Path to x86 frida-agent.dll (legacy 32-bit)

Sources: [.github/workflows/ci.yml:997-1000]()

## Development Kits: Distribution and Usage

Each core library is distributed as a development kit (devkit) containing headers and static libraries for embedding Frida into applications. These devkits are built for over 30 platform/architecture combinations during the CI/CD process.

### Devkit Structure

Each devkit follows a standard directory structure within `$PREFIX/lib/frida/devkits/{name}/`:

```
frida-gum-devkit/
├── frida-gum.h              # Public API header
├── frida-gum-{platform}.a   # Static library (Unix)
└── frida-gum.lib            # Static library (Windows)

frida-gumjs-devkit/
├── frida-gumjs.h
└── frida-gumjs-{platform}.a

frida-core-devkit/
├── frida-core.h
└── frida-core-{platform}.a
```

### Platform Coverage

Development kits are built for the following platform matrix:

| Platform | Architectures | Devkits Available |
|----------|---------------|-------------------|
| Windows | x86, x86_64, arm64 | gum, gumjs, core |
| macOS | x86_64, arm64, arm64e | gum, gumjs, core |
| Linux | x86, x86_64, x86_64-musl, armhf, armhf-musl, armbe8, arm64, arm64be, arm64-musl, mips, mipsel, mips64, mips64el | gum, gumjs, core |
| iOS | arm64, arm64e, x86_64-simulator, arm64-simulator | gum, gumjs, core |
| Android | x86, x86_64, arm, arm64 | gum, gumjs, core |
| watchOS | arm64, arm64-simulator | gum, gumjs, core |
| tvOS | arm64, arm64-simulator | gum, gumjs, core |
| QNX | armeabi | gum, gumjs, core |
| FreeBSD | x86_64 | gum, gumjs, core |

Sources: [.github/workflows/ci.yml:452-494](), [.github/workflows/ci.yml:523-562](), [.github/workflows/ci.yml:567-606](), [.cirrus.yml:1-88]()

### CI Build and Packaging

**Development Kit Build Flow**

```mermaid
graph LR
    subgraph "Build Jobs"
        BUILD["frida-{platform}<br/>Configure & compile"]
    end
    
    subgraph "Upload Artifacts"
        GUM_ART["Upload frida-gum-devkit-{platform}-{arch}"]
        GUMJS_ART["Upload frida-gumjs-devkit-{platform}-{arch}"]
        CORE_ART["Upload frida-core-devkit-{platform}-{arch}"]
    end
    
    subgraph "Package Jobs"
        PKG["package-{platform}<br/>Create .tar.xz archives"]
    end
    
    subgraph "Release Assets"
        RELEASE["GitHub Release<br/>frida-{type}-devkit-{platform}-{arch}.tar.xz"]
    end
    
    BUILD --> GUM_ART
    BUILD --> GUMJS_ART
    BUILD --> CORE_ART
    
    GUM_ART --> PKG
    GUMJS_ART --> PKG
    CORE_ART --> PKG
    
    PKG --> RELEASE
```

During the build process:

1. The `frida-{platform}` jobs compile the libraries with devkit generation enabled
2. Devkit files are uploaded as GitHub Actions artifacts: `frida-gum-devkit-{platform}-{arch}`, `frida-gumjs-devkit-{platform}-{arch}`, `frida-core-devkit-{platform}-{arch}`
3. The `package-{platform}` jobs download these artifacts and create compressed archives
4. For production releases (git tags), archives are published to GitHub Releases

Sources: [.github/workflows/ci.yml:457-468](), [.github/workflows/ci.yml:529-545]()

### Distribution Formats

Devkits are distributed in platform-appropriate archive formats:

- **Unix/Linux/macOS**: `.tar.xz` archives
- **Windows**: `.tar.xz` archives (for consistency) and `.exe` self-extracting archives for convenience

The self-extracting archives are created only for Windows x86 and x86_64 platforms using the `package-artifact-files-as-sfx` action.

Sources: [.github/workflows/ci.yml:496-517]()

## Build Integration

Both core libraries are integrated into the main Frida build system as Git submodules. The build system ensures these dependencies are available and properly configured before building dependent components.

The submodule configuration defines the exact repositories and commit references:

| Submodule | Local Path | Repository URL |
|-----------|------------|----------------|
| frida-gum | `subprojects/frida-gum` | `https://github.com/frida/frida-gum.git` |
| frida-core | `subprojects/frida-core` | `https://github.com/frida/frida-core.git` |

These submodules are automatically synchronized during the build process and their versions are coordinated through the release engineering system documented in [Release Process](#4.3).

Sources: [.gitmodules:1-6]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



Frida's language bindings provide language-specific APIs that wrap `frida-core` functionality. Each binding is maintained as a separate Git submodule in the `subprojects/` directory and follows distinct build and distribution patterns based on the target language ecosystem.

This page documents the six language bindings, their build processes, artifact generation, and distribution mechanisms. For the underlying core libraries, see page 3.1. For CLI tools that utilize these bindings, see page 3.3.

## Submodule Structure

All language bindings are defined in [.gitmodules:1-30]() as Git submodules:

| Binding | Submodule Path | Repository URL |
|---------|---------------|----------------|
| Python | `subprojects/frida-python` | `https://github.com/frida/frida-python.git` |
| Node.js | `subprojects/frida-node` | `https://github.com/frida/frida-node.git` |
| Swift | `subprojects/frida-swift` | `https://github.com/frida/frida-swift.git` |
| .NET | `subprojects/frida-clr` | `https://github.com/frida/frida-clr.git` |
| QML | `subprojects/frida-qml` | `https://github.com/frida/frida-qml.git` |
| Go | `subprojects/frida-go` | `https://github.com/frida/frida-go` |

Submodules are initialized via `tools/ensure-submodules.py`, which is invoked by both the Makefile and CI/CD workflows to ensure dependencies are present before building.

Sources: [.gitmodules:1-30](), [.github/workflows/ci.yml:39](), [.github/workflows/ci.yml:171]()

## Architecture: Binding to Core Integration

**Diagram: Language Binding Build and Distribution Flow**

```mermaid
graph TB
    subgraph "Submodule Initialization"
        EnsureSubmodules["tools/ensure-submodules.py"]
    end
    
    subgraph "Git Submodules (subprojects/)"
        FridaPython["frida-python"]
        FridaNode["frida-node"]
        FridaSwift["frida-swift"]
        FridaCLR["frida-clr"]
        FridaQML["frida-qml"]
        FridaGo["frida-go"]
    end
    
    subgraph "Core Dependencies"
        FridaCore["frida-core<br/>(PKG_CONFIG_PATH)"]
        FridaGum["frida-gum"]
    end
    
    subgraph "Build Outputs"
        PythonWheel["*.whl<br/>(pip wheels)"]
        NodePrebuild["*.tar.gz<br/>(Node-API prebuilds)"]
        CLRDll["Frida.dll"]
        QMLPlugin["qml/ plugins"]
    end
    
    subgraph "Distribution"
        PyPI["PyPI<br/>(pypi.org)"]
        NPM["npm Registry<br/>(npmjs.com)"]
        GitHub["GitHub Releases"]
    end
    
    EnsureSubmodules --> FridaPython
    EnsureSubmodules --> FridaNode
    EnsureSubmodules --> FridaSwift
    EnsureSubmodules --> FridaCLR
    EnsureSubmodules --> FridaQML
    EnsureSubmodules --> FridaGo
    
    FridaCore --> FridaPython
    FridaCore --> FridaNode
    FridaCore --> FridaCLR
    FridaCore --> FridaQML
    
    FridaPython --> PythonWheel
    FridaNode --> NodePrebuild
    FridaCLR --> CLRDll
    FridaQML --> QMLPlugin
    
    PythonWheel --> PyPI
    NodePrebuild --> NPM
    CLRDll --> GitHub
    QMLPlugin --> GitHub
```

Each binding links against `frida-core` via `PKG_CONFIG_PATH` during compilation. The CI/CD pipeline sets `PKG_CONFIG_PATH=$FRIDA_PREFIX/lib/pkgconfig` [.github/workflows/ci.yml:895]() to locate core library metadata.

Sources: [.github/workflows/ci.yml:39](), [.github/workflows/ci.yml:794-801](), [.github/workflows/ci.yml:892-907]()

## Python Bindings

**Submodule:** `subprojects/frida-python` [.gitmodules:7-9]()

**Build Process:**

Python bindings are built as platform-specific wheels using `pip wheel`. The build extracts the native extension module (`_frida.pyd` on Windows [.github/workflows/ci.yml:882](), `_frida.abi3.so` on Unix [.cirrus.yml:84]()) and packages it with Python source files.

Build steps on Windows:
```
$Env:FRIDA_EXTENSION = "$Env:FRIDA_PREFIX\lib\site-packages\frida\_frida.pyd"
cd subprojects\frida-python
pip wheel -w "$Env:FRIDA_PREFIX\wheels" --no-deps .
```
[.github/workflows/ci.yml:881-884]()

**Platform Support:**

| Platform | Architectures | Artifact Name Pattern |
|----------|--------------|----------------------|
| Windows | x86, x86_64, arm64 | `frida-python-windows-{arch}` |
| macOS | x86_64, arm64 | `frida-python-macos-{arch}` |
| Linux | x86, x86_64, armhf, arm64 | `frida-python-linux-{arch}` |
| FreeBSD | x86_64 | `frida-python-freebsd-x86_64` |

**Distribution:**

- Production releases: PyPI via `pypa/gh-action-pypi-publish` [.github/workflows/ci.yml:107-111]()
- Development builds: TestPyPI [.github/workflows/ci.yml:183-188]()
- Source distribution created via `python setup.py sdist` [.github/actions/prepare-python-packages/action.yml:6-10]()

Sources: [.github/workflows/ci.yml:880-889](), [.github/actions/prepare-python-packages/action.yml:1-57](), [.cirrus.yml:83-88]()

## Node.js Bindings

**Submodule:** `subprojects/frida-node` [.gitmodules:10-12]()

**Build Process:**

Node.js bindings use Node-API prebuilds packaged as tarballs. The build process involves:

1. Linking subprojects for local dependencies [.github/workflows/ci.yml:125-127]()
2. Setting npm version to `$FRIDA_VERSION` [.github/workflows/ci.yml:130]()
3. Configuring with `./configure` [.github/workflows/ci.yml:131]()
4. Running `make prebuild` to generate prebuilt binaries [.github/workflows/ci.yml:914]()

**Platform Support:**

Prebuilds are generated for:

| Platform | Architectures | Artifact Upload Name |
|----------|--------------|---------------------|
| Windows | x86_64, arm64 | `frida-node-windows-{arch}` |
| macOS | x86_64, arm64 | `frida-node-macos-{arch}` |
| Linux | x86, x86_64, armhf, arm64 | `frida-node-linux-{arch}` |
| FreeBSD | x86_64 | `frida-node-freebsd-x86_64` |

**Distribution:**

Published to npm registry after production builds [.github/workflows/ci.yml:122-134](). Prebuilds are installed in `$FRIDA_PREFIX/prebuilds/` and included in the npm package [.github/workflows/ci.yml:915-916]().

Additional iOS-specific package: `frida-gadget-ios` is published separately [.github/workflows/ci.yml:135-139]().

Sources: [.github/workflows/ci.yml:122-147](), [.github/workflows/ci.yml:890-922](), [.cirrus.yml:89-101]()

## .NET Bindings

**Submodule:** `subprojects/frida-clr` [.gitmodules:16-18]()

**Build Process:**

.NET bindings are built separately from main Frida components with specific flags:

```
--host=windows-{arch}-md
--enable-frida-clr
--disable-frida-python
--disable-frida-tools
-Dfrida-core:compiler_backend=disabled
```
[.github/workflows/ci.yml:926-934]()

The output is a single `Frida.dll` assembly [.github/workflows/ci.yml:939]().

**Platform Support:**

| Platform | Architectures | Artifact Name |
|----------|--------------|---------------|
| Windows | x86, x86_64 | `frida-clr-windows-{arch}` |

Note: arm64 builds excluded [.github/workflows/ci.yml:492]().

**Distribution:**

Distributed via GitHub releases as packaged files [.github/workflows/ci.yml:491-495]().

Sources: [.github/workflows/ci.yml:923-939](), [.github/workflows/ci.yml:491-495]()

## QML Bindings

**Submodule:** `subprojects/frida-qml` [.gitmodules:19-21]()

**Build Process:**

QML bindings require Qt installation and are enabled via Meson option:
```
-Dfrida_qml=auto
```
[.github/workflows/ci.yml:818]()

Qt is installed using `jurplel/install-qt-action@v4` with version 6.7.0 [.github/workflows/ci.yml:801-807]().

**Platform Support:**

Built only for x86_64 architectures:

| Platform | Architectures | Artifact Location |
|----------|--------------|-------------------|
| Windows | x86_64 | `$FRIDA_PREFIX/lib/qml/` |
| macOS | x86_64 | `$FRIDA_PREFIX/lib/qml/` |
| Linux | x86_64 | `$FRIDA_PREFIX/lib/qml/` |

**Distribution:**

Packaged as tarballs excluding `.lib` and `.pdb` files [.github/workflows/ci.yml:940-948]() and distributed via GitHub releases [.github/workflows/ci.yml:496-500]().

Sources: [.github/workflows/ci.yml:801-807](), [.github/workflows/ci.yml:818](), [.github/workflows/ci.yml:940-948]()

## Swift Bindings

**Submodule:** `subprojects/frida-swift` [.gitmodules:13-15]()

Swift bindings are maintained as a separate submodule but are not currently built or distributed through the main CI/CD pipeline. They are intended for iOS and macOS platforms.

Sources: [.gitmodules:13-15]()

## Go Bindings

**Submodule:** `subprojects/frida-go` [.gitmodules:25-27]()

Go bindings utilize CGO and require a Go toolchain. The CI/CD pipeline installs Go using the version specified in `subprojects/frida-core/src/compiler/go.mod` [.github/workflows/ci.yml:6]().

Go is installed via `actions/setup-go@v5` with cache support [.github/workflows/ci.yml:797-800]().

MinGW toolchains are required for CGO support on Windows:
- `MINGW32` with `mingw-w64-i686-gcc` for x86 [.github/workflows/ci.yml:771]()
- `MINGW64` with `mingw-w64-x86_64-gcc` for x86_64 [.github/workflows/ci.yml:772]()
- `CLANGARM64` with `mingw-w64-clang-aarch64-clang` for arm64 [.github/workflows/ci.yml:970-971]()

Sources: [.github/workflows/ci.yml:6](), [.github/workflows/ci.yml:788-801](), [.github/workflows/ci.yml:966-972]()

## Build Integration and Distribution

### Submodule Management

All language bindings are managed as Git submodules defined in `.gitmodules`. This approach ensures version consistency across the entire Frida ecosystem while allowing independent development of each binding.

```mermaid
graph TD
    subgraph "Main Repository"
        GITMOD[".gitmodules<br/>Submodule definitions"]
        MAKEFILE["Makefile<br/>Build orchestration"]
    end
    
    subgraph "Submodule Locations"
        SUBPROJ["subprojects/<br/>Directory structure"]
        PYPTH["subprojects/frida-python"]
        NODEPTH["subprojects/frida-node"] 
        SWIFTPTH["subprojects/frida-swift"]
        CLRPTH["subprojects/frida-clr"]
        QMLPTH["subprojects/frida-qml"]
        GOPTH["subprojects/frida-go"]
    end
    
    subgraph "Build Process"
        ENSURE["tools/ensure-submodules.py<br/>Dependency verification"]
        RELENG["releng/<br/>Release engineering"]
    end
    
    GITMOD --> PYPTH
    GITMOD --> NODEPTH
    GITMOD --> SWIFTPTH
    GITMOD --> CLRPTH
    GITMOD --> QMLPTH
    GITMOD --> GOPTH
    
    MAKEFILE --> ENSURE
    ENSURE --> SUBPROJ
    ENSURE --> RELENG
```

Sources: [.gitmodules:1-30]()

### CI/CD Integration

Language bindings are built and distributed through Frida's comprehensive CI/CD pipeline, which handles cross-platform compilation and package publishing to various distribution channels.

| Language | Package Manager | Distribution Channel |
|----------|----------------|---------------------|
| Python | PyPI | `pip install frida` |
| Node.js | npm | `npm install frida` |
| .NET | NuGet | NuGet package manager |
| Swift | Direct | GitHub releases |
| QML | Direct | GitHub releases |
| Go | Direct | GitHub releases |

### Version Synchronization

The `releng` submodule coordinates version management across all language bindings, ensuring consistent releases and dependency management through automated tooling.

Sources: [.gitmodules:28-30]()

## Usage Patterns

Language bindings typically follow these common patterns:

1. **Session Management**: Establish connections to target processes or devices
2. **Script Injection**: Load and execute JavaScript instrumentation code
3. **Message Handling**: Process bidirectional communication with injected agents
4. **Resource Cleanup**: Properly dispose of sessions and resources

Each binding implements these patterns using language-specific idioms and best practices, providing developers with familiar APIs while maintaining consistent underlying functionality across all supported languages.

---

# Page: CLI Tools

# CLI Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the Frida command-line interface (CLI) tools provided by the `frida-tools` package. These tools offer interactive and scriptable access to Frida's dynamic instrumentation capabilities through terminal commands. The CLI tools serve as one of three primary user interfaces to Frida, alongside the Python API (see [Language Bindings](#3.2)) and Node.js API. For information about the underlying core instrumentation libraries, see [Core Libraries](#3.1). For runtime components like frida-server and frida-gadget, see [Frida Server and Gadget](#3.4).

## Overview

The Frida CLI tools are distributed as a separate Python package and maintained in a dedicated Git submodule at [subprojects/frida-tools](). This modular organization allows the CLI utilities to evolve independently while remaining integrated with the main Frida release cycle.

The tools provide command-line interfaces for common dynamic instrumentation tasks including process enumeration, function tracing, device management, and interactive scripting. All CLI tools depend on the Python bindings to communicate with Frida's core instrumentation engine.

**Sources:** [README.md:29-34](), [.gitmodules:22-24]()

## Installation

### Via Package Manager

The recommended installation method uses pip to install pre-built packages:

```bash
pip install frida-tools
```

This command installs all CLI utilities and their required dependencies. The frida-tools package automatically depends on the `frida` Python bindings package, which provides the underlying API.

**Sources:** [README.md:13]()

### Runtime Dependencies

The CLI tools require several Python packages for terminal UI functionality:

| Package | Purpose |
|---------|---------|
| `colorama` | Cross-platform colored terminal output |
| `prompt-toolkit` | Interactive command-line prompts and completion |
| `pygments` | Syntax highlighting for code and output |

These dependencies are automatically installed when using pip to install frida-tools, but must be manually installed when building from source:

```bash
pip install colorama prompt-toolkit pygments
```

**Sources:** [README.md:34]()

### Building from Source

When building Frida from source, the CLI tools are built as part of the overall build process. The frida-tools submodule is automatically initialized during the build:

```bash
make
```

The build system ensures the frida-tools submodule is present by checking for its existence and initializing it if necessary through the `tools/ensure-submodules.py` script.

**Sources:** [README.md:24](), [.gitmodules:22-24]()

## Available Tools

The frida-tools package provides multiple command-line utilities, each designed for specific instrumentation tasks:

### Core CLI Utilities

```mermaid
graph TB
    subgraph "CLI Tools Package"
        FRIDA["frida<br/>Interactive REPL and script runner"]
        PS["frida-ps<br/>Process enumeration"]
        TRACE["frida-trace<br/>Function call tracer"]
        DISCOVER["frida-discover<br/>Symbol and API discovery"]
        KILL["frida-kill<br/>Process termination"]
        LS_DEV["frida-ls-devices<br/>Device listing"]
    end
    
    subgraph "Python Bindings Layer"
        FRIDA_PY["frida Python package<br/>Core API bindings"]
    end
    
    subgraph "Core Runtime"
        CORE["frida-core<br/>Instrumentation engine"]
        SERVER["frida-server<br/>Target agent"]
    end
    
    FRIDA --> FRIDA_PY
    PS --> FRIDA_PY
    TRACE --> FRIDA_PY
    DISCOVER --> FRIDA_PY
    KILL --> FRIDA_PY
    LS_DEV --> FRIDA_PY
    
    FRIDA_PY --> CORE
    CORE --> SERVER
```

**Tool Descriptions:**

- **`frida`**: The primary interactive tool providing a REPL (Read-Eval-Print Loop) for executing JavaScript code in target processes. Also serves as a script runner for standalone Frida scripts.

- **`frida-ps`**: Lists running processes on the target system or device. Essential for identifying target process IDs before attaching with other tools.

- **`frida-trace`**: Automatically generates and injects tracing scripts for specified functions. Supports pattern-based function matching and exports trace data.

- **`frida-discover`**: Discovers available APIs, symbols, and functions in target processes. Useful for reconnaissance during reverse engineering.

- **`frida-kill`**: Terminates target processes by name or PID using Frida's process management capabilities.

- **`frida-ls-devices`**: Enumerates available Frida-compatible devices including local system, USB-connected devices, and remote hosts.

**Sources:** [README.md:31-32]()

## Architecture and Integration

### Submodule Organization

The CLI tools are maintained as a Git submodule within the main Frida repository structure:

```mermaid
graph TB
    MAIN["frida/frida<br/>Main repository"]
    
    subgraph "subprojects/"
        TOOLS["frida-tools/<br/>CLI tools submodule"]
        PYTHON["frida-python/<br/>Python bindings"]
        CORE["frida-core/<br/>Core engine"]
        GUM["frida-gum/<br/>Instrumentation library"]
    end
    
    MAIN -->|"submodule"| TOOLS
    MAIN -->|"submodule"| PYTHON
    MAIN -->|"submodule"| CORE
    MAIN -->|"submodule"| GUM
    
    TOOLS -.->|"depends on"| PYTHON
    PYTHON -.->|"wraps"| CORE
    CORE -.->|"uses"| GUM
```

This submodule is defined in [.gitmodules:22-24]() with the repository URL `https://github.com/frida/frida-tools.git` and local path `subprojects/frida-tools`.

**Sources:** [.gitmodules:22-24]()

### Dependency Chain

The CLI tools form part of a layered architecture:

```mermaid
graph TB
    USER["User"]
    
    subgraph "User Interface Layer"
        CLI["CLI Tools<br/>frida-tools package"]
    end
    
    subgraph "Binding Layer"
        PY_BIND["Python Bindings<br/>frida package"]
    end
    
    subgraph "Core Layer"
        CORE_LIB["frida-core<br/>C library"]
        DEVKIT["frida-core-devkit<br/>Development kit"]
    end
    
    subgraph "Instrumentation Layer"
        GUM["frida-gum<br/>Code manipulation engine"]
    end
    
    subgraph "Target System"
        SERVER["frida-server<br/>or frida-gadget"]
        TARGET["Target Process"]
    end
    
    USER --> CLI
    CLI --> PY_BIND
    PY_BIND --> CORE_LIB
    CORE_LIB --> GUM
    
    CORE_LIB -.->|"communicates with"| SERVER
    SERVER -.->|"instruments"| TARGET
    
    PY_BIND -.->|"built against"| DEVKIT
```

The CLI tools depend on:
1. **Python Bindings** (`frida` package): Provides Python API for core Frida functionality
2. **UI Libraries** (`colorama`, `prompt-toolkit`, `pygments`): Enable rich terminal interfaces
3. **frida-core**: The underlying C library implementing instrumentation logic
4. **frida-server** or **frida-gadget**: Runtime components on target systems

**Sources:** [README.md:13-14](), [README.md:34](), [.gitmodules:1-24]()

## Distribution

### Package Distribution

The CLI tools are distributed through multiple channels as part of the Frida release process:

```mermaid
graph LR
    subgraph "Source"
        TOOLS_REPO["frida-tools<br/>Git repository"]
    end
    
    subgraph "Build Pipeline"
        CI["CI/CD Pipeline<br/>GitHub Actions"]
    end
    
    subgraph "Distribution Channels"
        PYPI["PyPI<br/>frida-tools package"]
        TEST_PYPI["TestPyPI<br/>Development builds"]
    end
    
    subgraph "End Users"
        PROD_USER["pip install frida-tools"]
        DEV_USER["pip install from TestPyPI"]
    end
    
    TOOLS_REPO --> CI
    
    CI -->|"Production release"| PYPI
    CI -->|"Development build"| TEST_PYPI
    
    PYPI --> PROD_USER
    TEST_PYPI --> DEV_USER
```

**Release Channels:**

| Channel | Trigger | Target |
|---------|---------|--------|
| Production | Git tag push | PyPI (`frida-tools`) |
| Development | Main branch push | TestPyPI (testing) |

Production releases are triggered when version tags are pushed to the repository, while development builds are automatically published to TestPyPI on each commit to the main branch.

**Sources:** [README.md:13]()

## Integration with Build System

When building Frida from source, the CLI tools are included in the overall build process:

```mermaid
graph TB
    DEV["Developer"]
    
    subgraph "Build Entry Points"
        MAKE["make command"]
        CONFIGURE["./configure"]
    end
    
    subgraph "Submodule Management"
        ENSURE["tools/ensure-submodules.py"]
        GITMOD[".gitmodules"]
    end
    
    subgraph "Submodules"
        TOOLS_SUB["subprojects/frida-tools/"]
        PYTHON_SUB["subprojects/frida-python/"]
        CORE_SUB["subprojects/frida-core/"]
    end
    
    subgraph "Build Output"
        TOOLS_PKG["frida-tools package<br/>Python wheel"]
        CLI_BINS["CLI executables<br/>frida, frida-ps, etc."]
    end
    
    DEV --> MAKE
    DEV --> CONFIGURE
    
    MAKE --> ENSURE
    CONFIGURE --> ENSURE
    
    ENSURE --> GITMOD
    GITMOD --> TOOLS_SUB
    GITMOD --> PYTHON_SUB
    GITMOD --> CORE_SUB
    
    TOOLS_SUB --> TOOLS_PKG
    TOOLS_PKG --> CLI_BINS
    
    PYTHON_SUB -.->|"required by"| TOOLS_SUB
    CORE_SUB -.->|"required by"| PYTHON_SUB
```

The build system automatically:
1. Checks for the presence of required submodules
2. Initializes missing submodules using `tools/ensure-submodules.py`
3. Builds the Python bindings before building CLI tools
4. Packages the CLI tools into installable Python wheels

**Sources:** [README.md:24-27](), [.gitmodules:22-24]()

## Platform Support

The CLI tools are platform-agnostic and support all operating systems where Python runs. They can control Frida instrumentation on any target platform that Frida supports:

| Host Platform | Target Platforms |
|---------------|------------------|
| Windows | Windows, Android, iOS (via USB), Linux (remote) |
| macOS | macOS, iOS, Android (via USB), Linux (remote), watchOS, tvOS |
| Linux | Linux, Android (via USB), iOS (via USB, limited), Windows (remote) |

The CLI tools themselves run on the host system while connecting to target processes either locally or on remote devices via frida-server.

**Sources:** [README.md:13]()

---

# Page: Frida Server and Gadget

# Frida Server and Gadget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/actions/package-ios-assets/action.yml](.github/actions/package-ios-assets/action.yml)
- [.github/actions/package-tvos-assets/action.yml](.github/actions/package-tvos-assets/action.yml)
- [.github/actions/publish-debs/action.yml](.github/actions/publish-debs/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document describes the core instrumentation tools produced by the Frida build system: `frida-server`, `frida-gadget`, `frida-portal`, and `frida-inject`. These components enable various deployment models for dynamic instrumentation, from remote process attachment to embedded self-instrumentation. For information about the underlying instrumentation engine and framework, see [Core Libraries](#3.1). For information about the command-line utilities that interact with these components, see [CLI Tools](#3.3).

## Overview

The Frida build system produces four primary instrumentation tools, each serving distinct use cases:

| Component | Type | Purpose | Output Format |
|-----------|------|---------|---------------|
| `frida-server` | Executable | Standalone server for remote instrumentation | Binary executable |
| `frida-gadget` | Library | Embeddable library for in-process instrumentation | Shared library (.dll/.dylib/.so) |
| `frida-portal` | Executable | Connection relay and cluster management | Binary executable |
| `frida-inject` | Executable | Utility for injecting gadget into running processes | Binary executable |

These components are built from the `frida-core` submodule and are enabled through build configuration flags during the configure step.

**Sources:** [.github/workflows/ci.yml:814-817](), [.cirrus.yml:58-61]()

## Component Architecture

```mermaid
graph TB
    subgraph "frida-core Build"
        CoreBuild["frida-core<br/>Source"]
        ConfigFlags["Configure Flags<br/>--enable-server<br/>--enable-gadget<br/>--enable-portal<br/>--enable-inject"]
    end
    
    subgraph "Build Outputs"
        Server["frida-server<br/>Executable"]
        Gadget["frida-gadget<br/>Shared Library"]
        Portal["frida-portal<br/>Executable"]
        Inject["frida-inject<br/>Executable"]
        Agent["frida-agent<br/>Internal Library"]
    end
    
    subgraph "Installation Locations"
        BinDir["$FRIDA_PREFIX/bin/"]
        LibDir32["$FRIDA_PREFIX/lib/frida/32/"]
        LibDir64["$FRIDA_PREFIX/lib/frida/64/"]
        LibDirGeneric["$FRIDA_PREFIX/lib/frida/"]
    end
    
    CoreBuild --> ConfigFlags
    ConfigFlags --> Server
    ConfigFlags --> Gadget
    ConfigFlags --> Portal
    ConfigFlags --> Inject
    ConfigFlags --> Agent
    
    Server --> BinDir
    Portal --> BinDir
    Inject --> BinDir
    Gadget --> LibDir32
    Gadget --> LibDir64
    Gadget --> LibDirGeneric
    Agent --> LibDirGeneric
```

**Sources:** [.github/workflows/ci.yml:809-821](), [.github/workflows/ci.yml:854-879](), [.cirrus.yml:55-67]()

## Frida Server

### Purpose

`frida-server` is a standalone executable that runs on the target system and exposes instrumentation capabilities over a network interface. It allows remote clients (using language bindings or CLI tools) to attach to processes, inject scripts, and perform dynamic instrumentation without requiring local build tools or development environments on the target device.

### Build Configuration

The server is enabled during the configure step with the `--enable-server` flag and is built for nearly all supported platforms:

```mermaid
graph LR
    Configure["./configure<br/>--enable-server"]
    
    subgraph "Platform Builds"
        Windows["Windows<br/>x86, x86_64, arm64"]
        macOS["macOS<br/>x86_64, arm64, arm64e"]
        Linux["Linux<br/>13 architectures"]
        iOS["iOS<br/>arm64, arm64e"]
        Android["Android<br/>x86, x86_64, arm, arm64"]
        Others["FreeBSD, QNX, tvOS"]
    end
    
    Configure --> Windows
    Configure --> macOS
    Configure --> Linux
    Configure --> iOS
    Configure --> Android
    Configure --> Others
    
    Windows --> ServerWin["frida-server.exe"]
    macOS --> ServerMac["frida-server"]
    Linux --> ServerLinux["frida-server"]
    iOS --> ServerIOS["frida-server"]
    Android --> ServerAndroid["frida-server"]
    Others --> ServerOthers["frida-server"]
```

**Sources:** [.github/workflows/ci.yml:814](), [.github/workflows/ci.yml:475-478](), [.github/workflows/ci.yml:552-555](), [.github/workflows/ci.yml:592-595](), [.github/workflows/ci.yml:710-713]()

### Artifact Locations

After building, `frida-server` is installed to specific locations depending on the platform:

| Platform | Build Path | Artifact Name Pattern |
|----------|------------|----------------------|
| Windows | `$FRIDA_PREFIX/bin/frida-server.exe` | `frida-server-windows-{arch}.exe` |
| macOS | `$FRIDA_PREFIX/bin/frida-server` | `frida-server-macos-{arch}` |
| Linux | `$FRIDA_PREFIX/bin/frida-server` | `frida-server-linux-{arch}` |
| iOS | `ios-assets/usr/bin/frida-server` | `frida-server-ios-universal` |
| Android | `$FRIDA_PREFIX/bin/frida-server` | `frida-server-android-{arch}` |
| FreeBSD | `$FRIDA_PREFIX/bin/frida-server` | `frida-server-freebsd-x86_64` |

**Sources:** [.github/workflows/ci.yml:857](), [.github/workflows/ci.yml:1171](), [.github/workflows/ci.yml:210-226](), [.cirrus.yml:75-76]()

### iOS Universal Binary Assembly

For iOS, `frida-server` receives special handling to create a universal binary supporting multiple architectures:

```mermaid
graph TB
    Download["Download<br/>frida-server-ios-arm64e"]
    
    ExtractArm64["lipo -thin arm64<br/>frida-server-arm64"]
    ExtractArm64e["lipo -thin arm64e<br/>frida-server-arm64e"]
    
    Codesign["codesign -f -s '-'<br/>--preserve-metadata=entitlements"]
    
    CreateUniversal["releng/mkfatmacho.py<br/>frida-server-ios-universal"]
    
    Install["Install to<br/>ios-assets/usr/bin/"]
    
    Download --> ExtractArm64
    Download --> ExtractArm64e
    ExtractArm64 --> Codesign
    ExtractArm64e --> Codesign
    Codesign --> CreateUniversal
    CreateUniversal --> Install
```

**Sources:** [.github/workflows/ci.yml:210-237]()

## Frida Gadget

### Purpose

`frida-gadget` is a shared library that can be embedded directly into applications or dynamically loaded into running processes. It provides in-process instrumentation capabilities without requiring a separate server. This is particularly useful for:

- Instrumenting applications where remote server deployment is impractical
- Standalone instrumentation scenarios
- Mobile app instrumentation (iOS, Android)
- Automated instrumentation through library injection

### Library Format by Platform

| Platform | Extension | Architecture Placement |
|----------|-----------|------------------------|
| Windows | `.dll` | `lib/frida/32/` or `lib/frida/64/` |
| macOS | `.dylib` | `lib/frida/` |
| Linux | `.so` | `lib/frida/64/` |
| iOS | `.dylib` | Universal binary |
| Android | `.so` | `lib/frida/` |

**Sources:** [.github/workflows/ci.yml:872-879](), [.github/workflows/ci.yml:1183-1187](), [.github/workflows/ci.yml:302-451]()

### Universal Binary Generation

Apple platforms receive special packaging to create universal binaries supporting multiple architectures and variants:

```mermaid
graph TB
    subgraph "macOS"
        MacX64["frida-gadget.dylib<br/>x86_64"]
        MacArm["frida-gadget.dylib<br/>arm64e"]
        MacLipo["lipo -create"]
        MacInstallName["install_name_tool<br/>-id @executable_path/../Frameworks/FridaGadget.dylib"]
        MacCodesign["codesign -f -s $MACOS_CERTID"]
        MacCompress["xz -T 0"]
        MacArtifact["frida-gadget-macos-universal.dylib.xz"]
        
        MacX64 --> MacLipo
        MacArm --> MacLipo
        MacLipo --> MacInstallName
        MacInstallName --> MacCodesign
        MacCodesign --> MacCompress
        MacCompress --> MacArtifact
    end
    
    subgraph "iOS"
        IOSArm["frida-gadget.dylib<br/>arm64e universal"]
        IOSInstallName["install_name_tool<br/>-id @executable_path/Frameworks/FridaGadget.dylib"]
        IOSCodesign["codesign -f -s $IOS_CERTID"]
        IOSCompress["gzip + xz"]
        IOSArtifact["frida-gadget-ios-universal.dylib.xz"]
        
        IOSArm --> IOSInstallName
        IOSInstallName --> IOSCodesign
        IOSCodesign --> IOSCompress
        IOSCompress --> IOSArtifact
    end
    
    subgraph "iOS Simulator"
        SimX64["frida-gadget.dylib<br/>x86_64-simulator"]
        SimArm["frida-gadget.dylib<br/>arm64-simulator"]
        SimLipo["lipo -create"]
        SimInstallName["install_name_tool"]
        SimCodesign["codesign"]
        SimCompress["xz -T 0"]
        SimArtifact["frida-gadget-ios-simulator-universal.dylib.xz"]
        
        SimX64 --> SimLipo
        SimArm --> SimLipo
        SimLipo --> SimInstallName
        SimInstallName --> SimCodesign
        SimCodesign --> SimCompress
        SimCompress --> SimArtifact
    end
```

**Sources:** [.github/workflows/ci.yml:312-387]()

### Code Signing and Install Names

For Apple platforms, gadget libraries require proper code signing and install name configuration:

```bash
# macOS
install_name_tool -id @executable_path/../Frameworks/FridaGadget.dylib frida-gadget-macos-universal.dylib
codesign -f -s "$MACOS_CERTID" frida-gadget-macos-universal.dylib

# iOS
install_name_tool -id @executable_path/Frameworks/FridaGadget.dylib frida-gadget-ios-universal.dylib
codesign -f -s "$IOS_CERTID" frida-gadget-ios-universal.dylib
```

**Sources:** [.github/workflows/ci.yml:318-323](), [.github/workflows/ci.yml:339-344]()

### watchOS and tvOS Variants

Both watchOS and tvOS receive separate gadget builds for device and simulator architectures:

```mermaid
graph LR
    subgraph "watchOS"
        WatchDev["arm64<br/>device"]
        WatchSim["arm64-simulator"]
    end
    
    subgraph "tvOS"
        TVDev["arm64<br/>device"]
        TVSim["arm64-simulator"]
    end
    
    WatchDev --> WatchArtifact["frida-gadget-watchos-arm64.dylib.xz"]
    WatchSim --> WatchSimArtifact["frida-gadget-watchos-arm64-simulator.dylib.xz"]
    TVDev --> TVArtifact["frida-gadget-tvos-arm64.dylib.xz"]
    TVSim --> TVSimArtifact["frida-gadget-tvos-arm64-simulator.dylib.xz"]
```

**Sources:** [.github/workflows/ci.yml:388-451]()

## Frida Portal

### Purpose

`frida-portal` is a connection relay and cluster management component that enables:

- Multi-device coordination
- Connection pooling and routing
- Distributed instrumentation scenarios
- Network topology bridging

### Platform Support

Portal is built for most platforms except iOS/watchOS/tvOS simulators:

| Platform | Built | Artifact Location |
|----------|-------|-------------------|
| Windows | Yes | `$FRIDA_PREFIX/bin/frida-portal.exe` |
| macOS | Yes | `$FRIDA_PREFIX/bin/frida-portal` |
| Linux | Yes | `$FRIDA_PREFIX/bin/frida-portal` |
| iOS (device) | Yes | Packaged in iOS assets |
| Android | Yes | `$FRIDA_PREFIX/bin/frida-portal` |
| FreeBSD | Yes | `$FRIDA_PREFIX/bin/frida-portal` |
| QNX | Yes | `$FRIDA_PREFIX/bin/frida-portal` |

**Sources:** [.github/workflows/ci.yml:479-482](), [.github/workflows/ci.yml:556-559](), [.github/workflows/ci.yml:596-599](), [.github/workflows/ci.yml:714-717](), [.cirrus.yml:77-78]()

## Frida Inject

### Purpose

`frida-inject` is a command-line utility for injecting `frida-gadget` or custom agents into running processes. It provides a standalone injection mechanism that can be used programmatically or manually.

### Build Configuration

The inject tool is enabled with the `--enable-inject` flag during configuration and is built for desktop and mobile platforms:

```mermaid
graph TB
    Configure["./configure<br/>--enable-inject"]
    
    Windows["Windows<br/>x86, x86_64, arm64"]
    macOS["macOS<br/>x86_64, arm64, arm64e"]
    Linux["Linux<br/>all architectures"]
    Android["Android<br/>x86, x86_64, arm, arm64"]
    QNX["QNX<br/>armeabi"]
    FreeBSD["FreeBSD<br/>x86_64"]
    
    Configure --> Windows
    Configure --> macOS
    Configure --> Linux
    Configure --> Android
    Configure --> QNX
    Configure --> FreeBSD
    
    Windows --> InjectExe["frida-inject.exe"]
    macOS --> InjectMac["frida-inject"]
    Linux --> InjectLinux["frida-inject"]
    Android --> InjectAndroid["frida-inject"]
    QNX --> InjectQNX["frida-inject"]
    FreeBSD --> InjectFreeBSD["frida-inject"]
```

**Sources:** [.github/workflows/ci.yml:816](), [.github/workflows/ci.yml:483-486](), [.github/workflows/ci.yml:560-563](), [.github/workflows/ci.yml:604-607](), [.github/workflows/ci.yml:722-725](), [.cirrus.yml:79-80]()

## Build System Integration

### Configure Flags

All four components are controlled through configure-time flags:

```bash
./configure \
    --enable-gadget \
    --enable-server \
    --enable-portal \
    --enable-inject \
    -- \
    -Dfrida-gum:devkits=gum,gumjs \
    -Dfrida-core:compiler_backend=enabled \
    -Dfrida-core:devkits=core
```

**Sources:** [.github/workflows/ci.yml:809-821](), [.cirrus.yml:55-66]()

### Compilation Flow

```mermaid
graph TB
    Configure["Configure Step<br/>Set enable flags"]
    
    subgraph "Meson Build"
        MesonSetup["meson setup<br/>build/"]
        MesonCompile["meson compile<br/>-C build/"]
    end
    
    subgraph "Install Step"
        InstallBin["Install to<br/>$FRIDA_PREFIX/bin/"]
        InstallLib["Install to<br/>$FRIDA_PREFIX/lib/frida/"]
    end
    
    Configure --> MesonSetup
    MesonSetup --> MesonCompile
    MesonCompile --> InstallBin
    MesonCompile --> InstallLib
    
    InstallBin --> Server["frida-server"]
    InstallBin --> Portal["frida-portal"]
    InstallBin --> Inject["frida-inject"]
    InstallLib --> Gadget["frida-gadget"]
```

**Sources:** [.github/workflows/ci.yml:824-827](), [.cirrus.yml:67-68]()

## Artifact Packaging

### Compression and Naming

Production release artifacts are compressed and packaged according to platform conventions:

```mermaid
graph TB
    subgraph "Download Phase"
        DownloadArtifacts["actions/download-artifact@v4<br/>Download build artifacts"]
    end
    
    subgraph "Packaging Actions"
        PackageFile["package-artifact-file<br/>Single file compression"]
        PackageTarball["package-artifact-files-as-tarball<br/>Multiple files"]
        PackageSFX["package-artifact-files-as-sfx<br/>Windows self-extracting"]
    end
    
    subgraph "Compressed Outputs"
        XZ["*.xz<br/>Linux, macOS, iOS"]
        GZ["*.gz<br/>iOS gadget"]
        TarGZ["*.tar.gz<br/>devkits, Node prebuilds"]
        SFX["*.exe<br/>Windows devkits"]
    end
    
    DownloadArtifacts --> PackageFile
    DownloadArtifacts --> PackageTarball
    DownloadArtifacts --> PackageSFX
    
    PackageFile --> XZ
    PackageFile --> GZ
    PackageTarball --> TarGZ
    PackageSFX --> SFX
```

**Sources:** [.github/workflows/ci.yml:463-523](), [.github/workflows/ci.yml:324-330](), [.github/workflows/ci.yml:345-358]()

### Release Asset Naming Convention

Packaged artifacts follow consistent naming patterns:

| Component | Pattern | Example |
|-----------|---------|---------|
| Server | `frida-server-{platform}-{arch}` | `frida-server-linux-x86_64` |
| Gadget | `frida-gadget-{platform}-{arch}.{ext}` | `frida-gadget-android-arm64.so` |
| Portal | `frida-portal-{platform}-{arch}` | `frida-portal-windows-x86_64.exe` |
| Inject | `frida-inject-{platform}-{arch}` | `frida-inject-macos-arm64` |

After compression, files receive extensions:
- `.xz` for most platforms
- `.gz` for iOS gadget (legacy compatibility)
- `.tar.gz` for tarball archives

**Sources:** [.github/workflows/ci.yml:97-98](), [.github/workflows/ci.yml:324-330]()

## Platform-Specific Details

### Windows Architecture Support

Windows builds support three architectures with architecture-specific library placement:

```mermaid
graph LR
    subgraph "x86 Build"
        X86Lib["lib/frida/32/<br/>frida-gadget.dll"]
    end
    
    subgraph "x86_64 Build"
        X64Lib["lib/frida/64/<br/>frida-gadget.dll"]
        X64Compat["Compat 32-bit<br/>agents in build/"]
    end
    
    subgraph "arm64 Build"
        Arm64Lib["lib/frida/64/<br/>frida-gadget.dll"]
        Arm64Emulation["x86_64 emulation<br/>components"]
    end
    
    X86Build["x86 Build"] --> X86Lib
    X64Build["x86_64 Build"] --> X64Lib
    X64Build --> X64Compat
    Arm64Build["arm64 Build"] --> Arm64Lib
    Arm64Build --> Arm64Emulation
```

**Sources:** [.github/workflows/ci.yml:868-879](), [.github/workflows/ci.yml:828-837](), [.github/workflows/ci.yml:979-1012]()

### Linux Multi-Architecture Matrix

Linux builds support the most extensive architecture matrix:

| Architecture | Library Path | Notes |
|--------------|-------------|-------|
| x86 | `lib/frida/32/` | 32-bit Intel/AMD |
| x86_64 | `lib/frida/64/` | 64-bit Intel/AMD |
| x86_64-musl | `lib/frida/64/` | Alpine Linux variant |
| armhf | `lib/frida/32/` | ARM hard-float |
| armhf-musl | `lib/frida/32/` | ARM hard-float musl |
| armbe8 | `lib/frida/32/` | ARM big-endian |
| arm64 | `lib/frida/64/` | 64-bit ARM |
| arm64be | `lib/frida/64/` | ARM64 big-endian |
| arm64-musl | `lib/frida/64/` | ARM64 musl |
| mips | `lib/frida/32/` | MIPS 32-bit |
| mipsel | `lib/frida/32/` | MIPS little-endian |
| mips64 | `lib/frida/64/` | MIPS 64-bit |
| mips64el | `lib/frida/64/` | MIPS64 little-endian |

**Sources:** [.github/workflows/ci.yml:570-613]()

### Android and Mobile Platforms

Android builds produce all four components for its architecture matrix:

```mermaid
graph TB
    subgraph "Android Architectures"
        X86["x86<br/>32-bit Intel"]
        X86_64["x86_64<br/>64-bit Intel"]
        ARM["arm<br/>32-bit ARM"]
        ARM64["arm64<br/>64-bit ARM"]
    end
    
    subgraph "Outputs per Architecture"
        AllOutputs["frida-server<br/>frida-portal<br/>frida-gadget<br/>frida-inject"]
    end
    
    X86 --> AllOutputs
    X86_64 --> AllOutputs
    ARM --> AllOutputs
    ARM64 --> AllOutputs
```

**Sources:** [.github/workflows/ci.yml:688-726]()

### iOS Special Assets

iOS and tvOS receive special assembly into asset bundles that include both server and agent components:

```mermaid
graph TB
    ServerArtifact["frida-server<br/>universal binary"]
    AgentArtifact["frida-agent.dylib<br/>universal dylib"]
    
    ServerProcess["Code signing<br/>Thin extraction<br/>Fat binary creation"]
    AgentProcess["Code signing"]
    
    AssetsDir["ios-assets/<br/>usr/bin/<br/>usr/lib/frida/"]
    
    ServerArtifact --> ServerProcess
    AgentArtifact --> AgentProcess
    
    ServerProcess --> AssetsDir
    AgentProcess --> AssetsDir
    
    AssetsDir --> Upload["Upload as<br/>ios-assets artifact"]
```

**Sources:** [.github/workflows/ci.yml:194-242](), [.github/workflows/ci.yml:244-283]()

## Distribution Channels

### GitHub Releases

All server, gadget, portal, and inject artifacts are published to GitHub Releases during production deployments:

- Single-file executables (server, portal, inject) are compressed with xz or gzip
- Gadget libraries are compressed with xz (and gz for iOS compatibility)
- Universal binaries are created for Apple platforms before compression

**Sources:** [.github/workflows/ci.yml:99-104]()

### NPM Package

A special npm package `frida-gadget-ios` is published containing iOS gadget assets:

```bash
cd releng/modules/frida-gadget-ios
npm version $FRIDA_VERSION
npm publish
```

**Sources:** [.github/workflows/ci.yml:135-139]()

### Debian Packages

The `.deb` packages include frida-server and related tools, distributed through the Frida Debian repository at `build.frida.re`.

**Sources:** [.github/workflows/ci.yml:112-115](), [.github/workflows/ci.yml:189-192]()

## Component Dependencies

```mermaid
graph TB
    subgraph "frida-core Components"
        FridaHelper["frida-helper<br/>Process spawning"]
        FridaAgent["frida-agent<br/>In-process runtime"]
        CompilerBackend["Compiler Backend<br/>Script compilation"]
    end
    
    subgraph "Built Tools"
        Server["frida-server"]
        Gadget["frida-gadget"]
        Portal["frida-portal"]
        Inject["frida-inject"]
    end
    
    FridaHelper --> Server
    FridaAgent --> Server
    FridaAgent --> Gadget
    CompilerBackend --> Server
    CompilerBackend --> Gadget
    
    Server -.->|"Injects"| FridaAgent
    Inject -.->|"Loads"| Gadget
```

**Sources:** [.github/workflows/ci.yml:834-837](), [.github/workflows/ci.yml:1003-1006]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document describes the continuous integration and continuous delivery infrastructure for the Frida project. The CI/CD pipeline is the most complex system in the repository, orchestrating builds for over 30 platform/architecture combinations, managing dependencies, and publishing to multiple distribution channels.

For information about the build system that the CI/CD pipeline invokes, see [Building from Source](#2.1). For release management and version control, see [Release Process](#4.3).

## Overview

The CI/CD pipeline consists of two primary workflows: GitHub Actions for most platforms and Cirrus CI for FreeBSD. The GitHub Actions workflow is defined in `.github/workflows/ci.yml` and implements a multi-stage pipeline with distinct phases for toolchain preparation, SDK building, compilation, packaging, and publishing. The system triggers on every push, with special handling for tagged releases versus development builds.

The pipeline produces three categories of artifacts:
- **Development kits**: C/C++ headers and libraries for embedding Frida
- **Runtime components**: `frida-server`, `frida-portal`, `frida-inject`, `frida-gadget`
- **Language bindings**: Python wheels, Node.js prebuilds, .NET assemblies

Sources: [.github/workflows/ci.yml:1-10](), [.cirrus.yml:1-12]()

## Workflow Triggers and Publishing Strategy

The pipeline implements a dual-path publishing strategy based on the Git reference that triggers the build.

```mermaid
graph TB
    PUSH["Push Event<br/>(on: push)"]
    TAG_CHECK{"Git ref starts with<br/>'refs/tags/'?"}
    MAIN_CHECK{"Git ref equals<br/>'refs/heads/main'?"}
    
    PUBLISH_PROD["publish-prod job<br/>Production Release"]
    PUBLISH_DEV["publish-dev job<br/>Development Release"]
    NO_PUBLISH["No publish job<br/>Build only"]
    
    GH_REL["GitHub Releases"]
    PYPI_PROD["PyPI<br/>(pypi.org)"]
    NPM["npm Registry"]
    DEB_PROD["Debian Repository<br/>(production)"]
    EXTERNAL["External Triggers<br/>frida-node, magisk-frida"]
    
    PYPI_TEST["TestPyPI<br/>(test.pypi.org)"]
    DEB_DEV["Debian Repository<br/>(development)"]
    
    PUSH --> TAG_CHECK
    TAG_CHECK -->|"Yes<br/>(startsWith)"| PUBLISH_PROD
    TAG_CHECK -->|No| MAIN_CHECK
    MAIN_CHECK -->|"Yes<br/>(==)"| PUBLISH_DEV
    MAIN_CHECK -->|No| NO_PUBLISH
    
    PUBLISH_PROD --> GH_REL
    PUBLISH_PROD --> PYPI_PROD
    PUBLISH_PROD --> NPM
    PUBLISH_PROD --> DEB_PROD
    PUBLISH_PROD --> EXTERNAL
    
    PUBLISH_DEV --> PYPI_TEST
    PUBLISH_DEV --> DEB_DEV
```

**Production Release Path** (`publish-prod`): Triggered when a Git tag is pushed (condition: `startsWith(github.ref, 'refs/tags/')`). Publishes to all distribution channels including GitHub Releases, PyPI, npm, production Debian repository, and triggers downstream CI in `frida-node` and `magisk-frida` repositories.

**Development Release Path** (`publish-dev`): Triggered on pushes to the `main` branch (condition: `github.ref == 'refs/heads/main'`). Publishes to TestPyPI and development Debian repository for testing purposes.

**Build-Only Path**: All other pushes (e.g., feature branches, pull requests) execute the build pipeline but skip publishing entirely.

Sources: [.github/workflows/ci.yml:3](), [.github/workflows/ci.yml:10-11](), [.github/workflows/ci.yml:142-143]()

## Pipeline Architecture

The pipeline consists of five sequential stages, with each stage depending on the completion of the previous stage. The dependency graph is strictly enforced through GitHub Actions `needs` declarations.

```mermaid
graph TB
    subgraph "Stage 1: Toolchain Preparation"
        TC_WIN["toolchain-windows<br/>Matrix: x86, arm64"]
        TC_MAC["toolchain-macos<br/>Matrix: x86_64, arm64"]
        TC_LIN["toolchain-linux<br/>Matrix: 10 architectures"]
    end
    
    subgraph "Stage 2: SDK Building"
        SDK_WIN["sdk-windows<br/>Matrix: 3 arch × 4 config = 12"]
        SDK_MAC["sdk-macos<br/>Matrix: x86_64, arm64, arm64e"]
        SDK_IOS["sdk-ios<br/>Matrix: 4 variants"]
        SDK_WATCH["sdk-watchos<br/>Matrix: 2 variants"]
        SDK_TV["sdk-tvos<br/>Matrix: 2 variants"]
        SDK_LIN["sdk-linux<br/>Matrix: 14 architectures"]
        SDK_AND32["sdk-android-32<br/>Matrix: x86, arm"]
        SDK_AND64["sdk-android-64<br/>Matrix: x86_64, arm64"]
    end
    
    subgraph "Stage 3: Compilation"
        FRIDA_WIN["frida-windows<br/>x86, x86_64, arm64"]
        FRIDA_MAC["frida-macos<br/>x86_64, arm64, arm64e"]
        FRIDA_LIN["frida-linux<br/>13 architectures"]
        FRIDA_IOS["frida-ios<br/>4 variants"]
        FRIDA_WATCH["frida-watchos<br/>2 variants"]
        FRIDA_TV["frida-tvos<br/>2 variants"]
        FRIDA_AND["frida-android<br/>x86, x86_64, arm, arm64"]
        FRIDA_QNX["frida-qnx<br/>armeabi"]
    end
    
    subgraph "Stage 4: Packaging"
        PKG_WIN["package-windows<br/>package-windows-sfx"]
        PKG_MAC["package-macos"]
        PKG_LIN["package-linux"]
        PKG_IOS["package-ios"]
        PKG_WATCH["package-watchos"]
        PKG_TV["package-tvos"]
        PKG_AND["package-android"]
        PKG_QNX["package-qnx"]
        PKG_UNIV["package-apple-universal"]
        ASM_IOS["assemble-ios-assets"]
        ASM_TV["assemble-tvos-assets"]
    end
    
    subgraph "Stage 5: Publishing"
        PUB_PROD["publish-prod"]
        PUB_DEV["publish-dev"]
    end
    
    TC_WIN --> SDK_WIN
    TC_MAC --> SDK_MAC
    TC_MAC --> SDK_IOS
    TC_MAC --> SDK_WATCH
    TC_MAC --> SDK_TV
    TC_LIN --> SDK_LIN
    TC_LIN --> SDK_AND32
    TC_LIN --> SDK_AND64
    
    SDK_WIN --> FRIDA_WIN
    SDK_MAC --> FRIDA_MAC
    SDK_LIN --> FRIDA_LIN
    SDK_IOS --> FRIDA_IOS
    SDK_WATCH --> FRIDA_WATCH
    SDK_TV --> FRIDA_TV
    SDK_AND32 --> FRIDA_AND
    SDK_AND64 --> FRIDA_AND
    SDK_LIN --> FRIDA_QNX
    
    FRIDA_WIN --> PKG_WIN
    FRIDA_MAC --> PKG_MAC
    FRIDA_MAC --> PKG_UNIV
    FRIDA_LIN --> PKG_LIN
    FRIDA_IOS --> PKG_IOS
    FRIDA_IOS --> PKG_UNIV
    FRIDA_IOS --> ASM_IOS
    FRIDA_WATCH --> PKG_WATCH
    FRIDA_WATCH --> PKG_UNIV
    FRIDA_TV --> PKG_TV
    FRIDA_TV --> PKG_UNIV
    FRIDA_TV --> ASM_TV
    FRIDA_AND --> PKG_AND
    FRIDA_QNX --> PKG_QNX
    
    PKG_WIN --> PUB_PROD
    PKG_MAC --> PUB_PROD
    PKG_LIN --> PUB_PROD
    PKG_IOS --> PUB_PROD
    PKG_WATCH --> PUB_PROD
    PKG_TV --> PUB_PROD
    PKG_AND --> PUB_PROD
    PKG_QNX --> PUB_PROD
    PKG_UNIV --> PUB_PROD
    ASM_IOS --> PUB_PROD
    ASM_IOS --> PUB_DEV
    ASM_TV --> PUB_PROD
    ASM_TV --> PUB_DEV
    
    FRIDA_WIN --> PUB_DEV
    FRIDA_MAC --> PUB_DEV
    FRIDA_LIN --> PUB_DEV
```

Each stage is executed in parallel within its matrix dimensions, but stages execute sequentially. For example, all SDK jobs must complete before any build jobs begin.

Sources: [.github/workflows/ci.yml:10-25](), [.github/workflows/ci.yml:142-150](), [.github/workflows/ci.yml:760-2065]()

## Toolchain and SDK Preparation

The toolchain and SDK stages establish the build environment for each target platform. This is handled by the `releng/deps.py` script with the `roll` command.

### Toolchain Jobs

Toolchain jobs prepare cross-compilation toolchains:

| Job Name | Matrix | Runner | Container | Purpose |
|----------|--------|--------|-----------|---------|
| `toolchain-windows` | `x86`, `arm64` | `windows-latest` or `windows-11-arm` | None | Visual Studio toolchain setup |
| `toolchain-macos` | `x86_64`, `arm64` | `macos-latest` | None | Xcode toolchain setup |
| `toolchain-linux` | 10 architectures | `ubuntu-latest` | `ghcr.io/frida/x-tools-linux-*` | Cross-compilation toolchains |

The toolchain setup invokes `releng/deps.py roll toolchain <target>`, which downloads and caches pre-built toolchains.

Sources: [.github/workflows/ci.yml:1811-1829](), [.github/workflows/ci.yml:1851-1871](), [.github/workflows/ci.yml:1962-1980]()

### SDK Jobs

SDK jobs build platform-specific dependencies and libraries:

```mermaid
graph LR
    subgraph "Windows SDKs"
        SDK_WIN_X86["sdk-windows<br/>x86-{md,mdd,mt,mtd}"]
        SDK_WIN_X64["sdk-windows<br/>x86_64-{md,mdd,mt,mtd}"]
        SDK_WIN_ARM["sdk-windows<br/>arm64-{md,mdd,mt,mtd}"]
    end
    
    subgraph "Apple SDKs"
        SDK_MAC["sdk-macos<br/>x86_64, arm64, arm64e"]
        SDK_IOS["sdk-ios<br/>arm64, arm64e,<br/>x86_64-simulator,<br/>arm64-simulator"]
        SDK_WATCH["sdk-watchos<br/>arm64,<br/>arm64-simulator"]
        SDK_TV["sdk-tvos<br/>arm64,<br/>arm64-simulator"]
    end
    
    subgraph "Linux SDKs"
        SDK_LIN["sdk-linux<br/>14 architectures<br/>including musl variants"]
    end
    
    subgraph "Android SDKs"
        SDK_AND32["sdk-android-32<br/>x86, arm"]
        SDK_AND64["sdk-android-64<br/>x86_64, arm64"]
    end
```

Each SDK job executes `releng/deps.py roll sdk <target> --activate`, which builds third-party dependencies (like OpenSSL, GLib, V8) for the target platform and caches them for use by subsequent build jobs.

The Windows SDK matrix is particularly extensive, with 12 total configurations (3 architectures × 4 runtime library configurations: `/MD`, `/MDd`, `/MT`, `/MTd`).

Sources: [.github/workflows/ci.yml:1830-1849](), [.github/workflows/ci.yml:1873-1894](), [.github/workflows/ci.yml:1896-1916](), [.github/workflows/ci.yml:1982-2007](), [.github/workflows/ci.yml:2009-2036](), [.github/workflows/ci.yml:2038-2065]()

## Build Jobs

Build jobs compile Frida components for each platform/architecture combination. Each job follows a consistent pattern: checkout, environment setup, configure, compile, install, and artifact upload.

### Build Job Structure

```mermaid
graph TB
    CHECKOUT["actions/checkout@v4<br/>with fetch-depth: 0"]
    ENV_SETUP["Custom environment setup<br/>.github/actions/setup-*-env"]
    SUBMODULES["python tools/ensure-submodules.py<br/>frida-core"]
    GO_SETUP["actions/setup-go@v5<br/>Go toolchain for compiler backend"]
    CONFIGURE["./configure<br/>--prefix=... --host=..."]
    COMPILE["make or .\\make"]
    INSTALL["make install or .\\make install"]
    ARTIFACTS["actions/upload-artifact@v4<br/>Multiple artifacts per job"]
    
    CHECKOUT --> ENV_SETUP
    ENV_SETUP --> SUBMODULES
    SUBMODULES --> GO_SETUP
    GO_SETUP --> CONFIGURE
    CONFIGURE --> COMPILE
    COMPILE --> INSTALL
    INSTALL --> ARTIFACTS
```

### Platform-Specific Build Jobs

#### Windows Builds

Windows builds are split into two jobs to handle Intel and ARM architectures separately:

- **`frida-windows-intel`**: Builds `x86` and `x86_64` variants on `windows-latest` runners using MinGW toolchains for Go cgo support
- **`frida-windows`**: Builds `arm64` variant on `windows-11-arm` runners, using emulation components from the Intel build for x86/x86_64 process handling

Key configuration details:
- MinGW installed via `msys2/setup-msys2@v2` for cgo support
- Qt installed for x86_64 builds to enable QML bindings
- Configure flags: `--enable-gadget --enable-server --enable-portal --enable-inject`
- Meson options: `-Dfrida-gum:devkits=gum,gumjs`, `-Dfrida-core:compiler_backend=enabled`, `-Dfrida-core:devkits=core`

The ARM64 build requires special handling for x86 emulation support, downloading pre-built `frida-helper.exe` and `frida-agent.dll` from the Intel build:

Sources: [.github/workflows/ci.yml:760-942](), [.github/workflows/ci.yml:944-1082]()

#### macOS Builds

The `frida-macos` job builds three architecture variants:

| Architecture | Compiler Backend | QML Bindings | Special Features |
|--------------|------------------|--------------|------------------|
| `x86_64` | Enabled | Enabled | Full feature set, Node.js bindings |
| `arm64` | Enabled | Enabled | Full feature set, Node.js bindings |
| `arm64e` | Disabled | Disabled | Pointer authentication, limited features |

Qt is installed for non-`arm64e` builds to enable QML bindings. The `arm64e` variant uses pointer authentication codes (PAC) and has the compiler backend disabled due to V8 limitations.

Sources: [.github/workflows/ci.yml:1084-1228]()

#### Linux Builds

The `frida-linux` job builds 13 architecture variants using Docker containers with pre-built cross-compilation toolchains:

```mermaid
graph LR
    subgraph "Standard glibc"
        X86["x86"]
        X64["x86_64"]
        ARMHF["armhf"]
        ARM64["arm64"]
        MIPS["mips"]
        MIPSEL["mipsel"]
        MIPS64["mips64"]
        MIPS64EL["mips64el"]
    end
    
    subgraph "musl libc"
        X64_MUSL["x86_64-musl"]
        ARMHF_MUSL["armhf-musl"]
        ARM64_MUSL["arm64-musl"]
    end
    
    subgraph "Big Endian"
        ARMBE8["armbe8"]
        ARM64BE["arm64be"]
    end
```

Each variant runs in a container: `ghcr.io/frida/x-tools-linux-${{ matrix.arch }}:latest`, which includes the cross-compilation toolchain and QEMU for running host binaries.

Notable configuration:
- QEMU configured for non-x86 architectures via `FRIDA_QEMU_SYSROOT` environment variable
- Qt installed only for `x86_64` to enable QML bindings
- Compiler backend disabled for MIPS and big-endian variants due to V8 limitations
- Node.js bindings built only for architectures with compiler backend support

Sources: [.github/workflows/ci.yml:1230-1407]()

#### iOS Builds

The `frida-ios` job builds four variants:

| Variant | Purpose | Code Signing | Compiler Backend |
|---------|---------|--------------|------------------|
| `arm64` | Device (older, without PAC) | Required | Enabled |
| `arm64e` | Device (with pointer authentication) | Required | Disabled |
| `x86_64-simulator` | Simulator on Intel Macs | Required | Enabled |
| `arm64-simulator` | Simulator on Apple Silicon Macs | Required | Enabled |

iOS builds use a different prefix (`/usr`) and install to `DESTDIR` to match iOS filesystem layout. The `arm64` build is deprecated but maintained for compatibility with older devices.

Sources: [.github/workflows/ci.yml:1409-1505]()

#### Android Builds

The `frida-android` job builds four architecture variants using the Android NDK:

- `x86`, `x86_64`: Intel/AMD emulator and devices
- `arm`, `arm64`: ARM devices (most Android hardware)

The NDK version is specified by `ANDROID_NDK_VERSION` environment variable (currently `r25b`). The NDK is installed via `nttld/setup-ndk@v1` and exposed through `ANDROID_NDK_ROOT`.

Sources: [.github/workflows/ci.yml:1651-1740](), [.github/workflows/ci.yml:7]()

#### QNX Build

The `frida-qnx` job builds for QNX 6.5.0 on ARM using a custom Docker container with QNX toolchain:

- Target: `arm-unknown-nto-qnx6.5.0eabi`
- SDK rolled on-demand: `releng/deps.py roll sdk arm-unknown-nto-qnx6.5.0eabi`
- Compiler backend disabled (V8 not available for QNX)

Sources: [.github/workflows/ci.yml:1742-1809]()

#### FreeBSD Build

FreeBSD builds are handled separately via Cirrus CI due to GitHub Actions' lack of native FreeBSD support:

- Runs on FreeBSD 15.0 AMD64 UFS image
- Single architecture: `x86_64`
- Installs dependencies via `pkg install`
- Follows same pattern as other platforms: roll toolchain, roll SDK, configure, build, install
- Uploads artifacts back to Cirrus CI artifact storage (not GitHub Actions artifacts)

Sources: [.cirrus.yml:1-101]()

## Packaging and Assembly

After build jobs complete, packaging jobs compress and prepare artifacts for distribution. This stage is conditional on tag pushes only (production releases).

### Standard Packaging Jobs

Standard packaging jobs compress individual artifacts:

```mermaid
graph TB
    subgraph "Packaging Actions"
        TARBALL[".github/actions/package-artifact-files-as-tarball<br/>Creates .tar.xz archives"]
        FILE[".github/actions/package-artifact-file<br/>Creates .xz compressed files"]
        SFX[".github/actions/package-artifact-files-as-sfx<br/>Creates self-extracting .exe"]
    end
    
    subgraph "Artifact Types"
        DEVKIT["Development Kits<br/>frida-gum-devkit-*<br/>frida-gumjs-devkit-*<br/>frida-core-devkit-*"]
        RUNTIME["Runtime Components<br/>frida-server-*<br/>frida-portal-*<br/>frida-inject-*<br/>frida-gadget-*"]
        BINDINGS["Bindings<br/>frida-clr-*<br/>frida-qml-*"]
    end
    
    DEVKIT --> TARBALL
    RUNTIME --> FILE
    BINDINGS --> TARBALL
    BINDINGS --> SFX
```

Each packaging job matrix iterates over the architectures built in the corresponding build job. For example, `package-linux` has a matrix with 13 architectures matching the `frida-linux` build matrix.

Sources: [.github/workflows/ci.yml:447-758]()

### Apple Universal Binary Creation

The `package-apple-universal` job creates universal (fat) binaries by combining multiple architecture variants:

**macOS Gadget Universal Binary**:
```
lipo macos-x86_64/frida-gadget.dylib \
     macos-arm64e/frida-gadget.dylib \
     -create -output frida-gadget-macos-universal.dylib
```

**iOS Gadget Universal Binary**:
The iOS gadget is already a fat binary containing both `arm64` and `arm64e` slices. The job modifies the install name and re-signs it.

**iOS Simulator Universal Binary**:
```
lipo ios-x86_64-simulator/frida-gadget.dylib \
     ios-arm64-simulator/frida-gadget.dylib \
     -create -output frida-gadget-ios-simulator-universal.dylib
```

Each universal binary is code-signed with the appropriate certificate (stored in `$MACOS_CERTID`, `$IOS_CERTID`, etc.) and compressed with xz or gzip.

Sources: [.github/workflows/ci.yml:279-445]()

### iOS and tvOS Asset Assembly

The `assemble-ios-assets` and `assemble-tvos-assets` jobs create complete installation packages for jailbroken devices:

**iOS Assets Structure**:
```
ios-assets/
├── usr/
│   ├── bin/
│   │   └── frida-server (universal: arm64 + arm64e)
│   └── usr/lib/frida/
│       └── frida-agent.dylib (universal: arm64 + arm64e)
```

The assembly process:
1. Downloads universal `frida-server` (arm64e artifact)
2. Splits into separate `arm64` and `arm64e` slices using `lipo -thin`
3. Re-signs each slice to preserve entitlements: `codesign -f -s "-" --preserve-metadata=entitlements`
4. Creates new universal binary: `./releng/mkfatmacho.py frida-server-ios-universal arm64 arm64e`
5. Downloads and signs `frida-agent.dylib`
6. Packages into directory structure matching iOS filesystem layout

Sources: [.github/workflows/ci.yml:188-236](), [.github/workflows/ci.yml:238-277]()

## Publishing

Publishing jobs orchestrate the distribution of artifacts to multiple channels. The `publish-prod` and `publish-dev` jobs run after all packaging completes.

### Production Publishing Workflow

```mermaid
graph TB
    DOWNLOAD["Download all artifacts<br/>actions/download-artifact@v4<br/>Pattern: release-asset-*<br/>+ Node-API prebuilds"]
    
    PKG_IOS[".github/actions/package-ios-assets<br/>Create frida-gadget-ios.tar.gz"]
    PKG_TVOS[".github/actions/package-tvos-assets<br/>Create frida-gadget-tvos.tar.gz"]
    
    RENAME[".github/scripts/rename-release-assets.sh<br/>Add version to filenames"]
    
    GH_REL["softprops/action-gh-release@v1<br/>Publish to GitHub Releases"]
    
    PREP_PY[".github/actions/prepare-python-packages<br/>Prepare Python wheels"]
    PYPI["pypa/gh-action-pypi-publish@release/v1<br/>Publish to pypi.org"]
    
    DEB[".github/actions/publish-debs<br/>site: production<br/>Publish to Debian repo"]
    
    NPM["npm publish<br/>releng/modules/frida-gadget-ios<br/>Publish to npm registry"]
    
    TRIGGER_NODE["gh api repos/frida/frida-node/dispatches<br/>event_type: publish-prod-started"]
    TRIGGER_MAGISK["curl GitHub API<br/>repos/ViRb3/magisk-frida/dispatches<br/>event_type: build"]
    
    DOWNLOAD --> PKG_IOS
    DOWNLOAD --> PKG_TVOS
    PKG_IOS --> RENAME
    PKG_TVOS --> RENAME
    RENAME --> GH_REL
    
    DOWNLOAD --> PREP_PY
    PREP_PY --> PYPI
    
    DOWNLOAD --> DEB
    
    RENAME --> NPM
    
    GH_REL --> TRIGGER_NODE
    GH_REL --> TRIGGER_MAGISK
```

The `publish-prod` job dependencies:
```yaml
needs:
  - package-windows
  - package-windows-sfx
  - package-macos
  - package-linux
  - package-ios
  - package-watchos
  - package-tvos
  - package-android
  - package-qnx
  - package-apple-universal
  - assemble-ios-assets
  - assemble-tvos-assets
```

**GitHub Releases**: Published via `softprops/action-gh-release@v1` with release name "Frida ${{ env.FRIDA_VERSION }}" and body linking to https://frida.re/news/

**PyPI**: Python wheels published using trusted publisher authentication (OIDC token via `id-token: write` permission) to pypi.org

**npm**: Only `frida-gadget-ios` package published to npm registry from `releng/modules/frida-gadget-ios/`

**Debian Repository**: Published via custom action `.github/actions/publish-debs` with `site: production`

**External Triggers**: 
- `frida-node`: Triggers CI via GitHub API repository dispatch with event type `publish-prod-started` and payload containing Frida version
- `magisk-frida`: Triggers build via repository dispatch API

Sources: [.github/workflows/ci.yml:10-140]()

### Development Publishing Workflow

The `publish-dev` job publishes a subset of artifacts for testing:

```mermaid
graph TB
    DEV_NEEDS["Needs:<br/>frida-windows<br/>frida-macos<br/>frida-linux<br/>assemble-ios-assets<br/>assemble-tvos-assets"]
    
    PKG_IOS[".github/actions/package-ios-assets"]
    PKG_TVOS[".github/actions/package-tvos-assets"]
    PREP_PY[".github/actions/prepare-python-packages"]
    
    PYPI_TEST["pypa/gh-action-pypi-publish@release/v1<br/>repository-url: test.pypi.org"]
    DEB_DEV[".github/actions/publish-debs<br/>site: development"]
    
    DEV_NEEDS --> PKG_IOS
    DEV_NEEDS --> PKG_TVOS
    DEV_NEEDS --> PREP_PY
    
    PREP_PY --> PYPI_TEST
    PKG_IOS --> DEB_DEV
    PKG_TVOS --> DEB_DEV
```

Key differences from production:
- Only needs core build jobs (Windows, macOS, Linux) plus iOS/tvOS assets
- Publishes to TestPyPI instead of PyPI
- Publishes to development Debian repository
- No GitHub Releases, npm, or external triggers

Sources: [.github/workflows/ci.yml:142-186]()

## Custom Actions

The pipeline uses several custom GitHub Actions to encapsulate common operations. These actions are defined in `.github/actions/` subdirectories.

### Environment Setup Actions

| Action | Purpose | Platforms | Key Operations |
|--------|---------|-----------|----------------|
| `.github/actions/setup-windows-env` | Windows environment setup | Windows | Configures AWS, Cloudflare credentials, sets `FRIDA_PREFIX`, `FRIDA_VERSION` |
| `.github/actions/setup-macos-env` | macOS environment setup | macOS | Imports Apple certificates to keychain, configures AWS/Cloudflare, sets environment |
| `.github/actions/setup-linux-env` | Linux environment setup | Linux, containers | Configures AWS/Cloudflare, sets environment variables |

All setup actions configure:
- AWS CLI credentials for S3 access (CDN cache)
- Cloudflare CLI credentials for cache purging
- `FRIDA_PREFIX` environment variable (installation directory)
- `FRIDA_VERSION` environment variable (derived from `releng/frida_version.py`)

The macOS action additionally handles:
- Apple certificate import: Decodes `${{ secrets.APPLE_CERTIFICATES_P12 }}`, imports to keychain with password
- Certificate IDs exported: `MACOS_CERTID`, `IOS_CERTID`, `WATCHOS_CERTID`, `TVOS_CERTID`

### Packaging Actions

| Action | Purpose | Compression | Use Cases |
|--------|---------|-------------|-----------|
| `.github/actions/package-artifact-files-as-tarball` | Create tar.xz archive | xz | Development kits, QML bindings |
| `.github/actions/package-artifact-file` | Compress single file | xz | Runtime components (server, portal, inject, gadget) |
| `.github/actions/package-artifact-files-as-sfx` | Create self-extracting archive | SFX | Windows development kits (x86, x86_64 only) |

These actions download artifacts from previous jobs, compress them, and upload as release assets.

### Publishing Actions

| Action | Purpose | Output |
|--------|---------|--------|
| `.github/actions/package-ios-assets` | Package iOS installation files | `frida-gadget-ios.tar.gz` |
| `.github/actions/package-tvos-assets` | Package tvOS installation files | `frida-gadget-tvos.tar.gz` |
| `.github/actions/prepare-python-packages` | Prepare Python wheels | Organized wheel files for PyPI upload |
| `.github/actions/publish-debs` | Publish to Debian repository | Updates repo metadata, purges CDN cache |

Sources: References to custom actions throughout [.github/workflows/ci.yml]()

## Artifact Management

The pipeline generates hundreds of artifacts across build jobs. Artifact names follow consistent conventions for downstream consumption.

### Artifact Naming Conventions

**Development Kits**:
```
frida-gum-devkit-{platform}-{arch}
frida-gumjs-devkit-{platform}-{arch}
frida-core-devkit-{platform}-{arch}
```

**Runtime Components**:
```
frida-server-{platform}-{arch}
frida-portal-{platform}-{arch}
frida-inject-{platform}-{arch}
frida-gadget-{platform}-{arch}
frida-helper-{platform}-{arch}      (iOS/tvOS only)
frida-agent-{platform}-{arch}       (iOS/tvOS only)
```

**Language Bindings**:
```
frida-python-{platform}-{arch}      (.whl files)
frida-node-{platform}-{arch}        (.tar.gz prebuilds)
frida-clr-{platform}-{arch}         (Frida.dll)
frida-qml-{platform}-{arch}         (QML plugin)
```

**Release Assets**:
```
release-asset-{artifact-name}       (compressed for distribution)
```

### Artifact Content Examples

**Gum DevKit Artifact** (`frida-gum-devkit-linux-x86_64`):
```
$FRIDA_PREFIX/lib/frida/devkits/gum/
├── frida-gum.h
├── frida-gum-1.0.vapi
├── libfrida-gum-1.0.a
└── ... (other headers and static libraries)
```

**Server Artifact** (`frida-server-android-arm64`):
```
$FRIDA_PREFIX/bin/frida-server
```

**Python Bindings Artifact** (`frida-python-windows-x86_64`):
```
$FRIDA_PREFIX/wheels/frida-<version>-*.whl
```

### Artifact Flow

```mermaid
graph TB
    BUILD["Build Jobs<br/>Upload uncompressed artifacts"]
    PKG["Package Jobs<br/>Download, compress, upload"]
    ASSEMBLE["Assembly Jobs<br/>Combine multiple artifacts"]
    PUB["Publish Jobs<br/>Download all artifacts"]
    
    DIST_GH["GitHub Releases<br/>Compressed binaries"]
    DIST_PYPI["PyPI<br/>Python wheels"]
    DIST_NPM["npm<br/>frida-gadget-ios"]
    DIST_DEB["Debian Repository<br/>.deb packages"]
    
    BUILD --> PKG
    BUILD --> ASSEMBLE
    PKG --> PUB
    ASSEMBLE --> PUB
    
    PUB --> DIST_GH
    PUB --> DIST_PYPI
    PUB --> DIST_NPM
    PUB --> DIST_DEB
```

Artifacts are retained by GitHub Actions for 90 days by default but are downloaded and distributed during publishing, so the retention period primarily serves as a backup mechanism.

Sources: [.github/workflows/ci.yml:833-873]() (example upload patterns), [.github/workflows/ci.yml:48-93]() (download patterns)

## Build Environment Variables

The CI/CD pipeline uses several environment variables to coordinate builds and manage dependencies.

### Global Environment Variables

| Variable | Set In | Purpose | Example Value |
|----------|--------|---------|---------------|
| `FRIDA_COMPILER_MOD` | Workflow env | Path to Go module for compiler backend | `subprojects/frida-core/src/compiler/go.mod` |
| `ANDROID_NDK_VERSION` | Workflow env | Android NDK version | `r25b` |
| `FRIDA_PREFIX` | Setup actions | Installation prefix | `/home/runner/frida-prefix` |
| `FRIDA_VERSION` | Setup actions | Current version | From `releng/frida_version.py` |
| `FRIDA_EXTENSION` | Build scripts | Python extension path | `$FRIDA_PREFIX/lib/site-packages/frida/_frida.pyd` |

### Platform-Specific Variables

**Linux Cross-Compilation**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `XTOOLS_HOST` | Target triplet | `x86_64-linux-gnu`, `aarch64-linux-gnu` |
| `FRIDA_QEMU_SYSROOT` | QEMU sysroot for running binaries | `/opt/x-tools/$XTOOLS_HOST/$XTOOLS_HOST/sysroot` |
| `FRIDA_CAN_RUN_HOST_BINARIES` | Indicates native execution possible | `yes` (for x86 on x86_64) |

**Windows**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `MSYS2_LOCATION` | Path to MSYS2 installation | From `msys2/setup-msys2` action output |

**Apple Platforms**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `MACOS_CERTID` | macOS code signing certificate ID | From setup-macos-env |
| `IOS_CERTID` | iOS code signing certificate ID | From setup-macos-env |
| `WATCHOS_CERTID` | watchOS code signing certificate ID | From setup-macos-env |
| `TVOS_CERTID` | tvOS code signing certificate ID | From setup-macos-env |
| `XCODE11` | Path to Xcode 11 | `/Applications/Xcode_11.7.app` |

**Android**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `ANDROID_NDK_ROOT` | Path to Android NDK | From `nttld/setup-ndk` action output |

**QNX**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `QNX_TARGET` | QNX target directory | Set by container |
| `CFLAGS` | Compiler flags | `--sysroot=$QNX_TARGET/armle-v7` |

Sources: [.github/workflows/ci.yml:5-7](), [.github/workflows/ci.yml:1259-1260](), [.github/workflows/ci.yml:1683-1684](), [.github/workflows/ci.yml:1758-1759]()

## Platform Build Matrix Summary

The following table summarizes all platform/architecture combinations built by the CI/CD pipeline:

| Platform | Architectures | Total Configs | Runner Type | Container |
|----------|---------------|---------------|-------------|-----------|
| Windows | x86, x86_64, arm64 | 3 | windows-latest, windows-11-arm | None |
| macOS | x86_64, arm64, arm64e | 3 | macos-latest | None |
| Linux (glibc) | x86, x86_64, armhf, arm64, mips, mipsel, mips64, mips64el | 8 | ubuntu-latest | x-tools-linux-* |
| Linux (musl) | x86_64-musl, armhf-musl, arm64-musl | 3 | ubuntu-latest | x-tools-linux-* |
| Linux (big-endian) | armbe8, arm64be | 2 | ubuntu-latest | x-tools-linux-* |
| iOS (device) | arm64, arm64e | 2 | macos-latest | None |
| iOS (simulator) | x86_64-simulator, arm64-simulator | 2 | macos-latest | None |
| watchOS | arm64, arm64-simulator | 2 | macos-latest | None |
| tvOS | arm64, arm64-simulator | 2 | macos-latest | None |
| Android | x86, x86_64, arm, arm64 | 4 | ubuntu-latest | None |
| QNX | armeabi | 1 | ubuntu-latest | qnx-tools |
| FreeBSD | x86_64 | 1 | Cirrus CI | None |

**Total: 33 platform/architecture combinations**

Additionally, the SDK stage builds 12 Windows SDK configurations (3 architectures × 4 runtime library types), bringing the total number of unique build configurations to over 40 when including toolchain and SDK preparation stages.

Sources: [.github/workflows/ci.yml:450-758]() (package jobs showing all platforms), [.cirrus.yml:1-4]()

## Configuration Patterns

Build jobs follow consistent configuration patterns with platform-specific variations.

### Common Configure Flags

All builds use similar base configuration:
```bash
./configure \
    --prefix=$FRIDA_PREFIX \
    --host=<platform>-<arch> \
    --enable-gadget \
    --enable-server \
    --enable-portal \
    --enable-inject \
    -- \
    -Dfrida-gum:devkits=gum,gumjs \
    -Dfrida-core:devkits=core \
    -Dfrida-core:compiler_backend=enabled
```

### Platform-Specific Variations

**macOS/iOS/tvOS**: Uses `--prefix=/usr` and `DESTDIR` install pattern for mobile platforms
```bash
./configure --prefix=/usr --host=ios-arm64e --enable-portal
make
DESTDIR="$FRIDA_PREFIX" make install
```

**Windows**: Uses `.bat` wrappers and backslashes
```powershell
.\configure `
    --prefix=$Env:FRIDA_PREFIX `
    --host=windows-x86_64 `
    --enable-gadget
.\make
.\make install
```

**Linux**: Uses `--host=$XTOOLS_HOST` from environment
```bash
./configure \
    --prefix=$FRIDA_PREFIX \
    --host=$XTOOLS_HOST \
    --enable-gadget
```

**QML Bindings**: Conditionally enabled based on Qt availability
```bash
-Dfrida_qml=enabled      # When Qt installed
-Dfrida_qml=disabled     # When Qt not installed
-Dfrida_qml=auto         # Auto-detect
```

**Compiler Backend**: Disabled for platforms without V8 support
```bash
-Dfrida-core:compiler_backend=disabled  # arm64e, mips*, big-endian, QNX
-Dfrida-core:compiler_backend=enabled   # Most other platforms
```

Sources: [.github/workflows/ci.yml:803-815]() (Windows), [.github/workflows/ci.yml:1121-1135]() (macOS), [.github/workflows/ci.yml:1273-1288]() (Linux), [.github/workflows/ci.yml:1440-1450]() (iOS)

## Performance and Optimization

The CI/CD pipeline implements several optimizations to improve build times and resource utilization.

### Parallel Execution

The pipeline maximizes parallelism through:
- **Matrix strategies**: All architectures within a platform build simultaneously
- **Stage isolation**: Independent platforms build in parallel (e.g., Windows, macOS, Linux all build concurrently)
- **Fail-fast disabled**: `fail-fast: false` ensures one architecture failure doesn't cancel others

### Caching Strategies

Multiple layers of caching reduce build times:

1. **GitHub Actions Cache**: Go modules cached via `actions/setup-go@v5` with `cache-dependency-path: ${{ env.FRIDA_COMPILER_MOD }}`
2. **Qt Cache**: Qt installations cached via `jurplel/install-qt-action@v4` with `cache: true`
3. **S3/CloudFlare CDN**: Toolchains and SDKs cached via `releng/deps.py` with CDN distribution
4. **Docker Container Images**: Pre-built cross-compilation toolchains in `ghcr.io/frida/x-tools-linux-*` containers

### Resource Allocation

GitHub Actions provides different runner types:
- **Linux**: `ubuntu-latest` with 7GB RAM, 2-core CPU
- **Windows**: `windows-latest` with 7GB RAM, 2-core CPU
- **Windows ARM**: `windows-11-arm` (dedicated ARM64 runners)
- **macOS**: `macos-latest` with 14GB RAM, 3-core CPU

Docker containers for Linux cross-compilation include pre-configured toolchains, eliminating compilation time for cross-compilers.

Sources: [.github/workflows/ci.yml:767]() (fail-fast), [.github/workflows/ci.yml:791-794]() (Go cache), [.github/workflows/ci.yml:1268-1272]() (Qt cache)

## Secrets Management

The pipeline uses GitHub Actions secrets for sensitive credentials. Secrets are passed to custom actions and jobs via workflow inputs.

### Required Secrets

| Secret Name | Purpose | Used By |
|-------------|---------|---------|
| `S3_ACCESS_KEY` | AWS S3 access for CDN cache | All platforms |
| `S3_SECRET_KEY` | AWS S3 secret for CDN cache | All platforms |
| `CF_EMAIL` | Cloudflare account email | All platforms |
| `CF_TOKEN` | Cloudflare API token for cache purging | All platforms |
| `APPLE_CERTIFICATES_P12` | Apple code signing certificates (P12 format) | macOS, iOS, watchOS, tvOS |
| `APPLE_CERTIFICATES_PASSWORD` | Password for P12 certificates | macOS, iOS, watchOS, tvOS |
| `APPLE_KEYCHAIN_PASSWORD` | Keychain password for certificate import | macOS, iOS, watchOS, tvOS |
| `FRIDA_NODE_BOT_PAT` | GitHub Personal Access Token for triggering frida-node CI | publish-prod |
| `MAGISK_FRIDA_TOKEN` | GitHub token for triggering magisk-frida CI | publish-prod |

### OIDC Token Authentication

The `publish-prod` and `publish-dev` jobs use GitHub's OpenID Connect (OIDC) token authentication for PyPI publishing:
```yaml
permissions:
  id-token: write
```

This enables trusted publisher authentication without storing PyPI API tokens as secrets.

Sources: [.github/workflows/ci.yml:27-28]() (permissions), [.github/workflows/ci.yml:36-40]() (secret usage), [.github/workflows/ci.yml:1099-1101]() (Apple secrets)

---

# Page: Workflow Overview

# Workflow Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document provides a high-level overview of Frida's CI/CD workflow orchestration, covering trigger mechanisms, the multi-stage pipeline architecture, and artifact flow. The workflow is implemented primarily through GitHub Actions ([.github/workflows/ci.yml:1-2066]()) with additional FreeBSD support via Cirrus CI ([.cirrus.yml:1-102]()). For detailed build configurations, see [Build Matrix](#4.2). For release management, see [Release Process](#4.3).

## Workflow Triggers

The CI/CD system is triggered by Git push events and uses conditional logic to determine which jobs execute based on the Git reference.

**Trigger Mechanism**

```mermaid
graph TD
    PUSH["Git Push Event<br/>on: push"] --> REF_CHECK{"Git Reference?"}
    
    REF_CHECK -->|"startsWith(github.ref, 'refs/tags/')"| TAG_FLOW["Tag Push<br/>Production Release"]
    REF_CHECK -->|"github.ref == 'refs/heads/main'"| MAIN_FLOW["Main Branch Push<br/>Development Build"]
    REF_CHECK -->|"Other branches"| BASE_JOBS["Base Jobs Only<br/>toolchain-*, sdk-*, frida-*"]
    
    TAG_FLOW --> FULL_PIPELINE["Full Pipeline<br/>toolchain → SDK → build → package → publish-prod"]
    MAIN_FLOW --> DEV_PIPELINE["Abbreviated Pipeline<br/>build (3 platforms) → publish-dev"]
    BASE_JOBS --> NO_PUBLISH["No Publication<br/>Build validation only"]
```

The `publish-prod` job condition is defined at [.github/workflows/ci.yml:11]() with `if: startsWith(github.ref, 'refs/tags/')`, while `publish-dev` at [.github/workflows/ci.yml:143]() uses `if: github.ref == 'refs/heads/main'`. All other jobs run unconditionally but only these two publication jobs gate the distribution of artifacts.

Sources: [.github/workflows/ci.yml:3](), [.github/workflows/ci.yml:10-11](), [.github/workflows/ci.yml:142-143]()

## Multi-Stage Pipeline Architecture

The workflow implements a five-stage pipeline: toolchain preparation, SDK building, platform compilation, artifact packaging, and publication.

**Pipeline Stages**

```mermaid
graph LR
    subgraph "Stage 1: Toolchain"
        TC_WIN["toolchain-windows<br/>releng/deps.py roll toolchain"]
        TC_MAC["toolchain-macos<br/>releng/deps.py roll toolchain"]
        TC_LIN["toolchain-linux<br/>releng/deps.py roll toolchain"]
    end
    
    subgraph "Stage 2: SDK"
        SDK_WIN["sdk-windows<br/>releng/deps.py roll sdk"]
        SDK_MAC["sdk-macos<br/>releng/deps.py roll sdk"]
        SDK_IOS["sdk-ios, sdk-watchos, sdk-tvos<br/>releng/deps.py roll sdk"]
        SDK_LIN["sdk-linux<br/>releng/deps.py roll sdk"]
        SDK_AND["sdk-android-32, sdk-android-64<br/>releng/deps.py roll sdk"]
    end
    
    subgraph "Stage 3: Build"
        BUILD_PLATFORMS["frida-windows<br/>frida-macos<br/>frida-linux<br/>frida-ios<br/>frida-android<br/>frida-qnx<br/>+ others"]
    end
    
    subgraph "Stage 4: Package"
        PKG["package-windows<br/>package-macos<br/>package-linux<br/>package-ios<br/>package-android<br/>package-qnx<br/>package-apple-universal<br/>assemble-ios-assets<br/>assemble-tvos-assets"]
    end
    
    subgraph "Stage 5: Publish"
        PUB_PROD["publish-prod<br/>GitHub, PyPI, npm, .deb"]
        PUB_DEV["publish-dev<br/>TestPyPI, dev .deb"]
    end
    
    TC_WIN --> SDK_WIN
    TC_MAC --> SDK_MAC
    TC_MAC --> SDK_IOS
    TC_LIN --> SDK_LIN
    TC_LIN --> SDK_AND
    
    SDK_WIN --> BUILD_PLATFORMS
    SDK_MAC --> BUILD_PLATFORMS
    SDK_IOS --> BUILD_PLATFORMS
    SDK_LIN --> BUILD_PLATFORMS
    SDK_AND --> BUILD_PLATFORMS
    
    BUILD_PLATFORMS --> PKG
    PKG --> PUB_PROD
    BUILD_PLATFORMS --> PUB_DEV
```

Each stage invokes `releng/deps.py` with specific commands. Toolchain jobs call `releng/deps.py roll toolchain <triplet>` to prepare cross-compilation toolchains. SDK jobs call `releng/deps.py roll sdk <triplet> --activate` to build platform-specific dependencies. Build jobs execute `./configure` and `make` to compile Frida components.

Sources: [.github/workflows/ci.yml:1828](), [.github/workflows/ci.yml:1849](), [.github/workflows/ci.yml:1871](), [.github/workflows/ci.yml:1894](), [.github/workflows/ci.yml:1980](), [.github/workflows/ci.yml:2007]()

## GitHub Actions Job Dependencies

The workflow defines explicit job dependencies using the `needs` keyword. The dependency graph ensures proper ordering and enables parallel execution where possible.

**Production Release Job Graph**

```mermaid
graph TD
    toolchain_windows["toolchain-windows<br/>(strategy: x86, arm64)"]
    toolchain_macos["toolchain-macos<br/>(strategy: x86_64, arm64)"]
    toolchain_linux["toolchain-linux<br/>(strategy: 10 arch variants)"]
    
    sdk_windows["sdk-windows<br/>(matrix: 3 arch × 4 config)"]
    sdk_macos["sdk-macos<br/>(matrix: x86_64, arm64, arm64e)"]
    sdk_ios["sdk-ios<br/>(matrix: 4 variants)"]
    sdk_watchos["sdk-watchos<br/>(matrix: 2 variants)"]
    sdk_tvos["sdk-tvos<br/>(matrix: 2 variants)"]
    sdk_linux["sdk-linux<br/>(matrix: 14 arch)"]
    sdk_android_32["sdk-android-32<br/>(matrix: x86, arm)"]
    sdk_android_64["sdk-android-64<br/>(matrix: x86_64, arm64)"]
    
    frida_windows_intel["frida-windows-intel<br/>(x86, x86_64)"]
    frida_windows["frida-windows<br/>(arm64)"]
    frida_macos["frida-macos<br/>(x86_64, arm64, arm64e)"]
    frida_linux["frida-linux<br/>(13 architectures)"]
    frida_ios["frida-ios<br/>(4 variants)"]
    frida_watchos["frida-watchos<br/>(2 variants)"]
    frida_tvos["frida-tvos<br/>(2 variants)"]
    frida_android["frida-android<br/>(x86, x86_64, arm, arm64)"]
    frida_qnx["frida-qnx<br/>(armeabi)"]
    
    package_windows["package-windows"]
    package_windows_sfx["package-windows-sfx"]
    package_macos["package-macos"]
    package_linux["package-linux"]
    package_ios["package-ios"]
    package_watchos["package-watchos"]
    package_tvos["package-tvos"]
    package_android["package-android"]
    package_qnx["package-qnx"]
    package_apple_universal["package-apple-universal"]
    
    assemble_ios_assets["assemble-ios-assets"]
    assemble_tvos_assets["assemble-tvos-assets"]
    
    publish_prod["publish-prod<br/>(needs: 11 package jobs)"]
    
    toolchain_windows --> sdk_windows
    toolchain_macos --> sdk_macos
    toolchain_macos --> sdk_ios
    toolchain_macos --> sdk_watchos
    toolchain_macos --> sdk_tvos
    toolchain_linux --> sdk_linux
    toolchain_linux --> sdk_android_32
    toolchain_linux --> sdk_android_64
    
    sdk_windows --> frida_windows_intel
    frida_windows_intel --> frida_windows
    sdk_macos --> frida_macos
    sdk_macos --> frida_ios
    sdk_macos --> sdk_watchos
    sdk_macos --> sdk_tvos
    sdk_watchos --> frida_watchos
    sdk_tvos --> frida_tvos
    sdk_linux --> frida_linux
    sdk_linux --> frida_qnx
    sdk_linux --> frida_android
    sdk_android_32 --> frida_android
    sdk_android_64 --> frida_android
    
    frida_windows --> package_windows
    frida_windows --> package_windows_sfx
    frida_macos --> package_macos
    frida_macos --> package_apple_universal
    frida_linux --> package_linux
    frida_ios --> package_ios
    frida_ios --> package_apple_universal
    frida_ios --> assemble_ios_assets
    frida_watchos --> package_watchos
    frida_watchos --> package_apple_universal
    frida_tvos --> package_tvos
    frida_tvos --> package_apple_universal
    frida_tvos --> assemble_tvos_assets
    frida_android --> package_android
    frida_qnx --> package_qnx
    
    package_windows --> publish_prod
    package_windows_sfx --> publish_prod
    package_macos --> publish_prod
    package_linux --> publish_prod
    package_ios --> publish_prod
    package_watchos --> publish_prod
    package_tvos --> publish_prod
    package_android --> publish_prod
    package_qnx --> publish_prod
    package_apple_universal --> publish_prod
    assemble_ios_assets --> publish_prod
    assemble_tvos_assets --> publish_prod
```

The `publish-prod` job at [.github/workflows/ci.yml:10-26]() explicitly lists all 11 packaging dependencies in its `needs` array. The `frida-windows` job depends on `frida-windows-intel` at [.github/workflows/ci.yml:945]() because ARM64 Windows builds require x86_64 emulation components.

Sources: [.github/workflows/ci.yml:10-26](), [.github/workflows/ci.yml:761](), [.github/workflows/ci.yml:944-945](), [.github/workflows/ci.yml:1084-1085](), [.github/workflows/ci.yml:1230-1231](), [.github/workflows/ci.yml:1409-1410](), [.github/workflows/ci.yml:1651-1652]()

**Development Build Job Graph**

```mermaid
graph TD
    frida_windows["frida-windows<br/>(Windows 11 ARM runner)"]
    frida_macos["frida-macos<br/>(macOS latest)"]
    frida_linux["frida-linux<br/>(Docker containers)"]
    frida_ios["frida-ios"]
    frida_tvos["frida-tvos"]
    
    assemble_ios_assets["assemble-ios-assets"]
    assemble_tvos_assets["assemble-tvos-assets"]
    
    publish_dev["publish-dev<br/>(needs: 5 jobs)"]
    
    frida_ios --> assemble_ios_assets
    frida_tvos --> assemble_tvos_assets
    
    frida_windows --> publish_dev
    frida_macos --> publish_dev
    frida_linux --> publish_dev
    assemble_ios_assets --> publish_dev
    assemble_tvos_assets --> publish_dev
```

The `publish-dev` job at [.github/workflows/ci.yml:142-150]() depends only on three platform builds plus two asset assembly jobs, enabling faster iteration for development releases.

Sources: [.github/workflows/ci.yml:142-150]()

## Cirrus CI Workflow for FreeBSD

FreeBSD builds use Cirrus CI instead of GitHub Actions due to better FreeBSD runner support. The workflow is defined in [.cirrus.yml:1-102]() and follows a similar pattern to the GitHub Actions workflow.

**FreeBSD Build Pipeline**

```mermaid
graph TD
    TRIGGER["Git Push or PR"]
    
    CLONE["clone_script:<br/>git clone + fetch"]
    SETUP["setup_environment_script:<br/>FRIDA_PREFIX, FRIDA_VERSION<br/>AWS credentials, CloudFlare config"]
    DEPS["install_dependencies_script:<br/>pkg install bash, bison, git, go, npm<br/>pip install awscli, typing-extensions"]
    
    TOOLCHAIN["roll_toolchain_script:<br/>releng/deps.py roll toolchain freebsd-x86_64 --activate"]
    SDK["roll_sdk_script:<br/>releng/deps.py roll sdk freebsd-x86_64"]
    
    CONFIGURE["configure_script:<br/>./configure --prefix=$FRIDA_PREFIX<br/>--enable-gadget --enable-server"]
    COMPILE["compile_script:<br/>make"]
    INSTALL["install_script:<br/>make install"]
    
    ARTIFACTS["Upload artifacts:<br/>frida-gum-devkit<br/>frida-gumjs-devkit<br/>frida-core-devkit<br/>frida-server<br/>frida-portal<br/>frida-inject<br/>frida-gadget<br/>frida-python wheels<br/>frida-node prebuilds"]
    
    TRIGGER --> CLONE
    CLONE --> SETUP
    SETUP --> DEPS
    DEPS --> TOOLCHAIN
    TOOLCHAIN --> SDK
    SDK --> CONFIGURE
    CONFIGURE --> COMPILE
    COMPILE --> INSTALL
    INSTALL --> ARTIFACTS
```

The Cirrus CI workflow uses encrypted secrets for AWS and CloudFlare credentials at [.cirrus.yml:6-9]() and runs on `freebsd-15-0-amd64-ufs` images. Unlike GitHub Actions, Cirrus CI artifacts are uploaded directly as task artifacts rather than through a separate action.

Sources: [.cirrus.yml:1-102](), [.cirrus.yml:25-33](), [.cirrus.yml:53-54](), [.cirrus.yml:55-66]()

## Artifact Generation and Flow

Platform build jobs generate multiple artifact types that flow through the pipeline to packaging and publication. Each artifact follows a consistent naming convention: `{component}-{platform}-{architecture}`.

**Artifact Types by Category**

| Category | Artifact Name Pattern | Source Path | Upload Location |
|----------|----------------------|-------------|-----------------|
| Development Kits | `frida-gum-devkit-{platform}-{arch}` | `$FRIDA_PREFIX/lib/frida/devkits/gum/` | [.github/workflows/ci.yml:833-836]() |
| Development Kits | `frida-gumjs-devkit-{platform}-{arch}` | `$FRIDA_PREFIX/lib/frida/devkits/gumjs/` | [.github/workflows/ci.yml:837-840]() |
| Development Kits | `frida-core-devkit-{platform}-{arch}` | `$FRIDA_PREFIX/lib/frida/devkits/core/` | [.github/workflows/ci.yml:841-844]() |
| Runtime Components | `frida-server-{platform}-{arch}` | `$FRIDA_PREFIX/bin/frida-server(.exe)` | [.github/workflows/ci.yml:845-848]() |
| Runtime Components | `frida-portal-{platform}-{arch}` | `$FRIDA_PREFIX/bin/frida-portal(.exe)` | [.github/workflows/ci.yml:849-852]() |
| Runtime Components | `frida-inject-{platform}-{arch}` | `$FRIDA_PREFIX/bin/frida-inject(.exe)` | [.github/workflows/ci.yml:853-856]() |
| Runtime Components | `frida-gadget-{platform}-{arch}` | `$FRIDA_PREFIX/lib/frida/*/frida-gadget.*` | [.github/workflows/ci.yml:862-873]() |
| Language Bindings | `frida-python-{platform}-{arch}` | `$FRIDA_PREFIX/wheels/*.whl` | [.github/workflows/ci.yml:874-883]() |
| Language Bindings | `frida-node-{platform}-{arch}` | `$FRIDA_PREFIX/prebuilds/*.tar.gz` | [.github/workflows/ci.yml:884-916]() |
| Language Bindings | `frida-clr-{platform}-{arch}` | `$FRIDA_PREFIX/bin/Frida.dll` | [.github/workflows/ci.yml:917-933]() |
| Language Bindings | `frida-qml-{platform}-{arch}` | `$FRIDA_PREFIX/lib/qml/` | [.github/workflows/ci.yml:934-942]() |
| Special | `frida-core-emulation-windows` | `build/subprojects/frida-core/*/frida-*` | [.github/workflows/ci.yml:822-831]() |

**Artifact Flow Through Pipeline**

```mermaid
graph TD
    subgraph "Build Stage"
        BUILD["Platform build jobs<br/>(frida-windows, frida-macos, etc.)"]
        UPLOAD_RAW["actions/upload-artifact@v4<br/>Uploads raw build outputs"]
    end
    
    subgraph "Package Stage (Production Only)"
        DOWNLOAD_RAW["actions/download-artifact@v4<br/>Downloads raw artifacts"]
        COMPRESS["Compression:<br/>package-artifact-file (xz)<br/>package-artifact-files-as-tarball (tar.xz)<br/>package-artifact-files-as-sfx (exe)"]
        UPLOAD_RELEASE["actions/upload-artifact@v4<br/>name: release-asset-*"]
    end
    
    subgraph "Publish Stage"
        DOWNLOAD_RELEASE["actions/download-artifact@v4<br/>pattern: release-asset-*<br/>merge-multiple: true"]
        RENAME["rename-release-assets.sh<br/>Version string in filename"]
        DISTRIBUTE["Distribution:<br/>GitHub Releases<br/>PyPI / TestPyPI<br/>npm<br/>Debian repos"]
    end
    
    BUILD --> UPLOAD_RAW
    UPLOAD_RAW --> DOWNLOAD_RAW
    DOWNLOAD_RAW --> COMPRESS
    COMPRESS --> UPLOAD_RELEASE
    UPLOAD_RELEASE --> DOWNLOAD_RELEASE
    DOWNLOAD_RELEASE --> RENAME
    RENAME --> DISTRIBUTE
```

The packaging stage is gated by `if: startsWith(github.ref, 'refs/tags/')` at [.github/workflows/ci.yml:447](), [.github/workflows/ci.yml:496](), [.github/workflows/ci.yml:519](), etc. The `merge-multiple: true` parameter at [.github/workflows/ci.yml:52]() combines all `release-asset-*` artifacts into a single directory for publication.

Sources: [.github/workflows/ci.yml:833-942](), [.github/workflows/ci.yml:447-758](), [.github/workflows/ci.yml:48-99]()

## Publication Channels and Distribution

The `publish-prod` and `publish-dev` jobs orchestrate distribution to multiple channels. Production releases publish to all channels, while development builds publish only to test repositories.

**Production Release Publication Flow**

```mermaid
graph TD
    subgraph "Artifact Download Phase"
        DOWNLOAD_PATTERN["actions/download-artifact@v4<br/>pattern: release-asset-*<br/>merge-multiple: true<br/>path: build/release-assets/"]
        DOWNLOAD_NODE["Download Node-API prebuilds<br/>frida-node-{platform}-{arch}"]
        DOWNLOAD_CIRRUS[".github/scripts/package-cirrus-ci-artifacts.sh"]
    end
    
    subgraph "Package Preparation Actions"
        IOS_PKG[".github/actions/package-ios-assets"]
        TVOS_PKG[".github/actions/package-tvos-assets"]
        PYTHON_PKG[".github/actions/prepare-python-packages<br/>Creates sdist + collects wheels"]
        RENAME["./github/scripts/rename-release-assets.sh"]
    end
    
    subgraph "Publication Channels"
        GITHUB["softprops/action-gh-release@v1<br/>name: Frida $FRIDA_VERSION<br/>files: build/release-assets/*"]
        PYPI["pypa/gh-action-pypi-publish@release/v1<br/>password: PYPI_API_TOKEN<br/>packages-dir: build/python-packages/"]
        NPM["npm publish<br/>NODE_AUTH_TOKEN"]
        DEB[".github/actions/publish-debs<br/>site: production<br/>reprepro tool"]
        MAGISK["curl POST to magisk-frida<br/>Authorization: MAGISK_FRIDA_TOKEN"]
    end
    
    DOWNLOAD_PATTERN --> RENAME
    DOWNLOAD_NODE --> PYTHON_PKG
    DOWNLOAD_CIRRUS --> RENAME
    IOS_PKG --> RENAME
    TVOS_PKG --> RENAME
    
    RENAME --> GITHUB
    PYTHON_PKG --> PYPI
    PYTHON_PKG --> NPM
    RENAME --> DEB
    GITHUB --> MAGISK
```

Sources: [.github/workflows/ci.yml:45-97](), [.github/workflows/ci.yml:99-104](), [.github/workflows/ci.yml:106-111](), [.github/workflows/ci.yml:113-115](), [.github/workflows/ci.yml:116-134](), [.github/workflows/ci.yml:135-139](), [.github/workflows/ci.yml:140-147]()

**Development Build Publication Flow**

```mermaid
graph TD
    subgraph "Preparation"
        IOS_PKG[".github/actions/package-ios-assets"]
        TVOS_PKG[".github/actions/package-tvos-assets"]
        PYTHON_PKG[".github/actions/prepare-python-packages"]
    end
    
    subgraph "Test Channels Only"
        TEST_PYPI["pypa/gh-action-pypi-publish@release/v1<br/>password: TEST_PYPI_API_TOKEN<br/>repository-url: https://test.pypi.org/legacy/"]
        DEV_DEB[".github/actions/publish-debs<br/>site: development"]
    end
    
    PYTHON_PKG --> TEST_PYPI
    PYTHON_PKG --> DEV_DEB
```

Sources: [.github/workflows/ci.yml:177-192]()

## Environment Setup and Configuration

Platform-specific builds use custom GitHub Actions located in `.github/actions/` for environment setup. Each action handles toolchain installation, certificate management, and credential configuration.

**Windows Build Environment Setup**

```mermaid
graph TD
    subgraph "Windows Job Step Sequence"
        CHECKOUT["actions/checkout@v4<br/>fetch-depth: 0"]
        WIN_ENV[".github/actions/setup-windows-env<br/>Input: aws-access-key-id<br/>Input: aws-secret-access-key<br/>Input: cloudflare-email<br/>Input: cloudflare-token<br/>Input: architecture"]
        MSYS2["msys2/setup-msys2@v2<br/>msystem: MINGW32/MINGW64/CLANGARM64<br/>install: mingw-w64-*-gcc/clang"]
        SUBMODULES["python tools/ensure-submodules.py frida-core"]
        GO_SETUP["actions/setup-go@v5<br/>go-version-file: FRIDA_COMPILER_MOD<br/>cache-dependency-path: FRIDA_COMPILER_MOD"]
        QT_INSTALL["jurplel/install-qt-action@v4<br/>version: 6.7.0<br/>cache: true"]
        CONFIGURE["./configure --prefix=FRIDA_PREFIX<br/>--host=windows-{arch}<br/>--enable-gadget --enable-server"]
        MAKE["./make"]
        INSTALL["./make install"]
    end
    
    CHECKOUT --> WIN_ENV
    WIN_ENV --> MSYS2
    MSYS2 --> SUBMODULES
    SUBMODULES --> GO_SETUP
    GO_SETUP --> QT_INSTALL
    QT_INSTALL --> CONFIGURE
    CONFIGURE --> MAKE
    MAKE --> INSTALL
```

Sources: [.github/workflows/ci.yml:776-827](), [.github/workflows/ci.yml:954-1012]()

**macOS Build Environment Setup**

```mermaid
graph TD
    subgraph "macOS Job Step Sequence"
        CHECKOUT["actions/checkout@v4<br/>fetch-depth: 0"]
        MAC_ENV[".github/actions/setup-macos-env<br/>Input: certificates-p12<br/>Input: certificates-password<br/>Input: keychain-password<br/>Input: aws-access-key-id<br/>Input: aws-secret-access-key"]
        SUBMODULES["python tools/ensure-submodules.py frida-core"]
        GO_SETUP["actions/setup-go@v5<br/>go-version-file: FRIDA_COMPILER_MOD"]
        QT_INSTALL["jurplel/install-qt-action@v4<br/>version: 6.7.0"]
        CONFIGURE["./configure --prefix=FRIDA_PREFIX<br/>--host=macos-{arch}<br/>--enable-gadget --enable-server<br/>-Dfrida-gum:graft_tool=enabled"]
        MAKE["make"]
        INSTALL["make install"]
    end
    
    CHECKOUT --> MAC_ENV
    MAC_ENV --> SUBMODULES
    SUBMODULES --> GO_SETUP
    GO_SETUP --> QT_INSTALL
    QT_INSTALL --> CONFIGURE
    CONFIGURE --> MAKE
    MAKE --> INSTALL
```

Sources: [.github/workflows/ci.yml:1098-1145]()

**Linux Build Environment Setup**

For Linux, the build system uses SDK jobs that prepare cross-compilation toolchains, followed by platform-specific container-based builds. See [Build Matrix](#4.2) for details on the Linux build infrastructure.

Sources: [.github/workflows/ci.yml:1301-1350]()

**Environment Variables Set by Setup Actions**

| Variable | Set By | Purpose |
|----------|--------|---------|
| `FRIDA_PREFIX` | All setup actions | Installation prefix path |
| `FRIDA_VERSION` | All setup actions | Version string from `releng/frida_version.py` |
| `MACOS_CERTID` | `setup-macos-env` | Code signing certificate identity |
| `IOS_CERTID` | `setup-macos-env` | iOS code signing certificate identity |
| `WATCHOS_CERTID` | `setup-macos-env` | watchOS code signing certificate identity |
| `TVOS_CERTID` | `setup-macos-env` | tvOS code signing certificate identity |
| `MSYS2_LOCATION` | Windows jobs | Path to MSYS2 installation |

Sources: [.github/workflows/ci.yml:781-787](), [.github/workflows/ci.yml:1103-1111]()

## Cross-Platform Build Matrix

The system supports an extensive cross-platform build matrix with architecture-specific configurations and conditional feature enablement.

| Platform | Architectures | Features | Build Environment |
|----------|---------------|----------|------------------|
| Windows | `x86`, `x86_64`, `arm64` | Full feature set, .NET bindings | `windows-latest`, `windows-11-arm` |
| macOS | `x86_64`, `arm64`, `arm64e` | Swift bindings, code signing | `macos-latest` |
| Linux | 13 architectures including MIPS | Container-based cross-compilation | `ubuntu-latest` + containers |
| iOS | `arm64`, `arm64e`, simulators | Device + simulator builds | `macos-latest` |
| Android | `x86`, `x86_64`, `arm`, `arm64` | NDK-based builds | `ubuntu-latest` |
| FreeBSD | `x86_64` | Cirrus CI integration | `freebsd-14-2` |

Sources: [.github/workflows/ci.yml:796-801](), [.github/workflows/ci.yml:970-972](), [.github/workflows/ci.yml:1124-1125](), [.cirrus.yml:2-4]()

---

# Page: Build Matrix

# Build Matrix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document details Frida's extensive cross-platform build matrix that enables building native components across multiple operating systems and architectures. The build matrix orchestrates the compilation of Frida's core libraries, development kits, and platform-specific binaries through a comprehensive CI/CD pipeline.

For information about the overall CI/CD workflow and release process, see [Workflow Overview](#4.1) and [Release Process](#4.3).

## Overview

Frida's build matrix spans **8 major platforms** with **28+ architecture combinations**, generating over 200 distinct build artifacts per release. The matrix is implemented through GitHub Actions workflows and Cirrus CI, using strategy matrices to parallelize builds across different platform-architecture combinations.

## Platform Coverage

### Supported Platforms and Architectures

The build matrix covers the following platforms with their respective architectures:

| Platform | Architectures | Runner Type | Container |
|----------|---------------|-------------|-----------|
| **Windows** | x86, x86_64, arm64 | GitHub Actions | Native |
| **macOS** | x86_64, arm64, arm64e | GitHub Actions | Native |
| **Linux** | x86, x86_64, x86_64-musl, armhf, armhf-musl, armbe8, arm64, arm64be, arm64-musl, mips, mipsel, mips64, mips64el | GitHub Actions | Cross-compilation containers |
| **iOS** | arm64, arm64e, x86_64-simulator, arm64-simulator | GitHub Actions | macOS runners |
| **watchOS** | arm64, arm64-simulator | GitHub Actions | macOS runners |
| **tvOS** | arm64, arm64-simulator | GitHub Actions | macOS runners |
| **Android** | x86, x86_64, arm, arm64 | GitHub Actions | Linux containers |
| **QNX** | armeabi | GitHub Actions | Linux containers |
| **FreeBSD** | x86_64 | Cirrus CI | FreeBSD VMs |

Sources: [.github/workflows/ci.yml:796-801](), [.github/workflows/ci.yml:1124-1125](), [.github/workflows/ci.yml:1545-1546](), [.cirrus.yml:2-4]()

## Build Matrix Architecture

### Primary Build Jobs

The build matrix is organized around platform-specific build jobs that use GitHub Actions matrix strategies. Jobs are defined with explicit dependencies using the `needs` keyword:

**CI Job Hierarchy with Actual Job Names**
```mermaid
graph TB
    subgraph "Windows Build Chain"
        FWI["frida-windows-intel<br/>Jobs: x86, x86_64<br/>strategy.matrix.arch"]
        FW["frida-windows<br/>arm64 only<br/>needs: frida-windows-intel"]
        FWI --> FW
    end
    
    subgraph "macOS and Apple Platforms"
        FM["frida-macos<br/>strategy.matrix.arch:<br/>x86_64, arm64, arm64e"]
        FI["frida-ios<br/>strategy.matrix.arch:<br/>arm64, arm64e,<br/>x86_64-simulator, arm64-simulator"]
        FWO["frida-watchos<br/>strategy.matrix.arch:<br/>arm64, arm64-simulator"]
        FT["frida-tvos<br/>strategy.matrix.arch:<br/>arm64, arm64-simulator"]
    end
    
    subgraph "Linux Build Chain"
        FL["frida-linux<br/>strategy.matrix.arch:<br/>13 architectures<br/>container: ghcr.io/frida/x-tools-linux-{arch}"]
        FA["frida-android<br/>strategy.matrix.arch:<br/>x86, x86_64, arm, arm64"]
        FQ["frida-qnx<br/>container: ghcr.io/frida/qnx-tools"]
    end
    
    subgraph "External CI"
        FB["freebsd-x86_64<br/>Cirrus CI task<br/>freebsd_instance"]
    end
```

**Windows Matrix Configuration Details**
```mermaid
graph TB
    WM["frida-windows-intel<br/>lines 760-768"] 
    WM --> W1["matrix.include:<br/>arch: x86<br/>sys: MINGW32<br/>pkg: mingw-w64-i686-gcc"]
    WM --> W2["matrix.include:<br/>arch: x86_64<br/>sys: MINGW64<br/>pkg: mingw-w64-x86_64-gcc"]
    
    WM2["frida-windows<br/>lines 944-1082"]
    WM2 --> W3["Single job<br/>runs-on: windows-11-arm<br/>msystem: CLANGARM64<br/>install: mingw-w64-clang-aarch64-clang"]
    
    WM --> WM2
```

Sources: [.github/workflows/ci.yml:760-768](), [.github/workflows/ci.yml:944-1002](), [.github/workflows/ci.yml:1084-1089](), [.github/workflows/ci.yml:1409-1414](), [.github/workflows/ci.yml:1507-1512](), [.github/workflows/ci.yml:1562-1567](), [.github/workflows/ci.yml:1651-1656](), [.github/workflows/ci.yml:1742-1745](), [.cirrus.yml:1-4]()

### Container-Based Cross-Compilation

Linux builds utilize specialized cross-compilation containers for each target architecture. The container image is dynamically constructed based on the matrix architecture variable:

**Linux Container Matrix Architecture**
```mermaid
graph TB
    subgraph "frida-linux Job Configuration"
        LJOB["frida-linux<br/>lines 1230-1407"]
        LJOB --> STRAT["strategy.matrix.arch:<br/>x86, x86_64, x86_64-musl,<br/>armhf, armhf-musl, armbe8,<br/>arm64, arm64be, arm64-musl,<br/>mips, mipsel, mips64, mips64el"]
        
        STRAT --> CONT["container:<br/>ghcr.io/frida/x-tools-linux-${{ matrix.arch }}:latest"]
    end
    
    subgraph "Container Environment Variables"
        CONT --> XTOOLS["$XTOOLS_HOST<br/>Set by container<br/>Used in configure --host=$XTOOLS_HOST"]
        CONT --> QEMU["$FRIDA_QEMU_SYSROOT<br/>Set at line 1259<br/>/opt/x-tools/$XTOOLS_HOST/$XTOOLS_HOST/sysroot"]
    end
    
    subgraph "Architecture-Specific Logic"
        XTOOLS --> CFG["./configure<br/>lines 1274-1288"]
        QEMU --> CFG
        CFG --> BACKEND["compiler_backend option<br/>disabled for: mips*, armbe8, arm64be"]
    end
```

**Container Selection Examples**
```mermaid
graph LR
    M1["matrix.arch: x86"] --> C1["container:<br/>ghcr.io/frida/x-tools-linux-x86:latest"]
    M2["matrix.arch: arm64-musl"] --> C2["container:<br/>ghcr.io/frida/x-tools-linux-arm64-musl:latest"]
    M3["matrix.arch: mips64el"] --> C3["container:<br/>ghcr.io/frida/x-tools-linux-mips64el:latest"]
```

Sources: [.github/workflows/ci.yml:1230-1237](), [.github/workflows/ci.yml:1257-1259](), [.github/workflows/ci.yml:1273-1288]()

## Build Triggers and Types

### Development vs Production Builds

The build matrix operates in two distinct modes based on trigger conditions:

```mermaid
graph TD
    subgraph "Build Triggers"
        PUSH["Git Push to main<br/>github.ref == 'refs/heads/main'"]
        TAG["Git Tag Creation<br/>startsWith(github.ref, 'refs/tags/')"]
    end
    
    subgraph "Development Builds"
        DEV_JOBS["Limited Platform Set"]
        DEV_JOBS --> DEV_WIN["frida-windows"]
        DEV_JOBS --> DEV_MAC["frida-macos"] 
        DEV_JOBS --> DEV_LIN["frida-linux"]
        DEV_JOBS --> DEV_IOS["iOS/tvOS assets only"]
    end
    
    subgraph "Production Builds"
        PROD_JOBS["Full Platform Matrix"]
        PROD_JOBS --> PROD_WIN["package-windows<br/>All Windows architectures"]
        PROD_JOBS --> PROD_MAC["package-macos<br/>All macOS architectures"]
        PROD_JOBS --> PROD_LIN["package-linux<br/>All Linux architectures"]
        PROD_JOBS --> PROD_IOS["package-ios<br/>All iOS architectures"]
        PROD_JOBS --> PROD_MORE["watchOS, tvOS, Android, QNX"]
    end
    
    PUSH --> DEV_JOBS
    TAG --> PROD_JOBS
```

Sources: [.github/workflows/ci.yml:10-11](), [.github/workflows/ci.yml:149-157](), [.github/workflows/ci.yml:481-529]()

### Platform-Specific Build Features

Different platforms in the matrix have varying feature sets and build configurations:

| Platform | Configure Flags | Meson Options | Special Requirements |
|----------|----------------|---------------|---------------------|
| **Windows** | `--enable-gadget --enable-server --enable-portal --enable-inject` | `-Dfrida_qml=auto -Dfrida-gum:devkits=gum,gumjs -Dfrida-core:compiler_backend=enabled -Dfrida-core:devkits=core` | MSYS2, MinGW toolchain, Go for compiler backend |
| **macOS** | `--enable-gadget --enable-server --enable-portal --enable-inject --enable-frida-python` | `-Dfrida_qml=enabled -Dfrida-gum:graft_tool=enabled -Dfrida-gum:devkits=gum,gumjs -Dfrida-core:compiler_backend=enabled -Dfrida-core:devkits=core` | Code signing with `$MACOS_CERTID`, Qt for QML |
| **Linux** | `--enable-gadget --enable-server --enable-portal --enable-inject --enable-frida-python` | `-Dlibdir=lib -Dfrida_qml=disabled -Dfrida-gum:devkits=gum,gumjs -Dfrida-core:compiler_backend=enabled -Dfrida-core:devkits=core` | Cross-compilation containers, QEMU for testing |
| **iOS** | `--prefix=/usr --enable-portal` | `-Dfrida-gum:devkits=gum,gumjs -Dfrida-core:compiler_backend=enabled -Dfrida-core:assets=installed -Dfrida-core:devkits=core` | Code signing with `$IOS_CERTID`, `DESTDIR` install |
| **Android** | `--enable-portal` | `-Dfrida-gum:devkits=gum,gumjs -Dfrida-core:compiler_backend=enabled -Dfrida-core:devkits=core` | Android NDK (`$ANDROID_NDK_ROOT`), version r25b |
| **FreeBSD** | `--enable-gadget --enable-server --enable-portal --enable-inject --disable-frida-tools` | `-Dfrida-gum:devkits=gum,gumjs -Dfrida-core:compiler_backend=enabled -Dfrida-core:devkits=core` | Cirrus CI, native FreeBSD VM |

**Configuration Option Details**
```mermaid
graph TB
    subgraph "Common Configure Pattern"
        CONF["./configure<br/>--prefix=$FRIDA_PREFIX<br/>--host={platform}-{arch}"]
        CONF --> COMP["Component Flags"]
        CONF --> MESON["-- (meson options)"]
    end
    
    subgraph "Component Enable Flags"
        COMP --> GADGET["--enable-gadget<br/>Build frida-gadget.{dll,dylib,so}"]
        COMP --> SERVER["--enable-server<br/>Build frida-server executable"]
        COMP --> PORTAL["--enable-portal<br/>Build frida-portal executable"]
        COMP --> INJECT["--enable-inject<br/>Build frida-inject executable"]
        COMP --> PYTHON["--enable-frida-python<br/>Build Python bindings"]
    end
    
    subgraph "Meson Devkit Options"
        MESON --> GDEV["-Dfrida-gum:devkits=gum,gumjs<br/>Generate C/C++ headers"]
        MESON --> CDEV["-Dfrida-core:devkits=core<br/>Generate core devkit"]
        MESON --> BACK["-Dfrida-core:compiler_backend=enabled<br/>Include Go compiler (if supported)"]
    end
```

Sources: [.github/workflows/ci.yml:803-815](), [.github/workflows/ci.yml:1120-1135](), [.github/workflows/ci.yml:1273-1288](), [.github/workflows/ci.yml:1440-1450](), [.github/workflows/ci.yml:1685-1694](), [.cirrus.yml:55-66]()

## Artifact Generation Matrix

### Development Kits by Platform

Each platform build generates standardized development kits as GitHub Actions artifacts. The artifact names follow a consistent pattern:

**Upload Artifact Naming Convention**
```mermaid
graph TB
    subgraph "Devkit Artifact Uploads"
        GUM["actions/upload-artifact@v4<br/>name: frida-gum-devkit-{platform}-{arch}<br/>path: $FRIDA_PREFIX/lib/frida/devkits/gum/"]
        GUMJS["actions/upload-artifact@v4<br/>name: frida-gumjs-devkit-{platform}-{arch}<br/>path: $FRIDA_PREFIX/lib/frida/devkits/gumjs/"]
        CORE["actions/upload-artifact@v4<br/>name: frida-core-devkit-{platform}-{arch}<br/>path: $FRIDA_PREFIX/lib/frida/devkits/core/"]
    end
    
    subgraph "Runtime Binary Uploads"
        SERVER["actions/upload-artifact@v4<br/>name: frida-server-{platform}-{arch}<br/>path: frida-server executable"]
        PORTAL["actions/upload-artifact@v4<br/>name: frida-portal-{platform}-{arch}<br/>path: frida-portal executable"]
        INJECT["actions/upload-artifact@v4<br/>name: frida-inject-{platform}-{arch}<br/>path: frida-inject executable"]
        GADGET["actions/upload-artifact@v4<br/>name: frida-gadget-{platform}-{arch}<br/>path: frida-gadget library"]
    end
    
    subgraph "Platform-Specific Artifacts"
        HELPER["frida-helper-{platform}-{arch}<br/>iOS/tvOS only"]
        AGENT["frida-agent-{platform}-{arch}<br/>iOS/tvOS only"]
        GRAFT["gum-graft-{platform}-{arch}<br/>macOS only (non-arm64e)"]
    end
```

**Language Binding Build Process**
```mermaid
graph LR
    subgraph "Python Bindings"
        PYEXT["Set $FRIDA_EXTENSION<br/>to _frida.{pyd,abi3.so}"]
        PYEXT --> PYBUILD["cd subprojects/frida-python<br/>pip wheel -w wheels --no-deps ."]
        PYBUILD --> PYUP["actions/upload-artifact@v4<br/>name: frida-python-{platform}-{arch}<br/>path: wheels/*.whl"]
    end
    
    subgraph "Node.js Bindings"
        NODEENV["Set $FRIDA_DEPS, $PKG_CONFIG_PATH"]
        NODEENV --> NODEBUILD["cd subprojects/frida-node<br/>npm version $FRIDA_VERSION<br/>./configure --prefix=... --host=...<br/>make prebuild"]
        NODEBUILD --> NODEUP["actions/upload-artifact@v4<br/>name: frida-node-{platform}-{arch}<br/>path: prebuilds/*.tar.gz"]
    end
    
    subgraph "NET Bindings (Windows Only)"
        NETBUILD["Remove build/<br/>./configure --enable-frida-clr<br/>--host=windows-{arch}-md"]
        NETBUILD --> NETUP["actions/upload-artifact@v4<br/>name: frida-clr-windows-{arch}<br/>path: Frida.dll"]
    end
    
    subgraph "QML Bindings (x86_64 Only)"
        QMLBUILD["Configure with -Dfrida_qml=enabled<br/>Qt 6.7.0 required"]
        QMLBUILD --> QMLUP["actions/upload-artifact@v4<br/>name: frida-qml-{platform}-x86_64<br/>path: lib/qml/"]
    end
```

Sources: [.github/workflows/ci.yml:833-871](), [.github/workflows/ci.yml:874-916](), [.github/workflows/ci.yml:918-933](), [.github/workflows/ci.yml:1007-1051](), [.github/workflows/ci.yml:1052-1082](), [.github/workflows/ci.yml:1140-1228](), [.github/workflows/ci.yml:1182-1222]()

### Architecture-Specific Binary Paths

The build matrix uses conditional logic in upload steps to select the correct binary path based on architecture bit-width:

**Gadget Path Selection Logic**
```mermaid
graph TB
    subgraph "Windows Gadget Upload Logic"
        WARCH["Check matrix.arch"]
        WARCH --> W32["if: matrix.arch != 'x86_64'<br/>path: lib/frida/32/frida-gadget.dll"]
        WARCH --> W64["if: matrix.arch == 'x86_64'<br/>path: lib/frida/64/frida-gadget.dll"]
    end
    
    subgraph "Linux Gadget Upload Logic"
        LARCH["Check matrix.arch<br/>using contains()"]
        LARCH --> L32["if: !contains(matrix.arch, '64')<br/>path: lib/frida/32/frida-gadget.so<br/>Matches: x86, armhf, armbe8, mips, mipsel"]
        LARCH --> L64["if: contains(matrix.arch, '64')<br/>path: lib/frida/64/frida-gadget.so<br/>Matches: x86_64*, arm64*, mips64*"]
    end
    
    subgraph "Android Gadget Upload Logic"
        AARCH["Check matrix.arch<br/>using contains()"]
        AARCH --> A32["if: !contains(matrix.arch, '64')<br/>path: lib/frida/32/frida-gadget.so<br/>Matches: x86, arm"]
        AARCH --> A64["if: contains(matrix.arch, '64')<br/>path: lib/frida/64/frida-gadget.so<br/>Matches: x86_64, arm64"]
    end
```

**Path Construction in Actions**
```mermaid
graph LR
    PREFIX["$FRIDA_PREFIX<br/>or $Env:FRIDA_PREFIX"]
    
    PREFIX --> DEVKIT["lib/frida/devkits/{gum,gumjs,core}/"]
    PREFIX --> BIN["bin/{frida-server,frida-portal,frida-inject}"]
    PREFIX --> G32["lib/frida/32/frida-gadget.*"]
    PREFIX --> G64["lib/frida/64/frida-gadget.*"]
    PREFIX --> MACOS["lib/frida/frida-gadget.dylib<br/>(macOS, no 32/64 split)"]
    PREFIX --> WHEELS["wheels/*.whl"]
    PREFIX --> PREBUILDS["prebuilds/*.tar.gz"]
```

Sources: [.github/workflows/ci.yml:862-873](), [.github/workflows/ci.yml:1323-1334](), [.github/workflows/ci.yml:1729-1740](), [.github/workflows/ci.yml:1036-1041]()

## Cross-Platform Considerations

### Toolchain and SDK Dependencies

The build matrix coordinates with SDK preparation jobs that must complete before platform builds. Each SDK job calls `releng/deps.py roll sdk` with platform-specific arguments:

**SDK Job Dependencies (needs keyword)**
```mermaid
graph TD
    subgraph "Toolchain Layer"
        TC_WIN["toolchain-windows<br/>lines 1811-1828<br/>releng/deps.py roll toolchain windows-{arch}"]
        TC_MAC["toolchain-macos<br/>lines 1851-1871<br/>releng/deps.py roll toolchain macos-{arch}"]
        TC_LIN["toolchain-linux<br/>lines 1962-1980<br/>releng/deps.py roll toolchain $XTOOLS_HOST"]
    end
    
    subgraph "SDK Preparation Layer"
        SDK_WIN["sdk-windows<br/>needs: toolchain-windows<br/>lines 1830-1849"]
        SDK_MAC["sdk-macos<br/>needs: toolchain-macos<br/>lines 1873-1894"]
        SDK_IOS["sdk-ios<br/>needs: toolchain-macos<br/>lines 1896-1916"]
        SDK_WOS["sdk-watchos<br/>needs: toolchain-macos<br/>lines 1918-1938"]
        SDK_TVO["sdk-tvos<br/>needs: toolchain-macos<br/>lines 1940-1960"]
        SDK_LIN["sdk-linux<br/>needs: toolchain-linux<br/>lines 1982-2007"]
        SDK_AND32["sdk-android-32<br/>needs: toolchain-linux<br/>lines 2009-2036"]
        SDK_AND64["sdk-android-64<br/>needs: toolchain-linux<br/>lines 2038-2065"]
    end
    
    subgraph "Platform Build Jobs (needs keyword)"
        FWI["frida-windows-intel<br/>needs: sdk-windows<br/>line 761"]
        FM2["frida-macos<br/>needs: sdk-macos<br/>line 1085"]
        FI2["frida-ios<br/>needs: [sdk-macos, sdk-ios]<br/>line 1410"]
        FWO2["frida-watchos<br/>needs: [sdk-macos, sdk-watchos]<br/>line 1508"]
        FT2["frida-tvos<br/>needs: [sdk-macos, sdk-tvos]<br/>line 1563"]
        FL2["frida-linux<br/>needs: sdk-linux<br/>line 1231"]
        FA2["frida-android<br/>needs: [sdk-linux, sdk-android-32, sdk-android-64]<br/>line 1652"]
    end
    
    TC_WIN --> SDK_WIN
    TC_MAC --> SDK_MAC
    TC_MAC --> SDK_IOS
    TC_MAC --> SDK_WOS
    TC_MAC --> SDK_TVO
    TC_LIN --> SDK_LIN
    TC_LIN --> SDK_AND32
    TC_LIN --> SDK_AND64
    
    SDK_WIN --> FWI
    SDK_MAC --> FM2
    SDK_MAC --> FI2
    SDK_IOS --> FI2
    SDK_MAC --> FWO2
    SDK_WOS --> FWO2
    SDK_MAC --> FT2
    SDK_TVO --> FT2
    SDK_LIN --> FL2
    SDK_LIN --> FA2
    SDK_AND32 --> FA2
    SDK_AND64 --> FA2
```

**SDK Matrix Dimensions**
```mermaid
graph LR
    W["sdk-windows<br/>matrix.arch: x86, x86_64, arm64<br/>matrix.config: md, mdd, mt, mtd<br/>12 jobs total"] 
    M["sdk-macos<br/>matrix.arch: x86_64, arm64, arm64e<br/>3 jobs total"]
    I["sdk-ios<br/>matrix.arch: arm64, arm64e,<br/>x86_64-simulator, arm64-simulator<br/>4 jobs total"]
    L["sdk-linux<br/>matrix.arch: 14 architectures<br/>14 jobs total"]
    A32["sdk-android-32<br/>matrix.arch: x86, arm<br/>2 jobs total"]
    A64["sdk-android-64<br/>matrix.arch: x86_64, arm64<br/>2 jobs total"]
```

Sources: [.github/workflows/ci.yml:760-761](), [.github/workflows/ci.yml:1085](), [.github/workflows/ci.yml:1231](), [.github/workflows/ci.yml:1410](), [.github/workflows/ci.yml:1508](), [.github/workflows/ci.yml:1563](), [.github/workflows/ci.yml:1652](), [.github/workflows/ci.yml:1811-1849](), [.github/workflows/ci.yml:1851-1960](), [.github/workflows/ci.yml:1962-2065]()

### Universal Binary Creation

macOS and iOS platforms generate universal binaries by combining multiple architecture builds. The `package-apple-universal` job depends on multiple platform builds and uses Apple toolchain utilities:

**Universal Binary Assembly Job**
```mermaid
graph TB
    subgraph "package-apple-universal Job Dependencies"
        JOB["package-apple-universal<br/>lines 279-445<br/>needs: [frida-macos, frida-ios, frida-watchos, frida-tvos]"]
        
        JOB --> DL["actions/download-artifact@v4<br/>Downloads per-architecture builds"]
    end
    
    subgraph "macOS Gadget Universal Binary"
        DL --> M64["Download:<br/>frida-gadget-macos-x86_64"]
        DL --> MARM["Download:<br/>frida-gadget-macos-arm64e"]
        
        M64 --> LIPO_M["lipo -create<br/>macos-x86_64/frida-gadget.dylib<br/>macos-arm64e/frida-gadget.dylib<br/>-create -output frida-gadget-macos-universal.dylib"]
        MARM --> LIPO_M
        
        LIPO_M --> IDTOOL_M["install_name_tool -id<br/>@executable_path/../Frameworks/FridaGadget.dylib"]
        IDTOOL_M --> SIGN_M["codesign -f -s $MACOS_CERTID"]
        SIGN_M --> XZ_M["xz -T 0"]
    end
    
    subgraph "iOS Gadget Fat Binary"
        DL --> IARM["Download:<br/>frida-gadget-ios-arm64e<br/>(already contains arm64+arm64e)"]
        
        IARM --> IDTOOL_I["install_name_tool -id<br/>@executable_path/Frameworks/FridaGadget.dylib"]
        IDTOOL_I --> SIGN_I["codesign -f -s $IOS_CERTID"]
        SIGN_I --> COMP_I["gzip -k (keep original)<br/>xz -T 0"]
    end
    
    subgraph "iOS Server Universal Binary (assemble-ios-assets)"
        DLSRV["Download frida-server-ios-arm64e<br/>(contains arm64+arm64e slices)"]
        
        DLSRV --> THIN["lipo -thin arm64 -output frida-server-arm64<br/>lipo -thin arm64e -output frida-server-arm64e"]
        THIN --> RESIGN["codesign -f -s - --preserve-metadata=entitlements"]
        RESIGN --> MKFAT["./releng/mkfatmacho.py<br/>frida-server-ios-universal<br/>frida-server-arm64<br/>frida-server-arm64e"]
    end
```

**Universal Binary Upload Artifacts**
```mermaid
graph LR
    UP["Upload Artifacts<br/>(package-apple-universal)"]
    
    UP --> UPM["release-asset-frida-gadget-macos-universal<br/>.dylib.xz"]
    UP --> UPI["release-asset-frida-gadget-ios-universal-gz<br/>.dylib.gz"]
    UP --> UPIX["release-asset-frida-gadget-ios-universal-xz<br/>.dylib.xz"]
    UP --> UPIS["release-asset-frida-gadget-ios-simulator-universal<br/>.dylib.xz"]
    UP --> UPW["release-asset-frida-gadget-watchos-{arm64,arm64-simulator}<br/>.dylib.xz"]
    UP --> UPT["release-asset-frida-gadget-tvos-{arm64,arm64-simulator}<br/>.dylib.xz"]
```

Sources: [.github/workflows/ci.yml:279-282](), [.github/workflows/ci.yml:296-323](), [.github/workflows/ci.yml:325-352](), [.github/workflows/ci.yml:363-381](), [.github/workflows/ci.yml:209-225]()

This comprehensive build matrix ensures Frida can run natively across all major computing platforms while maintaining consistent APIs and functionality through standardized development kits and cross-platform packaging strategies.

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/scripts/repo.py](.github/scripts/repo.py)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document describes the release process for the Frida project, explaining how releases are created and published to various repositories. For information about the build process itself, see [Build Process](#4.1).

## Overview

Frida has a sophisticated release process that enables automatic building, packaging, and distribution of artifacts for multiple platforms and architectures. The release process handles both production releases (triggered by Git tags) and development releases (triggered by pushes to the main branch).

The process utilizes GitHub Actions as the primary CI/CD platform, with additional support from Cirrus CI for FreeBSD builds. Artifacts are published to GitHub Releases, PyPI, npm, and Debian package repositories.

```mermaid
flowchart TD
    push["Git Push"] --> check{"Is it a tag?"}
    check -->|"Yes"| buildRelease["Build Release Artifacts"]
    check -->|"No, main branch"| buildDev["Build Dev Artifacts"]
    check -->|"Other branch"| buildOnly["Build Only"]
    
    buildRelease --> packageRelease["Package Artifacts"]
    buildDev --> packageDev["Package Dev Artifacts"]
    
    packageRelease --> publishRelease["Publish Production Release"]
    packageDev --> publishDev["Publish Development Release"]
    
    publishRelease --> gh["GitHub Release"]
    publishRelease --> pypi["PyPI"]
    publishRelease --> npm["npm"]
    publishRelease --> deb["Debian Packages"]
    
    publishDev --> testpypi["TestPyPI"]
    publishDev --> devDeb["Development Debian Packages"]
```

Sources: [.github/workflows/ci.yml:1-150](), [.cirrus.yml:1-115]()

## Types of Releases

### Production Releases

Production releases are triggered when a Git tag is pushed to the repository. The tag name determines the version number for the release.

**Trigger condition:**
```yaml
if: startsWith(github.ref, 'refs/tags/')
```

Production releases result in:
- Full builds for all supported platforms and architectures
- Artifacts published to GitHub Releases
- Python packages published to PyPI
- Node.js packages published to npm
- Debian packages published to production repositories
- Triggering of related projects like magisk-frida

Sources: [.github/workflows/ci.yml:13-146]()

### Development Releases

Development releases are triggered when changes are pushed to the main branch. These releases provide early access to new features and bug fixes.

**Trigger condition:**
```yaml
if: github.ref == 'refs/heads/main'
```

Development releases result in:
- Builds for select platforms
- Python packages published to TestPyPI
- Debian packages published to development repositories

Sources: [.github/workflows/ci.yml:148-191]()

## Multi-Repository Coordination

Frida's release process involves coordinating multiple repositories that are part of the release cycle. This coordination is handled by the `repo.py` script, which manages version synchronization and tagging across all related repositories.

### Release Cycle Repositories

The following repositories are managed as part of the coordinated release cycle:

```python
PROJECT_NAMES_IN_RELEASE_CYCLE = [
    "frida-gum",
    "frida-core", 
    "frida-clr",
    "frida-node",
    "frida-python",
    "frida-qml",
    "frida-swift",
]
```

### Repository Management Commands

The `repo.py` script provides three main commands for release management:

| Command | Function | Purpose |
|---------|----------|---------|
| `bump` | `bump()` | Updates all dependency versions across repositories |
| `tag` | `tag(version)` | Creates coordinated release tags across all repositories |
| `backtag` | `backtag(version)` | Retroactively tags old releases across repositories |

#### Repository Coordination Flow

```mermaid
flowchart TD
    subgraph "repo.py Commands"
        bump_cmd["bump command"]
        tag_cmd["tag version command"]
        backtag_cmd["backtag version command"]
    end
    
    subgraph "Release Repositories"
        frida_gum["frida-gum"]
        frida_core["frida-core"]
        frida_clr["frida-clr"]
        frida_node["frida-node"]
        frida_python["frida-python"]
        frida_qml["frida-qml"]
        frida_swift["frida-swift"]
        frida_tools["frida-tools"]
        frida_main["frida (main)"]
    end
    
    subgraph "Operations"
        bump_releng["bump_releng()"]
        bump_subproject["bump_subproject()"]
        prepublish["prepublish()"]
        push_changes["push_changes()"]
    end
    
    bump_cmd --> bump_releng
    bump_cmd --> bump_subproject
    tag_cmd --> prepublish
    tag_cmd --> push_changes
    
    bump_subproject --> frida_gum & frida_core & frida_clr & frida_node & frida_python & frida_qml & frida_swift
    prepublish --> frida_gum & frida_core & frida_clr & frida_node & frida_python & frida_qml & frida_swift & frida_main
```

Sources: [.github/scripts/repo.py:19-27](), [.github/scripts/repo.py:62-82](), [.github/scripts/repo.py:163-194]()

## Release Workflow

The release workflow combines multi-repository coordination with the GitHub Actions CI system, plus additional FreeBSD builds handled by Cirrus CI.

### CI/CD Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Release Engineering"
        repo_py[".github/scripts/repo.py"]
        bump_func["bump()"]
        tag_func["tag(version)"]
    end
    
    subgraph "CI Triggers"
        git_push["Git Push"] 
        git_tag["Git Tag Creation"]
    end
    
    subgraph "GitHub Actions Jobs"
        publish_prod["publish-prod"]
        publish_dev["publish-dev"]
        package_windows["package-windows"]
        package_macos["package-macos"]
        package_linux["package-linux"]
        frida_windows["frida-windows"]
        frida_macos["frida-macos"]
        frida_linux["frida-linux"]
    end
    
    subgraph "External CI"
        cirrus_freebsd["Cirrus CI FreeBSD"]
    end
    
    repo_py --> tag_func
    tag_func --> git_tag
    git_tag --> publish_prod
    git_push --> publish_dev
    
    publish_prod --> package_windows & package_macos & package_linux
    package_windows --> frida_windows
    package_macos --> frida_macos  
    package_linux --> frida_linux
    
    publish_prod --> cirrus_freebsd
```

Sources: [.github/workflows/ci.yml:10-147](), [.github/scripts/repo.py:163-194](), [.cirrus.yml:1-102]()

## Build Matrix

Frida supports an extensive array of platforms and architectures, which are built and packaged as part of the release process:

| Platform | Architectures |
|----------|---------------|
| Windows | x86, x86_64, arm64 |
| macOS | x86_64, arm64, arm64e |
| Linux | x86, x86_64, x86_64-musl, armhf, armhf-musl, armbe8, arm64, arm64be, arm64-musl, mips, mipsel, mips64, mips64el |
| iOS | arm64, arm64e, x86_64-simulator, arm64-simulator |
| Android | x86, x86_64, arm, arm64 |
| watchOS | arm64, arm64-simulator |
| tvOS | arm64, arm64-simulator |
| FreeBSD | x86_64 |
| QNX | armeabi |

Each platform-architecture combination has dedicated build and packaging jobs in the CI workflow. Windows builds are split between Intel architectures (built on `windows-latest`) and ARM64 (built on `windows-11-arm` runners with x86_64 emulation components).

Sources: [.github/workflows/ci.yml:447-495](), [.github/workflows/ci.yml:944-1082](), [.cirrus.yml:1-102]()

## Release Artifacts

Frida generates multiple types of artifacts during the release process, organized by artifact type and platform:

### Artifact Structure by Type

```mermaid
flowchart LR
    subgraph runtime["Runtime Components"]
        server["frida-server"]
        gadget["frida-gadget"]
        inject["frida-inject"]
        portal["frida-portal"]
        helper["frida-helper (iOS/tvOS)"]
        agent["frida-agent (iOS/tvOS)"]
    end
    
    subgraph devkits["Development Kits"]
        gum["frida-gum-devkit"]
        gumjs["frida-gumjs-devkit"]
        core["frida-core-devkit"]
        graft["gum-graft (macOS)"]
    end
    
    subgraph bindings["Language Bindings"]
        python[".whl packages"]
        node[".tar.gz prebuilds"]
        clr["Frida.dll"]
        qml["QML plugin files"]
    end
    
    subgraph platform_specific["Platform-Specific Artifacts"]
        universal_ios["Universal binaries (iOS)"]
        universal_macos["Universal binaries (macOS)"]
        sfx["Self-extracting archives (Windows)"]
    end
```

### Artifact Upload Pattern

Each build job uploads artifacts using a consistent naming pattern:
- **Development Kits**: `frida-{gum,gumjs,core}-devkit-{platform}-{arch}`
- **Runtime Components**: `frida-{server,portal,inject,gadget}-{platform}-{arch}`
- **Language Bindings**: `frida-{python,node,clr,qml}-{platform}-{arch}`

For example:
- `frida-gum-devkit-linux-x86_64`
- `frida-server-android-arm64`
- `frida-python-windows-x86_64`

These artifacts are later downloaded and packaged during the `package-*` jobs for release.

Sources: [.github/workflows/ci.yml:833-941](), [.github/workflows/ci.yml:1140-1228](), [.github/workflows/ci.yml:1293-1407]()

## Packaging Process

After building, artifacts go through a comprehensive packaging process to prepare them for distribution. This process is orchestrated through multiple GitHub Actions jobs that run only for production releases (`if: startsWith(github.ref, 'refs/tags/')`).

### Packaging Pipeline

```mermaid
flowchart TB
    subgraph build_jobs["Build Jobs"]
        frida_windows["frida-windows"]
        frida_macos["frida-macos"]
        frida_linux["frida-linux"]
        frida_ios["frida-ios"]
        frida_android["frida-android"]
        frida_other["frida-{watchos,tvos,qnx}"]
    end
    
    subgraph assembly["Assembly Jobs"]
        assemble_ios["assemble-ios-assets"]
        assemble_tvos["assemble-tvos-assets"]
    end
    
    subgraph packaging["Packaging Jobs"]
        package_windows["package-windows"]
        package_macos["package-macos"]
        package_linux["package-linux"]
        package_ios["package-ios"]
        package_android["package-android"]
        package_universal["package-apple-universal"]
    end
    
    subgraph publish["Publishing"]
        publish_prod["publish-prod"]
    end
    
    frida_windows --> package_windows
    frida_macos --> package_macos & package_universal
    frida_linux --> package_linux
    frida_ios --> package_ios & assemble_ios & package_universal
    frida_android --> package_android
    frida_other --> package_universal
    
    package_windows --> publish_prod
    package_macos --> publish_prod
    package_linux --> publish_prod
    package_ios --> publish_prod
    package_android --> publish_prod
    package_universal --> publish_prod
    assemble_ios --> publish_prod
    assemble_tvos --> publish_prod
```

### Packaging Operations

The packaging process includes:

1. **Compression**: Individual artifacts are compressed using XZ (`.xz`) or gzip (`.gz`)
2. **Tarball Creation**: Multi-file artifacts like devkits are packaged as `.tar.xz` archives
3. **Self-Extracting Archives**: Windows devkits are packaged as `.exe` self-extracting archives
4. **Universal Binary Creation**: Apple platform gadgets are combined into universal binaries using `lipo`
5. **Code Signing**: All Apple platform binaries are signed with appropriate certificates
6. **Asset Assembly**: iOS and tvOS require special assembly of `frida-server` and `frida-agent.dylib`
7. **Renaming**: The `.github/scripts/rename-release-assets.sh` script standardizes artifact names

### Custom GitHub Actions

| Action | Purpose | Used By |
|--------|---------|---------|
| `.github/actions/package-artifact-file` | Compresses single files with XZ | All package-* jobs |
| `.github/actions/package-artifact-files-as-tarball` | Creates `.tar.xz` archives | Devkit packaging |
| `.github/actions/package-artifact-files-as-sfx` | Creates `.exe` self-extracting archives | Windows devkits |
| `.github/actions/package-ios-assets` | Packages iOS assets as `.deb` | publish-prod |
| `.github/actions/package-tvos-assets` | Packages tvOS assets as `.deb` | publish-prod |

### Apple Universal Binary Creation

The `package-apple-universal` job creates fat binaries that support multiple architectures. This process:

1. Downloads individual architecture artifacts (e.g., `frida-gadget-macos-x86_64`, `frida-gadget-macos-arm64e`)
2. Uses `lipo` to create universal binaries
3. Updates install names with `install_name_tool`
4. Code signs with platform-specific certificates (`$MACOS_CERTID`, `$IOS_CERTID`, etc.)
5. Compresses and uploads as release assets

Example for macOS gadget:
```bash
lipo \
    macos-x86_64/frida-gadget.dylib \
    macos-arm64e/frida-gadget.dylib \
    -create -output frida-gadget-macos-universal.dylib
install_name_tool \
    -id @executable_path/../Frameworks/FridaGadget.dylib \
    frida-gadget-macos-universal.dylib
codesign -f -s "$MACOS_CERTID" frida-gadget-macos-universal.dylib
```

Sources: [.github/workflows/ci.yml:279-445](), [.github/workflows/ci.yml:447-517](), [.github/workflows/ci.yml:188-236](), [.github/workflows/ci.yml:238-277](), [.github/workflows/ci.yml:99]()

## Publishing Destinations

The `publish-prod` and `publish-dev` jobs coordinate distribution to multiple channels. The `publish-prod` job includes comprehensive dependencies:

```yaml
needs:
  - package-windows
  - package-windows-sfx
  - package-macos
  - package-linux
  - package-ios
  - package-watchos
  - package-tvos
  - package-android
  - package-qnx
  - package-apple-universal
  - assemble-ios-assets
  - assemble-tvos-assets
```

### Artifact Preparation

Before publishing, the `publish-prod` job performs several preparation steps:

1. **Download Artifacts**: Downloads all release assets from completed package jobs using `actions/download-artifact@v4` with pattern matching: `pattern: release-asset-*`
2. **Package iOS/tvOS Assets**: Uses custom actions to create `.deb` packages for iOS and tvOS
3. **Rename Assets**: Executes `.github/scripts/rename-release-assets.sh` to standardize naming
4. **Prepare Python Packages**: Uses `.github/actions/prepare-python-packages` to organize Python wheels

### GitHub Releases

Production releases are created using `softprops/action-gh-release@v1`:

```yaml
name: "Frida ${{ env.FRIDA_VERSION }}"
body: "See https://frida.re/news/ for details."
files: build/release-assets/*
```

All packaged artifacts from `build/release-assets/` are attached to the GitHub release.

Sources: [.github/workflows/ci.yml:10-105]()

### PyPI Distribution

Python packages are published using `pypa/gh-action-pypi-publish@release/v1`:

**Production releases** (`publish-prod`):
- Target: `https://pypi.org` (default)
- Source: `build/python-packages/`
- Requires: OpenID Connect token (`id-token: write` permission)

**Development releases** (`publish-dev`):
- Target: `https://test.pypi.org/legacy/`
- Source: `build/python-packages/`
- Provides early access to unreleased versions

The `.github/actions/prepare-python-packages` action organizes wheel files for all platforms and architectures before publishing.

Sources: [.github/workflows/ci.yml:106-111](), [.github/workflows/ci.yml:176-182]()

### npm Registry

Two npm packages are published during production releases:

1. **frida-node**: Published via external trigger to the `frida/frida-node` repository
   - Uses GitHub API with personal access token: `GH_TOKEN: ${{ secrets.FRIDA_NODE_BOT_PAT }}`
   - Dispatches `publish-prod-started` event with `frida_version` payload
   
2. **frida-gadget-ios**: Published directly from `releng/modules/frida-gadget-ios`
   - Updates version with `npm version $FRIDA_VERSION`
   - Publishes to npm registry

Sources: [.github/workflows/ci.yml:116-132]()

### Debian Repository

Debian packages are published using `.github/actions/publish-debs`:

**Production**: `site: production`
**Development**: `site: development`

The action uses `reprepro` to manage the Debian repository and requires AWS S3 and Cloudflare credentials for CDN distribution.

Sources: [.github/workflows/ci.yml:112-115](), [.github/workflows/ci.yml:183-186]()

### External Triggers

Production releases trigger CI in dependent projects:

1. **frida-node**: Repository dispatch to build Node.js packages
2. **magisk-frida**: HTTP POST to trigger Magisk module build
   - URL: `https://api.github.com/repos/ViRb3/magisk-frida/dispatches`
   - Event: `{"event_type":"build"}`
   - Auth: `${{ secrets.MAGISK_FRIDA_TOKEN }}`

Sources: [.github/workflows/ci.yml:116-140]()

## Environment Setup

The release process requires various environment setups, including:

1. **Authentication credentials** for:
   - GitHub
   - AWS S3
   - Cloudflare
   - PyPI
   - npm
   - Apple Developer certificates (for code signing)

2. **Platform-specific setup** using custom actions:
   - setup-macos-env
   - setup-windows-env
   - setup-linux-env

These actions configure the necessary environment for building and signing artifacts on each platform.

```mermaid
flowchart TD
    subgraph "Environment Setup"
        macos-setup["setup-macos-env"]
        windows-setup["setup-windows-env"]
        linux-setup["setup-linux-env"]
    end
    
    subgraph "Credentials"
        apple["Apple Certificates"]
        aws["AWS S3"]
        cloudflare["Cloudflare"]
        pypi["PyPI Tokens"]
        npm["npm Token"]
        magisk["Magisk Frida Token"]
    end
    
    macos-setup --> apple & aws & cloudflare
    windows-setup --> aws & cloudflare
    linux-setup --> aws & cloudflare
    
    release-process["Release Process"] --> macos-setup & windows-setup & linux-setup
    release-process --> pypi & npm & magisk
```

Sources: [.github/actions/setup-macos-env/action.yml:1-95](), [.github/actions/setup-windows-env/action.yml:1-64]()

## Version Management

Frida uses a coordinated versioning system across all repositories in the release cycle. The `repo.py` script manages dependency versions through Meson wrap files and ensures consistency across the ecosystem.

### Dependency Update Process

The `bump_subproject()` function updates dependency versions in each repository:

```mermaid
flowchart TD
    subgraph "Version Management Flow"
        load_deps["load_dependency_parameters()"]
        enumerate_wraps["enumerate_git_wraps_in_repo()"]
        query_commits["query_repo_commits()"]
        update_revision["Update wrap-git revision"]
        commit_changes["Git commit changes"]
    end
    
    subgraph "Wrap Files"
        frida_gum_wrap["frida-gum.wrap"]
        frida_core_wrap["frida-core.wrap"]
        other_wraps["other *.wrap files"]
    end
    
    subgraph "Version Sources"
        dep_packages["deps.packages"]
        git_repos["Git repositories"]
        github_api["GitHub API"]
    end
    
    load_deps --> dep_packages
    enumerate_wraps --> frida_gum_wrap & frida_core_wrap & other_wraps
    query_commits --> github_api
    
    dep_packages --> update_revision
    git_repos --> update_revision
    github_api --> update_revision
    
    update_revision --> commit_changes
```

Sources: [.github/scripts/repo.py:84-138](), [.github/scripts/repo.py:212-222]()

## Triggering a Release

### Production Release Process

The proper way to create a production release is using the `repo.py` script, which coordinates all repositories:

1. **Update dependencies across all repositories:**
   ```bash
   python .github/scripts/repo.py bump
   ```

2. **Create coordinated release tags:**
   ```bash
   python .github/scripts/repo.py tag x.y.z
   ```

The `tag` command performs the following operations:
- Calls `prepublish()` for each repository in `PROJECT_NAMES_IN_RELEASE_CYCLE`
- Updates wrap file revisions to point to the release version
- Creates Git tags across all repositories
- Pushes changes atomically with `git push --atomic origin main version`

3. **CI automation triggers:**
   - Tag creation triggers the `publish-prod` job in GitHub Actions
   - Builds artifacts for all platforms and architectures
   - Packages and signs artifacts
   - Creates GitHub release
   - Publishes to PyPI, npm, and Debian repositories
   - Triggers external projects like magisk-frida

### Retroactive Release Tagging

For tagging old releases across repositories:

```bash
python .github/scripts/repo.py backtag x.y.z
```

The `backtag()` function:
- Checks out the specified version in the main repository
- Updates all submodules to the historical state
- Creates tags in repositories that don't already have them
- Pushes tags to remote repositories

Sources: [.github/scripts/repo.py:163-194](), [.github/scripts/repo.py:197-205](), [.github/workflows/ci.yml:11-147]()

### Development Release

Development releases are triggered automatically when changes are pushed to the main branch. This allows for continuous testing of new features and fixes through TestPyPI and development Debian repositories.

Sources: [.github/workflows/ci.yml:150-192]()

## FreeBSD Release Process

FreeBSD builds are handled by Cirrus CI rather than GitHub Actions, using a `freebsd-15-0-amd64-ufs` image. The workflow is defined in `.cirrus.yml` and executes the following pipeline:

### FreeBSD Build Pipeline

```mermaid
flowchart TD
    trigger["Git Push or PR"] --> install["install_dependencies_script"]
    install --> clone["clone_script"]
    clone --> setup["setup_environment_script"]
    setup --> toolchain["roll_toolchain_script"]
    toolchain --> sdk["roll_sdk_script"]
    sdk --> configure["configure_script"]
    configure --> compile["compile_script"]
    compile --> install_out["install_script"]
    install_out --> artifacts["Upload Artifacts"]
    
    artifacts --> devkits["frida-{gum,gumjs,core}-devkit"]
    artifacts --> runtime["frida-{server,portal,inject,gadget}"]
    artifacts --> bindings["frida-{python,node}"]
```

### Environment Setup

The Cirrus CI environment configures:

**Environment Variables**:
- `S3_ACCESS_KEY` and `S3_SECRET_KEY`: For artifact storage
- `CF_EMAIL` and `CF_TOKEN`: For Cloudflare CDN
- `PYTHON=/usr/local/bin/python3.11`: Python interpreter path
- `FRIDA_PREFIX=$CIRRUS_WORKING_DIR/dist`: Installation prefix
- `FRIDA_VERSION`: Extracted via `python releng/frida_version.py`

**Installed Dependencies**:
```bash
pkg install -y bash bison git go npm py311-pip py311-setuptools
pip install awscli typing-extensions
npm install -g cloudflare-cli@5.0.5
```

### Toolchain and SDK Preparation

Unlike GitHub Actions which uses pre-built toolchains, Cirrus CI rolls its own:

```bash
python releng/deps.py roll toolchain freebsd-x86_64 --activate
python releng/deps.py roll sdk freebsd-x86_64
```

### Build Configuration

The FreeBSD build is configured with:

```bash
./configure \
    "--prefix=$FRIDA_PREFIX" \
    --enable-gadget \
    --enable-server \
    --enable-portal \
    --enable-inject \
    --disable-frida-tools \
    -- \
    -Dfrida-gum:devkits=gum,gumjs \
    -Dfrida-core:compiler_backend=enabled \
    -Dfrida-core:devkits=core
```

Note: `--disable-frida-tools` prevents building CLI tools on FreeBSD.

### Artifact Collection

Cirrus CI artifacts are defined using the `*_artifacts` syntax and include:

- Development kits: `frida-gum-devkit-freebsd-x86_64`, `frida-gumjs-devkit-freebsd-x86_64`, `frida-core-devkit-freebsd-x86_64`
- Runtime: `frida-server`, `frida-portal`, `frida-inject`, `frida-gadget.so`
- Bindings: Python wheels and Node.js prebuilds

These artifacts are stored separately from GitHub Actions artifacts and must be manually incorporated into releases or published to separate channels.

Sources: [.cirrus.yml:1-102]()

## Post-Release Actions

After a successful release, the process:

1. Purges CDN caches via Cloudflare
2. Triggers the magisk-frida project to build using the new Frida release
3. Updates website documentation

Sources: [.github/workflows/ci.yml:139-146]()

---

# Page: Environment Setup Actions

# Environment Setup Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/actions/setup-freebsd-env/action.yml](.github/actions/setup-freebsd-env/action.yml)
- [.github/actions/setup-linux-env/action.yml](.github/actions/setup-linux-env/action.yml)
- [.github/actions/setup-macos-env/action.yml](.github/actions/setup-macos-env/action.yml)
- [.github/actions/setup-windows-env/action.yml](.github/actions/setup-windows-env/action.yml)

</details>



## Purpose and Scope

This document describes the custom GitHub Actions used to configure build environments across different platforms in Frida's CI/CD pipeline. These actions standardize environment preparation for macOS, Windows, Linux, and FreeBSD build runners, handling credential management, dependency installation, and platform-specific configuration.

For information about how these actions are used within the broader CI/CD workflow, see [Workflow Overview](#4.1). For details on the packaging and publishing steps that follow environment setup, see [Packaging and Publishing Actions](#4.5).

## Overview

Frida provides four platform-specific composite actions for environment setup:

| Action | Path | Primary Use Case |
|--------|------|------------------|
| `setup-macos-env` | [.github/actions/setup-macos-env/action.yml]() | macOS builds with code-signing |
| `setup-windows-env` | [.github/actions/setup-windows-env/action.yml]() | Windows builds with Python architecture selection |
| `setup-linux-env` | [.github/actions/setup-linux-env/action.yml]() | Linux container builds |
| `setup-freebsd-env` | [.github/actions/setup-freebsd-env/action.yml]() | FreeBSD builds via Cirrus CI |

Each action is implemented as a composite action (using `using: composite`) and encapsulates multiple setup steps executed sequentially.

**Sources:** [.github/actions/setup-macos-env/action.yml:1-95](), [.github/actions/setup-windows-env/action.yml:1-64](), [.github/actions/setup-linux-env/action.yml:1-53](), [.github/actions/setup-freebsd-env/action.yml:1-53]()

## Common Setup Flow

```mermaid
graph TD
    Start["Action Invocation"]
    Git["Configure git<br/>user.name, user.email"]
    Releng["Check out releng submodule<br/>git submodule update --init"]
    RelengSub["Initialize releng submodules<br/>recursive init"]
    Env["Set environment variables<br/>FRIDA_PREFIX, FRIDA_VERSION"]
    AWS["Configure AWS credentials<br/>aws-actions/configure-aws-credentials@v4"]
    CF["Configure Cloudflare credentials<br/>~/.cfcli.yml"]
    End["Environment Ready"]
    
    Start --> Git
    Git --> Releng
    Releng --> RelengSub
    RelengSub --> Env
    Env --> AWS
    AWS --> CF
    CF --> End
    
    style Start fill:#f9f9f9
    style End fill:#f9f9f9
```

**Diagram: Common Setup Steps Across All Platforms**

All four actions execute a core sequence:

1. **Git Configuration** - Sets global git identity for commits
2. **Releng Submodule Initialization** - Checks out the release engineering tools
3. **Environment Variables** - Establishes `FRIDA_PREFIX` and `FRIDA_VERSION`
4. **AWS Credentials** - Configures access to AWS S3 for artifact storage
5. **Cloudflare Credentials** - Sets up DNS management credentials

**Sources:** [.github/actions/setup-macos-env/action.yml:52-84](), [.github/actions/setup-windows-env/action.yml:22-52](), [.github/actions/setup-linux-env/action.yml:19-52](), [.github/actions/setup-freebsd-env/action.yml:19-52]()

## Platform-Specific Configuration

### macOS Environment Setup

The macOS action includes additional code-signing capabilities required for Apple platform builds.

```mermaid
graph TD
    Input["Required Inputs:<br/>certificates-p12<br/>certificates-password<br/>keychain-password<br/>aws-access-key-id<br/>aws-secret-access-key<br/>cloudflare-email<br/>cloudflare-token"]
    
    Cert["Install Apple Certificates"]
    Decode["Decode base64 P12 file<br/>$RUNNER_TEMP/apple-certificates.p12"]
    Keychain["Create temporary keychain<br/>$RUNNER_TEMP/frida-signing.keychain-db"]
    Import["Import certificates<br/>security import"]
    Extract["Extract certificate IDs<br/>security find-identity"]
    EnvVars["Set environment variables:<br/>MACOS_CERTID<br/>IOS_CERTID<br/>WATCHOS_CERTID<br/>TVOS_CERTID"]
    
    Git["Configure git identity"]
    Releng["Check out releng submodule"]
    Prefix["Set FRIDA_PREFIX, FRIDA_VERSION"]
    AWS["Configure AWS credentials"]
    CF["Configure Cloudflare credentials"]
    Python["Install Python 3.12<br/>actions/setup-python@v6"]
    Setup["Install setuptools<br/>pip install setuptools"]
    CLI["Install cloudflare-cli@5.0.5<br/>npm install -g"]
    
    Input --> Cert
    Cert --> Decode
    Decode --> Keychain
    Keychain --> Import
    Import --> Extract
    Extract --> EnvVars
    
    EnvVars --> Git
    Git --> Releng
    Releng --> Prefix
    Prefix --> AWS
    AWS --> CF
    CF --> Python
    Python --> Setup
    Setup --> CLI
    
    style Input fill:#f9f9f9
```

**Diagram: macOS Environment Setup Flow**

#### Certificate Management

The macOS action performs certificate installation using the `security` command-line tool:

1. **Decode P12** - Base64-encoded certificate bundle is written to `$RUNNER_TEMP/apple-certificates.p12` [.github/actions/setup-macos-env/action.yml:34-36]()
2. **Create Keychain** - Temporary keychain created with timeout of 21600 seconds (6 hours) [.github/actions/setup-macos-env/action.yml:37-38]()
3. **Unlock Keychain** - Keychain unlocked for use during build [.github/actions/setup-macos-env/action.yml:39]()
4. **Import Certificates** - P12 imported with `-A` flag for all apps access [.github/actions/setup-macos-env/action.yml:40]()
5. **Set Default Keychain** - Temporary keychain set as default for user [.github/actions/setup-macos-env/action.yml:41]()
6. **Extract Certificate IDs** - Certificate SHA-1 hashes extracted and set as environment variables [.github/actions/setup-macos-env/action.yml:44-50]()

The action extracts two types of certificates:
- **`MACOS_CERTID`** - "Developer ID Application:" certificate for macOS binaries
- **`IOS_CERTID`** - "Apple Development:" certificate for iOS/watchOS/tvOS

The same iOS certificate ID is aliased for `WATCHOS_CERTID` and `TVOS_CERTID`.

#### Additional Tools

macOS requires Python 3.12, setuptools, and cloudflare-cli for release operations:
- `actions/setup-python@v6` installs Python 3.12 [.github/actions/setup-macos-env/action.yml:85-88]()
- `pip install setuptools` [.github/actions/setup-macos-env/action.yml:90]()
- `npm install -g cloudflare-cli@5.0.5` [.github/actions/setup-macos-env/action.yml:93]()

**Sources:** [.github/actions/setup-macos-env/action.yml:28-94]()

### Windows Environment Setup

The Windows action uses PowerShell syntax and supports architecture selection for Python.

```mermaid
graph TD
    Input["Required Inputs:<br/>aws-access-key-id<br/>aws-secret-access-key<br/>cloudflare-email<br/>cloudflare-token<br/>Optional: architecture (default: x64)"]
    
    Git["Configure git (pwsh)<br/>git config --global"]
    Releng["Check out releng (pwsh)<br/>git submodule update"]
    Env["Set environment variables (pwsh)<br/>$Env:RUNNER_WORKSPACE\dist<br/>python releng/frida_version.py"]
    AWS["Configure AWS credentials"]
    CF["Configure Cloudflare (pwsh)<br/>Set-Content $HOME\.cfcli.yml"]
    Python["Install Python 3.12<br/>with architecture parameter"]
    Setup["Install setuptools (pwsh)<br/>pip install setuptools"]
    CLI["Install cloudflare-cli@5.0.5 (pwsh)<br/>npm install -g"]
    
    Input --> Git
    Git --> Releng
    Releng --> Env
    Env --> AWS
    AWS --> CF
    CF --> Python
    Python --> Setup
    Setup --> CLI
    
    style Input fill:#f9f9f9
```

**Diagram: Windows Environment Setup Flow**

#### PowerShell Execution

All Windows steps use `shell: pwsh` for cross-platform PowerShell compatibility [.github/actions/setup-windows-env/action.yml:26-63]().

#### Architecture Selection

The action accepts an `architecture` input (default: `x64`) passed to Python installation [.github/actions/setup-windows-env/action.yml:16-18](), [.github/actions/setup-windows-env/action.yml:57](). This enables building Python bindings for x86, x64, or ARM64 Windows.

#### Path Differences

Windows uses backslash paths:
- `FRIDA_PREFIX` set to `$Env:RUNNER_WORKSPACE\dist` [.github/actions/setup-windows-env/action.yml:35]()
- Cloudflare config written to `$HOME\.cfcli.yml` [.github/actions/setup-windows-env/action.yml:51]()

**Sources:** [.github/actions/setup-windows-env/action.yml:19-64]()

### Linux Environment Setup

The Linux action is minimal, executing only core setup steps without additional tooling.

```mermaid
graph TD
    Input["Required Inputs:<br/>aws-access-key-id<br/>aws-secret-access-key<br/>cloudflare-email<br/>cloudflare-token"]
    
    Git["Configure git<br/>Add safe.directory"]
    Releng["Check out releng submodule"]
    Env["Set FRIDA_PREFIX, FRIDA_VERSION"]
    AWS["Configure AWS credentials"]
    CF["Configure Cloudflare credentials"]
    
    Input --> Git
    Git --> Releng
    Releng --> Env
    Env --> AWS
    AWS --> CF
    
    style Input fill:#f9f9f9
```

**Diagram: Linux Environment Setup Flow**

#### Safe Directory Configuration

Linux and FreeBSD add `--add safe.directory $GITHUB_WORKSPACE` to git configuration [.github/actions/setup-linux-env/action.yml:23](), addressing git security checks in container environments.

#### No Additional Tools

Unlike macOS and Windows, Linux does not install Python or cloudflare-cli within the action. These are either pre-installed in the container image or not required for Linux builds.

**Sources:** [.github/actions/setup-linux-env/action.yml:16-53]()

### FreeBSD Environment Setup

The FreeBSD action mirrors the Linux action, with identical steps.

```mermaid
graph TD
    Input["Required Inputs:<br/>aws-access-key-id<br/>aws-secret-access-key<br/>cloudflare-email<br/>cloudflare-token"]
    
    Git["Configure git<br/>Add safe.directory"]
    Releng["Check out releng submodule"]
    Env["Set FRIDA_PREFIX, FRIDA_VERSION"]
    AWS["Configure AWS credentials"]
    CF["Configure Cloudflare credentials"]
    
    Input --> Git
    Git --> Releng
    Releng --> Env
    Env --> AWS
    AWS --> CF
    
    style Input fill:#f9f9f9
```

**Diagram: FreeBSD Environment Setup Flow**

FreeBSD builds run on Cirrus CI rather than GitHub Actions, but use the same setup pattern.

**Sources:** [.github/actions/setup-freebsd-env/action.yml:16-53]()

## Credential Management

### Input Parameters

All actions require cloud service credentials as inputs:

| Input | Purpose | Used In |
|-------|---------|---------|
| `aws-access-key-id` | AWS S3 access for artifact storage | All platforms |
| `aws-secret-access-key` | AWS S3 secret key | All platforms |
| `cloudflare-email` | Cloudflare account email | All platforms |
| `cloudflare-token` | Cloudflare API token | All platforms |
| `certificates-p12` | Base64-encoded Apple certificates | macOS only |
| `certificates-password` | P12 password | macOS only |
| `keychain-password` | Temporary keychain password | macOS only |

### AWS Credentials

All platforms use the official `aws-actions/configure-aws-credentials@v4` action with region `us-east-1`:

```yaml
- name: Configure AWS credentials
  uses: aws-actions/configure-aws-credentials@v4
  with:
    aws-access-key-id: ${{ inputs.aws-access-key-id }}
    aws-secret-access-key: ${{ inputs.aws-secret-access-key }}
    aws-region: us-east-1
```

**Sources:** [.github/actions/setup-macos-env/action.yml:70-75](), [.github/actions/setup-windows-env/action.yml:38-43](), [.github/actions/setup-linux-env/action.yml:38-43](), [.github/actions/setup-freebsd-env/action.yml:38-43]()

### Cloudflare Credentials

Cloudflare configuration is written to `~/.cfcli.yml` (or `$HOME\.cfcli.yml` on Windows) in YAML format:

```yaml
defaults:
    domain: frida.re
    email: <cloudflare-email>
    token: <cloudflare-token>
```

This configuration is consumed by the `cloudflare-cli` tool for DNS management during releases.

**Sources:** [.github/actions/setup-macos-env/action.yml:76-84](), [.github/actions/setup-windows-env/action.yml:44-52](), [.github/actions/setup-linux-env/action.yml:44-52](), [.github/actions/setup-freebsd-env/action.yml:44-52]()

## Environment Variables

### Standard Variables

All actions set two standard environment variables:

| Variable | Value | Purpose |
|----------|-------|---------|
| `FRIDA_PREFIX` | `$RUNNER_WORKSPACE/dist` (Unix) or `$Env:RUNNER_WORKSPACE\dist` (Windows) | Installation prefix for build artifacts |
| `FRIDA_VERSION` | Output of `releng/frida_version.py` | Current Frida version string |

The `FRIDA_VERSION` is extracted by executing the Python script from the releng submodule [.github/actions/setup-macos-env/action.yml:67]().

### macOS-Specific Variables

macOS sets additional environment variables for code-signing:

| Variable | Value Source | Purpose |
|----------|--------------|---------|
| `MACOS_CERTID` | `security find-identity -v -p codesigning \| grep "Developer ID Application:"` | SHA-1 hash for macOS binary signing |
| `IOS_CERTID` | `security find-identity -v -p codesigning \| grep "Apple Development:"` | SHA-1 hash for iOS binary signing |
| `WATCHOS_CERTID` | Same as `IOS_CERTID` | SHA-1 hash for watchOS binary signing |
| `TVOS_CERTID` | Same as `IOS_CERTID` | SHA-1 hash for tvOS binary signing |

These certificate IDs are used by the Meson build system to sign binaries during compilation.

**Sources:** [.github/actions/setup-macos-env/action.yml:43-50](), [.github/actions/setup-macos-env/action.yml:63-69](), [.github/actions/setup-windows-env/action.yml:33-37](), [.github/actions/setup-linux-env/action.yml:31-37](), [.github/actions/setup-freebsd-env/action.yml:31-37]()

## Git Configuration

All actions configure git with the same identity:

```bash
git config --global user.name "Frida Developers"
git config --global user.email "oleavr@frida.re"
```

This identity is used for any git operations during the build process, such as creating tags or committing version bumps.

Linux and FreeBSD additionally configure the workspace as a safe directory:

```bash
git config --global --add safe.directory $GITHUB_WORKSPACE
```

This bypasses git's ownership checks when running in containers where the repository owner may differ from the executing user.

**Sources:** [.github/actions/setup-macos-env/action.yml:52-56](), [.github/actions/setup-windows-env/action.yml:22-26](), [.github/actions/setup-linux-env/action.yml:19-24](), [.github/actions/setup-freebsd-env/action.yml:19-24]()

## Releng Submodule Initialization

All actions initialize the `releng` submodule and its nested submodules:

```bash
git submodule update --init --depth 1 releng
cd releng
git submodule update --init --depth 1
```

The `--depth 1` flag performs a shallow clone for faster initialization. The releng submodule contains:
- Build system integration (`releng.meson_configure`, `releng.meson_make`)
- Version management (`frida_version.py`)
- Release automation tools
- Meson build system

This initialization is critical as subsequent build steps depend on releng utilities.

**Sources:** [.github/actions/setup-macos-env/action.yml:57-62](), [.github/actions/setup-windows-env/action.yml:27-32](), [.github/actions/setup-linux-env/action.yml:25-30](), [.github/actions/setup-freebsd-env/action.yml:25-30]()

## Platform Comparison Table

| Feature | macOS | Windows | Linux | FreeBSD |
|---------|-------|---------|-------|---------|
| Shell | bash | pwsh | bash | bash |
| Certificate Installation | ✓ | ✗ | ✗ | ✗ |
| Python Installation | ✓ (3.12) | ✓ (3.12) | ✗ | ✗ |
| Architecture Selection | ✗ | ✓ | ✗ | ✗ |
| setuptools Installation | ✓ | ✓ | ✗ | ✗ |
| cloudflare-cli Installation | ✓ | ✓ | ✗ | ✗ |
| Safe Directory Config | ✗ | ✗ | ✓ | ✓ |
| Code-Signing Env Vars | ✓ | ✗ | ✗ | ✗ |

## Usage in CI/CD Workflows

These actions are invoked at the beginning of build jobs in `.github/workflows/ci.yml`. Example usage:

```yaml
- name: Set up environment
  uses: ./.github/actions/setup-macos-env
  with:
    certificates-p12: ${{ secrets.APPLE_CERTIFICATES_P12 }}
    certificates-password: ${{ secrets.APPLE_CERTIFICATES_PASSWORD }}
    keychain-password: ${{ secrets.APPLE_KEYCHAIN_PASSWORD }}
    aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
    aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
    cloudflare-email: ${{ secrets.CLOUDFLARE_EMAIL }}
    cloudflare-token: ${{ secrets.CLOUDFLARE_TOKEN }}
```

The secrets are stored in GitHub repository settings and injected at runtime. Each platform-specific build job uses the corresponding setup action before proceeding with toolchain preparation, SDK building, or artifact compilation.

**Sources:** All action files in [.github/actions/]()

---

# Page: Packaging and Publishing Actions

# Packaging and Publishing Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/actions/package-ios-assets/action.yml](.github/actions/package-ios-assets/action.yml)
- [.github/actions/package-tvos-assets/action.yml](.github/actions/package-tvos-assets/action.yml)
- [.github/actions/publish-debs/action.yml](.github/actions/publish-debs/action.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document details the custom GitHub Actions and workflows that package Frida build artifacts and publish them to various distribution channels. These actions orchestrate the final stages of the CI/CD pipeline, transforming raw build artifacts into distributable packages and deploying them to GitHub Releases, PyPI, npm, and Debian repositories.

For information about the overall CI/CD pipeline structure, see [Workflow Overview](#4.1) and [Build Matrix](#4.2). For details about the release process and version management, see [Release Process](#4.3). For information about environment setup, see [Environment Setup Actions](#4.4).

## Overview

The packaging and publishing system consists of two types of custom GitHub Actions:

1. **Packaging Actions** - Transform build artifacts into distributable formats (tarballs, self-extracting archives, Debian packages)
2. **Publishing Actions** - Upload packaged artifacts to distribution channels (GitHub Releases, PyPI, npm, Debian repositories)

These actions are invoked by two main orchestration jobs:
- `publish-prod` [.github/workflows/ci.yml:10-140]() - Production releases triggered by Git tags
- `publish-dev` [.github/workflows/ci.yml:142-186]() - Development releases triggered by main branch pushes

Sources: [.github/workflows/ci.yml:10-186]()

## Asset Assembly Jobs

Before packaging, iOS and tvOS require special assembly jobs that combine architecture-specific builds into unified asset bundles. These jobs run on macOS to access Apple-specific tooling.

### assemble-ios-assets Job

The `assemble-ios-assets` job [.github/workflows/ci.yml:188-236]() creates universal binaries and prepares iOS-specific directory structures:

Title: iOS Asset Assembly Pipeline

```mermaid
graph TB
    subgraph "Input Artifacts"
        DL_SERVER["actions/download-artifact@v4<br/>frida-server-ios-arm64e"]
        DL_AGENT["actions/download-artifact@v4<br/>frida-agent-ios-arm64e"]
    end
    
    subgraph "Universal Binary Creation"
        LIPO_SERVER["lipo ios-arm64e/frida-server<br/>-thin arm64 -output frida-server-arm64<br/>-thin arm64e -output frida-server-arm64e"]
        CODESIGN_SERVER["codesign -f -s '-'<br/>--preserve-metadata=entitlements<br/>frida-server-{arm64,arm64e}"]
        MKFATMACHO["./releng/mkfatmacho.py<br/>frida-server-ios-universal<br/>frida-server-arm64<br/>frida-server-arm64e"]
        CODESIGN_AGENT["codesign -f -s '-'<br/>ios-arm64e/frida-agent.dylib"]
    end
    
    subgraph "Directory Assembly"
        MKDIR["mkdir -p ios-assets/usr/bin<br/>ios-assets/usr/lib/frida"]
        MV_SERVER["mv frida-server-ios-universal<br/>ios-assets/usr/bin/frida-server"]
        MV_AGENT["mv ios-arm64e/frida-agent.dylib<br/>ios-assets/usr/lib/frida/"]
    end
    
    subgraph "Output"
        UPLOAD["actions/upload-artifact@v4<br/>name: ios-assets<br/>path: ios-assets/*"]
    end
    
    DL_SERVER --> LIPO_SERVER
    LIPO_SERVER --> CODESIGN_SERVER
    CODESIGN_SERVER --> MKFATMACHO
    DL_AGENT --> CODESIGN_AGENT
    
    MKFATMACHO --> MKDIR
    CODESIGN_AGENT --> MKDIR
    MKDIR --> MV_SERVER
    MKDIR --> MV_AGENT
    MV_SERVER --> UPLOAD
    MV_AGENT --> UPLOAD
```

The job uses Apple's `lipo` tool to extract individual architectures from the universal binary, then recombines them using `releng/mkfatmacho.py` to create a properly formatted fat Mach-O binary. Code signing with ad-hoc signatures (`-s "-"`) is applied while preserving existing entitlements.

Sources: [.github/workflows/ci.yml:188-236]()

### assemble-tvos-assets Job

The `assemble-tvos-assets` job [.github/workflows/ci.yml:238-277]() follows a similar pattern but handles only arm64 architecture:

Title: tvOS Asset Assembly Pipeline

```mermaid
graph TB
    subgraph "Input Artifacts"
        DL_SERVER["actions/download-artifact@v4<br/>frida-server-tvos-arm64"]
        DL_AGENT["actions/download-artifact@v4<br/>frida-agent-tvos-arm64"]
    end
    
    subgraph "Code Signing"
        SIGN_SERVER["codesign -f -s '-'<br/>--preserve-metadata=entitlements<br/>tvos-arm64/frida-server"]
        SIGN_AGENT["codesign -f -s '-'<br/>tvos-arm64/frida-agent.dylib"]
    end
    
    subgraph "Directory Assembly"
        MKDIR["mkdir -p tvos-assets/usr/bin<br/>tvos-assets/usr/lib/frida"]
        MV_SERVER["mv tvos-arm64/frida-server<br/>tvos-assets/usr/bin/frida-server"]
        MV_AGENT["mv tvos-arm64/frida-agent.dylib<br/>tvos-assets/usr/lib/frida/"]
    end
    
    subgraph "Output"
        UPLOAD["actions/upload-artifact@v4<br/>name: tvos-assets<br/>path: tvos-assets/*"]
    end
    
    DL_SERVER --> SIGN_SERVER
    DL_AGENT --> SIGN_AGENT
    SIGN_SERVER --> MKDIR
    SIGN_AGENT --> MKDIR
    MKDIR --> MV_SERVER
    MKDIR --> MV_AGENT
    MV_SERVER --> UPLOAD
    MV_AGENT --> UPLOAD
```

Sources: [.github/workflows/ci.yml:238-277]()

## Packaging Actions

Custom GitHub Actions handle the transformation of build artifacts into distributable packages. These actions are referenced by `uses:` statements in package jobs.

### package-ios-assets Action

The `package-ios-assets` action [.github/actions/package-ios-assets/action.yml:1-22]() creates Debian packages for iOS using the `package-server-fruity.sh` script:

Title: package-ios-assets Action Flow

```mermaid
graph TB
    subgraph "Action: package-ios-assets"
        DL["actions/download-artifact@v4<br/>name: ios-assets<br/>path: build/ios-assets/"]
        SCRIPT["subprojects/frida-core/tools/<br/>package-server-fruity.sh"]
        ARM["package-server-fruity.sh<br/>iphoneos-arm<br/>ios-assets<br/>release-assets/frida_$FRIDA_VERSION_iphoneos-arm.deb"]
        ARM64["package-server-fruity.sh<br/>iphoneos-arm64<br/>ios-assets<br/>release-assets/frida_$FRIDA_VERSION_iphoneos-arm64.deb"]
    end
    
    subgraph "Outputs"
        DEB_ARM["frida_$FRIDA_VERSION_iphoneos-arm.deb"]
        DEB_ARM64["frida_$FRIDA_VERSION_iphoneos-arm64.deb"]
    end
    
    DL --> SCRIPT
    SCRIPT --> ARM
    SCRIPT --> ARM64
    ARM --> DEB_ARM
    ARM64 --> DEB_ARM64
```

The action creates two separate .deb packages (arm and arm64) from the same universal binary assets, using the `package-server-fruity.sh` script from frida-core. The script constructs proper Debian package metadata and directory structures for Cydia/APT repositories.

Sources: [.github/actions/package-ios-assets/action.yml:1-22]()

### package-tvos-assets Action

The `package-tvos-assets` action [.github/actions/package-tvos-assets/action.yml:1-20]() creates a single Debian package for tvOS:

Title: package-tvos-assets Action Flow

```mermaid
graph TB
    subgraph "Action: package-tvos-assets"
        DL["actions/download-artifact@v4<br/>name: tvos-assets<br/>path: build/tvos-assets/"]
        SCRIPT["subprojects/frida-core/tools/<br/>package-server-fruity.sh<br/>appletvos-arm64<br/>tvos-assets<br/>release-assets/frida_$FRIDA_VERSION_appletvos-arm64.deb"]
    end
    
    subgraph "Output"
        DEB["frida_$FRIDA_VERSION_appletvos-arm64.deb"]
    end
    
    DL --> SCRIPT
    SCRIPT --> DEB
```

Sources: [.github/actions/package-tvos-assets/action.yml:1-20]()

### Generic Packaging Actions

Three generic packaging actions handle different artifact types:

| Action | Purpose | Compression | Output Format |
|--------|---------|-------------|---------------|
| `package-artifact-file` | Single binary files | `xz -T 0` | `{name}.xz` |
| `package-artifact-files-as-tarball` | Directory trees (devkits) | `tar.xz` | `{name}.tar.xz` |
| `package-artifact-files-as-sfx` | Windows self-extracting archives | 7-Zip | `{name}.exe` |

These actions are invoked by package jobs using matrix strategies to process multiple platforms in parallel. For example, the `package-windows` job [.github/workflows/ci.yml:447-494]() packages artifacts for three architectures:

```yaml
strategy:
  matrix:
    arch: [x86, x86_64, arm64]
steps:
  - name: Package Gum devkit
    uses: ./.github/actions/package-artifact-files-as-tarball
    with:
      name: frida-gum-devkit-windows-${{ matrix.arch }}
```

Sources: [.github/workflows/ci.yml:447-494](), [.github/workflows/ci.yml:496-517](), [.github/workflows/ci.yml:519-562]()

## Python Package Preparation

The `prepare-python-packages` action aggregates Python wheels from all platform builds into a single directory for PyPI publication.

### prepare-python-packages Action

This action [.github/actions/prepare-python-packages/action.yml]() performs two key tasks:

1. Creates a source distribution (sdist) from `subprojects/frida-python`
2. Downloads all platform-specific wheel artifacts into a consolidated directory

Title: prepare-python-packages Action Workflow

```mermaid
graph TB
    subgraph "Action Steps"
        SDIST["python subprojects/frida-python/setup.py sdist<br/>--dist-dir build/python-packages/"]
        DL_WIN_X86["actions/download-artifact@v4<br/>name: frida-python-windows-x86<br/>path: build/python-packages/"]
        DL_WIN_X64["actions/download-artifact@v4<br/>name: frida-python-windows-x86_64"]
        DL_WIN_ARM64["actions/download-artifact@v4<br/>name: frida-python-windows-arm64"]
        DL_MAC_X64["actions/download-artifact@v4<br/>name: frida-python-macos-x86_64"]
        DL_MAC_ARM["actions/download-artifact@v4<br/>name: frida-python-macos-arm64"]
        DL_LINUX["Download 9 Linux architectures<br/>x86, x86_64, x86_64-musl, armhf,<br/>armhf-musl, arm64, arm64-musl,<br/>mips, mipsel"]
    end
    
    subgraph "Output Directory"
        PKG_DIR["build/python-packages/<br/>- frida-{version}.tar.gz (sdist)<br/>- frida-{version}-{tags}.whl (15+ wheels)"]
    end
    
    SDIST --> PKG_DIR
    DL_WIN_X86 --> PKG_DIR
    DL_WIN_X64 --> PKG_DIR
    DL_WIN_ARM64 --> PKG_DIR
    DL_MAC_X64 --> PKG_DIR
    DL_MAC_ARM --> PKG_DIR
    DL_LINUX --> PKG_DIR
```

The action collects wheels with different platform tags:

| Platform | Platform Tag Examples |
|----------|----------------------|
| Windows | `win32`, `win_amd64`, `win_arm64` |
| macOS | `macosx_10_13_x86_64`, `macosx_11_0_arm64` |
| Linux (glibc) | `manylinux_2_5_i686`, `manylinux_2_17_aarch64` |
| Linux (musl) | `musllinux_1_1_x86_64`, `musllinux_1_1_aarch64` |

All wheels use the stable ABI (`abi3`) tag for compatibility across Python 3.10-3.12.

Sources: [.github/actions/prepare-python-packages/action.yml](), [.github/workflows/ci.yml:106-107](), [.github/workflows/ci.yml:176-177]()

## Publishing Actions

Publishing actions upload packaged artifacts to their final distribution channels. The most complex is the `publish-debs` action, which manages Debian repository metadata and CDN cache invalidation.

### publish-debs Action

The `publish-debs` action [.github/actions/publish-debs/action.yml:1-84]() creates a complete Debian repository structure and synchronizes it to AWS S3 with Cloudflare CDN cache invalidation:

Title: publish-debs Action Implementation

```mermaid
graph TB
    subgraph "Input Parameter"
        SITE["site: production | development"]
    end
    
    subgraph "Repository Metadata Creation"
        DISTRIBUTIONS["Create deb-repo-config/distributions<br/>Origin: Cydia/Frida<br/>Label: frida<br/>Architectures: iphoneos-arm iphoneos-arm64 appletvos-arm64<br/>Components: main"]
        RELEASE["Create deb-repo/Release<br/>Origin: Frida<br/>Suite: stable<br/>Codename: ios"]
    end
    
    subgraph "Package Processing"
        COPY_DEBS["cp build/release-assets/*.deb<br/>deb-repo/debs/"]
        REPREPRO["reprepro -Vb .<br/>--confdir deb-repo-config<br/>--ignore=forbiddenchar<br/>includedeb stable debs/*.deb"]
    end
    
    subgraph "Index Generation"
        PACKAGES["zcat dists/stable/main/binary-*/Packages.gz<br/>> Packages"]
        GZIP["gzip -9k Packages"]
    end
    
    subgraph "S3 Upload"
        PREFIX_CHECK["site == production ? '' : '/dev'"]
        SYNC_POOL["aws s3 sync --delete<br/>pool/ s3://build.frida.re${prefix}/pool/"]
        COPY_FILES["aws s3 cp {Release,Packages,Packages.gz}<br/>s3://build.frida.re${prefix}/"]
    end
    
    subgraph "CDN Cache Invalidation"
        CF_URLS["https://build.frida.re${prefix}/Release<br/>https://build.frida.re${prefix}/Packages<br/>https://build.frida.re${prefix}/Packages.gz"]
        CF_PURGE["cfcli purge ${urls_to_invalidate[@]}"]
    end
    
    SITE --> PREFIX_CHECK
    DISTRIBUTIONS --> REPREPRO
    RELEASE --> PACKAGES
    COPY_DEBS --> REPREPRO
    REPREPRO --> PACKAGES
    PACKAGES --> GZIP
    GZIP --> PREFIX_CHECK
    PREFIX_CHECK --> SYNC_POOL
    PREFIX_CHECK --> COPY_FILES
    COPY_FILES --> CF_URLS
    CF_URLS --> CF_PURGE
```

The action uses `reprepro` to manage the Debian repository structure, which creates the standard APT repository layout with package pools and architecture-specific indices. The action supports two repository sites:

| Site | S3 Path Prefix | URL | Purpose |
|------|----------------|-----|---------|
| `production` | `/` | `https://build.frida.re/` | Stable releases |
| `development` | `/dev` | `https://build.frida.re/dev/` | Development builds |

Key steps:
1. **Metadata creation** - Generates `distributions` config and repository `Release` file
2. **Package inclusion** - Uses `reprepro includedeb` to add .deb files to the repository
3. **Index generation** - Extracts and combines `Packages.gz` files for all architectures
4. **S3 synchronization** - Uploads pool directory and metadata files
5. **Cache invalidation** - Purges Cloudflare CDN cache for updated files

Sources: [.github/actions/publish-debs/action.yml:1-84]()

### PyPI Publication

PyPI publication uses the official `pypa/gh-action-pypi-publish` action with OIDC-based authentication:

```yaml
- name: Publish Python bindings to pypi.org
  uses: pypa/gh-action-pypi-publish@release/v1
  with:
    packages-dir: build/python-packages/
```

The action automatically discovers and uploads all `.whl` and `.tar.gz` files in the specified directory. OIDC authentication is enabled via the `id-token: write` permission [.github/workflows/ci.yml:28]().

For development builds, the action publishes to TestPyPI with an explicit repository URL:

```yaml
- name: Publish Python bindings to TestPyPI
  uses: pypa/gh-action-pypi-publish@release/v1
  with:
    packages-dir: build/python-packages/
    repository-url: https://test.pypi.org/legacy/
```

Sources: [.github/workflows/ci.yml:108-111](), [.github/workflows/ci.yml:178-182]()

### GitHub Releases Publication

GitHub Releases uses the third-party `softprops/action-gh-release` action [.github/workflows/ci.yml:100-105]():

```yaml
- name: Publish release to GitHub
  uses: softprops/action-gh-release@v1
  with:
    name: "Frida ${{ env.FRIDA_VERSION }}"
    body: "See https://frida.re/news/ for details."
    files: build/release-assets/*
```

The action uploads all files matching the `build/release-assets/*` pattern. Before this step, the `rename-release-assets.sh` script [.github/workflows/ci.yml:98-99]() standardizes filenames to include version numbers.

Sources: [.github/workflows/ci.yml:98-105]()

### npm Publication

npm publication is handled directly using the `npm publish` command with registry authentication configured via `actions/setup-node`:

```yaml
- name: Setup Node.js
  uses: actions/setup-node@v6
  with:
    node-version: 24
- name: Publish frida-gadget-ios to npm
  run: |
    cd releng/modules/frida-gadget-ios
    npm version $FRIDA_VERSION
    npm publish
```

The action publishes two npm packages:
1. `frida-gadget-ios` [.github/workflows/ci.yml:128-132]() - iOS gadget wrapper module
2. Triggers external `frida-node` repository publication via GitHub API dispatch [.github/workflows/ci.yml:116-123]()

Sources: [.github/workflows/ci.yml:124-132](), [.github/workflows/ci.yml:116-123]()

## Publishing Workflows

The publish-prod and publish-dev jobs orchestrate the entire publishing process, coordinating multiple publishing actions.

### publish-prod Job

The `publish-prod` job [.github/workflows/ci.yml:10-140]() runs only for Git tag pushes and coordinates production releases:

Title: publish-prod Job Dependencies and Flow

```mermaid
graph TB
    subgraph "Trigger"
        TAG["if: startsWith(github.ref, 'refs/tags/')"]
    end
    
    subgraph "Dependencies (needs:)"
        PKG_WIN["package-windows"]
        PKG_WIN_SFX["package-windows-sfx"]
        PKG_MAC["package-macos"]
        PKG_LIN["package-linux"]
        PKG_IOS["package-ios"]
        PKG_WATCH["package-watchos"]
        PKG_TV["package-tvos"]
        PKG_AND["package-android"]
        PKG_QNX["package-qnx"]
        PKG_UNIVERSAL["package-apple-universal"]
        ASM_IOS["assemble-ios-assets"]
        ASM_TV["assemble-tvos-assets"]
    end
    
    subgraph "Setup Steps"
        CHECKOUT["actions/checkout@v4"]
        SETUP_ENV["setup-linux-env"]
        INSTALL["apt-get install reprepro<br/>npm install cloudflare-cli"]
    end
    
    subgraph "Artifact Collection"
        DL_RELEASE["Download release-asset-*"]
        DL_NODE["Download frida-node prebuilds"]
        PKG_IOS_ACTION["package-ios-assets action"]
        PKG_TV_ACTION["package-tvos-assets action"]
        RENAME["rename-release-assets.sh"]
    end
    
    subgraph "Publishing Steps"
        GH_REL["softprops/action-gh-release@v1"]
        PREP_PY["prepare-python-packages"]
        PY_PUBLISH["pypa/gh-action-pypi-publish"]
        DEB_PUBLISH["publish-debs (production)"]
        NODE_TRIGGER["gh api repos/frida/frida-node/dispatches"]
        NPM_PUBLISH["npm publish (frida-gadget-ios)"]
        MAGISK["curl magisk-frida webhook"]
    end
    
    TAG --> CHECKOUT
    PKG_WIN --> DL_RELEASE
    PKG_WIN_SFX --> DL_RELEASE
    PKG_MAC --> DL_RELEASE
    PKG_LIN --> DL_RELEASE
    PKG_IOS --> DL_RELEASE
    PKG_WATCH --> DL_RELEASE
    PKG_TV --> DL_RELEASE
    PKG_AND --> DL_RELEASE
    PKG_QNX --> DL_RELEASE
    PKG_UNIVERSAL --> DL_RELEASE
    ASM_IOS --> PKG_IOS_ACTION
    ASM_TV --> PKG_TV_ACTION
    
    CHECKOUT --> SETUP_ENV
    SETUP_ENV --> INSTALL
    INSTALL --> DL_RELEASE
    DL_RELEASE --> DL_NODE
    DL_NODE --> PKG_IOS_ACTION
    PKG_IOS_ACTION --> PKG_TV_ACTION
    PKG_TV_ACTION --> RENAME
    
    RENAME --> GH_REL
    RENAME --> PREP_PY
    PREP_PY --> PY_PUBLISH
    PKG_IOS_ACTION --> DEB_PUBLISH
    GH_REL --> NODE_TRIGGER
    GH_REL --> NPM_PUBLISH
    GH_REL --> MAGISK
```

The job waits for all package jobs to complete before aggregating their outputs. It downloads 10+ artifact patterns and processes them through packaging actions before publishing to all distribution channels simultaneously.

Sources: [.github/workflows/ci.yml:10-140]()

### publish-dev Job

The `publish-dev` job [.github/workflows/ci.yml:142-186]() runs for main branch pushes and publishes to development channels:

Title: publish-dev Job Flow

```mermaid
graph TB
    subgraph "Trigger"
        MAIN["if: github.ref == 'refs/heads/main'"]
    end
    
    subgraph "Dependencies (needs:)"
        BUILD_WIN["frida-windows"]
        BUILD_MAC["frida-macos"]
        BUILD_LIN["frida-linux"]
        ASM_IOS["assemble-ios-assets"]
        ASM_TV["assemble-tvos-assets"]
    end
    
    subgraph "Setup"
        CHECKOUT["actions/checkout@v4"]
        SETUP_ENV["setup-linux-env"]
        INSTALL["apt-get install reprepro<br/>npm install cloudflare-cli"]
    end
    
    subgraph "Package and Publish"
        PKG_IOS["package-ios-assets"]
        PKG_TV["package-tvos-assets"]
        PREP_PY["prepare-python-packages"]
        TEST_PYPI["PyPI publish (TestPyPI)"]
        DEV_DEBS["publish-debs (development)"]
    end
    
    MAIN --> CHECKOUT
    BUILD_WIN --> PREP_PY
    BUILD_MAC --> PREP_PY
    BUILD_LIN --> PREP_PY
    ASM_IOS --> PKG_IOS
    ASM_TV --> PKG_TV
    
    CHECKOUT --> SETUP_ENV
    SETUP_ENV --> INSTALL
    INSTALL --> PKG_IOS
    PKG_IOS --> PKG_TV
    PKG_TV --> PREP_PY
    PREP_PY --> TEST_PYPI
    PREP_PY --> DEV_DEBS
```

The development job skips GitHub Releases, npm publication, and external triggers. It only publishes Python packages to TestPyPI and Debian packages to the development repository at `build.frida.re/dev/`.

Sources: [.github/workflows/ci.yml:142-186]()

## Distribution Channels Summary

| Channel | Trigger | Authentication | Action/Tool | Target URL |
|---------|---------|----------------|-------------|------------|
| GitHub Releases | Git tags | `GITHUB_TOKEN` | `softprops/action-gh-release` | `github.com/frida/frida/releases` |
| PyPI | Git tags | OIDC | `pypa/gh-action-pypi-publish` | `pypi.org/project/frida` |
| TestPyPI | main branch | OIDC | `pypa/gh-action-pypi-publish` | `test.pypi.org/project/frida` |
| npm Registry | Git tags | `NODE_AUTH_TOKEN` | `npm publish` | `npmjs.com/package/frida-gadget-ios` |
| Debian (production) | Git tags | AWS credentials | `publish-debs` + `reprepro` | `build.frida.re/` |
| Debian (development) | main branch | AWS credentials | `publish-debs` + `reprepro` | `build.frida.re/dev/` |

All publishing actions authenticate using GitHub Actions secrets configured in the repository settings. The Debian repositories additionally use Cloudflare credentials for CDN cache purging.

Sources: [.github/workflows/ci.yml:10-186](), [.github/actions/publish-debs/action.yml:1-84]()

## FreeBSD Artifact Generation

FreeBSD builds run on Cirrus CI and generate the same artifact types as other platforms:

```mermaid
graph LR
    subgraph "Cirrus CI FreeBSD"
        SETUP["Install Dependencies<br/>pkg install"]
        CONFIG["Configure Build"]
        COMPILE["make && make install"]
    end
    
    subgraph "FreeBSD Artifacts"
        DEVKITS["DevKits<br/>gum, gumjs, core"]
        BINARIES["Binaries<br/>server, portal, inject, gadget"]
        BINDINGS["Language Bindings<br/>Python wheel, Node.js prebuild"]
    end
    
    SETUP --> CONFIG
    CONFIG --> COMPILE
    COMPILE --> DEVKITS
    COMPILE --> BINARIES
    COMPILE --> BINDINGS
```

FreeBSD artifacts are later packaged by the main GitHub Actions workflow using a script that downloads them from Cirrus CI.

Sources: [.cirrus.yml:1-101](), [.github/workflows/ci.yml:95-96]()