<!-- source: DeepWiki mcp.deepwiki.com · repo frida/frida · page 3 Core Components · fetched 2026-11-16 -->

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

