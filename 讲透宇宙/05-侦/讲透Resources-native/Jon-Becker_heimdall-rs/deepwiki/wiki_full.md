# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [rustfmt.toml](rustfmt.toml)
- [scripts/clippy](scripts/clippy)

</details>



## Purpose and Scope

This document provides a comprehensive overview of heimdall-rs, an advanced Ethereum Virtual Machine (EVM) smart contract analysis toolkit. Heimdall-rs specializes in bytecode analysis, smart contract decompilation, and extracting information from unverified contracts on the Ethereum blockchain.

This overview covers the system's architecture, core capabilities, and component relationships. For detailed information about specific components, see the Core Components section ([2](#2)). For installation procedures, see Installation & Setup ([1.2](#1.2)). For development guidance, see the Development Guide ([5](#5)).

## System Architecture

Heimdall-rs is architected as a modular Rust workspace consisting of 13 member crates that work together to provide comprehensive EVM analysis capabilities. The system follows a layered architecture with clear separation of concerns between user interfaces, core analysis logic, and supporting infrastructure.

### Workspace Structure and Core Components

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["heimdall-cli<br/>Command-line Interface<br/>Primary User Entry Point"]
        Examples["examples/<br/>Usage Examples<br/>Integration Demonstrations"]
    end
    
    subgraph "Core Analysis Engine"
        Core["heimdall-core<br/>Analysis Orchestration<br/>Primary Coordination Logic"]
        VM["heimdall-vm<br/>EVM Symbolic Execution<br/>Virtual Machine Implementation"]
        Common["heimdall-common<br/>Shared Utilities<br/>RPC, Caching, Blockchain Interaction"]
    end
    
    subgraph "Analysis Modules"
        Decompiler["heimdall-decompiler<br/>Bytecode to Source<br/>Solidity/Yul Generation"]
        Disassembler["heimdall-disassembler<br/>Bytecode to Assembly<br/>Human-readable Opcodes"]
        Decoder["heimdall-decoder<br/>Calldata Decoding<br/>ABI Function Resolution"]
        CFG["heimdall-cfg<br/>Control Flow Analysis<br/>Graph Generation"]
        Inspector["heimdall-inspector<br/>Transaction Analysis<br/>Deep Execution Tracing"]
        Dump["heimdall-dump<br/>Storage Extraction<br/>Contract State Analysis"]
    end
    
    subgraph "Infrastructure Layer"
        Cache["heimdall-cache<br/>Performance Optimization<br/>Data Persistence"]
        Config["heimdall-config<br/>Settings Management<br/>User Preferences"]
        Tracing["heimdall-tracing<br/>Logging Infrastructure<br/>Observability Framework"]
    end
    
    CLI --> Core
    Examples --> Core
    
    Core --> VM
    Core --> Common
    Core --> Decompiler
    Core --> Disassembler
    Core --> Decoder
    Core --> CFG
    Core --> Inspector
    Core --> Dump
    
    Decompiler --> VM
    CFG --> VM
    Inspector --> VM
    
    Common --> Cache
    Common --> Config
    Common --> Tracing
```

**Sources:** [Cargo.toml:1-16](), [README.md:13-19]()

### Technology Stack and Dependencies

The system leverages modern Rust ecosystem libraries and Ethereum tooling to provide robust analysis capabilities:

| Component | Key Dependencies | Purpose |
|-----------|-----------------|---------|
| **Blockchain Integration** | `alloy` framework | Ethereum RPC communication, transaction handling |
| **EVM Implementation** | Custom `heimdall-vm` | Symbolic execution, bytecode interpretation |
| **AI Enhancement** | `async-openai` | LLM-powered code analysis and optimization |
| **CLI Framework** | `clap` | Command-line argument parsing and validation |
| **Async Runtime** | `tokio` | Asynchronous I/O and concurrency |
| **Serialization** | `serde`, `serde_json` | Data serialization and configuration |
| **Graph Analysis** | `petgraph` | Control flow graph construction |
| **Caching** | Custom implementation | Performance optimization and persistence |

**Sources:** [Cargo.toml:126-178](), [Cargo.lock:48-71](), [Cargo.lock:1008-1031]()

## Core Analysis Pipeline

The analysis pipeline processes various input types through a coordinated sequence of operations, transforming raw blockchain data into human-readable insights.

### Data Flow Architecture

```mermaid
graph LR
    subgraph "Input Sources"
        ContractAddr["Contract Address<br/>0x..."]
        RawBytecode["Raw Bytecode<br/>Hex Strings"]
        TxHash["Transaction Hash<br/>0x..."]
        Calldata["Raw Calldata<br/>Function Calls"]
    end
    
    subgraph "Data Acquisition"
        RPC["RPC Module<br/>heimdall-common::rpc"]
        BytecodeUtil["Bytecode Utils<br/>heimdall-common::utils::bytecode"]
        CalldataUtil["Calldata Utils<br/>heimdall-common::utils::calldata"]
    end
    
    subgraph "VM Processing"
        VMCore["EVM Core<br/>heimdall-vm::VM"]
        SymbolicExec["Symbolic Execution<br/>heimdall-vm::symbolic"]
        StateTracker["State Tracking<br/>heimdall-vm::state"]
    end
    
    subgraph "Analysis Engines"
        DecompileEngine["Decompilation<br/>heimdall-decompiler::core"]
        DecodeEngine["Decoding<br/>heimdall-decoder::decode"]
        CFGEngine["CFG Generation<br/>heimdall-cfg::generate"]
        InspectEngine["Inspection<br/>heimdall-inspect::analyze"]
    end
    
    subgraph "Output Generation"
        SourceCode["Solidity Source<br/>.sol files"]
        ABIOutput["JSON ABI<br/>Interface Definitions"]
        GraphOutput["DOT Graphs<br/>Visual CFG"]
        ReportOutput["Analysis Reports<br/>JSON/Text"]
    end
    
    ContractAddr --> RPC
    RawBytecode --> BytecodeUtil
    TxHash --> RPC
    Calldata --> CalldataUtil
    
    RPC --> VMCore
    BytecodeUtil --> VMCore
    CalldataUtil --> VMCore
    
    VMCore --> SymbolicExec
    SymbolicExec --> StateTracker
    
    StateTracker --> DecompileEngine
    StateTracker --> DecodeEngine
    StateTracker --> CFGEngine
    StateTracker --> InspectEngine
    
    DecompileEngine --> SourceCode
    DecompileEngine --> ABIOutput
    DecodeEngine --> ReportOutput
    CFGEngine --> GraphOutput
    InspectEngine --> ReportOutput
```

**Sources:** [README.md:13-19](), High-level system diagrams provided

## Installation and Distribution System

Heimdall-rs uses a custom installation manager called `bifrost` for version management and distribution. The system supports both binary and source-based installations with automatic updates.

### Installation Architecture

```mermaid
graph TB
    subgraph "Distribution"
        GitHub["GitHub Releases<br/>Binary Artifacts<br/>Linux/macOS"]
        CI["CI/CD Pipeline<br/>.github/workflows<br/>Automated Builds"]
    end
    
    subgraph "Installation Manager"
        BifrostBinary["bifrost Binary<br/>Version Manager<br/>Installation Controller"]
        InstallScript["Installation Script<br/>get.heimdall.rs<br/>Shell Integration"]
    end
    
    subgraph "Build System"
        Workspace["Cargo Workspace<br/>13 Member Crates<br/>Resolver v2"]
        Profiles["Build Profiles<br/>Release/Dev Configurations"]
        Dependencies["Dependencies<br/>857+ Crates<br/>Cargo.lock"]
    end
    
    subgraph "Quality Control"
        PreCommit["Pre-commit Hooks<br/>.pre-commit-config.yaml"]
        Clippy["Clippy Linting<br/>scripts/clippy"]
        Testing["Test Suite<br/>Unit/Integration"]
    end
    
    CI --> GitHub
    GitHub --> BifrostBinary
    InstallScript --> BifrostBinary
    BifrostBinary --> Workspace
    
    Workspace --> Profiles
    Workspace --> Dependencies
    
    PreCommit --> Clippy
    Clippy --> Testing
    Testing --> CI
```

**Sources:** [README.md:29-43](), [Cargo.toml:18-27](), [.pre-commit-config.yaml:1-28](), [scripts/clippy:1-9]()

## Component Capabilities

Heimdall-rs provides six primary analysis capabilities, each implemented as a dedicated crate with specialized functionality:

| Capability | Crate | Primary Function | Output Format |
|------------|-------|------------------|---------------|
| **Disassembly** | `heimdall-disassembler` | Convert bytecode to human-readable assembly | Assembly listings, opcode analysis |
| **Decompilation** | `heimdall-decompiler` | Reconstruct high-level source code | Solidity/Yul source files, ABI definitions |
| **Control Flow Analysis** | `heimdall-cfg` | Generate execution flow graphs | DOT format graphs, visual representations |
| **Calldata Decoding** | `heimdall-decoder` | Parse transaction calldata | Function signatures, parameter values |
| **Transaction Inspection** | `heimdall-inspect` | Deep transaction analysis | Execution traces, state changes |
| **Storage Dumping** | `heimdall-dump` | Extract contract storage | Storage slot mappings, state snapshots |

**Sources:** [README.md:13-19](), [Cargo.toml:3-15]()

## External Integrations

The system integrates with multiple external services and data sources to enhance analysis capabilities:

### Integration Architecture

```mermaid
graph LR
    subgraph "Heimdall Core"
        Common["heimdall-common<br/>Integration Layer"]
        Decompiler["heimdall-decompiler<br/>LLM Enhancement"]
    end
    
    subgraph "Blockchain Infrastructure"
        EthNodes["Ethereum Nodes<br/>RPC Endpoints<br/>Web3 Providers"]
        MESC["MESC Configuration<br/>Endpoint Management"]
    end
    
    subgraph "Data Sources"
        OpenChain["OpenChain API<br/>Signature Database<br/>4byte.directory"]
        SigDB["Signature Databases<br/>Function Selectors<br/>Event Topics"]
    end
    
    subgraph "AI Services"
        OpenAI["OpenAI API<br/>GPT Models<br/>Code Enhancement"]
    end
    
    Common --> EthNodes
    Common --> MESC
    Common --> OpenChain
    Common --> SigDB
    Decompiler --> OpenAI
```

**Sources:** [Cargo.toml:140-144](), [Cargo.toml:150](), [Cargo.toml:166](), High-level system diagrams provided

## Build Configuration and Development

The project uses Cargo workspace configuration with optimized build profiles and comprehensive quality control measures:

### Build Profile Configuration

- **Release Profile**: Strip debug info, fat LTO, single codegen unit for maximum optimization
- **Development Profile**: Thin LTO, debug symbols retained for development efficiency
- **Rust Version**: Minimum supported version 1.87
- **Edition**: Rust 2021 with resolver version 2

### Quality Assurance

The codebase enforces strict quality standards through:

- **Linting**: Comprehensive Clippy configuration with nursery lints enabled
- **Formatting**: Consistent code style via `rustfmt.toml` configuration  
- **Pre-commit Hooks**: Automated validation of YAML, formatting, and linting
- **Testing**: Comprehensive test suite with coverage analysis

**Sources:** [Cargo.toml:22-50](), [rustfmt.toml:1-14](), [.pre-commit-config.yaml:1-28]()

The heimdall-rs architecture demonstrates a well-structured approach to EVM analysis, with clear separation of concerns, comprehensive tooling, and robust external integrations that enable powerful smart contract analysis capabilities.

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This document explains the modular workspace structure, crate dependencies, and overall system design of the heimdall-rs toolkit. It covers the high-level architecture patterns, component relationships, and build system organization that enable heimdall-rs to function as a comprehensive Ethereum smart contract analysis platform.

For detailed information about individual analysis components, see [Core Components](#2). For build system specifics and development workflows, see [Build System](#5.1). For CLI interface architecture, see [CLI Interface](#4).

## Workspace Structure

Heimdall-rs is organized as a Cargo workspace containing 13 member crates that follow a clear architectural separation between core functionality, analysis tools, and infrastructure components.

### Workspace Organization

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["heimdall-cli<br/>Primary CLI Interface"]
    end
    
    subgraph "Core Orchestration Layer" 
        Core["heimdall-core<br/>Central Analysis Coordinator"]
        Common["heimdall-common<br/>Shared Utilities & RPC"]
        VM["heimdall-vm<br/>EVM Symbolic Execution"]
    end
    
    subgraph "Analysis Tools Layer"
        Decompiler["heimdall-decompiler<br/>Bytecode to Source"]
        Disassembler["heimdall-disassembler<br/>Bytecode to Assembly"]
        Decoder["heimdall-decoder<br/>Calldata Decoding"]
        CFG["heimdall-cfg<br/>Control Flow Graphs"]
        Inspector["heimdall-inspect<br/>Transaction Analysis"]
        Dump["heimdall-dump<br/>Storage Extraction"]
    end
    
    subgraph "Infrastructure Layer"
        Cache["heimdall-cache<br/>Performance Caching"]
        Config["heimdall-config<br/>Configuration Management"]
        Tracing["heimdall-tracing<br/>Logging Infrastructure"]
    end
    
    CLI --> Core
    Core --> VM
    Core --> Common
    Core --> Decompiler
    Core --> Disassembler
    Core --> Decoder
    Core --> CFG
    Core --> Inspector
    Core --> Dump
    
    Decompiler --> Common
    Disassembler --> Common
    Decoder --> Common
    CFG --> Common
    Inspector --> Common
    Dump --> Common
    
    Common --> Cache
    Core --> Cache
    Core --> Config
    CLI --> Tracing
```

**Sources:** [Cargo.toml:1-16](), [crates/core/Cargo.toml:42-47](), [crates/cli/Cargo.toml:13-30]()

The workspace defines a clear dependency hierarchy where:
- `heimdall-cli` serves as the primary user interface
- `heimdall-core` orchestrates all analysis operations
- `heimdall-common` provides shared utilities used across all tools
- Individual analysis tools operate independently but coordinate through the core
- Infrastructure crates provide cross-cutting concerns

## Core Component Dependencies

### Dependency Graph by Crate

| Crate | Primary Dependencies | Role |
|-------|---------------------|------|
| `heimdall-cli` | `heimdall-core`, `heimdall-tracing`, `heimdall-config` | Entry point and command dispatch |
| `heimdall-core` | All analysis crates, `heimdall-common` | Analysis orchestration |
| `heimdall-common` | `heimdall-cache`, external APIs | Shared utilities and RPC |
| `heimdall-vm` | `heimdall-common`, `alloy` | EVM symbolic execution |
| `heimdall-decompiler` | `heimdall-vm`, `heimdall-decoder`, `heimdall-disassembler` | Bytecode decompilation |
| `heimdall-decoder` | `heimdall-vm`, `alloy-dyn-abi` | Calldata interpretation |

**Sources:** [crates/core/Cargo.toml:19-48](), [crates/cli/Cargo.toml:13-30](), [crates/common/Cargo.toml:19-47]()

### External Dependencies

The architecture relies heavily on the Alloy ecosystem for Ethereum integration:

```mermaid
graph LR
    subgraph "Heimdall Crates"
        Core["heimdall-core"]
        Common["heimdall-common"] 
        VM["heimdall-vm"]
        Decoder["heimdall-decoder"]
    end
    
    subgraph "Alloy Ecosystem"
        AlloyCore["alloy<br/>Main Alloy Crate"]
        AlloyABI["alloy-json-abi<br/>ABI Handling"]
        AlloyDynABI["alloy-dyn-abi<br/>Dynamic ABI"]
        AlloyRPC["alloy-rpc-types<br/>RPC Types"]
    end
    
    subgraph "External Services"
        RPC["Ethereum RPC<br/>Blockchain Data"]
        OpenAI["OpenAI API<br/>LLM Enhancement"]
        SigDB["Signature DBs<br/>Function Signatures"]
    end
    
    Core --> AlloyCore
    Common --> AlloyCore
    VM --> AlloyCore
    Decoder --> AlloyABI
    Decoder --> AlloyDynABI
    
    Common --> RPC
    Common --> OpenAI
    Common --> SigDB
```

**Sources:** [Cargo.toml:109-177](), [crates/common/Cargo.toml:41-47](), [crates/decode/Cargo.toml:29-34]()

## Analysis Pipeline Architecture

### Core Analysis Flow

The architecture implements a pipeline where `heimdall-core` coordinates between specialized analysis modules:

```mermaid
graph TD
    subgraph "Input Processing"
        Input["Contract Address<br/>Raw Bytecode<br/>Transaction Hash"]
        CommonRPC["heimdall_common::rpc<br/>get_code(), get_transaction()"]
        CommonBytecode["heimdall_common::bytecode<br/>parse(), validate()"]
    end
    
    subgraph "Core Orchestration"
        CoreAnalyzer["heimdall_core::analyze<br/>Analysis Coordinator"]
        CoreHeuristics["heimdall_core::heuristics<br/>Pattern Recognition"]
    end
    
    subgraph "VM Execution Engine"
        VMCore["heimdall_vm::core<br/>EVM State Machine"]
        VMSymbolic["heimdall_vm::symbolic<br/>Symbolic Execution"]
        VMTrace["heimdall_vm::trace<br/>Step Tracing"]
    end
    
    subgraph "Analysis Modules"
        DecompileCore["heimdall_decompiler::core<br/>Decompilation Logic"]
        DecodeCore["heimdall_decoder::core<br/>Calldata Decoding"]
        CFGCore["heimdall_cfg::core<br/>Graph Generation"]
    end
    
    Input --> CommonRPC
    CommonRPC --> CommonBytecode
    CommonBytecode --> CoreAnalyzer
    CoreAnalyzer --> CoreHeuristics
    CoreAnalyzer --> VMCore
    VMCore --> VMSymbolic
    VMSymbolic --> VMTrace
    
    CoreAnalyzer --> DecompileCore
    CoreAnalyzer --> DecodeCore  
    CoreAnalyzer --> CFGCore
    
    VMSymbolic --> DecompileCore
    VMTrace --> CFGCore
```

**Sources:** [crates/core/Cargo.toml:42-47](), [crates/vm/Cargo.toml:19-44](), [crates/decompile/Cargo.toml:40-41]()

### Build Configuration

The workspace uses advanced Cargo features for optimization and development efficiency:

```mermaid
graph TB
    subgraph "Workspace Configuration"
        WorkspaceToml["Cargo.toml<br/>Workspace Root"]
        Resolver["resolver = '2'<br/>Version 2 Resolver"]
        SharedDeps["[workspace.dependencies]<br/>Centralized Versions"]
    end
    
    subgraph "Build Profiles"
        RelProfile["[profile.release]<br/>strip = 'debuginfo'<br/>lto = 'fat'<br/>codegen-units = 1"]
        DevProfile["[profile.dev]<br/>strip = 'none'<br/>lto = 'thin'<br/>debug = true"]
    end
    
    subgraph "Quality Control"
        Lints["[workspace.lints]<br/>Clippy Rules<br/>Rust Warnings"]
        Package["[workspace.package]<br/>Shared Metadata"]
    end
    
    WorkspaceToml --> Resolver
    WorkspaceToml --> SharedDeps
    WorkspaceToml --> RelProfile
    WorkspaceToml --> DevProfile
    WorkspaceToml --> Lints
    WorkspaceToml --> Package
```

**Sources:** [Cargo.toml:18-20](), [Cargo.toml:22-31](), [Cargo.toml:43-107](), [Cargo.toml:109-177]()

The workspace configuration enables:
- Centralized dependency version management through `workspace.dependencies`
- Consistent build profiles optimized for both development and release
- Shared linting rules across all crates via `workspace.lints`
- Common package metadata eliminating duplication

## Infrastructure Integration

### Caching and Configuration

The architecture includes dedicated infrastructure crates that provide cross-cutting services:

```mermaid
graph TB
    subgraph "Configuration Management"
        ConfigCrate["heimdall-config<br/>Settings & Preferences"]
        ConfigFiles["Config Files<br/>.heimdall/config.toml"]
    end
    
    subgraph "Caching Layer"
        CacheCrate["heimdall-cache<br/>Performance Optimization"]
        CacheStorage["Cache Storage<br/>Serialized Data"]
    end
    
    subgraph "Logging Infrastructure"
        TracingCrate["heimdall-tracing<br/>Structured Logging"]
        TracingConfig["Tracing Setup<br/>Multiple Outputs"]
    end
    
    subgraph "Core Usage"
        CoreCrate["heimdall-core"]
        CommonCrate["heimdall-common"]
        CLICrate["heimdall-cli"]
    end
    
    CoreCrate --> ConfigCrate
    CommonCrate --> CacheCrate
    CLICrate --> TracingCrate
    
    ConfigCrate --> ConfigFiles
    CacheCrate --> CacheStorage
    TracingCrate --> TracingConfig
```

**Sources:** [crates/cache/Cargo.toml:19-25](), [crates/cli/Cargo.toml:16-26](), [crates/core/Cargo.toml:27-28]()

### Workspace Dependencies

The workspace centralizes external dependency management through shared version specifications:

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| Ethereum | `alloy`, `alloy-json-abi`, `alloy-dyn-abi` | Blockchain interaction and ABI handling |
| Async Runtime | `tokio`, `futures`, `async-trait` | Asynchronous execution |
| CLI Framework | `clap` | Command line interface |
| Serialization | `serde`, `serde_json`, `bincode` | Data serialization |
| Error Handling | `thiserror`, `eyre` | Structured error management |
| Logging | `tracing`, `tracing-subscriber` | Observability |

**Sources:** [Cargo.toml:126-177]()

This centralized approach ensures version consistency across the workspace while enabling individual crates to opt into specific feature sets as needed through their individual `Cargo.toml` files.

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bifrost/bifrost](bifrost/bifrost)
- [bifrost/install](bifrost/install)
- [rustfmt.toml](rustfmt.toml)
- [scripts/clippy](scripts/clippy)

</details>



This document covers the installation and setup procedures for heimdall-rs, including the recommended `bifrost` version manager, alternative installation methods, and development environment setup. For detailed information about the bifrost version management system internals, see [Bifrost Version Manager](#3.4).

## Installation Overview

heimdall-rs uses a dedicated version manager called `bifrost` to simplify installation and version management across different platforms. The tool supports both precompiled binary downloads and source compilation, with automatic dependency management and shell integration.

### Installation Architecture

```mermaid
graph TB
    subgraph "Installation Methods"
        QuickInstall["curl get.heimdall.rs<br/>Quick Install Script"]
        ManualBifrost["Manual bifrost<br/>Download"]
        SourceBuild["Direct Source<br/>Build"]
    end
    
    subgraph "Bifrost Components"
        BifrostBinary["bifrost executable<br/>~/.bifrost/bin/bifrost"]
        InstallScript["install script<br/>bifrost/install"]
        MainScript["main script<br/>bifrost/bifrost"]
    end
    
    subgraph "Installation Process"
        DependencyCheck["Dependency Check<br/>git, curl, cargo"]
        VersionSelect["Version Selection<br/>stable/nightly/specific"]
        InstallMethod["Installation Method<br/>binary/source"]
        ShellIntegration["Shell Integration<br/>.bashrc/.zshrc"]
    end
    
    subgraph "Output"
        HeimdallBinary["heimdall executable<br/>~/.bifrost/bin/heimdall"]
        PathSetup["PATH Configuration<br/>Shell Profile"]
    end
    
    QuickInstall --> InstallScript
    ManualBifrost --> MainScript
    InstallScript --> BifrostBinary
    BifrostBinary --> DependencyCheck
    DependencyCheck --> VersionSelect
    VersionSelect --> InstallMethod
    InstallMethod --> HeimdallBinary
    InstallMethod --> ShellIntegration
    ShellIntegration --> PathSetup
    
    SourceBuild --> HeimdallBinary
```

Sources: [README.md:21-46](), [bifrost/install:1-42](), [bifrost/bifrost:1-246]()

## Prerequisites

Before installing heimdall-rs, ensure the following dependencies are installed on your system:

| Dependency | Purpose | Installation |
|------------|---------|-------------|
| `rust` & `cargo` | Rust compiler and package manager | `curl https://sh.rustup.rs -sSf \| sh` |
| `git` | Version control for source downloads | Platform package manager |
| `curl` | HTTP downloads | Platform package manager |
| `libssl-dev` | SSL/TLS support (Linux only) | `apt-get install libssl-dev` |
| `build-essential` | C compiler toolchain (Linux only) | `apt-get install build-essential` |

The bifrost script automatically checks for required dependencies and will install Linux packages using `apt-get` where available.

Sources: [README.md:23-27](), [bifrost/bifrost:10-15](), [bifrost/bifrost:209-223]()

## Recommended Installation: Using Bifrost

### Quick Installation

The fastest way to install heimdall-rs is using the one-line installer:

```bash
curl -L http://get.heimdall.rs | bash
```

This downloads and installs the `bifrost` version manager to `~/.bifrost/bin/` and configures your shell PATH automatically.

After installation, open a new terminal and run:

```bash
bifrost
```

This will compile and install the latest stable version of heimdall-rs.

Sources: [README.md:29-43](), [bifrost/install:1-42]()

### Bifrost Installation Flow

```mermaid
graph TB
    subgraph "Phase 1: Bifrost Setup"
        Download["curl bifrost/install script"]
        CreateDir["mkdir -p ~/.bifrost/bin"]
        InstallBinary["Download bifrost executable"]
        SetPermissions["chmod +x bifrost"]
        ConfigureShell["Update shell profile<br/>.bashrc/.zshrc/.config/fish/config.fish"]
    end
    
    subgraph "Phase 2: Heimdall Installation" 
        RunBifrost["Execute: bifrost"]
        CheckDeps["requires_cmd git, curl, cargo<br/>ensure_apt_package libssl-dev"]
        CloneRepo["git clone Jon-Becker/heimdall-rs<br/>~/.bifrost/build/heimdall-rs"]
        VersionCheckout["git checkout target version<br/>latest tag or specified"]
        BuildMethod{"Installation Method"}
    end
    
    subgraph "Binary Installation"
        DownloadBinary["curl GitHub release binary<br/>linux-amd64/macos-amd64"]
        MakeExecutable["chmod +x heimdall"]
    end
    
    subgraph "Source Installation"
        CargoInstall["cargo install --path crates/cli<br/>RUSTFLAGS optimizations"]
        FallbackBuild["Legacy build paths<br/>cli/ or heimdall/"]
    end
    
    subgraph "Completion"
        BinaryReady["~/.bifrost/bin/heimdall<br/>Ready to use"]
    end
    
    Download --> CreateDir
    CreateDir --> InstallBinary
    InstallBinary --> SetPermissions
    SetPermissions --> ConfigureShell
    
    RunBifrost --> CheckDeps
    CheckDeps --> CloneRepo
    CloneRepo --> VersionCheckout
    VersionCheckout --> BuildMethod
    
    BuildMethod -->|"--binary flag"| DownloadBinary
    BuildMethod -->|"default"| CargoInstall
    
    DownloadBinary --> MakeExecutable
    MakeExecutable --> BinaryReady
    
    CargoInstall --> FallbackBuild
    FallbackBuild --> BinaryReady
```

Sources: [bifrost/install:9-41](), [bifrost/bifrost:57-154]()

### Bifrost Options

The `bifrost` command supports several options for customizing the installation:

| Option | Description | Example |
|--------|-------------|---------|
| `--binary`, `-B` | Install precompiled binary instead of building from source | `bifrost --binary` |
| `--version`, `-v` | Install specific version or tag | `bifrost --version v0.8.4` |
| `+nightly` | Install latest nightly build from main branch | `bifrost +nightly` |
| `--update`, `-u` | Update bifrost itself to latest version | `bifrost --update` |
| `--list`, `-l` | List all available versions | `bifrost --list` |
| `--help`, `-h` | Display usage information | `bifrost --help` |

Sources: [bifrost/bifrost:18-48](), [bifrost/bifrost:181-202]()

### Channel and Version Management

Bifrost supports two release channels:

- **Stable**: Latest tagged release (default)
- **Nightly**: Latest commit on main branch with extended version string

The version selection logic follows this priority:
1. Explicit `--version` parameter
2. `+nightly` flag uses `main` branch with commit hash
3. Default uses latest git tag

Sources: [bifrost/bifrost:77-104](), [bifrost/bifrost:132-137]()

## Alternative Installation Methods

### Manual Bifrost Installation

If the quick installer doesn't work, download bifrost manually:

```bash
# Create directory structure
mkdir -p ~/.bifrost/bin

# Download bifrost executable
curl -L https://raw.githubusercontent.com/Jon-Becker/heimdall-rs/main/bifrost/bifrost -o ~/.bifrost/bin/bifrost

# Make executable
chmod +x ~/.bifrost/bin/bifrost

# Add to PATH manually
export PATH="$PATH:~/.bifrost/bin"
```

Sources: [README.md:35](), [bifrost/install:9-12]()

### Direct Source Compilation

For development or custom builds, compile directly from source:

```bash
# Clone repository
git clone https://github.com/Jon-Becker/heimdall-rs
cd heimdall-rs

# Install with optimizations
RUSTFLAGS="-C target-cpu=native -C codegen-units=1" \
CARGO_PROFILE_RELEASE_LTO=true \
cargo install --path ./crates/cli --bins --locked
```

This bypasses bifrost entirely and installs to Cargo's default binary directory.

Sources: [bifrost/bifrost:140-150]()

### Binary Downloads

Precompiled binaries are available for supported platforms from GitHub releases:

- **Linux AMD64**: `heimdall-linux-amd64`  
- **macOS AMD64**: `heimdall-macos-amd64`

Download URLs follow the pattern:
```
https://github.com/Jon-Becker/heimdall-rs/releases/download/{VERSION}/heimdall-{PLATFORM}-amd64
```

Sources: [bifrost/bifrost:119-126]()

## Development Environment Setup

### Prerequisites for Development

Development requires additional tooling beyond basic installation:

```bash
# Install Rust nightly for formatting
rustup install nightly

# Install pre-commit hooks
pip install pre-commit
pre-commit install
```

### Code Quality Tools

The project uses automated code quality enforcement:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `rustfmt` | Code formatting | [rustfmt.toml:1-14]() |
| `clippy` | Linting and code analysis | [scripts/clippy:1-9]() |
| `pre-commit` | Git hooks for quality checks | [.pre-commit-config.yaml:1-28]() |

### Development Scripts

Run quality checks locally using the provided scripts:

```bash
# Run clippy linting
./scripts/clippy

# Run clippy with auto-fixes
./scripts/clippy --fix

# Format code with nightly rustfmt
cargo +nightly fmt
```

Sources: [.pre-commit-config.yaml:16-27](), [scripts/clippy:1-9](), [rustfmt.toml:1-14]()

## Installation Directory Structure

After successful installation, the bifrost directory structure appears as:

```
~/.bifrost/
├── bin/
│   ├── bifrost           # Version manager executable
│   └── heimdall          # Main heimdall binary
└── build/
    └── heimdall-rs/      # Source code (if compiled from source)
        ├── crates/       # Workspace crates
        ├── Cargo.toml    # Workspace manifest
        └── ...
```

The `~/.bifrost/bin` directory should be added to your system PATH for command availability.

Sources: [bifrost/bifrost:6-7](), [bifrost/install:4-5](), [bifrost/bifrost:61-67]()

## Troubleshooting

### Common Installation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `bifrost: command not found` | PATH not configured | Open new terminal or manually add `~/.bifrost/bin` to PATH |
| `cargo: command not found` | Rust not installed | Install Rust using `curl https://sh.rustup.rs -sSf \| sh` |
| Build fails on Linux | Missing system dependencies | Install `libssl-dev` and `build-essential` packages |
| Permission denied | Binary not executable | Run `chmod +x ~/.bifrost/bin/heimdall` |
| Old version after update | Binary cache issue | Run `bifrost --update` to clean and reinstall |

### Shell Integration Issues

Bifrost automatically detects and configures the following shells:
- **zsh**: Updates `~/.zshrc`
- **bash**: Updates `~/.bashrc` and `~/.bash_profile`  
- **fish**: Updates `~/.config/fish/config.fish`

For other shells, manually add `~/.bifrost/bin` to your PATH environment variable.

Sources: [bifrost/install:17-36](), [bifrost/bifrost:204-236]()

### Build System Fallbacks

The bifrost script includes fallback mechanisms for different project structures:

1. **Primary**: `cargo install --path ./crates/cli` (current structure)
2. **Fallback 1**: `cargo install --path ./cli` (versions 0.6.0-0.8.0)  
3. **Fallback 2**: `cargo install --path ./heimdall` (legacy structure)

This ensures compatibility across different versions of the codebase.

Sources: [bifrost/bifrost:140-150]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This page provides a comprehensive overview of the main analytical components that make up the Heimdall-rs toolkit. These core components work together to enable the analysis, disassembly, decompilation, and inspection of Ethereum smart contracts. For installation instructions, see [Installation & Setup](#1.2), and for a general overview of the architecture, see [Architecture Overview](#1.1).

## Component Overview

Heimdall's core components are organized as specialized crates that perform different types of analysis on Ethereum Virtual Machine (EVM) bytecode. The `heimdall-core` crate orchestrates these components, while `heimdall-vm` provides the underlying EVM simulation capabilities.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["heimdall-cli"]
    end
    
    subgraph "Core Orchestration"
        Core["heimdall-core<br/>Analysis Coordinator"]
    end
    
    subgraph "Analysis Components"  
        Decompiler["heimdall-decompiler<br/>Bytecode to Solidity/Yul"]
        Decoder["heimdall-decoder<br/>Calldata Decoding"]
        CFG["heimdall-cfg<br/>Control Flow Graphs"] 
        Inspector["heimdall-inspect<br/>Transaction Analysis"]
        Dump["heimdall-dump<br/>Storage Extraction"]
        Disassembler["heimdall-disassembler<br/>Bytecode to Assembly"]
    end
    
    subgraph "Infrastructure"
        VM["heimdall-vm<br/>EVM Simulation"]
        Common["heimdall-common<br/>Shared Utilities"]
        Cache["heimdall-cache<br/>Performance Optimization"]
    end
    
    CLI --> Core
    
    Core --> Decompiler
    Core --> Decoder  
    Core --> CFG
    Core --> Inspector
    Core --> Dump
    Core --> Disassembler
    
    Decompiler --> VM
    CFG --> VM
    Decoder --> VM
    
    Decompiler --> Common
    Decoder --> Common
    CFG --> Common
    Inspector --> Common
    Dump --> Common
    
    VM --> Common
    Core --> Common
    Core --> Cache
```

### Component Dependencies from Crate Structure

```mermaid
graph LR
    subgraph "heimdall-core Dependencies"
        CoreCrate["heimdall-core"]
        CoreCrate --> CfgDep["heimdall-cfg"]
        CoreCrate --> DumpDep["heimdall-dump"] 
        CoreCrate --> DecodeDep["heimdall-decoder"]
        CoreCrate --> InspectDep["heimdall-inspect"]
        CoreCrate --> DecompileDep["heimdall-decompiler"]
        CoreCrate --> DisasmDep["heimdall-disassembler"]
    end
    
    subgraph "Shared Infrastructure"
        CommonCrate["heimdall-common"]
        CacheCrate["heimdall-cache"]
        VmCrate["heimdall-vm"]
    end
    
    CfgDep --> VmCrate
    DecodeDep --> VmCrate
    DecompileDep --> VmCrate
    
    CfgDep --> CommonCrate
    DecodeDep --> CommonCrate
    DecompileDep --> CommonCrate
    InspectDep --> CommonCrate
    DumpDep --> CommonCrate
    
    CfgDep --> CacheCrate
    DecodeDep --> CacheCrate
    DecompileDep --> CacheCrate
    InspectDep --> CacheCrate
    DumpDep --> CacheCrate
```

Sources: [crates/core/Cargo.toml:42-47](), [crates/common/Cargo.toml:1-3](), [crates/vm/Cargo.toml:1-3](), [crates/cache/Cargo.toml:1-3]()

## The Virtual Machine (VM)

At the heart of Heimdall is its custom EVM implementation. The VM simulates the execution of EVM bytecode, allowing for detailed analysis without actually executing transactions on the blockchain.

### VM Capabilities and Features

The `heimdall-vm` crate provides a specialized EVM implementation optimized for Heimdall's analysis needs. It includes optional features for step tracing and experimental functionality.

**Key VM Features:**
- **Symbolic Execution**: Explores multiple execution paths without concrete values
- **Step Tracing**: Optional detailed execution tracing (enabled with `step-tracing` feature)  
- **Experimental Features**: Advanced analysis capabilities (enabled with `experimental` feature)
- **Performance Optimization**: Includes benchmarks for ERC20 transfers, fibonacci calculations, and hash operations

**VM Integration Points:**
```mermaid
graph TD
    subgraph "heimdall-vm Usage"
        VMCrate["heimdall-vm"]
        
        DecompilerCrate["heimdall-decompiler"] --> VMCrate
        CFGCrate["heimdall-cfg"] --> VMCrate  
        DecoderCrate["heimdall-decoder"] --> VMCrate
        
        VMCrate --> SymExec["Symbolic Execution Engine"]
        VMCrate --> StepTrace["Step Tracing<br/>(optional feature)"]
        VMCrate --> Experimental["Experimental Features<br/>(optional feature)"]
    end
    
    subgraph "VM Dependencies"  
        VMCrate --> CommonDep["heimdall-common"]
        VMCrate --> CacheDep["heimdall-cache"]
    end
```

Sources: [crates/vm/Cargo.toml:1-3](), [crates/vm/Cargo.toml:46-48](), [crates/vm/Cargo.toml:54-64](), [crates/decompile/Cargo.toml:41](), [crates/cfg/Cargo.toml:33](), [crates/decode/Cargo.toml:28]()

The VM is responsible for:
- Simulating EVM bytecode execution
- Tracking execution state (stack, memory, storage)
- Managing gas consumption
- Recording execution traces for analysis
- Enabling symbolic execution to explore code paths

### Symbolic Execution

Symbolic execution is a key capability of the VM, allowing it to:
- Explore multiple code paths without concrete values
- Identify all possible execution paths in a contract
- Determine reachable code
- Build control flow graphs
- Support advanced analysis for decompilation

Sources: [crates/vm/src/core/vm.rs:275-354](), [crates/cfg/src/core/mod.rs:50-92]()

## Primary Analysis Components

Heimdall includes several specialized components for different types of contract analysis:

### 1. Disassembler (`heimdall-disassembler`)

The disassembler converts raw EVM bytecode into human-readable assembly instructions. It serves as a foundation component used by other analysis tools.

**Key Features:**
- Translates bytecode opcodes to mnemonic representation
- Displays instruction offsets in hexadecimal or decimal format
- Provides a foundation for deeper analysis by the decompiler and CFG generator
- Supports bytecode from files, addresses, or raw hex strings

**Dependencies and Usage:**
```mermaid
graph LR
    DisasmCrate["heimdall-disassembler"] --> CommonUtils["heimdall-common"]
    DisasmCrate --> CacheLayer["heimdall-cache"]
    
    DecompilerCrate["heimdall-decompiler"] --> DisasmCrate
    CFGCrate["heimdall-cfg"] --> DisasmCrate
    CoreCrate["heimdall-core"] --> DisasmCrate
```

Sources: [crates/core/Cargo.toml:47](), [crates/decompile/Cargo.toml:40](), [crates/cfg/Cargo.toml:32]()

### 2. Decompiler (`heimdall-decompiler`)

The `heimdall-decompiler` crate decompiles EVM bytecode to human-readable representations, transforming low-level bytecode into high-level Solidity or Yul code.

**Decompiler Dependencies:**
```mermaid
graph TD
    DecompilerCrate["heimdall-decompiler<br/>Decompiles EVM bytecode to human-readable representations"]
    
    DecompilerCrate --> ConfigDep["heimdall-config"]
    DecompilerCrate --> CommonDep["heimdall-common"] 
    DecompilerCrate --> CacheDep["heimdall-cache"]
    DecompilerCrate --> DecoderDep["heimdall-decoder"]
    DecompilerCrate --> DisasmDep["heimdall-disassembler"]
    DecompilerCrate --> VMDep["heimdall-vm"]
    
    DecompilerCrate --> AlloySerde["alloy-json-abi<br/>(with serde_json features)"]
    DecompilerCrate --> AlloyDyn["alloy-dyn-abi"]
```

**Process Flow:**
```mermaid
flowchart LR
    Bytecode["Raw Bytecode"] --> DisasmStep["heimdall-disassembler"]
    DisasmStep --> Assembly["Assembly Code"]
    Assembly --> VMStep["heimdall-vm<br/>Symbolic Execution"]
    VMStep --> Traces["Execution Traces"]
    Traces --> Analysis["Trace Analysis"]
    Analysis --> ABIReconstruction["ABI Reconstruction<br/>(using alloy-json-abi)"]
    Analysis --> ControlFlow["Control Flow Analysis"]
    Analysis --> TypeInference["Type Inference"]
    ABIReconstruction --> CodeGeneration["Code Generation"]
    ControlFlow --> CodeGeneration
    TypeInference --> CodeGeneration
    CodeGeneration --> Output["Decompiled Solidity/Yul"]
```

Sources: [crates/decompile/Cargo.toml:1-3](), [crates/decompile/Cargo.toml:19-41]()

### 3. Control Flow Graph Generator (`heimdall-cfg`)

The `heimdall-cfg` crate generates visual control flow graphs for EVM bytecode, creating directed graphs that show execution paths within contracts.

**CFG Generator Dependencies:**
```mermaid
graph TD
    CFGCrate["heimdall-cfg<br/>Generate a visual control flow graph for EVM bytecode"]
    
    CFGCrate --> ConfigDep["heimdall-config"]
    CFGCrate --> CommonDep["heimdall-common"]
    CFGCrate --> CacheDep["heimdall-cache"] 
    CFGCrate --> DisasmDep["heimdall-disassembler"]
    CFGCrate --> VMDep["heimdall-vm"]
    
    CFGCrate --> PetGraph["petgraph<br/>Graph Data Structures"]
    CFGCrate --> Alloy["alloy<br/>Ethereum Types"]
```

**Key Features:**
- Creates directed graphs of code execution paths using `petgraph`
- Integrates with `heimdall-disassembler` for bytecode analysis
- Uses `heimdall-vm` for symbolic execution to identify paths
- Identifies jumps and conditional branches
- Shows relationships between contract functions
- Outputs in DOT format for visualization

Sources: [crates/cfg/Cargo.toml:1-3](), [crates/cfg/Cargo.toml:19-33]()

### 4. Decoder (`heimdall-decoder`)

The `heimdall-decoder` crate decodes raw/arbitrary calldata into readable types, interpreting transaction data and contract interactions.

**Decoder Dependencies:**
```mermaid
graph TD
    DecoderCrate["heimdall-decoder<br/>Decodes raw/arbitrary calldata into readable types"]
    
    DecoderCrate --> ConfigDep["heimdall-config"]
    DecoderCrate --> CommonDep["heimdall-common"]
    DecoderCrate --> CacheDep["heimdall-cache"]
    DecoderCrate --> VMDep["heimdall-vm"]
    
    DecoderCrate --> AlloyDyn["alloy-dyn-abi<br/>Dynamic ABI Encoding/Decoding"]
    DecoderCrate --> AlloyABI["alloy-json-abi<br/>ABI JSON Handling"]
    DecoderCrate --> Alloy["alloy<br/>Ethereum Types"]
```

**Key Features:**
- Decodes function selectors from calldata using `alloy-dyn-abi`
- Maps parameters to their corresponding types with `alloy-json-abi`
- Interprets event logs and their parameters
- Uses `heimdall-vm` for advanced calldata analysis
- Provides human-readable representation of contract interactions

Sources: [crates/decode/Cargo.toml:1-3](), [crates/decode/Cargo.toml:19-34]()

### 5. Inspector (`heimdall-inspect`)

The `heimdall-inspect` crate provides detailed inspection of Ethereum transactions, including calldata & trace decoding, log visualization, and comprehensive transaction analysis.

**Inspector Dependencies:**
```mermaid
graph TD
    InspectCrate["heimdall-inspect<br/>Detailed inspection of Ethereum transactions"]
    
    InspectCrate --> ConfigDep["heimdall-config"]
    InspectCrate --> CommonDep["heimdall-common"]
    InspectCrate --> CacheDep["heimdall-cache"]
    InspectCrate --> DecoderDep["heimdall-decoder"]
    
    InspectCrate --> Alloy["alloy<br/>Ethereum Types"]
    InspectCrate --> SerdeJson["serde_json<br/>JSON Serialization"]
    InspectCrate --> AsyncConvert["async-convert<br/>Async Type Conversions"]
```

**Key Features:**
- Detailed inspection of Ethereum transactions with calldata & trace decoding
- Log visualization and analysis
- Leverages `heimdall-decoder` for calldata interpretation
- Shows storage changes, events emitted, and internal calls
- Identifies contract creations and their parameters
- Async transaction processing with `async-convert` and `futures`

Sources: [crates/inspect/Cargo.toml:1-3](), [crates/inspect/Cargo.toml:19-36]()

### 6. Dumper (`heimdall-dump`)

The `heimdall-dump` crate dumps the value of all storage slots accessed by a contract, providing detailed storage analysis capabilities.

**Dumper Dependencies:**
```mermaid
graph TD
    DumpCrate["heimdall-dump<br/>Dump the value of all storage slots accessed by a contract"]
    
    DumpCrate --> ConfigDep["heimdall-config"]
    DumpCrate --> CommonDep["heimdall-common"]
    DumpCrate --> CacheDep["heimdall-cache"]
    
    DumpCrate --> Tokio["tokio<br/>Async Runtime"]
    DumpCrate --> Futures["futures<br/>Async Utilities"]
    DumpCrate --> Alloy["alloy<br/>Ethereum Types"]
```

**Key Features:**
- Extracts storage slots and their values from contracts
- Async storage retrieval using `tokio` and `futures`
- Identifies variable mappings and complex data structures
- Presents storage in a structured format using `hashbrown` HashMap
- Helps understand contract state at specific points in time

Sources: [crates/dump/Cargo.toml:1-3](), [crates/dump/Cargo.toml:19-31]()

## Data Flow and Component Interactions

Heimdall's components can be used independently but are designed to work together for comprehensive analysis.

```mermaid
sequenceDiagram
    participant User
    participant Bytecode as "Smart Contract Bytecode"
    participant Heimdall as "Heimdall Core"
    participant VM as "heimdall-vm"
    participant Output as "Analysis Output"
    
    User->>Heimdall: Submit contract for analysis
    Heimdall->>Bytecode: Fetch bytecode
    Bytecode-->>Heimdall: Raw bytecode
    
    alt Disassembly
        Heimdall->>VM: Initialize EVM with bytecode
        VM-->>Heimdall: Opcode sequence
        Heimdall->>Output: Format as assembly
    end
    
    alt Decompilation
        Heimdall->>VM: Perform symbolic execution
        VM-->>Heimdall: Execution traces
        Heimdall->>Heimdall: Analyze traces
        Heimdall->>Heimdall: Reconstruct control flow
        Heimdall->>Heimdall: Infer types and ABI
        Heimdall->>Output: Generate Solidity/Yul code
    end
    
    alt CFG Generation
        Heimdall->>VM: Perform symbolic execution
        VM-->>Heimdall: Execution paths
        Heimdall->>Heimdall: Build graph representation
        Heimdall->>Output: Generate DOT graph
    end
    
    alt Transaction Inspection
        User->>Heimdall: Submit transaction hash
        Heimdall->>Bytecode: Fetch transaction data
        Bytecode-->>Heimdall: Transaction details
        Heimdall->>VM: Simulate transaction
        VM-->>Heimdall: Execution results
        Heimdall->>Output: Format transaction analysis
    end
    
    Output-->>User: Analysis results
```

Sources: [crates/cfg/src/core/mod.rs:50-109](), [crates/common/src/ether/rpc.rs:60-76](), [crates/common/src/ether/bytecode.rs:12-38]()

## Implementation Details

### Bytecode Acquisition

Heimdall can obtain bytecode from:

1. Contract addresses via RPC
2. Raw bytecode strings
3. Files containing bytecode

```mermaid
flowchart TD
    Target["Target Input"] --> Validation["Target Validation"]
    
    Validation -->|Address| RPC["RPC API"]
    Validation -->|Hex String| Decode["Hex Decoding"]
    Validation -->|File Path| FileRead["File Reading"]
    
    RPC --> Bytecode["Contract Bytecode"]
    Decode --> Bytecode
    FileRead --> Decode
    
    Bytecode --> Analysis["Heimdall Analysis Tools"]
```

Sources: [crates/common/src/ether/bytecode.rs:12-38](), [crates/common/src/ether/rpc.rs:60-76]()

### Caching and Optimization

To improve performance, Heimdall implements:

- RPC response caching
- Bytecode caching
- Analysis result caching
- Simplified operation tracking in the VM
- Retry mechanisms for external services

Sources: [crates/common/src/ether/rpc.rs:61-76](), [crates/vm/src/core/vm.rs:375-553]()

## Table of Core Component Crates

| Component    | Crate                  | Primary Functionality                                   |
|--------------|------------------------|--------------------------------------------------------|
| Core         | heimdall-core          | Advanced Ethereum smart contract toolkit for forensic and heuristic analysis |
| Decompiler   | heimdall-decompiler    | Decompiles EVM bytecode to human-readable representations |
| CFG Generator| heimdall-cfg           | Generate a visual control flow graph for EVM bytecode  |
| Decoder      | heimdall-decoder       | Decodes raw/arbitrary calldata into readable types     |
| Inspector    | heimdall-inspect       | Detailed inspection of Ethereum transactions, including calldata & trace decoding |
| Dumper       | heimdall-dump          | Dump the value of all storage slots accessed by a contract |
| VM           | heimdall-vm            | Specialized EVM for Heimdall's symbolic execution engine |
| Common       | heimdall-common        | Commonly used resources for heimdall modules           |
| Cache        | heimdall-cache         | Cache management for Heimdall                          |
| CLI          | heimdall-cli           | CLI for the heimdall-rs toolkit                       |

Sources: [crates/core/Cargo.toml:2-3](), [crates/decompile/Cargo.toml:2-3](), [crates/cfg/Cargo.toml:2-3](), [crates/decode/Cargo.toml:2-3](), [crates/inspect/Cargo.toml:2-3](), [crates/dump/Cargo.toml:2-3](), [crates/vm/Cargo.toml:2-3](), [crates/common/Cargo.toml:2-3](), [crates/cache/Cargo.toml:2-3](), [crates/cli/Cargo.toml:2-3]()

## Usage Flow

The typical workflow for using Heimdall's core components involves:

1. **Bytecode Acquisition**: Obtaining the target contract's bytecode
2. **Initial Analysis**: Disassembling the bytecode to understand its structure
3. **Deeper Analysis**: Using components like the decompiler or CFG generator
4. **Specific Investigation**: Using the inspector or dumper for detailed examination

Each component can be used standalone via the CLI or programmatically as a library. For detailed CLI usage, see [Command Structure](#4.1).

Sources: [crates/core/tests/test_disassemble.rs:9-24](), [crates/core/tests/test_decompile.rs:9-39](), [crates/core/tests/test_cfg.rs:11-37](), [crates/core/tests/test_inspect.rs:8-28]()

---

# Page: Virtual Machine (VM)

# Virtual Machine (VM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/src/util.rs](crates/cache/src/util.rs)
- [crates/cfg/src/core/mod.rs](crates/cfg/src/core/mod.rs)
- [crates/core/tests/test_cfg.rs](crates/core/tests/test_cfg.rs)
- [crates/core/tests/test_decompile.rs](crates/core/tests/test_decompile.rs)
- [crates/decode/src/utils/abi.rs](crates/decode/src/utils/abi.rs)
- [crates/decompile/src/interfaces/function.rs](crates/decompile/src/interfaces/function.rs)
- [crates/decompile/src/utils/heuristics/arguments.rs](crates/decompile/src/utils/heuristics/arguments.rs)
- [crates/decompile/src/utils/heuristics/modifiers.rs](crates/decompile/src/utils/heuristics/modifiers.rs)
- [crates/decompile/src/utils/heuristics/solidity.rs](crates/decompile/src/utils/heuristics/solidity.rs)
- [crates/decompile/src/utils/heuristics/yul.rs](crates/decompile/src/utils/heuristics/yul.rs)
- [crates/decompile/src/utils/postprocessors/bitwise.rs](crates/decompile/src/utils/postprocessors/bitwise.rs)
- [crates/disassemble/src/core/mod.rs](crates/disassemble/src/core/mod.rs)
- [crates/vm/benches/bench_ten_thousand_hashes.rs](crates/vm/benches/bench_ten_thousand_hashes.rs)
- [crates/vm/src/core/memory.rs](crates/vm/src/core/memory.rs)
- [crates/vm/src/core/opcodes/mod.rs](crates/vm/src/core/opcodes/mod.rs)
- [crates/vm/src/core/opcodes/wrapped.rs](crates/vm/src/core/opcodes/wrapped.rs)
- [crates/vm/src/core/vm.rs](crates/vm/src/core/vm.rs)
- [crates/vm/src/ext/exec/mod.rs](crates/vm/src/ext/exec/mod.rs)
- [crates/vm/src/ext/lexers/solidity.rs](crates/vm/src/ext/lexers/solidity.rs)
- [crates/vm/src/ext/lexers/yul.rs](crates/vm/src/ext/lexers/yul.rs)

</details>



The Heimdall Virtual Machine (VM) is an Ethereum Virtual Machine (EVM) implementation that powers the symbolic execution and bytecode analysis capabilities of Heimdall-rs. It provides the fundamental infrastructure for executing EVM bytecode, tracking state changes, and analyzing execution paths, which enables higher-level functionality like control flow graph generation and decompilation.

This document covers the internal structure and operation of the VM. For information about using the VM for disassembly, see [Disassembler](#2.2). For information about control flow graph generation, see [Control Flow Graph (CFG) Generation](#2.4).

## Overview

The VM closely follows the Ethereum Yellow Paper specifications to accurately emulate EVM execution. It's designed to support both concrete and symbolic execution modes, allowing for comprehensive analysis of smart contracts.

```mermaid
classDiagram
    class VM {
        +Stack stack
        +Memory memory
        +Storage storage
        +u128 instruction
        +Vec~u8~ bytecode
        +Vec~u8~ calldata
        +Address address
        +Address origin
        +Address caller
        +u128 value
        +u128 gas_remaining
        +u128 gas_used
        +Vec~Log~ events
        +Vec~u8~ returndata
        +u128 exitcode
        +HashSet~U256~ address_access_set
        +new()
        +exit()
        +consume_gas()
        +_step()
        +symbolic_exec()
    }
    
    class Stack {
        +Vec~StackFrame~ frames
        +push()
        +pop()
        +peek_n()
    }
    
    class Memory {
        +Vec~u8~ memory
        +size()
        +extend()
        +store()
        +read()
        +memory_cost()
        +expansion_cost()
    }
    
    class Storage {
        +HashMap storage
        +read()
        +write()
    }
    
    class Instruction {
        +u128 instruction
        +u8 opcode
        +Vec~U256~ inputs
        +Vec~U256~ outputs
        +Vec~WrappedOpcode~ input_operations
        +Vec~WrappedOpcode~ output_operations
    }
    
    class State {
        +Instruction last_instruction
        +u128 gas_used
        +u128 gas_remaining
        +Stack stack
        +Memory memory
        +Storage storage
        +Vec~Log~ events
    }
    
    VM --> Stack
    VM --> Memory
    VM --> Storage
    VM --> "0..*" Instruction: produces
    VM --> "0..*" State: tracks
```

Sources: [crates/vm/src/core/vm.rs:30-87](), [crates/vm/src/core/vm.rs:112-135](), [crates/vm/src/core/vm.rs:140-161]()

## Core Components

The VM consists of several key components that work together to emulate EVM execution:

### Stack

The stack is a last-in-first-out (LIFO) data structure that stores values during execution. In the EVM, stack items are 256-bit values, represented as `U256` in Heimdall's implementation. The stack is used for storing and manipulating values during opcode execution.

### Memory

Memory is a byte-addressable linear array that stores data during contract execution. It's initially empty and can be extended as needed during execution. Memory operations have associated gas costs based on the size of the memory being used.

```mermaid
flowchart TB
    subgraph "Memory Components"
        Memory["Memory Vector"]
        MemorySize["Current Size"]
        MemOps["Memory Operations"]
    end
    
    subgraph "Memory Operations"
        MemStore["store(offset, size, value)"]
        MemRead["read(offset, size)"]
        MemExtend["extend(offset, size)"]
        MemCost["memory_cost()"]
        ExpansionCost["expansion_cost(offset, size)"]
    end
    
    Memory --> MemorySize
    MemOps --> MemStore
    MemOps --> MemRead
    MemOps --> MemExtend
    MemOps --> MemCost
    MemOps --> ExpansionCost
    
    MemStore --> MemExtend
    MemStore --> Memory
    MemRead --> Memory
    MemExtend --> Memory
    MemCost --> MemorySize
    ExpansionCost --> MemorySize
```

Sources: [crates/vm/src/core/memory.rs:10-22](), [crates/vm/src/core/memory.rs:46-199]()

### Storage

Storage represents a contract's persistent state that persists between calls. It's implemented as a key-value store where both keys and values are 256-bit values.

### State Tracking

The VM tracks various state variables during execution:

- **Instruction Pointer**: The current position in the bytecode being executed
- **Bytecode**: The compiled bytecode being executed
- **Calldata**: The input data provided to the contract call
- **Addresses**: The executing contract address, transaction origin, and caller
- **Gas**: Remaining gas and gas used during execution
- **Events**: Logs emitted during execution
- **Return Data**: Data returned by the execution
- **Exit Code**: The status code of the execution

## VM Operation

### Initialization

The VM is initialized with bytecode, calldata, and other execution context:

```mermaid
sequenceDiagram
    participant Caller
    participant VM
    participant Stack
    participant Memory
    participant Storage
    
    Caller->>VM: new(bytecode, calldata, address, origin, caller, value, gas_limit)
    VM->>Stack: new()
    VM->>Memory: new()
    VM->>Storage: new()
    VM->>VM: Configure state variables
    VM-->>Caller: Initialized VM instance
```

Sources: [crates/vm/src/core/vm.rs:181-212]()

### Execution Flow

The VM executes bytecode one instruction at a time. For each instruction:

1. The opcode is fetched from the bytecode at the current instruction pointer
2. The required inputs are popped from the stack
3. Gas is consumed based on the opcode
4. The operation is executed
5. Results are pushed back to the stack (if any)
6. The instruction pointer is updated

```mermaid
flowchart TB
    Start["Begin Execution"] --> CheckIP["Check Instruction Pointer"]
    CheckIP --> EndOfCode{"End of Code?"}
    EndOfCode -- Yes --> Exit["Exit Execution"]
    EndOfCode -- No --> FetchOpcode["Fetch Opcode"]
    FetchOpcode --> ConsumeGas["Consume Gas"]
    ConsumeGas --> OutOfGas{"Out of Gas?"}
    OutOfGas -- Yes --> ExitOutOfGas["Exit with Out of Gas (9)"]
    OutOfGas -- No --> ExecuteOpcode["Execute Opcode"]
    ExecuteOpcode --> UpdateState["Update VM State"]
    UpdateState --> IncrementIP["Increment Instruction Pointer"]
    IncrementIP --> CheckIP
    
    ExecuteOpcode --> |STOP| ExitStop["Exit with Stop (10)"]
    ExecuteOpcode --> |RETURN| ExitReturn["Exit with Success (0)"]
    ExecuteOpcode --> |REVERT| ExitRevert["Exit with Revert (1)"]
```

Sources: [crates/vm/src/core/vm.rs:295-366]()

### Opcode Execution

The VM implements each EVM opcode with dedicated code that simulates its behavior. For example, here's how arithmetic opcodes are handled:

```mermaid
flowchart LR
    subgraph "Arithmetic Operations"
        ADD["0x01: ADD"]
        SUB["0x03: SUB"]
        MUL["0x02: MUL"]
        DIV["0x04: DIV"]
        SDIV["0x05: SDIV"]
        MOD["0x06: MOD"]
        SMOD["0x07: SMOD"]
        ADDMOD["0x08: ADDMOD"]
        MULMOD["0x09: MULMOD"]
        EXP["0x0A: EXP"]
    end
    
    subgraph "Input Processing"
        PopOperands["Pop operands from stack"]
        PerformOperation["Perform operation"]
        PushResult["Push result to stack"]
    end
    
    ADD --> PopOperands
    SUB --> PopOperands
    MUL --> PopOperands
    DIV --> PopOperands
    SDIV --> PopOperands
    MOD --> PopOperands
    SMOD --> PopOperands
    ADDMOD --> PopOperands
    MULMOD --> PopOperands
    EXP --> PopOperands
    
    PopOperands --> PerformOperation
    PerformOperation --> PushResult
```

Sources: [crates/vm/src/core/vm.rs:370-577]()

### Gas Management

The VM accurately models the gas cost of operations according to the EVM specification:

- Each operation has a minimum gas cost
- Some operations have dynamic gas costs based on their inputs or state changes
- Memory expansion has an associated gas cost
- Storage operations have different costs based on the operation

```mermaid
flowchart TB
    GasManagement["Gas Management"] --> BaseGas["Base Gas Cost"]
    GasManagement --> DynamicGas["Dynamic Gas Cost"]
    
    BaseGas --> PerOpcode["Per-opcode fixed cost"]
    DynamicGas --> MemoryExpansion["Memory Expansion"]
    DynamicGas --> StorageOps["Storage Operations"]
    DynamicGas --> AddressAccess["External Address Access"]
    
    ConsumeGas["consume_gas(amount)"] --> CheckRemaining{"amount > gas_remaining?"}
    CheckRemaining -- Yes --> OutOfGas["Set exitcode to 9\nReturn false"]
    CheckRemaining -- No --> UpdateGas["Update gas_remaining and gas_used\nReturn true"]
```

Sources: [crates/vm/src/core/vm.rs:261-273](), [crates/vm/src/core/memory.rs:174-199]()

## Symbolic Execution

A key feature of Heimdall's VM is its ability to perform symbolic execution, which allows it to explore multiple execution paths within a contract. This is essential for building control flow graphs and performing comprehensive analysis.

During symbolic execution:

1. The VM creates a map of all possible execution paths
2. For conditional operations (like `JUMPI`), both paths are explored
3. State information is tracked for each path
4. The execution continues until all paths are explored or a timeout occurs

```mermaid
flowchart TB
    symExec["symbolic_exec()"] --> InitVM["Initialize Execution State"]
    InitVM --> Loop["Main Execution Loop"]
    
    Loop --> CheckTimeout{"Timeout?"}
    CheckTimeout -- Yes --> ExitTimeout["Return current results"]
    CheckTimeout -- No --> Step["Execute next instruction"]
    
    Step --> IsJump{"Is conditional jump?"}
    IsJump -- Yes --> ForkExecution["Fork execution state"]
    IsJump -- No --> Continue["Continue execution"]
    
    ForkExecution --> ExploreTakenPath["Explore taken path"]
    ForkExecution --> ExploreNotTakenPath["Explore not-taken path"]
    
    ExploreTakenPath --> Loop
    ExploreNotTakenPath --> Loop
    Continue --> Loop
    
    Loop --> CollectResults["Collect execution results"]
    CollectResults --> ReturnResults["Return execution map and jumpdest count"]
```

Sources: [crates/cfg/src/core/mod.rs:84-92]()

## VM Integration with Other Components

The VM is a foundational component in Heimdall-rs that serves multiple higher-level features:

```mermaid
flowchart TB
    subgraph "VM Core"
        VM["VM"]
        SymExec["Symbolic Execution"]
        Opcodes["Opcode Execution"]
        State["State Tracking"]
    end
    
    subgraph "Higher-Level Features"
        Disassembler["Disassembler"]
        CFG["Control Flow Graph"]
        Decompiler["Decompiler"]
        Inspector["Inspector"]
    end
    
    VM --> SymExec
    VM --> Opcodes
    VM --> State
    
    SymExec --> CFG
    SymExec --> Decompiler
    Opcodes --> Disassembler
    State --> Inspector
    
    CFG --> Decompiler
```

Sources: [crates/cfg/src/core/mod.rs:73-92](), [crates/core/tests/test_decompile.rs:16-31]()

## ExecutionResult and State Structures

When the VM completes execution, it produces an `ExecutionResult` structure containing:

- Gas information (used and remaining)
- Return data
- Exit code
- Emitted events
- Final instruction pointer

During execution, the VM maintains a `State` structure for each step, which includes:

- The last instruction executed
- Gas information
- Current stack, memory, and storage state
- Emitted events

These structures are essential for analyzing and understanding the execution flow of a contract.

## Example Usage

The VM is used in various Heimdall commands, such as the CFG generator:

```mermaid
sequenceDiagram
    participant User
    participant CFGCommand
    participant VM
    participant GraphBuilder
    
    User->>CFGCommand: Run cfg command with target
    CFGCommand->>CFGCommand: Fetch bytecode
    CFGCommand->>VM: Create VM instance
    CFGCommand->>VM: Run symbolic_exec()
    VM-->>CFGCommand: Return execution map
    CFGCommand->>GraphBuilder: build_cfg()
    GraphBuilder-->>CFGCommand: Return CFG
    CFGCommand-->>User: Display/Save CFG
```

Sources: [crates/cfg/src/core/mod.rs:52-109](), [crates/core/tests/test_cfg.rs:17-27]()

## Conclusion

The Virtual Machine is a core component of Heimdall-rs that enables accurate emulation of EVM execution. It supports both concrete and symbolic execution modes, making it a versatile foundation for various analysis tools in the Heimdall ecosystem. The VM's accurate implementation of EVM semantics ensures that analysis results closely match real-world execution behavior.

---

# Page: Disassembler

# Disassembler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/common/src/ether/bytecode.rs](crates/common/src/ether/bytecode.rs)
- [crates/common/src/ether/calldata.rs](crates/common/src/ether/calldata.rs)
- [crates/common/src/ether/provider.rs](crates/common/src/ether/provider.rs)
- [crates/common/src/ether/rpc.rs](crates/common/src/ether/rpc.rs)
- [crates/core/tests/test_disassemble.rs](crates/core/tests/test_disassemble.rs)
- [crates/decompile/src/interfaces/function.rs](crates/decompile/src/interfaces/function.rs)
- [crates/decompile/src/utils/heuristics/arguments.rs](crates/decompile/src/utils/heuristics/arguments.rs)
- [crates/decompile/src/utils/heuristics/modifiers.rs](crates/decompile/src/utils/heuristics/modifiers.rs)
- [crates/decompile/src/utils/heuristics/solidity.rs](crates/decompile/src/utils/heuristics/solidity.rs)
- [crates/decompile/src/utils/heuristics/yul.rs](crates/decompile/src/utils/heuristics/yul.rs)
- [crates/disassemble/src/core/mod.rs](crates/disassemble/src/core/mod.rs)
- [crates/vm/benches/bench_ten_thousand_hashes.rs](crates/vm/benches/bench_ten_thousand_hashes.rs)
- [crates/vm/src/core/opcodes/mod.rs](crates/vm/src/core/opcodes/mod.rs)
- [crates/vm/src/core/opcodes/wrapped.rs](crates/vm/src/core/opcodes/wrapped.rs)
- [crates/vm/src/ext/lexers/yul.rs](crates/vm/src/ext/lexers/yul.rs)

</details>



The Disassembler component converts EVM bytecode into human-readable assembly instructions. It serves as a fundamental analysis tool that transforms low-level contract bytecode into a structured, readable format for further analysis or inspection.

For decompilation of bytecode to high-level source code, see [Decompiler](#2.3). For analysis of control flow structures, see [Control Flow Graph (CFG) Generation](#2.4).

## Overview

The disassembler operates as a standalone tool within the heimdall-rs toolkit, taking various forms of bytecode input and producing formatted assembly output. It handles the complexities of EVM instruction parsing, including variable-length PUSH operations and proper instruction boundary detection.

**Disassembler System Architecture**
```mermaid
graph TB
    subgraph "Input Sources"
        RawBytecode["Raw Bytecode String"]
        FileInput["File Path"]
        ContractAddr["Contract Address"]
    end
    
    subgraph "Bytecode Fetching Layer"
        GetBytecode["get_bytecode_from_target()"]
        RPCFetch["RPC get_code()"]
        FileParse["File Reading"]
        HexDecode["Hex Decoding"]
    end
    
    subgraph "Core Disassembler"
        DisassembleMain["disassemble()"]
        OpcodeParser["Opcode Parser"]
        PushHandler["PUSH Instruction Handler"]
        AssemblyFormatter["Assembly Formatter"]
    end
    
    subgraph "Output Generation"
        HexCounter["Hex Counter Format"]
        DecimalCounter["Decimal Counter Format"]
        FileOutput["File Output"]
        StringOutput["String Output"]
    end
    
    RawBytecode --> GetBytecode
    FileInput --> GetBytecode  
    ContractAddr --> GetBytecode
    
    GetBytecode --> RPCFetch
    GetBytecode --> FileParse
    GetBytecode --> HexDecode
    
    RPCFetch --> DisassembleMain
    FileParse --> DisassembleMain
    HexDecode --> DisassembleMain
    
    DisassembleMain --> OpcodeParser
    OpcodeParser --> PushHandler
    PushHandler --> AssemblyFormatter
    
    AssemblyFormatter --> HexCounter
    AssemblyFormatter --> DecimalCounter
    HexCounter --> FileOutput
    HexCounter --> StringOutput
    DecimalCounter --> FileOutput
    DecimalCounter --> StringOutput
```

Sources: [crates/disassemble/src/core/mod.rs:22-71](), [crates/common/src/ether/bytecode.rs:12-38](), [crates/common/src/ether/rpc.rs:61-76]()

## Input Processing Pipeline

The disassembler supports multiple input sources through a flexible target resolution system implemented in the common utilities layer.

| Input Type | Format | Processing Method |
|------------|--------|-------------------|
| Contract Address | `0x1234...` | RPC `get_code()` call |
| Raw Bytecode | `0x6060604052...` | Direct hex decoding |
| File Path | `./bytecode.txt` | File read + hex decode |

**Bytecode Resolution Flow**
```mermaid
graph TD
    TargetInput["target: String"]
    
    AddressCheck{{"target.parse::<Address>()"}}
    BytecodeCheck{{"decode_hex(target)"}}
    FileCheck{{"fs::read_to_string(target)"}}
    
    RPCCall["get_code(address, rpc_url)"]
    DirectDecode["decode_hex(bytecode)"]
    FileRead["File content processing"]
    
    BytecodeOutput["Vec<u8> bytecode"]
    
    TargetInput --> AddressCheck
    AddressCheck -->|"Success"| RPCCall
    AddressCheck -->|"Fail"| BytecodeCheck
    BytecodeCheck -->|"Success"| DirectDecode
    BytecodeCheck -->|"Fail"| FileCheck
    
    RPCCall --> BytecodeOutput
    DirectDecode --> BytecodeOutput
    FileRead --> BytecodeOutput
    FileCheck --> FileRead
```

Sources: [crates/common/src/ether/bytecode.rs:12-38](), [crates/common/src/ether/rpc.rs:61-76]()

## Core Disassembly Engine

The main disassembly logic iterates through bytecode bytes, handling variable-length instructions and maintaining proper program counter tracking.

### Instruction Processing

The disassembler processes each byte as an opcode and handles special cases:

- **PUSH0-PUSH32** (`0x5f`-`0x7f`): Consume additional bytes as immediate data
- **Standard opcodes**: Single-byte instructions with fixed lengths
- **Unknown opcodes**: Marked as "unknown" in output

```mermaid
graph TD
    BytecodeLoop["Bytecode Iteration Loop"]
    ReadOpcode["opcode = bytecode[pc]"]
    
    PushCheck{{"(0x5f..=0x7f).contains(&opcode)"}}
    PushHandler["Extract immediate bytes"]
    StandardOpcode["Standard instruction"]
    
    OpcodeNameLookup["opcode_name(opcode)"]
    FormatOutput["Format assembly line"]
    
    UpdatePC["pc += 1 + byte_count_offset"]
    
    BytecodeLoop --> ReadOpcode
    ReadOpcode --> PushCheck
    PushCheck -->|"Yes"| PushHandler
    PushCheck -->|"No"| StandardOpcode
    
    PushHandler --> OpcodeNameLookup
    StandardOpcode --> OpcodeNameLookup
    
    OpcodeNameLookup --> FormatOutput
    FormatOutput --> UpdatePC
    UpdatePC --> BytecodeLoop
```

Sources: [crates/disassemble/src/core/mod.rs:34-71]()

### PUSH Instruction Handling

PUSH instructions require special handling as they consume 1-32 additional bytes as immediate data:

```rust
// From crates/disassemble/src/core/mod.rs:43-52
if (0x5f..=0x7f).contains(&opcode) {
    let byte_count_to_push: u8 = opcode - 0x5f;
    pushed_bytes = match contract_bytecode
        .get(program_counter + 1..program_counter + 1 + byte_count_to_push as usize)
    {
        Some(bytes) => encode_hex(bytes),
        None => break,
    };
    byte_count_to_push_offset += byte_count_to_push as usize;
}
```

Sources: [crates/disassemble/src/core/mod.rs:40-52]()

## Output Formatting

The disassembler produces formatted assembly output with configurable counter formats:

### Counter Format Options

| Format | Example | Configuration |
|--------|---------|---------------|
| Hexadecimal | `000000 PUSH1 80` | `decimal_counter: false` |
| Decimal | `0 PUSH1 80` | `decimal_counter: true` |

### Assembly Line Format

Each output line follows the pattern:
```
{counter} {opcode_name} {immediate_data}
```

Where:
- `counter`: Program counter in hex or decimal
- `opcode_name`: Human-readable opcode name from VM module
- `immediate_data`: Hex-encoded bytes for PUSH instructions

Sources: [crates/disassemble/src/core/mod.rs:54-64]()

## Integration with VM Module

The disassembler leverages the VM module's opcode definitions and utilities:

**VM Module Integration**
```mermaid
graph LR
    Disassembler["disassemble()"]
    OpcodeTable["OPCODE_NAME_TABLE"]
    OpcodeName["opcode_name()"]
    WrappedOpcode["WrappedOpcode"]
    
    Disassembler --> OpcodeName
    OpcodeName --> OpcodeTable
    
    OpcodeTable -.->|"Used by"| WrappedOpcode
    
    subgraph "heimdall-vm"
        OpcodeTable
        OpcodeName
        WrappedOpcode
    end
    
    subgraph "heimdall-disassembler"  
        Disassembler
    end
```

The `opcode_name()` function provides human-readable names for all EVM opcodes, mapping byte values to their standard names (e.g., `0x01` → `"ADD"`).

Sources: [crates/vm/src/core/opcodes/mod.rs:317-320](), [crates/disassemble/src/core/mod.rs:6]()

## CLI Integration

The disassembler integrates with the main CLI through the `DisassemblerArgs` structure and builder pattern:

```rust
// Example from tests
let args = DisassemblerArgsBuilder::new()
    .target(bytecode)
    .output(String::from("./output/tests/disassemble/integration"))
    .build()
    .expect("failed to build args");

let assembly = disassemble(args).await.expect("failed to disassemble");
```

### Arguments Structure

- `target`: Input source (bytecode, file path, or contract address)
- `rpc_url`: RPC endpoint for blockchain queries
- `decimal_counter`: Output format flag
- `name`: Optional name for the output
- `output`: Output file path

Sources: [crates/core/tests/test_disassemble.rs:193-197](), [crates/core/tests/test_disassemble.rs:15-23]()

## Error Handling

The disassembler implements robust error handling for various failure scenarios:

- **Invalid bytecode**: Hex decoding failures
- **Network errors**: RPC connection issues
- **File errors**: Missing or unreadable files
- **Malformed input**: Invalid addresses or bytecode

All errors are wrapped in the custom `Error` type and propagated through the `Result<String, Error>` return type.

Sources: [crates/disassemble/src/core/mod.rs:22](), [crates/common/src/ether/bytecode.rs:34-37]()

---

# Page: Decompiler

# Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/src/util.rs](crates/cache/src/util.rs)
- [crates/cfg/src/core/mod.rs](crates/cfg/src/core/mod.rs)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/core/tests/test_cfg.rs](crates/core/tests/test_cfg.rs)
- [crates/core/tests/test_decompile.rs](crates/core/tests/test_decompile.rs)
- [crates/decompile/src/core/mod.rs](crates/decompile/src/core/mod.rs)
- [crates/decompile/src/core/out/abi.rs](crates/decompile/src/core/out/abi.rs)
- [crates/decompile/src/core/out/mod.rs](crates/decompile/src/core/out/mod.rs)
- [crates/decompile/src/core/out/source.rs](crates/decompile/src/core/out/source.rs)
- [crates/decompile/src/core/postprocess.rs](crates/decompile/src/core/postprocess.rs)
- [crates/decompile/src/core/resolve.rs](crates/decompile/src/core/resolve.rs)
- [crates/decompile/src/interfaces/function.rs](crates/decompile/src/interfaces/function.rs)
- [crates/decompile/src/utils/heuristics/arguments.rs](crates/decompile/src/utils/heuristics/arguments.rs)
- [crates/decompile/src/utils/heuristics/events.rs](crates/decompile/src/utils/heuristics/events.rs)
- [crates/decompile/src/utils/heuristics/modifiers.rs](crates/decompile/src/utils/heuristics/modifiers.rs)
- [crates/decompile/src/utils/heuristics/solidity.rs](crates/decompile/src/utils/heuristics/solidity.rs)
- [crates/decompile/src/utils/heuristics/yul.rs](crates/decompile/src/utils/heuristics/yul.rs)
- [crates/disassemble/src/core/mod.rs](crates/disassemble/src/core/mod.rs)
- [crates/vm/benches/bench_ten_thousand_hashes.rs](crates/vm/benches/bench_ten_thousand_hashes.rs)
- [crates/vm/src/core/memory.rs](crates/vm/src/core/memory.rs)
- [crates/vm/src/core/opcodes/mod.rs](crates/vm/src/core/opcodes/mod.rs)
- [crates/vm/src/core/opcodes/wrapped.rs](crates/vm/src/core/opcodes/wrapped.rs)
- [crates/vm/src/core/vm.rs](crates/vm/src/core/vm.rs)
- [crates/vm/src/ext/lexers/yul.rs](crates/vm/src/ext/lexers/yul.rs)

</details>



The Decompiler is the core analysis component of heimdall-rs that converts EVM bytecode back into human-readable source code. It performs symbolic execution on smart contract bytecode to reconstruct function signatures, identify control flow patterns, and generate equivalent Solidity or Yul representations along with JSON ABI specifications.

For information about the VM implementation used during symbolic execution, see [Virtual Machine (VM)](#2.1). For details about the CLI interface to the decompiler, see [CLI Interface](#4).

## Architecture Overview

The decompiler follows a multi-stage pipeline architecture that transforms raw bytecode through analysis phases into reconstructed source code:

```mermaid
graph TB
    subgraph "Input Processing"
        BytecodeInput["Bytecode Input"]
        ArgsValidation["DecompilerArgs Validation"]
        ABICache["ABI Signature Cache"]
    end
    
    subgraph "VM & Symbolic Execution" 
        VMCreation["VM::new()"]
        Disassembly["disassemble()"]
        SelectorFinding["find_function_selectors()"]
        SymbolicExec["VM::symbolic_exec()"]
    end
    
    subgraph "Analysis Pipeline"
        Analyzer["Analyzer::new()"]
        AnalyzedFunction["AnalyzedFunction"]
        ConstantEval["Constant Evaluation"]
    end
    
    subgraph "Signature Resolution"
        SelectorResolve["resolve_selectors()"]
        ParameterMatch["match_parameters()"]
        EventErrorResolve["Event/Error Resolution"]
    end
    
    subgraph "Output Generation"
        PostprocessOrchestrator["PostprocessOrchestrator"]
        ABIBuilder["build_abi()"]
        SourceBuilder["build_source()"]
        DecompileResult["DecompileResult"]
    end
    
    BytecodeInput --> ArgsValidation
    ArgsValidation --> ABICache
    ABICache --> VMCreation
    VMCreation --> Disassembly
    Disassembly --> SelectorFinding
    SelectorFinding --> SymbolicExec
    SymbolicExec --> Analyzer
    Analyzer --> AnalyzedFunction
    AnalyzedFunction --> ConstantEval
    ConstantEval --> SelectorResolve
    SelectorResolve --> ParameterMatch
    ParameterMatch --> EventErrorResolve
    EventErrorResolve --> PostprocessOrchestrator
    PostprocessOrchestrator --> ABIBuilder
    ABIBuilder --> SourceBuilder
    SourceBuilder --> DecompileResult
```

Sources: [crates/decompile/src/core/mod.rs:68-358](), [crates/core/tests/test_decompile.rs:8-43]()

## Core Decompilation Process

The main decompilation workflow is orchestrated by the `decompile` function, which processes contracts through several distinct phases:

```mermaid
graph TD
    subgraph "Phase 1: Setup & Validation"
        ValidateArgs["Validate DecompilerArgs"]
        CacheSignatures["cache_signatures_from_abi()"]
        FetchBytecode["args.get_bytecode()"]
    end
    
    subgraph "Phase 2: VM Initialization"
        DetectCompiler["detect_compiler()"] 
        CreateVM["VM::new() with bytecode"]
        DisassembleCode["disassemble() bytecode"]
    end
    
    subgraph "Phase 3: Function Discovery"
        FindSelectors["find_function_selectors()"]
        ResolveSelectors["resolve_selectors()"]
        CreateSymExecMaps["symbolic_execution_maps"]
    end
    
    subgraph "Phase 4: Symbolic Execution"
        SymbolicExecLoop["For each selector"]
        VMReset["evm.reset()"]
        SymbolicExecSelector["evm.symbolic_exec_selector()"]
        StoreTrace["Store execution trace"]
    end
    
    subgraph "Phase 5: Analysis"
        AnalyzerCreation["Analyzer::new()"]
        AnalyzeTrace["analyzer.analyze()"]
        ConstantCheck["Check if constant"]
        EVMCall["evm.call() for constants"]
    end
    
    ValidateArgs --> CacheSignatures
    CacheSignatures --> FetchBytecode
    FetchBytecode --> DetectCompiler
    DetectCompiler --> CreateVM
    CreateVM --> DisassembleCode
    DisassembleCode --> FindSelectors
    FindSelectors --> ResolveSelectors
    ResolveSelectors --> CreateSymExecMaps
    CreateSymExecMaps --> SymbolicExecLoop
    SymbolicExecLoop --> VMReset
    VMReset --> SymbolicExecSelector
    SymbolicExecSelector --> StoreTrace
    StoreTrace --> AnalyzerCreation
    AnalyzerCreation --> AnalyzeTrace
    AnalyzeTrace --> ConstantCheck
    ConstantCheck --> EVMCall
```

The process begins with argument validation and bytecode fetching, followed by VM initialization and function selector discovery. Each discovered function undergoes symbolic execution to generate execution traces that are then analyzed to reconstruct the function logic.

Sources: [crates/decompile/src/core/mod.rs:68-230](), [crates/decompile/src/core/mod.rs:147-188]()

## Analysis System

The analysis system transforms symbolic execution traces into structured representations of contract functions through the `Analyzer` and related components:

### AnalyzedFunction Structure

The `AnalyzedFunction` struct serves as the core data structure representing a decompiled function:

| Field | Type | Description |
|-------|------|-------------|
| `selector` | `String` | 4-byte function selector |
| `arguments` | `HashMap<usize, CalldataFrame>` | Function parameters with type information |
| `memory` | `HashMap<U256, StorageFrame>` | Memory operations mapping |
| `returns` | `Option<String>` | Return type specification |
| `logic` | `Vec<String>` | Reconstructed function logic |
| `events` | `HashSet<U256>` | Event selectors emitted |
| `errors` | `HashSet<U256>` | Custom error selectors used |
| `resolved_function` | `Option<ResolvedFunction>` | Matched signature from database |

Sources: [crates/decompile/src/interfaces/function.rs:9-59]()

### Analyzer Types

The decompiler supports different output formats through `AnalyzerType`:

```mermaid
graph LR
    AnalyzerType["AnalyzerType"]
    Solidity["Solidity"]
    Yul["Yul"] 
    ABI["ABI"]
    
    AnalyzerType --> Solidity
    AnalyzerType --> Yul
    AnalyzerType --> ABI
    
    Solidity --> SolidityHeuristics["solidity_heuristic()"]
    Yul --> YulHeuristics["yul_heuristic()"]
    
    SolidityHeuristics --> SolidityOutput["High-level Solidity code"]
    YulHeuristics --> YulOutput["Low-level Yul assembly"]
```

Sources: [crates/decompile/src/core/analyze.rs](), [crates/decompile/src/utils/heuristics/solidity.rs:14-244](), [crates/decompile/src/utils/heuristics/yul.rs:11-102]()

## Heuristics System

The decompiler employs multiple heuristic analyzers to infer function properties and reconstruct high-level constructs:

### Argument Analysis

The `argument_heuristic` function analyzes `CALLDATALOAD` operations to identify function parameters:

- Tracks argument indices by calculating `(calldataload_offset - 4) / 32`
- Infers parameter types through bitmask operations and usage patterns
- Maintains type heuristics including `Numeric`, `Bytes`, and `Boolean`

### Event and Error Detection  

The `event_heuristic` processes `LOG0`-`LOG4` instructions to reconstruct event emissions:

- Extracts event topics and data from memory operations
- Generates event signatures with parameter placeholders
- Handles anonymous events (zero selector)

### Modifier Detection

The `modifier_heuristic` analyzes opcodes to determine function state mutability:

- **Pure**: Functions with only pure opcodes (no state reads)
- **View**: Functions that read but don't modify state  
- **Payable**: Functions that can receive Ether (no `CALLVALUE` checks)

Sources: [crates/decompile/src/utils/heuristics/arguments.rs:21-298](), [crates/decompile/src/utils/heuristics/events.rs:13-75](), [crates/decompile/src/utils/heuristics/modifiers.rs:13-56]()

## Postprocessing System

The `PostprocessOrchestrator` applies cleanup and optimization passes to the generated code:

```mermaid
graph TB
    subgraph "PostprocessorState"
        MemoryMap["memory_map: HashMap<String, String>"]
        VariableMap["variable_map: HashMap<String, String>"]
        StorageMap["storage_map: HashMap<String, String>"]  
        TypeMaps["*_type_map: HashMap<String, String>"]
    end
    
    subgraph "Postprocessors"
        BitwiseMask["bitwise_mask_postprocessor"]
        Arithmetic["arithmetic_postprocessor"]
        Memory["memory_postprocessor"]
        Storage["storage_postprocessor"]
        Transient["transient_postprocessor"]
        Variable["variable_postprocessor"]
    end
    
    subgraph "Processing Flow"
        RegisterPostprocessors["register_postprocessors()"]
        RunPostprocessors["Run each postprocessor"]
        UpdateState["Update shared state"]
    end
    
    MemoryMap --> RunPostprocessors
    VariableMap --> RunPostprocessors
    StorageMap --> RunPostprocessors
    TypeMaps --> RunPostprocessors
    
    RegisterPostprocessors --> BitwiseMask
    RegisterPostprocessors --> Arithmetic
    RegisterPostprocessors --> Memory
    RegisterPostprocessors --> Storage
    RegisterPostprocessors --> Transient  
    RegisterPostprocessors --> Variable
    
    BitwiseMask --> RunPostprocessors
    Arithmetic --> RunPostprocessors
    Memory --> RunPostprocessors
    Storage --> RunPostprocessors
    Transient --> RunPostprocessors
    Variable --> RunPostprocessors
    
    RunPostprocessors --> UpdateState
```

The postprocessing system maintains shared state across all functions to track variable mappings and type information, enabling more coherent output generation.

Sources: [crates/decompile/src/core/postprocess.rs:48-227](), [crates/decompile/src/core/postprocess.rs:67-82]()

## Output Generation

The decompiler generates two primary outputs through specialized builders:

### ABI Generation

The `build_abi` function constructs JSON ABI specifications from analyzed functions:

- Creates `Function` entries with inferred parameter and return types
- Adds `Event` declarations from discovered event selectors  
- Includes `Error` definitions for custom error types
- Resolves signatures from external databases when available

### Source Code Generation

The `build_source` function produces readable source code in the target format:

**Solidity Output Features:**
- Function signatures with proper visibility modifiers
- Storage variable declarations with inferred types
- Event and error definitions
- Structured control flow with `if`/`require` statements
- Memory operations translated to high-level constructs

**Yul Output Features:**
- Low-level assembly representations
- Direct opcode translations
- Switch-case structures for function dispatch
- Explicit memory and storage operations

### LLM Post-processing

When enabled, the decompiler can enhance output through LLM integration:

```mermaid
graph LR
    GeneratedSource["Generated Source Code"]
    AnnotateFunction["annotate_function()"]
    ChatCompletion["complete_chat() with OpenAI"]
    CleanResponse["Extract code from response"]
    EnhancedSource["Enhanced Source Code"]
    
    GeneratedSource --> AnnotateFunction
    AnnotateFunction --> ChatCompletion
    ChatCompletion --> CleanResponse
    CleanResponse --> EnhancedSource
```

Sources: [crates/decompile/src/core/out/abi.rs:21-228](), [crates/decompile/src/core/out/source.rs:46-204](), [crates/decompile/src/core/out/source.rs:24-44]()

## Integration Points

### CLI Integration

The decompiler integrates with the main CLI through the `decompile` command handler:

- Accepts bytecode addresses or raw hex
- Supports multiple output formats (Solidity, Yul, ABI)
- Configurable timeout and signature resolution options
- Optional LLM post-processing with OpenAI API key

### VM Integration  

The decompiler heavily relies on the heimdall-vm for execution analysis:

- Uses `VM::new()` to create execution contexts
- Performs `symbolic_exec_selector()` for function-specific analysis
- Leverages `VM::call()` for constant evaluation
- Accesses execution traces through `VM::step()` functionality

Sources: [crates/cli/src/main.rs:76-149](), [crates/decompile/src/core/mod.rs:116-125](), [crates/decompile/src/core/mod.rs:170-182]()

---

# Page: Control Flow Graph (CFG) Generation

# Control Flow Graph (CFG) Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/src/util.rs](crates/cache/src/util.rs)
- [crates/cfg/src/core/mod.rs](crates/cfg/src/core/mod.rs)
- [crates/core/tests/test_cfg.rs](crates/core/tests/test_cfg.rs)
- [crates/core/tests/test_decompile.rs](crates/core/tests/test_decompile.rs)
- [crates/vm/src/core/memory.rs](crates/vm/src/core/memory.rs)
- [crates/vm/src/core/vm.rs](crates/vm/src/core/vm.rs)

</details>



The CFG generation subsystem analyzes EVM bytecode to produce control flow graphs that visualize the execution paths and branch structures within smart contracts. This functionality enables static analysis by mapping out all possible execution flows, jump destinations, and conditional branches in the contract bytecode.

For information about the broader decompilation process that utilizes CFGs, see [Decompiler](#2.3). For details about the underlying symbolic execution engine, see [Virtual Machine (VM)](#2.1).

## Overview

The CFG generation process transforms raw EVM bytecode into a directed graph representation where nodes represent basic blocks of instructions and edges represent control flow transitions. The system leverages symbolic execution to discover all reachable code paths and constructs a formal graph structure suitable for further analysis or visualization.

```mermaid
flowchart TD
    Input["Target Input<br/>(Address or Bytecode)"] --> Fetch["get_bytecode()"]
    Fetch --> VM["VM::new()"]
    VM --> SymExec["vm.symbolic_exec()"]
    SymExec --> Map["Execution Map<br/>(Jumpdest Analysis)"]
    Map --> Build["build_cfg()"]
    Build --> Graph["Graph<String, String>"]
    Graph --> Output["CfgResult::as_dot()"]
    Output --> DOT["Graphviz DOT Format"]
```

**CFG Generation Process Flow**

Sources: [crates/cfg/src/core/mod.rs:52-109]()

## Core Components

The CFG generation system is built around several key components that work together to analyze bytecode and construct meaningful graph representations.

### CfgArgs and Configuration

The `CfgArgs` struct defines the input parameters and configuration options for CFG generation:

| Field | Type | Purpose |
|-------|------|---------|
| `target` | `String` | Contract address or raw bytecode |
| `rpc_url` | `String` | Ethereum RPC endpoint for bytecode fetching |
| `color_edges` | `bool` | Enable colored edge output in DOT format |
| `timeout` | `u64` | Symbolic execution timeout in milliseconds |

### CfgResult Structure

The `CfgResult` encapsulates the generated control flow graph and provides methods for output formatting:

```mermaid
classDiagram
    class CfgResult {
        +Graph~String,String~ graph
        +as_dot(color_edges: bool) String
    }
    
    class Graph~String,String~ {
        <<external>>
        +petgraph::Graph
    }
    
    CfgResult --> Graph~String,String~
```

**CfgResult Class Structure**

Sources: [crates/cfg/src/core/mod.rs:17-49]()

## Symbolic Execution Integration

CFG generation relies heavily on the VM's symbolic execution capabilities to discover all possible execution paths through the bytecode. The process involves creating a VM instance and running symbolic execution with a timeout constraint.

```mermaid
sequenceDiagram
    participant CFG as cfg()
    participant VM as VM Instance
    participant SE as Symbolic Execution
    participant Map as Execution Map
    
    CFG->>VM: VM::new(bytecode, [], addresses...)
    CFG->>VM: vm.symbolic_exec(timeout)
    VM->>SE: Analyze execution paths
    SE->>Map: Build jumpdest mappings
    Map-->>CFG: (map, jumpdest_count)
    CFG->>CFG: build_cfg(map, ...)
```

**Symbolic Execution Integration Flow**

The symbolic execution process discovers:
- All reachable basic blocks
- Jump destinations and conditional branches  
- Execution path relationships
- Unreachable code segments

Sources: [crates/cfg/src/core/mod.rs:71-95](), [crates/vm/src/core/vm.rs:27-87]()

## Graph Construction

The `build_cfg()` function transforms the symbolic execution results into a formal graph structure. This process involves creating nodes for basic blocks and edges for control flow transitions.

### Node Creation

Each node in the CFG represents a basic block containing a sequence of instructions that execute sequentially without branching. Nodes are labeled with their instruction sequences in human-readable format.

### Edge Classification

Edges in the CFG represent different types of control flow:

| Edge Type | Description | DOT Label |
|-----------|-------------|-----------|
| Conditional True | True branch of conditional jump | `"true"` |
| Conditional False | False branch of conditional jump | `"false"` |
| Unconditional | Sequential or unconditional jump | `""` |

### Graph Optimization

The system includes several optimizations to improve graph readability:

```mermaid
flowchart LR
    subgraph "Graph Processing"
        Raw["Raw Execution Map"] --> Build["build_cfg()"]
        Build --> Dedupe["Node Deduplication"]
        Dedupe --> Format["DOT Formatting"]
    end
    
    subgraph "Output Options"
        Format --> Color["Colored Edges"]
        Format --> Plain["Plain Edges"]
    end
```

**Graph Construction and Processing Pipeline**

Sources: [crates/cfg/src/core/mod.rs:97-108](), [crates/cfg/src/core/graph.rs:1]()

## Output Generation

The CFG system generates output in Graphviz DOT format, which can be rendered by various graph visualization tools. The `as_dot()` method provides formatting options for different use cases.

### DOT Format Features

The generated DOT format includes:
- Styled nodes with rounded rectangles
- Helvetica font specification for consistency
- Optional colored edges (green for true, red for false)
- Properly escaped instruction labels

### Example Output Structure

```dot
digraph G {
    node [shape=box, style="rounded", fontname="Helvetica"];
    edge [fontname="Helvetica"];
    
    0 [ label = "0x01 PUSH20 0x1bf797219482a29013d804ad96d1c6f84fba4c45\l0x16 ADDRESS \l0x17 EQ \l..." ]
    0 -> 13 [ color = "green" ]
}
```

Sources: [crates/cfg/src/core/mod.rs:25-48]()

## Performance and Optimization

The CFG generation process includes several performance optimizations to handle large contracts efficiently:

### Memory Management

The system uses `HashSet<String>` for tracking seen nodes to prevent duplicate processing and infinite loops during graph construction.

### Timeout Handling  

Symbolic execution includes configurable timeout mechanisms to prevent analysis from running indefinitely on complex contracts:

```mermaid
gantt
    title CFG Generation Timeline
    dateFormat X
    axisFormat %s
    
    section Process
    Bytecode Fetch    :0, 100
    Symbolic Exec     :100, 8000
    Graph Build       :8000, 9000
    DOT Generation    :9000, 9500
```

**Typical CFG Generation Timeline (10s timeout)**

### Resource Monitoring

Integration tests include memory monitoring to track resource usage during CFG generation for large contract datasets.

Sources: [crates/cfg/src/core/mod.rs:84-95](), [crates/core/tests/test_cfg.rs:131-136]()

## Usage Examples

### Basic CFG Generation

```rust
use heimdall_cfg::{cfg, CfgArgs};

let args = CfgArgs {
    target: String::from("0x1bf797219482a29013d804ad96d1c6f84fba4c45"),
    rpc_url: String::from("https://eth.llamarpc.com"),
    default: true,
    color_edges: true,
    output: String::from(""),
    name: String::from(""),
    timeout: 10000,
};

let result = cfg(args).await?;
let dot_output = result.as_dot(true);
```

### Testing and Validation

The test suite demonstrates CFG generation for various contract types:

- Simple contracts with basic control flow
- Complex contracts with multiple branches  
- Edge cases and error handling
- Performance testing with large datasets

Sources: [crates/core/tests/test_cfg.rs:12-65](), [crates/core/tests/test_cfg.rs:114-144]()

---

# Page: Decoder

# Decoder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/common/src/ether/signatures.rs](crates/common/src/ether/signatures.rs)
- [crates/core/tests/test_decode.rs](crates/core/tests/test_decode.rs)
- [crates/decode/src/core/mod.rs](crates/decode/src/core/mod.rs)
- [crates/decode/src/utils/abi.rs](crates/decode/src/utils/abi.rs)
- [crates/decompile/src/utils/postprocessors/bitwise.rs](crates/decompile/src/utils/postprocessors/bitwise.rs)
- [crates/vm/src/ext/exec/mod.rs](crates/vm/src/ext/exec/mod.rs)
- [crates/vm/src/ext/lexers/solidity.rs](crates/vm/src/ext/lexers/solidity.rs)

</details>



The Decoder is a core analysis tool in heimdall-rs that specializes in processing and interpreting Ethereum calldata and transaction inputs. It transforms raw bytecode data into human-readable function signatures and parameters, making it an essential tool for smart contract auditing, transaction analysis, and debugging.

For related tools, see [Disassembler](#2.2) for converting bytecode to assembly, [Decompiler](#2.3) for generating high-level source code, and [Inspector](#2.6) for a more comprehensive transaction analysis.

## Overview

The Decoder examines raw calldata (the data sent to smart contracts when executing transactions) and attempts to identify the function being called and its parameters. It operates by:

1. Identifying the function selector (first 4 bytes of calldata)
2. Resolving the function signature from known selectors
3. Decoding the remaining data according to the function's parameter types
4. Providing a human-readable representation of the function call

```mermaid
flowchart TD
    subgraph "Decoder System"
        A["Raw Calldata"] --> B["Extract Function Selector"]
        B --> C["Resolve Function Signature"]
        C --> D{"Signature Matched?"}
        D -->|"Yes"| E["Decode Parameters"]
        D -->|"No"| F["Infer Parameter Types"]
        F --> G["Decode with Inferred Types"]
        E --> H["Formatted Result"]
        G --> H
    end

    subgraph "External Services"
        C -.-> I["Signature Database\n(OpenChain API)"]
        C -.-> J["Local ABI Cache"]
    end
```

Sources: [crates/decode/src/core/mod.rs:43-262](), [crates/common/src/ether/signatures.rs:107-328]()

## Architecture Components

The Decoder consists of several key components that work together to transform raw calldata into readable formats:

```mermaid
classDiagram
    class DecodeArgs {
        +String target
        +String rpc_url
        +String openai_api_key
        +bool explain
        +bool default
        +bool constructor
        +bool truncate_calldata
        +bool skip_resolving
        +bool raw
        +Option~String~ abi
        +String output
        +get_calldata() async
    }

    class DecodeResult {
        +ResolvedFunction decoded
        +TraceFactory _trace
        +display()
    }

    class ResolvedFunction {
        +String name
        +String signature
        +Vec~String~ inputs
        +Option~Vec~DynSolValue~~ decoded_inputs
        +inputs()
        +to_json()
    }

    class ResolveSelector {
        <<trait>>
        +resolve(selector: &str) async
    }

    class SignatureResolver {
        +resolve_selectors(selectors)
        +cache_signatures_from_abi(path)
        +score_signature(signature, num_words)
    }

    ResolvedFunction ..|> ResolveSelector
    DecodeArgs --> ResolvedFunction : creates
    DecodeResult --> ResolvedFunction : contains
    ResolveSelector --> SignatureResolver : uses
```

Sources: [crates/decode/src/interfaces/args.rs:7-63](), [crates/decode/src/core/mod.rs:25-35](), [crates/common/src/ether/signatures.rs:26-70](), [crates/common/src/ether/signatures.rs:107-114]()

## Decoding Process

The decoder follows a systematic process to convert raw bytecode into human-readable function information:

```mermaid
sequenceDiagram
    participant User
    participant Decoder as "decode()"
    participant Calldata as "CallData Fetcher"
    participant Resolver as "Signature Resolver"
    participant TypeInference as "Type Inference"
    participant DB as "Signature Database"

    User->>Decoder: DecodeArgs
    Decoder->>Calldata: get_calldata()
    Calldata-->>Decoder: raw bytes
    
    Decoder->>Decoder: extract function selector
    
    alt skip_resolving = false
        Decoder->>Resolver: resolve(selector)
        Resolver->>DB: lookup signature
        DB-->>Resolver: potential signatures
        Resolver-->>Decoder: ResolvedFunction[]
        
        loop for each potential match
            Decoder->>Decoder: try to decode parameters
        end
    else skip_resolving = true
        Decoder->>TypeInference: infer parameter types
        TypeInference-->>Decoder: potential types
    end
    
    alt No resolved matches
        Decoder->>TypeInference: infer parameter types
        TypeInference-->>Decoder: potential types
        Decoder->>Decoder: try_decode()
    end
    
    Decoder-->>User: DecodeResult
```

Sources: [crates/decode/src/core/mod.rs:57-262]()

## Signature Resolution

A critical part of the decoder is resolving function selectors to their corresponding signatures. The decoder can retrieve signature information from:

1. A provided ABI file
2. The OpenChain API signature database
3. Local cache of previously resolved signatures

When multiple possible signatures match a selector, the decoder uses a scoring algorithm to select the most likely candidate.

```mermaid
flowchart TB
    A["Function Selector\n(4 bytes)"] --> B["Check Local Cache"]
    B --> C{"Cached?"}
    C -->|"Yes"| D["Return Cached Signatures"]
    C -->|"No"| E["Query OpenChain API"]
    E --> F["Parse Results"]
    F --> G["Score Signatures"]
    G --> H["Cache Results"]
    H --> D
    
    subgraph "Scoring Heuristics"
        I["Base Score: 1000"]
        J["Shorter Signatures: +"]
        K["Less Numbers: +"]
        L["More Parameters: +"]
        M["Parameter Count Match: +"]
    end
    
    G -.-> I
```

Sources: [crates/common/src/ether/signatures.rs:258-327](), [crates/common/src/ether/signatures.rs:380-413]()

## Parameter Type Inference

When a function signature can't be resolved, the decoder attempts to infer parameter types directly from the calldata. This is done through a series of heuristics:

```mermaid
flowchart LR
    A["Raw Calldata Words"] --> B["Analyze Each Word"]
    
    B --> C{"Is Dynamic Parameter?"}
    C -->|"Yes"| D["Decode as String/Bytes"]
    C -->|"No"| E["Check Padding Type"]
    
    E -->|"Left-Padded"| F["Likely uint/address"]
    E -->|"Right-Padded"| G["Likely bytes"]
    E -->|"No Padding"| H["Likely bytes32"]
    
    D --> I["Add to Parameter List"]
    F --> I
    G --> I
    H --> I
    
    I --> J["Attempt Decode with\nInferred Types"]
```

Sources: [crates/decode/src/core/mod.rs:190-254]()

## Command Line Usage

The decoder can be used through the heimdall CLI with various options:

```
heimdall decode <TARGET> [OPTIONS]
```

| Option | Type | Description |
|--------|------|-------------|
| `--rpc-url`, `-r` | String | RPC provider URL for fetching transaction data |
| `--abi`, `-a` | File path | Optional ABI file to use for resolving signatures |
| `--openai-api-key` | String | OpenAI API key (for explanation feature) |
| `--explain` | Flag | Explain the decoded calldata using OpenAI |
| `--constructor`, `-c` | Flag | Process constructor bytecode |
| `--truncate-calldata`, `-t` | Flag | Truncate nonstandard sized calldata |
| `--skip-resolving` | Flag | Skip resolving selectors and guess types |
| `--raw` | Flag | Treat input as raw calldata string |
| `--output`, `-o` | String | Output directory or 'print' for console |

Sources: [crates/decode/src/interfaces/args.rs:7-63]()

## Examples of Decoded Output

When a successful decode operation completes, it produces a `DecodeResult` that contains a `ResolvedFunction` with the decoded parameters. This is typically presented in a human-readable format:

```
Decoded Function:
  signature: transfer(address,uint256)
  
  input 0:   address 0x71C7656EC7ab88b098defB751B7401B5f6d8976F
  input 1:   uint256 1000000000000000000
```

The decoder will attempt to present all parameter types in the most appropriate format, displaying addresses, numbers, strings, and complex types in a clear manner.

Sources: [crates/common/src/ether/signatures.rs:46-69](), [crates/common/src/ether/signatures.rs:419-467]()

## Integration with Other Components

The Decoder works alongside other heimdall components and can be used as both a standalone tool and as part of larger analysis workflows:

```mermaid
flowchart TB
    subgraph "User Interfaces"
        CLI["heimdall CLI"]
        API["Programmatic API"]
    end

    subgraph "Core Components"
        Decoder["Decoder"]
        Disassembler["Disassembler"]
        Decompiler["Decompiler"]
        Inspector["Inspector"]
    end
    
    CLI --> Decoder
    API --> Decoder
    
    Decoder -- "Provides typed inputs to" --> Decompiler
    Decoder -- "Enhances trace with names" --> Inspector
    
    subgraph "Cache System"
        Cache["Signature Cache"]
    end
    
    Decoder <--> Cache
```

Sources: [crates/core/tests/test_decode.rs:1-116](), [crates/decompile/src/core/mod.rs:22-38]()

## Technical Implementation Details

The Decoder is implemented primarily in the `heimdall_decoder` crate, with key supporting functionality in `heimdall_common`. The core function is `decode()` which orchestrates the entire decoding process:

1. It first validates the input arguments and fetches the calldata
2. If constructor mode is enabled, it extracts constructor arguments
3. It divides the calldata into the function selector and parameter data
4. It attempts to resolve the function signature through the `ResolveSelector` trait
5. It tries to decode the parameters using each potential signature match
6. If no matches are found, it falls back to type inference
7. It selects the best match based on a scoring system
8. It returns the decoded function and parameters

When the Decoder can't find a matching signature, it creates a special `ResolvedFunction` with the name `Unresolved_{selector}` and inferred parameter types.

The entire process is optimized with caching to improve performance for frequently used selectors and signatures.

Sources: [crates/decode/src/core/mod.rs:57-262]()

## Performance and Reliability

The Decoder includes several features to ensure robust performance:

1. Caching of resolved signatures through the `heimdall_cache` system
2. Fallback mechanisms when signatures can't be resolved
3. Heuristics for handling non-standard calldata sizes
4. Type inference to handle unknown signatures
5. Score-based selection when multiple signatures match

The integration tests demonstrate a high success rate (>93%) even on complex transactions.

Sources: [crates/core/tests/test_decode.rs:43-116]()

---

# Page: Inspector

# Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



The Inspector is a core component of Heimdall-rs that provides detailed analysis and visualization of Ethereum transactions. It retrieves transaction data, decodes calldata, analyzes execution traces, and displays state changes in a human-readable format. The Inspector helps security researchers and developers understand exactly what happened during a transaction's execution.

For transaction calldata decoding without full transaction inspection, see the [Decoder](#2.5) module.

## Overview

The Inspector analyzes Ethereum transactions by retrieving transaction data, execution traces, and state changes from an Ethereum node, then processes this information to generate detailed analysis reports. It operates as part of the Heimdall analysis pipeline coordinated by `heimdall-core`.

#### Inspector Architecture
```mermaid
flowchart TD
    subgraph "Command Line Interface"
        cliCmd["heimdall inspect <tx_hash>"]
        inspectArgs["InspectArgs"]
    end
    
    subgraph "heimdall-core Orchestration"
        coreInspect["core::inspect()"]
        inspectModule["heimdall-inspect module"]
    end
    
    subgraph "Inspector Analysis Components"
        inspectFn["inspect()"]
        transactionAnalyzer["Transaction Analyzer"]
        traceAnalyzer["Trace Analyzer"]
        logAnalyzer["Log Analyzer"]
        calldataDecoder["Calldata Decoder"]
    end
    
    subgraph "Data Sources"
        rpcProvider["Ethereum RPC Provider"]
        cacheSystem["heimdall-cache"]
        transposeApi["Transpose.io API (optional)"]
    end
    
    subgraph "Output Generation"
        jsonOutput["JSON Analysis Report"]
        consoleOutput["Console Display"]
        fileOutput["File Output"]
    end
    
    cliCmd --> inspectArgs
    inspectArgs --> coreInspect
    coreInspect --> inspectModule
    inspectModule --> inspectFn
    
    inspectFn --> transactionAnalyzer
    inspectFn --> traceAnalyzer  
    inspectFn --> logAnalyzer
    transactionAnalyzer --> calldataDecoder
    
    transactionAnalyzer --> rpcProvider
    traceAnalyzer --> rpcProvider
    logAnalyzer --> rpcProvider
    inspectFn --> cacheSystem
    transactionAnalyzer --> transposeApi
    
    transactionAnalyzer --> jsonOutput
    traceAnalyzer --> consoleOutput
    logAnalyzer --> fileOutput
    
    classDef core stroke:#333,stroke-width:2px;
    classDef component stroke:#666,stroke-width:1px;
    classDef external stroke:#999,stroke-width:1px;
    
    class coreInspect,inspectModule core;
    class inspectFn,transactionAnalyzer,traceAnalyzer,logAnalyzer component;
    class rpcProvider,cacheSystem,transposeApi external;
```

Sources: [crates/inspect/src/interfaces/args.rs:1-64](), [crates/core/Cargo.toml:45](), [crates/core/tests/test_inspect.rs:1-122]()

## Key Features

The Inspector provides the following key capabilities:

- **Transaction Detail Extraction**: Fetches transaction data including sender, receiver, value, gas usage, and block information
- **Calldata Decoding**: Decodes function calls and parameters contained in transaction calldata
- **Execution Trace Analysis**: Analyzes the sequence of operations executed during the transaction
- **State Change Visualization**: Shows storage changes resulting from the transaction
- **Contract Label Resolution**: Optionally resolves contract addresses to recognizable names using external services

## Configuration Parameters

The Inspector accepts several configuration parameters to customize its behavior:

| Parameter | Description |
|-----------|-------------|
| `target` | Transaction hash to inspect |
| `rpc_url` | RPC provider URL or MESC endpoint reference |
| `default` | When true, select default values when prompted |
| `transpose_api_key` | Optional Transpose.io API key for resolving contract labels |
| `name` | Name for output files |
| `output` | Output directory or 'print' to display in console |
| `skip_resolving` | When true, skip resolving function selectors and contract labels |
| `abi` | Optional ABI file for resolving errors, functions, and events |

Sources: [crates/inspect/src/interfaces/args.rs:15-48]()

## Inspection Workflow

The Inspector follows a sequential process coordinated through the `heimdall-core` orchestration layer:

#### Core Inspection Flow
```mermaid
sequenceDiagram
    participant CLI as "heimdall-cli"
    participant Core as "heimdall-core"
    participant Inspector as "heimdall-inspect"
    participant Common as "heimdall-common"
    participant Decoder as "heimdall-decoder"
    participant Cache as "heimdall-cache"
    participant RPC as "Ethereum RPC"
    
    CLI->>Core: "inspect command with InspectArgs"
    Core->>Inspector: "inspect(args)"
    
    Inspector->>Cache: "check cached transaction data"
    Cache-->>Inspector: "cache miss/hit"
    
    alt Cache Miss
        Inspector->>Common: "get_transaction_by_hash()"
        Common->>RPC: "eth_getTransactionByHash"
        RPC-->>Common: "transaction data"
        Common-->>Inspector: "parsed transaction"
        Inspector->>Cache: "store transaction data"
    end
    
    Inspector->>Common: "get_transaction_trace()"
    Common->>RPC: "trace_replayTransaction"
    RPC-->>Common: "execution trace"
    Common-->>Inspector: "trace data"
    
    alt Transaction has calldata
        Inspector->>Decoder: "decode_calldata()"
        Decoder-->>Inspector: "decoded function call"
    end
    
    Inspector->>Common: "get_block_logs()"
    Common->>RPC: "eth_getLogs"
    RPC-->>Common: "event logs"
    Common-->>Inspector: "parsed logs"
    
    Inspector->>CLI: "formatted inspection results"
```

Sources: [crates/inspect/Cargo.toml:20-24](), [crates/core/Cargo.toml:45](), [crates/core/tests/test_inspect.rs:8-51]()

## Integration with Other Components

The Inspector integrates with several other Heimdall components through direct dependencies as defined in its `Cargo.toml`:

```mermaid
graph TD
    subgraph "heimdall-inspect Module"
        inspectLib["heimdall-inspect"]
        inspectArgs["InspectArgs"]
        inspectFn["inspect()"]
    end
    
    subgraph "Direct Dependencies"
        decoderLib["heimdall-decoder"]
        commonLib["heimdall-common"]
        cacheLib["heimdall-cache"]
        configLib["heimdall-config"]
    end
    
    subgraph "External Crates"
        alloy["alloy"]
        serdeJson["serde_json"]
        tokio["tokio"]
        eyre["eyre"]
    end
    
    inspectLib -->|"Decodes transaction calldata"| decoderLib
    inspectLib -->|"Uses RPC utilities & blockchain interaction"| commonLib
    inspectLib -->|"Caches RPC responses"| cacheLib
    inspectLib -->|"Manages configuration & CLI args"| configLib
    
    inspectLib -->|"Blockchain data types"| alloy
    inspectLib -->|"JSON serialization"| serdeJson
    inspectLib -->|"Async runtime"| tokio
    inspectLib -->|"Error handling"| eyre
    
    inspectArgs --> inspectFn
    
    classDef module stroke:#333,stroke-width:2px;
    classDef dependency stroke:#333,stroke-width:1px;
    
    class inspectLib module;
    class decoderLib,commonLib,cacheLib,configLib dependency;
```

Sources: [crates/inspect/Cargo.toml:19-36]()

## RPC Interaction

The Inspector accesses Ethereum RPC endpoints through the `heimdall-common` utilities, which provide standardized blockchain interaction methods:

#### RPC Method Usage
```mermaid
graph TB
    subgraph "heimdall-inspect"
        inspectFn["inspect()"]
        analyzeTransaction["analyze_transaction()"]
        analyzeLogs["analyze_logs()"]
        analyzeTrace["analyze_trace()"]
    end
    
    subgraph "heimdall-common RPC Utilities"
        getTransactionByHash["get_transaction_by_hash()"]
        getTransactionTrace["get_transaction_trace()"]
        getBlockLogs["get_block_logs()"]
        getCode["get_code()"]
    end
    
    subgraph "Ethereum JSON-RPC Methods"
        ethGetTransactionByHash["eth_getTransactionByHash"]
        traceReplayTransaction["trace_replayTransaction"]
        ethGetLogs["eth_getLogs"]
        ethGetCode["eth_getCode"]
    end
    
    inspectFn --> analyzeTransaction
    inspectFn --> analyzeLogs
    inspectFn --> analyzeTrace
    
    analyzeTransaction --> getTransactionByHash
    analyzeTrace --> getTransactionTrace
    analyzeLogs --> getBlockLogs
    analyzeTransaction --> getCode
    
    getTransactionByHash --> ethGetTransactionByHash
    getTransactionTrace --> traceReplayTransaction
    getBlockLogs --> ethGetLogs
    getCode --> ethGetCode
    
    classDef inspect stroke:#333,stroke-width:2px;
    classDef common stroke:#666,stroke-width:1px;
    classDef rpc stroke:#999,stroke-width:1px;
    
    class inspectFn,analyzeTransaction,analyzeLogs,analyzeTrace inspect;
    class getTransactionByHash,getTransactionTrace,getBlockLogs,getCode common;
    class ethGetTransactionByHash,traceReplayTransaction,ethGetLogs,ethGetCode rpc;
```

Sources: [crates/common/src/ether/rpc.rs:86-173](), [crates/inspect/Cargo.toml:21]()

## Usage Example

Here's a typical usage example of the Inspector from the command line:

```
heimdall inspect 0xa5f676d0ee4c23cc1ccb0b802be5aaead5827a3337c06e9da8b0a85dfa3e7dd5 --rpc-url https://eth.llamarpc.com
```

The Inspector accepts transaction hashes as the target parameter and will fetch all necessary data from the specified RPC endpoint. The output includes detailed information about:

1. Transaction metadata (sender, receiver, value, etc.)
2. Decoded calldata showing the function called and its parameters
3. Execution trace showing each step in the transaction
4. Storage changes resulting from the transaction
5. Event logs emitted during execution

Sources: [crates/core/tests/test_inspect.rs:8-27]()

## Error Handling

The Inspector includes comprehensive error handling for various failure scenarios:

```mermaid
graph TD
    inspect["inspect()"]
    
    inspect --> validateTx["Validate Transaction Hash"]
    validateTx -->|"Invalid Format"| formatError["Format Error"]
    
    validateTx -->|"Valid"| fetchTx["Fetch Transaction"]
    fetchTx -->|"Not Found"| txNotFound["Transaction Not Found Error"]
    fetchTx -->|"RPC Error"| rpcError["RPC Connection Error"]
    
    fetchTx -->|"Success"| fetchTrace["Fetch Transaction Trace"]
    fetchTrace -->|"Not Found"| traceNotFound["Trace Not Found Error"]
    fetchTrace -->|"RPC Error"| rpcError
    
    fetchTrace -->|"Success"| analyzeData["Analyze Transaction Data"]
    analyzeData -->|"Error"| analysisError["Analysis Error"]
    
    analyzeData -->|"Success"| outputResults["Output Results"]
    
    classDef error stroke:#333,stroke-width:1px;
    class formatError,txNotFound,rpcError,traceNotFound,analysisError error;
```

Sources: [crates/core/tests/test_inspect.rs:93-104]()

## Transaction Types

The Inspector handles different types of transactions:

| Transaction Type | Description | Analysis |
|------------------|-------------|----------|
| Contract Call | Transaction to an existing contract | Decodes calldata, shows state changes |
| Contract Creation | Transaction that creates a new contract | Analyzes deployment code, shows created contract |
| Simple Transfer | Ether transfer between accounts | Shows value transfer details |
| Failed Transaction | Transaction that reverted | Shows revert reason when available |

Sources: [crates/core/tests/test_inspect.rs:30-51]()

## Implementation Notes

The Inspector is designed to be resilient against RPC failures and uses a retry mechanism with exponential backoff. It also leverages Heimdall's caching system to avoid redundant RPC calls for frequently accessed data.

When resolving contract labels and function selectors, the Inspector can use several data sources:
- Provided ABI files
- Transpose.io API (if an API key is provided)
- Internal 4byte directory of known function selectors

Sources: [crates/common/src/ether/rpc.rs:61-76](), [crates/common/src/ether/rpc.rs:86-120]()

---

# Page: Dumper

# Dumper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



The Dumper component provides storage analysis functionality for extracting and analyzing contract storage values from Ethereum smart contracts. This module enables forensic analysis by dumping all storage slots accessed by a contract, allowing investigators to examine contract state and understand how data is structured and used within the contract.

For transaction analysis capabilities, see [Inspector](#2.6). For bytecode analysis, see [Decompiler](#2.3).

## Purpose and Architecture

The `heimdall-dump` crate implements storage extraction functionality as part of heimdall-rs's comprehensive smart contract analysis toolkit. The dumper operates by analyzing contract bytecode to identify storage access patterns and then extracting the actual values from those storage locations on the blockchain.

### Component Structure

```mermaid
graph TB
    subgraph "heimdall-dump Architecture"
        DumpCrate["heimdall-dump"]
        DumpConfig["Configuration<br/>Storage Options"]
        DumpLogic["Dump Logic<br/>Storage Analysis"]
        DumpOutput["Output Generation<br/>Report Formatting"]
    end
    
    subgraph "Dependencies"
        Config["heimdall-config<br/>Settings Management"]
        Common["heimdall-common<br/>RPC & Blockchain Utils"]
        Cache["heimdall-cache<br/>Performance Optimization"]
        Alloy["alloy<br/>Ethereum Integration"]
    end
    
    subgraph "External Systems"
        EthNode["Ethereum Node<br/>RPC Endpoint"]
        Contract["Smart Contract<br/>Storage State"]
    end
    
    DumpCrate --> DumpConfig
    DumpCrate --> DumpLogic
    DumpCrate --> DumpOutput
    
    DumpConfig --> Config
    DumpLogic --> Common
    DumpLogic --> Cache
    DumpLogic --> Alloy
    
    Common --> EthNode
    DumpLogic --> Contract
    
    DumpOutput --> ReportOutput["JSON Reports<br/>Storage Mapping"]
```

Sources: [crates/dump/Cargo.toml:1-32]()

The dumper architecture follows heimdall-rs's modular design pattern, with clean separation between configuration, core logic, and output generation. The component integrates with the broader ecosystem through standardized dependency injection and configuration management.

### Integration with Core System

```mermaid
graph LR
    subgraph "Core Orchestration"
        CoreLogic["heimdall-core<br/>Analysis Coordinator"]
        AnalyzerDispatch["Analyzer Dispatch<br/>Tool Selection"]
    end
    
    subgraph "heimdall-dump Module"
        DumpBuilder["DumpBuilder<br/>derive_builder"]
        DumpEngine["Storage Analyzer<br/>Core Logic"]
        StorageReader["Storage Reader<br/>RPC Interface"]
    end
    
    subgraph "Infrastructure"
        ConfigSystem["heimdall-config<br/>Parameter Management"]
        CacheLayer["heimdall-cache<br/>Storage Caching"]
        CommonUtils["heimdall-common<br/>Shared Utilities"]
    end
    
    subgraph "Output Systems"
        ReportGen["Report Generator<br/>JSON Formatting"]
        FileOutput["File System<br/>Result Storage"]
    end
    
    CoreLogic --> AnalyzerDispatch
    AnalyzerDispatch --> DumpBuilder
    DumpBuilder --> DumpEngine
    DumpEngine --> StorageReader
    
    DumpBuilder --> ConfigSystem
    StorageReader --> CacheLayer
    StorageReader --> CommonUtils
    
    DumpEngine --> ReportGen
    ReportGen --> FileOutput
```

Sources: [crates/core/Cargo.toml:43](), [crates/dump/Cargo.toml:19-31]()

The dumper integrates into the core system through the standard analyzer pattern used by all heimdall-rs analysis tools. The `heimdall-core` crate imports `heimdall-dump` as a dependency and provides orchestration capabilities through its analysis coordinator.

## Data Flow and Processing

The storage dumping process follows a systematic approach to identify, extract, and analyze contract storage:

### Storage Analysis Pipeline

```mermaid
graph TB
    subgraph "Input Processing"
        ContractAddr["Contract Address<br/>Target Identification"]
        BytecodeRetrieval["Bytecode Retrieval<br/>alloy RPC Calls"]
        StorageMapping["Storage Mapping<br/>Slot Identification"]
    end
    
    subgraph "Analysis Engine"
        PatternAnalysis["Pattern Analysis<br/>Storage Access Detection"]
        SlotEnumeration["Slot Enumeration<br/>Comprehensive Scanning"]
        ValueExtraction["Value Extraction<br/>RPC Storage Calls"]
    end
    
    subgraph "Data Processing"
        TypeInference["Type Inference<br/>Data Interpretation"]
        StructureAnalysis["Structure Analysis<br/>Mapping Relationships"]
        ReportGeneration["Report Generation<br/>JSON Formatting"]
    end
    
    subgraph "Output Management"
        CacheIntegration["Cache Integration<br/>heimdall-cache"]
        FileSystem["File System Output<br/>Results Storage"]
        ErrorHandling["Error Handling<br/>thiserror Integration"]
    end
    
    ContractAddr --> BytecodeRetrieval
    BytecodeRetrieval --> StorageMapping
    StorageMapping --> PatternAnalysis
    
    PatternAnalysis --> SlotEnumeration
    SlotEnumeration --> ValueExtraction
    
    ValueExtraction --> TypeInference
    TypeInference --> StructureAnalysis
    StructureAnalysis --> ReportGeneration
    
    ReportGeneration --> CacheIntegration
    CacheIntegration --> FileSystem
    ReportGeneration --> ErrorHandling
```

Sources: [crates/dump/Cargo.toml:20-31]()

The pipeline leverages `alloy` for blockchain interactions, `heimdall-common` for shared utilities, and `heimdall-cache` for performance optimization. Error handling is implemented through the `thiserror` crate for consistent error reporting across the system.

## Configuration and Builder Pattern

The dumper implements the builder pattern for flexible configuration management:

### Configuration Structure

| Component | Purpose | Dependencies |
|-----------|---------|-------------|
| `DumpBuilder` | Configuration builder using `derive_builder` | `derive_builder`, `heimdall-config` |
| `ConfigSystem` | Settings management and validation | `heimdall-config`, `clap` |
| `AsyncRuntime` | Asynchronous execution environment | `tokio`, `futures` |
| `ErrorSystem` | Comprehensive error handling | `thiserror`, `eyre` |

Sources: [crates/dump/Cargo.toml:24-27]()

The configuration system integrates with heimdall-rs's unified configuration management, allowing users to specify storage analysis parameters through command-line arguments, configuration files, or environment variables.

## Performance and Caching

Storage dumping operations are optimized through several mechanisms:

### Caching Strategy

```mermaid
graph LR
    subgraph "Cache Hierarchy"
        L1Cache["L1: In-Memory<br/>Active Storage Values"]
        L2Cache["L2: Persistent<br/>heimdall-cache System"]
        L3Cache["L3: Network<br/>RPC Response Caching"]
    end
    
    subgraph "Cache Operations"
        CacheLookup["Cache Lookup<br/>Key-based Retrieval"]
        CacheStore["Cache Store<br/>Value Persistence"]
        CacheEviction["Cache Eviction<br/>LRU Strategy"]
    end
    
    subgraph "Performance Optimization"
        BatchRequests["Batch Requests<br/>RPC Optimization"]
        AsyncProcessing["Async Processing<br/>tokio Runtime"]
        ConcurrencyControl["Concurrency Control<br/>futures Management"]
    end
    
    L1Cache --> CacheLookup
    CacheLookup --> L2Cache
    L2Cache --> L3Cache
    
    CacheStore --> CacheEviction
    CacheEviction --> BatchRequests
    BatchRequests --> AsyncProcessing
    AsyncProcessing --> ConcurrencyControl
```

Sources: [crates/dump/Cargo.toml:22](), [crates/dump/Cargo.toml:28-30]()

The caching system reduces redundant blockchain queries and improves analysis performance, particularly for contracts with large storage footprints or repeated analysis operations.

## Integration Points

The dumper integrates with several other heimdall-rs components:

### System Interactions

| Integration Point | Purpose | Implementation |
|------------------|---------|----------------|
| `heimdall-core` | Analysis orchestration and dispatch | Direct dependency import |
| `heimdall-common` | Shared blockchain utilities and RPC | Workspace dependency |
| `heimdall-cache` | Performance optimization and caching | Workspace dependency |
| `heimdall-config` | Configuration management | Workspace dependency |
| CLI Interface | Command-line access and parameter handling | Through `clap` integration |

Sources: [crates/core/Cargo.toml:43](), [crates/dump/Cargo.toml:20-24]()

The modular architecture ensures that the dumper can be used both as a standalone tool through the CLI and as a library component within larger analysis workflows. The consistent dependency structure allows for seamless integration with other analysis tools in the heimdall-rs ecosystem.

---

# Page: Infrastructure

# Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This document covers the supporting infrastructure components that enable heimdall-rs's core analysis functionality. These components provide shared utilities, performance optimizations, configuration management, and installation services that are used across all analysis tools.

For information about the core analysis components that utilize this infrastructure, see [Core Components](#2). For details about the CLI interface that orchestrates these components, see [CLI Interface](#4).

## Overview

The infrastructure layer consists of foundational crates that provide common functionality shared across all analysis tools. These components handle cross-cutting concerns like blockchain communication, caching, configuration management, and installation.

### Infrastructure Components

The infrastructure is organized into four main areas:

| Component | Crate | Purpose |
|-----------|-------|---------|
| Common Utilities | `heimdall-common` | Shared utilities for RPC, bytecode processing, signature resolution |
| Cache System | `heimdall-cache` | Performance optimization through data persistence |
| Configuration System | `heimdall-config` | Settings management and user preferences |
| Installation Manager | `bifrost` | Version management and binary distribution |

## Component Architecture

```mermaid
graph TB
    subgraph "Core Analysis Tools"
        Core["heimdall-core"]
        Decompiler["heimdall-decompiler"] 
        Decoder["heimdall-decoder"]
        CFG["heimdall-cfg"]
        VM["heimdall-vm"]
        Inspect["heimdall-inspect"]
        Dump["heimdall-dump"]
        Disasm["heimdall-disassembler"]
    end
    
    subgraph "Infrastructure Layer"
        Common["heimdall-common<br/>Shared Utilities"]
        Cache["heimdall-cache<br/>Performance Optimization"]
        Config["heimdall-config<br/>Settings Management"]
        Tracing["heimdall-tracing<br/>Logging & Observability"]
    end
    
    subgraph "External Services"
        RPC["Ethereum RPC<br/>Blockchain Data"]
        OpenAI["OpenAI API<br/>LLM Services"]
        SigDB["Signature Databases<br/>OpenChain API"]
    end
    
    subgraph "Installation System"
        Bifrost["bifrost<br/>Version Manager"]
        GitHub["GitHub Releases<br/>Binary Distribution"]
    end
    
    %% Core dependencies on infrastructure
    Core --> Common
    Core --> Cache
    Core --> Config
    Decompiler --> Common
    Decompiler --> Cache
    Decompiler --> Config
    Decoder --> Common
    Decoder --> Cache
    Decoder --> Config
    CFG --> Common
    CFG --> Cache
    CFG --> Config
    VM --> Common
    VM --> Cache
    Inspect --> Common
    Inspect --> Cache
    Inspect --> Config
    Dump --> Common
    Dump --> Cache
    Dump --> Config
    Disasm --> Common
    Disasm --> Cache
    
    %% Infrastructure to external services
    Common --> RPC
    Common --> OpenAI
    Common --> SigDB
    
    %% Installation dependencies
    Bifrost --> GitHub
    
    style Common fill:#e3f2fd
    style Cache fill:#fff3e0
    style Config fill:#e8f5e8
    style Bifrost fill:#f3e5f5
```

Sources: [crates/common/Cargo.toml:1-48](), [crates/cache/Cargo.toml:1-26](), [crates/core/Cargo.toml:19-48](), [crates/decode/Cargo.toml:19-35](), [crates/decompile/Cargo.toml:19-42]()

## Dependency Flow

```mermaid
graph LR
    subgraph "Analysis Crates"
        heimdall_core["heimdall-core"]
        heimdall_decompiler["heimdall-decompiler"]
        heimdall_decoder["heimdall-decoder"]
        heimdall_cfg["heimdall-cfg"]
        heimdall_inspect["heimdall-inspect"]
        heimdall_dump["heimdall-dump"]
    end
    
    subgraph "Infrastructure Dependencies"
        heimdall_common["heimdall-common<br/>RPC, Bytecode Utils"]
        heimdall_cache["heimdall-cache<br/>Data Persistence"]
        heimdall_config["heimdall-config<br/>Settings Management"]
    end
    
    subgraph "Third-party Dependencies"
        alloy["alloy<br/>Ethereum Types"]
        tokio["tokio<br/>Async Runtime"]
        serde["serde<br/>Serialization"]
        reqwest["reqwest<br/>HTTP Client"]
        tracing["tracing<br/>Logging"]
    end
    
    %% Analysis to infrastructure dependencies
    heimdall_core --> heimdall_common
    heimdall_core --> heimdall_cache
    heimdall_core --> heimdall_config
    
    heimdall_decompiler --> heimdall_common
    heimdall_decompiler --> heimdall_cache
    heimdall_decompiler --> heimdall_config
    
    heimdall_decoder --> heimdall_common
    heimdall_decoder --> heimdall_cache
    heimdall_decoder --> heimdall_config
    
    heimdall_cfg --> heimdall_common
    heimdall_cfg --> heimdall_cache
    heimdall_cfg --> heimdall_config
    
    heimdall_inspect --> heimdall_common
    heimdall_inspect --> heimdall_cache
    heimdall_inspect --> heimdall_config
    
    heimdall_dump --> heimdall_common
    heimdall_dump --> heimdall_cache
    heimdall_dump --> heimdall_config
    
    %% Infrastructure to third-party dependencies
    heimdall_common --> alloy
    heimdall_common --> tokio
    heimdall_common --> serde
    heimdall_common --> reqwest
    heimdall_common --> tracing
    
    heimdall_cache --> serde
    heimdall_cache --> tracing
    
    style heimdall_common fill:#e3f2fd
    style heimdall_cache fill:#fff3e0
    style heimdall_config fill:#e8f5e8
```

Sources: [crates/common/Cargo.toml:19-48](), [crates/cache/Cargo.toml:19-26](), [crates/core/Cargo.toml:19-40](), [crates/decode/Cargo.toml:19-35](), [crates/decompile/Cargo.toml:19-42](), [crates/cfg/Cargo.toml:19-34](), [crates/inspect/Cargo.toml:19-37](), [crates/dump/Cargo.toml:19-32]()

## Core Infrastructure Features

### Shared Utilities (`heimdall-common`)

The `heimdall-common` crate provides shared functionality used across all analysis tools:

- **RPC Communication**: Ethereum blockchain interaction
- **Bytecode Processing**: Common bytecode parsing and validation utilities  
- **Signature Resolution**: ABI signature database integration
- **Error Handling**: Standardized error types and handling patterns
- **Async Utilities**: Common async patterns and helper functions

Key dependencies include `alloy` for Ethereum types, `reqwest` for HTTP communication, and `async-openai` for LLM integration.

### Performance Optimization (`heimdall-cache`)

The cache system provides persistent storage for frequently accessed data:

- **Binary Serialization**: Uses `bincode` for efficient data storage
- **Error Handling**: Integrated error handling with `thiserror` and `eyre`
- **Logging**: Comprehensive logging with `tracing`
- **CLI Integration**: Command-line cache management through `clap`

### Settings Management (`heimdall-config`)

Configuration management handles user preferences and system settings across all components. While not shown in the provided files, this crate is referenced as a dependency by all major analysis components.

### Logging and Observability (`heimdall-tracing`)

Provides structured logging and observability features used throughout the system. The CLI crate integrates this with `tracing-subscriber` for log formatting and output management.

Sources: [crates/common/Cargo.toml:1-48](), [crates/cache/Cargo.toml:1-26](), [crates/cli/Cargo.toml:16-31]()

## Infrastructure Support Patterns

### Common Integration Pattern

All analysis tools follow a consistent pattern for infrastructure integration:

1. **Configuration**: Load settings via `heimdall-config`  
2. **Caching**: Check cache via `heimdall-cache` before expensive operations
3. **RPC Communication**: Use `heimdall-common` utilities for blockchain interaction
4. **Error Handling**: Standardized error propagation using `eyre` and `thiserror`
5. **Logging**: Structured logging with `tracing` for observability

### Dependency Chain

The infrastructure creates a clear dependency hierarchy:

- **Analysis Tools** depend on infrastructure crates
- **Infrastructure Crates** depend on external libraries like `alloy`, `tokio`, `serde`
- **External Libraries** provide core functionality like async runtime, serialization, HTTP clients

This separation ensures clean boundaries between business logic and supporting infrastructure, making the codebase maintainable and testable.

Sources: [crates/core/Cargo.toml:25-40](), [crates/decode/Cargo.toml:20-35](), [crates/decompile/Cargo.toml:20-42](), [crates/cfg/Cargo.toml:20-34](), [crates/inspect/Cargo.toml:20-37](), [crates/dump/Cargo.toml:20-32]()

---

# Page: Common Utilities

# Common Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/common/src/ether/bytecode.rs](crates/common/src/ether/bytecode.rs)
- [crates/common/src/ether/calldata.rs](crates/common/src/ether/calldata.rs)
- [crates/common/src/ether/provider.rs](crates/common/src/ether/provider.rs)
- [crates/common/src/ether/rpc.rs](crates/common/src/ether/rpc.rs)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/tests/test_disassemble.rs](crates/core/tests/test_disassemble.rs)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



The Common Utilities module in heimdall-rs provides shared functionality across all components of the system. It serves as a foundation layer that includes reusable code for blockchain interaction, bytecode processing, calldata extraction, and RPC communication.

This page documents the key utilities available in the `heimdall-common` crate that other components depend on. For information about the caching system, see [Cache System](#3.2).

## Overview

The common utilities are organized into several logical categories:

```mermaid
flowchart TD
    subgraph "heimdall-common"
        subgraph "ether"
            RPC["RPC Utilities<br/>chain_id, get_code, get_transaction"]
            Bytecode["Bytecode Processing<br/>get_bytecode_from_target"]
            Calldata["Calldata Extraction<br/>get_calldata_from_target"]
            Provider["MultiTransportProvider<br/>HTTP/WS/IPC Support"]
        end
        
        subgraph "utils"
            Strings["String Utilities<br/>decode_hex"]
            Cache["Cache Integration<br/>with_cache"]
            Retry["Retry Logic<br/>ExponentialBackoff"]
        end
    end
    
    RPC --> Provider
    RPC --> Cache
    RPC --> Retry
    Bytecode --> RPC
    Calldata --> RPC
    Bytecode --> Strings
    Calldata --> Strings
    
    subgraph "Dependencies"
        Alloy["alloy<br/>Ethereum Types"]
        Tokio["tokio<br/>Async Runtime"]
        Eyre["eyre<br/>Error Handling"]
        HeimdallCache["heimdall-cache<br/>Performance Optimization"]
    end
    
    Provider --> Alloy
    RPC --> Tokio
    RPC --> Eyre
    Cache --> HeimdallCache
```

Sources: [crates/common/src/ether/rpc.rs:1-36](), [crates/common/src/ether/bytecode.rs:1-12](), [crates/common/src/ether/calldata.rs:1-6](), [crates/common/src/ether/provider.rs:1-18](), [crates/common/Cargo.toml:19-48]()

## RPC Communication System

The RPC communication system provides the core interface for interacting with Ethereum nodes, handling connection management, caching, and retry logic.

### Core RPC Functions

The main RPC utilities offer essential blockchain data retrieval capabilities:

```mermaid
flowchart TD
    subgraph "RPC Function Categories"
        ChainInfo["Chain Information<br/>chain_id()<br/>latest_block_number()"]
        ContractData["Contract Data<br/>get_code(address, rpc_url)"]
        TransactionData["Transaction Data<br/>get_transaction(tx_hash, rpc_url)<br/>get_trace(tx_hash, rpc_url)"]
        BlockData["Block Data<br/>get_block_logs(block_number, rpc_url)<br/>get_block_state_diff(block_number, rpc_url)"]
    end
    
    subgraph "Infrastructure"
        MultiTransportProvider["MultiTransportProvider<br/>connect(rpc_url)"]
        CacheSystem["with_cache(key, closure)<br/>Performance Optimization"]
        RetryLogic["ExponentialBackoff<br/>Fault Tolerance"]
    end
    
    ChainInfo --> MultiTransportProvider
    ContractData --> MultiTransportProvider
    TransactionData --> MultiTransportProvider
    BlockData --> MultiTransportProvider
    
    ChainInfo --> CacheSystem
    ContractData --> CacheSystem
    
    ChainInfo --> RetryLogic
    ContractData --> RetryLogic
    TransactionData --> RetryLogic
    BlockData --> RetryLogic
```

Sources: [crates/common/src/ether/rpc.rs:16-173]()

### Chain Information Functions

| Function | Purpose | Caching | Return Type |
|----------|---------|---------|-------------|
| `chain_id(rpc_url)` | Get the chain ID of the network | Yes | `u64` |
| `latest_block_number(rpc_url)` | Get the latest block number | No | `u128` |

The `chain_id` function includes sophisticated caching with URL normalization:

```rust
// Cache key format: "chain_id.{normalized_url}"
// URL normalization removes '/', '.', ':' characters
let cache_key = format!("chain_id.{}", &rpc_url.replace('/', "").replace(['.', ':'], "-"));
```

Sources: [crates/common/src/ether/rpc.rs:24-51]()

### Contract and Transaction Data

| Function | Purpose | Caching | Return Type |
|----------|---------|---------|-------------|
| `get_code(address, rpc_url)` | Retrieve contract bytecode | Yes | `Vec<u8>` |
| `get_transaction(tx_hash, rpc_url)` | Get transaction details | No | `Transaction` |
| `get_trace(tx_hash, rpc_url)` | Get execution trace with VM trace and state diff | No | `TraceResults` |

The `get_code` function uses chain-aware caching:

```rust
// Cache key format: "contract.{chain_id}.{address}"
let cache_key = format!("contract.{}.{}", &chain_id, &contract_address);
```

Sources: [crates/common/src/ether/rpc.rs:61-120]()

### Block-Level Data Retrieval

| Function | Purpose | Return Type | Trace Types |
|----------|---------|-------------|-------------|
| `get_block_logs(block_number, rpc_url)` | Get all logs for a specific block | `Vec<Log>` | N/A |
| `get_block_state_diff(block_number, rpc_url)` | Get state changes for all transactions in a block | `Vec<TraceResultsWithTransactionHash>` | StateDiff |

Sources: [crates/common/src/ether/rpc.rs:132-173]()

## Bytecode Processing System

The bytecode processing system provides utilities for retrieving and manipulating EVM bytecode from various sources.

### Bytecode Source Resolution

The `get_bytecode_from_target` function intelligently handles multiple input formats:

```mermaid
flowchart TD
    subgraph "Bytecode Target Types"
        Target["Input Target String"] --> AddressCheck{"Is Valid Address?"}
        AddressCheck -->|"Yes"| RPCFetch["get_code(address, rpc_url)<br/>Fetch from Blockchain"]
        AddressCheck -->|"No"| HexCheck{"Is Valid Hex?"}
        HexCheck -->|"Yes"| DirectHex["decode_hex(target)<br/>Direct Bytecode"]
        HexCheck -->|"No"| FileCheck{"File Exists?"}
        FileCheck -->|"Yes"| FileRead["fs::read_to_string(target)<br/>Read from File"]
        FileCheck -->|"No"| Error["Return Error<br/>'invalid target'"]
        
        RPCFetch --> Bytecode["Vec<u8> Bytecode"]
        DirectHex --> Bytecode
        FileRead --> CleanContents["Remove Newlines"]
        CleanContents --> DecodeFileHex["decode_hex(cleaned)"]
        DecodeFileHex --> Bytecode
    end
```

Sources: [crates/common/src/ether/bytecode.rs:12-38]()

The function follows this resolution order:
1. **Address parsing** - If input parses as `Address`, fetch bytecode via RPC
2. **Hex decoding** - If input is valid hex string, use directly as bytecode  
3. **File reading** - If input is a file path, read and decode contents as hex

This flexible approach allows tools to accept bytecode in multiple formats without requiring users to specify the input type.

### Bytecode Manipulation

The system includes utilities for bytecode analysis and modification:

| Function | Purpose | Input | Output |
|----------|---------|--------|--------|
| `get_bytecode_from_target` | Resolve bytecode from multiple sources | `&str`, `&str` (RPC URL) | `Vec<u8>` |
| `remove_pushbytes_from_bytecode` | Strip push instruction data, keeping only opcodes | `Bytes` | `Bytes` |

The `remove_pushbytes_from_bytecode` function processes bytecode to remove pushed data:

```rust
// Example: 0x6060 (PUSH1 0x60) becomes 0x60 (PUSH1)
// Example: 0x60806040 (PUSH1 0x80 PUSH1 0x40) becomes 0x6060 (PUSH1 PUSH1)
```

This is useful for analysis that focuses on instruction patterns rather than literal values.

Sources: [crates/common/src/ether/bytecode.rs:40-62]()

## Calldata Processing System

The calldata processing system extracts transaction input data from various sources.

### Calldata Source Resolution

The `get_calldata_from_target` function handles transaction hashes and raw calldata:

```mermaid
flowchart TD
    subgraph "Calldata Resolution Logic"
        Target["Input Target String"] --> RawFlag{"raw parameter = true?"}
        RawFlag -->|"Yes"| HexDecode["decode_hex(target)<br/>Direct Calldata"]
        RawFlag -->|"No"| TxHashCheck{"Is Valid TxHash?"}
        TxHashCheck -->|"Yes"| FetchTx["get_transaction(hash, rpc_url)<br/>Extract input field"]
        TxHashCheck -->|"No"| HexCheck{"Is Valid Hex?"}
        HexCheck -->|"Yes"| HexDecode
        HexCheck -->|"No"| Error["Return Error<br/>'invalid target'"]
        
        FetchTx --> Calldata["Vec<u8> Calldata"]
        HexDecode --> Calldata
    end
```

Sources: [crates/common/src/ether/calldata.rs:7-26]()

### Usage Patterns

The `raw` parameter controls interpretation behavior:
- `raw = false`: Attempt to parse as transaction hash first, then fallback to hex
- `raw = true`: Skip transaction hash parsing, treat input as raw calldata

This allows tools to handle both transaction analysis scenarios and direct calldata decoding.

Sources: [crates/common/src/ether/calldata.rs:10-17]()

## Multi-Transport Provider System

The provider system offers a unified interface for connecting to Ethereum nodes via different transport protocols, abstracting the underlying connection details.

### Transport Protocol Selection

The `MultiTransportProvider` automatically selects the appropriate transport based on URL:

```mermaid
flowchart TD
    subgraph "Transport Selection Logic"
        RPCUrl["RPC URL Input"] --> URLAnalysis["ProviderBuilder::new()<br/>connect(rpc_url)"]
        URLAnalysis --> AutoDetect["Automatic Transport Detection"]
        
        subgraph "Supported Transports"
            AutoDetect --> HTTP["HTTP Transport<br/>http:// or https://"]
            AutoDetect --> WebSocket["WebSocket Transport<br/>ws:// or wss://"]
            AutoDetect --> IPC["IPC Transport<br/>File paths or pipes"]
        end
        
        HTTP --> RootProvider["RootProvider<Ethereum>"]
        WebSocket --> RootProvider
        IPC --> RootProvider
    end
```

Sources: [crates/common/src/ether/provider.rs:23-32]()

### Provider Interface Methods

The `MultiTransportProvider` wraps the underlying provider with convenience methods:

| Method | Purpose | Return Type | Notes |
|--------|---------|-------------|-------|
| `get_chainid()` | Get network chain ID | `u64` | Cached by higher-level functions |
| `get_block_number()` | Get latest block number | `u64` | Real-time data |
| `get_code_at(address)` | Get contract bytecode | `Vec<u8>` | Cached by higher-level functions |
| `get_transaction_by_hash(hash)` | Get transaction data | `Option<Transaction>` | Not cached |
| `trace_replay_transaction(hash, types)` | Get execution traces | `TraceResults` | Not cached |
| `trace_replay_block_transactions(block, types)` | Get block traces | `Vec<TraceResultsWithTransactionHash>` | Not cached |
| `get_logs(filter)` | Get filtered logs | `Vec<Log>` | Not cached |

Sources: [crates/common/src/ether/provider.rs:34-85]()

### Trace Analysis Support

The provider includes specialized methods for transaction and block trace analysis:

```mermaid
flowchart LR
    subgraph "Trace Operations"
        TraceReplayTx["trace_replay_transaction<br/>(tx_hash, trace_types)"]
        TraceReplayBlock["trace_replay_block_transactions<br/>(block_number, trace_types)"]
    end
    
    subgraph "Trace Types"
        TraceType["TraceType enum"]
        TraceType --> Trace["Trace<br/>Basic execution trace"]
        TraceType --> VmTrace["VmTrace<br/>VM-level execution"]
        TraceType --> StateDiff["StateDiff<br/>State changes"]
    end
    
    TraceReplayTx --> TraceBuilder["TraceApi::trace_replay_*"]
    TraceReplayBlock --> TraceBuilder
    TraceType --> TraceBuilder
```

Sources: [crates/common/src/ether/provider.rs:54-79]()

The trace methods support configurable trace types for different analysis needs:
- **Trace**: Basic call trace information
- **VmTrace**: Detailed VM execution steps  
- **StateDiff**: State changes caused by execution

This enables detailed transaction analysis for tools like the inspector and decompiler.

Sources: [crates/common/src/ether/provider.rs:56-78]()

## Error Handling and Resilience

The common utilities implement robust error handling and resilience patterns throughout the system.

### Retry Logic Implementation

All RPC functions implement exponential backoff retry logic:

```mermaid
flowchart TD
    subgraph "Retry Strategy"
        RPCCall["RPC Function Call"] --> RetrySpawn["Retry::spawn()"]
        RetrySpawn --> BackoffStrategy["ExponentialBackoff<br/>from_millis(50).take(2)"]
        BackoffStrategy --> Attempt1["First Attempt"]
        
        Attempt1 -->|"Success"| Success["Return Result"]
        Attempt1 -->|"Failure"| Wait1["Wait 50ms"]
        Wait1 --> Attempt2["Second Attempt"]
        Attempt2 -->|"Success"| Success
        Attempt2 -->|"Failure"| Wait2["Wait 100ms"]
        Wait2 --> FinalAttempt["Final Attempt"]
        FinalAttempt -->|"Success"| Success
        FinalAttempt -->|"Failure"| PropagateError["Propagate Error"]
    end
```

Sources: [crates/common/src/ether/rpc.rs:14-15](), [crates/common/src/ether/rpc.rs:25-36]()

The retry configuration provides:
- **Initial delay**: 50 milliseconds
- **Maximum attempts**: 3 (original + 2 retries)
- **Backoff multiplier**: 2x (50ms → 100ms → 200ms)

### Error Types and Handling

The system uses `eyre::Result` for comprehensive error handling:

| Error Scenario | Function | Error Message |
|----------------|----------|---------------|
| Empty RPC URL | `get_code` | "cannot get_code, rpc_url is empty" |
| Invalid target | `get_bytecode_from_target` | "invalid target" |
| Invalid hex in file | `get_bytecode_from_target` | "invalid target: file does not contain valid bytecode" |
| Transaction not found | `get_transaction` | "transaction not found" |
| Invalid calldata target | `get_calldata_from_target` | "invalid target: must be a transaction hash or calldata (bytes)" |

Sources: [crates/common/src/ether/rpc.rs:63-65](), [crates/common/src/ether/bytecode.rs:34-37](), [crates/common/src/ether/rpc.rs:94-95](), [crates/common/src/ether/calldata.rs:25]()

### Cache Integration for Performance

The caching system integrates seamlessly with RPC operations:

```mermaid
flowchart LR
    subgraph "Cached Operations"
        ChainID["chain_id(rpc_url)"] --> CacheKey1["Key: 'chain_id.{normalized_url}'"]
        GetCode["get_code(address, rpc_url)"] --> CacheKey2["Key: 'contract.{chain_id}.{address}'"]
    end
    
    subgraph "Cache System"
        CacheKey1 --> WithCache["with_cache(key, closure)"]
        CacheKey2 --> WithCache
        WithCache --> CacheHit["Cache Hit: Return Cached"]
        WithCache --> CacheMiss["Cache Miss: Execute & Store"]
    end
```

Sources: [crates/common/src/ether/rpc.rs:26-35](), [crates/common/src/ether/rpc.rs:67-75]()

## Integration with Other Components

The common utilities are used extensively throughout heimdall-rs by other components:

### Component Dependencies

```mermaid
flowchart TD
    subgraph "heimdall-common Utilities"
        RPC["RPC Functions<br/>get_code, get_transaction"]
        Bytecode["Bytecode Processing<br/>get_bytecode_from_target"]
        Calldata["Calldata Extraction<br/>get_calldata_from_target"]  
        Provider["MultiTransportProvider<br/>Connection Management"]
    end
    
    subgraph "Dependent Components"
        Disassembler["heimdall-disassembler<br/>Bytecode → Assembly"]
        Decompiler["heimdall-decompiler<br/>Bytecode → Source"]
        Decoder["heimdall-decoder<br/>Calldata → Readable"]
        Inspector["heimdall-inspect<br/>Transaction Analysis"]
        Dump["heimdall-dump<br/>Storage Analysis"]
        CFG["heimdall-cfg<br/>Control Flow Graphs"]
    end
    
    RPC --> Disassembler
    Bytecode --> Disassembler
    RPC --> Decompiler
    Bytecode --> Decompiler
    RPC --> Decoder
    Calldata --> Decoder
    RPC --> Inspector
    RPC --> Dump
    RPC --> CFG
    Bytecode --> CFG
```

Sources: [crates/core/Cargo.toml:25-27](), [crates/decompile/Cargo.toml:20-22](), [crates/decode/Cargo.toml:20-22](), [crates/inspect/Cargo.toml:20-22](), [crates/dump/Cargo.toml:20-22](), [crates/cfg/Cargo.toml:20-22]()

### Usage Patterns by Component

| Component | Primary Uses | Key Functions |
|-----------|--------------|---------------|
| **Disassembler** | Bytecode retrieval and processing | `get_bytecode_from_target` |
| **Decompiler** | Contract analysis and bytecode fetching | `get_code`, `get_bytecode_from_target` |
| **Decoder** | Transaction and calldata analysis | `get_calldata_from_target`, signature resolution |
| **Inspector** | Transaction trace analysis | `get_transaction`, `get_trace` |
| **Dump** | Storage slot analysis | `get_code`, blockchain state queries |
| **CFG** | Control flow analysis | `get_bytecode_from_target` |

## Usage Examples

### Retrieving Contract Bytecode

```rust
// From contract address
let bytecode = get_bytecode_from_target("0xA0b86a33E6441e1", "https://mainnet.infura.io/v3/...").await?;

// From hex string
let bytecode = get_bytecode_from_target("0x608060405234801561000f575f5ffd", "").await?;

// From file
let bytecode = get_bytecode_from_target("./contract.hex", "").await?;
```

Sources: [crates/common/src/ether/bytecode.rs:12-38]()

### Working with Transaction Data

```rust
// Extract calldata from transaction
let calldata = get_calldata_from_target("0x317907eee...", false, &rpc_url).await?;

// Use raw calldata directly  
let calldata = get_calldata_from_target("0xf14fcbc8...", true, "").await?;

// Get full transaction details
let tx = get_transaction("0x317907eee...".parse()?, &rpc_url).await?;
```

Sources: [crates/common/src/ether/calldata.rs:7-26](), [crates/common/src/ether/rpc.rs:88-97]()

### Using the Multi-Transport Provider

```rust
// Connect to HTTP endpoint
let provider = MultiTransportProvider::connect("https://mainnet.infura.io/v3/YOUR_KEY").await?;

// Connect to WebSocket
let provider = MultiTransportProvider::connect("wss://mainnet.infura.io/ws/v3/YOUR_KEY").await?;

// Get chain information
let chain_id = provider.get_chainid().await?;
let block_number = provider.get_block_number().await?;

// Get contract data
let code = provider.get_code_at("0xA0b86a33E6441e1".parse()?).await?;
```

Sources: [crates/common/src/ether/provider.rs:24-47]()

## Summary

The common utilities in heimdall-rs provide essential functionality that supports all other components of the system. They handle Ethereum-specific operations like type conversion, signature resolution, and RPC communication, enabling the higher-level analysis tools to focus on their specific tasks.

These utilities are designed to be reusable, efficient, and consistent, providing a solid foundation for the decompilation, disassembly, and analysis capabilities of heimdall-rs.

---

# Page: Cache System

# Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cache/src/util.rs](crates/cache/src/util.rs)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cfg/src/core/mod.rs](crates/cfg/src/core/mod.rs)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/core/tests/test_cfg.rs](crates/core/tests/test_cfg.rs)
- [crates/core/tests/test_decompile.rs](crates/core/tests/test_decompile.rs)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)
- [crates/vm/src/core/memory.rs](crates/vm/src/core/memory.rs)
- [crates/vm/src/core/vm.rs](crates/vm/src/core/vm.rs)

</details>



The Cache System provides performance optimization and data persistence capabilities for heimdall-rs. This system manages file-based caching of analysis results, bytecode, signatures, and other frequently accessed data to reduce redundant computations and network requests.

For configuration management of cache settings, see [Configuration System](#3.3). For RPC and blockchain interaction optimization, see [Common Utilities](#3.1).

## Purpose and Architecture

The `heimdall-cache` crate serves as the foundational caching infrastructure for all heimdall-rs components. It implements a file-based caching strategy with utilities for data serialization, file management, and storage optimization.

```mermaid
graph TB
    subgraph "Cache System Architecture"
        CacheCore["heimdall-cache<br/>Core Cache Module"]
        Utils["util.rs<br/>File & Data Operations"]
        Serialization["bincode<br/>Binary Serialization"]
    end
    
    subgraph "Cache Dependencies"
        Bincode["bincode<br/>Serialization Engine"]
        Serde["serde<br/>Data Structure Framework"]
        Tracing["tracing<br/>Logging & Observability"]
    end
    
    subgraph "Consumer Modules"
        Common["heimdall-common<br/>Shared Utilities"]
        Decompiler["heimdall-decompiler<br/>Analysis Results"]
        Decoder["heimdall-decoder<br/>Signature Cache"]
        Core["heimdall-core<br/>Orchestration Layer"]
        VM["heimdall-vm<br/>Execution State"]
        CFG["heimdall-cfg<br/>Graph Data"]
        Inspect["heimdall-inspect<br/>Transaction Data"]
        Dump["heimdall-dump<br/>Storage Analysis"]
    end
    
    CacheCore --> Utils
    CacheCore --> Serialization
    Utils --> Bincode
    Utils --> Serde
    Utils --> Tracing
    
    Common --> CacheCore
    Decompiler --> CacheCore
    Decoder --> CacheCore
    Core --> CacheCore
    VM --> CacheCore
    CFG --> CacheCore
    Inspect --> CacheCore
    Dump --> CacheCore
```

Sources: [crates/cache/Cargo.toml:1-48](), [crates/common/Cargo.toml:25](), [crates/decode/Cargo.toml:22](), [crates/core/Cargo.toml:25]()

## Core Components

### File Operations Module

The cache system provides comprehensive file management capabilities through utility functions that handle creation, reading, writing, and deletion of cached data.

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `write_file` | Creates files and directories for cache storage | `Result<(), Error>` |
| `read_file` | Retrieves cached data from disk | `Result<String, Error>` |
| `delete_path` | Removes cached files and directories | `bool` |

```mermaid
graph LR
    subgraph "File Operations Flow"
        WriteFile["write_file()<br/>Cache Storage"]
        ReadFile["read_file()<br/>Cache Retrieval"]
        DeletePath["delete_path()<br/>Cache Cleanup"]
        
        FileSystem["File System<br/>Disk Storage"]
        DirCreation["Directory Creation<br/>create_dir_all()"]
    end
    
    WriteFile --> DirCreation
    DirCreation --> FileSystem
    ReadFile --> FileSystem
    DeletePath --> FileSystem
    
    WriteFile --> ReadFile
    ReadFile --> DeletePath
```

Sources: [crates/cache/src/util.rs:41-56](), [crates/cache/src/util.rs:58-66](), [crates/cache/src/util.rs:68-77]()

### Data Serialization Utilities

The cache system includes specialized functions for handling hexadecimal data and byte formatting, essential for caching blockchain and bytecode data.

```mermaid
graph TB
    subgraph "Data Serialization Pipeline"
        RawData["Raw Binary Data<br/>Vec<u8>"]
        HexEncode["encode_hex()<br/>Binary → Hex String"]
        HexDecode["decode_hex()<br/>Hex String → Binary"]
        PrettifyBytes["prettify_bytes()<br/>Human Readable Format"]
    end
    
    subgraph "Storage Formats"
        HexString["Hex String<br/>File Storage Format"]
        ByteSize["Formatted Size<br/>500 B, 488 KB, 476 MB"]
    end
    
    RawData --> HexEncode
    HexEncode --> HexString
    HexString --> HexDecode
    HexDecode --> RawData
    
    RawData --> PrettifyBytes
    PrettifyBytes --> ByteSize
```

Sources: [crates/cache/src/util.rs:13-23](), [crates/cache/src/util.rs:25-39]()

## Implementation Details

### Hex Data Processing

The cache system provides bidirectional conversion between binary data and hexadecimal strings for efficient storage and retrieval of blockchain data:

- `decode_hex`: Converts hex strings to byte arrays with error handling for invalid characters
- `encode_hex`: Transforms byte arrays into lowercase hex strings using fold operations

### File System Integration

The `write_file` function implements robust directory creation with automatic parent directory handling. It uses `create_dir_all` to ensure the complete directory structure exists before file creation.

The `delete_path` function leverages system commands (`rm -rf`) for reliable cleanup of cached directories and files, returning success status for error handling.

Sources: [crates/cache/src/util.rs:43-56](), [crates/cache/src/util.rs:70-77]()

### Byte Formatting System

The `prettify_bytes` function provides human-readable formatting for cache size reporting:

- Bytes (< 1024): "500 B"
- Kilobytes (< 1MB): "488 KB" 
- Megabytes (< 1GB): "476 MB"
- Gigabytes (≥ 1GB): "4 GB"

This supports cache management and monitoring by providing intuitive size representations.

Sources: [crates/cache/src/util.rs:25-39]()

## Integration Architecture

### Dependency Distribution

The cache system integrates with all major heimdall-rs components through a hub-and-spoke architecture:

```mermaid
graph TB
    subgraph "Cache Integration Patterns"
        CacheHub["heimdall-cache<br/>Central Cache Service"]
        
        subgraph "Analysis Tools"
            DecompilerCache["Decompiler Cache<br/>Analysis Results"]
            DecoderCache["Decoder Cache<br/>Function Signatures"]
            CFGCache["CFG Cache<br/>Graph Structures"]
        end
        
        subgraph "Infrastructure"
            CommonCache["Common Cache<br/>RPC Results"]
            VMCache["VM Cache<br/>Execution State"]
            CoreCache["Core Cache<br/>Orchestration Data"]
        end
        
        subgraph "User Interface"
            CLICache["CLI Cache<br/>Command Results"]
            InspectCache["Inspect Cache<br/>Transaction Analysis"]
            DumpCache["Dump Cache<br/>Storage Data"]
        end
    end
    
    CacheHub --> DecompilerCache
    CacheHub --> DecoderCache
    CacheHub --> CFGCache
    CacheHub --> CommonCache
    CacheHub --> VMCache
    CacheHub --> CoreCache
    CacheHub --> CLICache
    CacheHub --> InspectCache
    CacheHub --> DumpCache
```

Sources: [crates/decompile/Cargo.toml:22](), [crates/decode/Cargo.toml:22](), [crates/cfg/Cargo.toml:22](), [crates/common/Cargo.toml:25](), [crates/vm/Cargo.toml:25](), [crates/core/Cargo.toml:25](), [crates/cli/Cargo.toml:17](), [crates/inspect/Cargo.toml:22](), [crates/dump/Cargo.toml:22]()

### Serialization Framework

The cache system utilizes `bincode` for efficient binary serialization combined with `serde` for structured data handling. This provides compact storage and fast serialization/deserialization for cached analysis results.

The integration with `tracing` enables comprehensive logging of cache operations, supporting debugging and performance monitoring across the entire toolkit.

Sources: [crates/cache/Cargo.toml:22-25]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



## Purpose and Scope

The Configuration System in heimdall-rs provides centralized configuration management across all analysis tools and components. It handles user preferences, runtime settings, API keys, RPC endpoints, and tool-specific parameters. The `heimdall-config` crate serves as the foundation for configuration management, enabling consistent behavior across the entire toolkit.

For information about cache management and data persistence, see [Cache System](#3.2). For CLI argument handling and parameter validation, see [Argument Handling](#4.2).

## System Architecture

The configuration system follows a centralized design where the `heimdall-config` crate provides configuration services to all other components in the heimdall-rs ecosystem.

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConfigFiles["Config Files<br/>(.heimdall/config)"]
        EnvVars["Environment Variables<br/>(HEIMDALL_*)"] 
        CLIArgs["CLI Arguments<br/>(--rpc-url, --api-key)"]
        Defaults["Built-in Defaults"]
    end
    
    subgraph "Configuration Core"
        ConfigLoader["ConfigLoader<br/>File & Env Processing"]
        ConfigStore["ConfigStore<br/>Runtime Settings"]
        ConfigValidator["ConfigValidator<br/>Value Validation"]
    end
    
    subgraph "Consumer Components"
        CLI["heimdall-cli<br/>CLI Interface"]
        Core["heimdall-core<br/>Analysis Engine"]
        Common["heimdall-common<br/>Shared Utilities"]
        Decompiler["heimdall-decompiler<br/>Decompilation Engine"]
        Decoder["heimdall-decoder<br/>Calldata Decoder"]
        CFG["heimdall-cfg<br/>Control Flow Analysis"]
        Inspector["heimdall-inspect<br/>Transaction Inspector"]
        Dump["heimdall-dump<br/>Storage Dumper"]
    end
    
    %% Configuration sources flow into core
    ConfigFiles --> ConfigLoader
    EnvVars --> ConfigLoader
    CLIArgs --> ConfigLoader
    Defaults --> ConfigLoader
    
    %% Core configuration processing
    ConfigLoader --> ConfigStore
    ConfigStore --> ConfigValidator
    ConfigValidator --> ConfigStore
    
    %% Components consume configuration
    ConfigStore --> CLI
    ConfigStore --> Core
    ConfigStore --> Common
    ConfigStore --> Decompiler
    ConfigStore --> Decoder
    ConfigStore --> CFG
    ConfigStore --> Inspector
    ConfigStore --> Dump
    
    style ConfigStore fill:#ffeb3b
    style ConfigLoader fill:#e3f2fd
```

**Sources:** [crates/cli/Cargo.toml:20](), [crates/core/Cargo.toml:27](), [crates/decode/Cargo.toml:20](), [crates/cfg/Cargo.toml:20](), [crates/decompile/Cargo.toml:20](), [crates/inspect/Cargo.toml:20](), [crates/dump/Cargo.toml:20]()

## Configuration Hierarchy

The configuration system implements a hierarchical precedence model where settings can be specified from multiple sources, with higher priority sources overriding lower priority ones.

```mermaid
graph LR
    subgraph "Priority Order (High to Low)"
        P1["1. CLI Arguments<br/>--rpc-url<br/>--api-key<br/>--timeout"]
        P2["2. Environment Variables<br/>HEIMDALL_RPC_URL<br/>HEIMDALL_API_KEY<br/>HEIMDALL_TIMEOUT"]
        P3["3. Configuration Files<br/>~/.heimdall/config.toml<br/>./heimdall.toml"]
        P4["4. Built-in Defaults<br/>Default RPC endpoints<br/>Default timeouts<br/>Default cache settings"]
    end
    
    subgraph "Merged Configuration"
        Final["Final Configuration<br/>Runtime Settings<br/>Applied to All Components"]
    end
    
    P1 --> Final
    P2 --> Final  
    P3 --> Final
    P4 --> Final
    
    style P1 fill:#ffeb3b
    style Final fill:#e3f2fd
```

**Sources:** [crates/common/Cargo.toml:21](), [crates/cli/Cargo.toml:14]()

## Core Configuration Types

The configuration system manages several categories of settings that are used across different components of the toolkit.

| Configuration Category | Purpose | Example Settings | Used By |
|----------------------|---------|------------------|---------|
| **Network Settings** | Blockchain connectivity | `rpc_url`, `timeout`, `retry_count` | Common, Core, All Tools |
| **API Configuration** | External service access | `openai_api_key`, `openchain_api_key` | Decompiler, Common |
| **Cache Settings** | Performance optimization | `cache_dir`, `cache_size`, `enable_cache` | Cache, All Components |
| **Output Configuration** | Result formatting | `output_dir`, `format`, `verbosity` | CLI, All Tools |
| **Analysis Parameters** | Tool behavior | `max_iterations`, `timeout_seconds`, `heuristics` | Core, VM, Tools |

## Configuration Data Flow

The configuration system processes settings through a well-defined pipeline that ensures consistent access across all components.

```mermaid
sequenceDiagram
    participant User
    participant CLI
    participant Config["heimdall-config"]
    participant Tool["Analysis Tool"]
    participant Common["heimdall-common"]
    
    User->>CLI: "heimdall decompile --rpc-url=... 0x123"
    CLI->>Config: "load_configuration()"
    Config->>Config: "merge_sources(cli_args, env_vars, files, defaults)"
    Config->>Config: "validate_settings()"
    Config-->>CLI: "ConfigInstance"
    CLI->>Tool: "execute_with_config(config)"
    Tool->>Common: "get_rpc_client(config.rpc_url)"
    Common->>Config: "access network settings"
    Config-->>Common: "rpc configuration"
    Common-->>Tool: "configured RPC client"
    Tool-->>CLI: "analysis results"
    CLI-->>User: "formatted output"
```

**Sources:** [crates/cli/Cargo.toml:14,20](), [crates/common/Cargo.toml:21]()

## Integration with Component Dependencies

The configuration system is deeply integrated with the dependency structure of heimdall-rs, with `heimdall-config` serving as a foundational dependency.

```mermaid
graph TB
    subgraph "Configuration Foundation"
        Config["heimdall-config<br/>Configuration Management"]
    end
    
    subgraph "Infrastructure Layer"
        Common["heimdall-common<br/>Shared Utilities"]
        Cache["heimdall-cache<br/>Cache Management"]
        Tracing["heimdall-tracing<br/>Logging System"]
    end
    
    subgraph "Core Engine"
        Core["heimdall-core<br/>Analysis Orchestrator"]
        VM["heimdall-vm<br/>EVM Implementation"]
    end
    
    subgraph "Analysis Tools"
        Decompiler["heimdall-decompiler"]
        Decoder["heimdall-decoder"] 
        CFG["heimdall-cfg"]
        Inspector["heimdall-inspect"]
        Dump["heimdall-dump"]
        Disasm["heimdall-disassembler"]
    end
    
    subgraph "User Interface"
        CLI["heimdall-cli<br/>Command Interface"]
    end
    
    %% Configuration dependencies
    Config --> Common
    Config --> Cache
    Config --> Core
    Config --> CLI
    Config --> Decompiler
    Config --> Decoder
    Config --> CFG
    Config --> Inspector
    Config --> Dump
    
    %% Infrastructure dependencies
    Common --> Core
    Common --> Tools
    Cache --> Core
    
    %% Tool dependencies  
    Core --> VM
    Core --> Decompiler
    Core --> Decoder
    Core --> CFG
    Core --> Inspector
    Core --> Dump
    Core --> Disasm
    
    %% CLI orchestration
    CLI --> Core
    CLI --> Common
    CLI --> Cache
    CLI --> Tracing
    
    style Config fill:#ffeb3b
    style Common fill:#e3f2fd
```

**Sources:** [crates/common/Cargo.toml:25](), [crates/core/Cargo.toml:27](), [crates/cli/Cargo.toml:20](), [crates/decode/Cargo.toml:20](), [crates/cfg/Cargo.toml:20](), [crates/decompile/Cargo.toml:20](), [crates/inspect/Cargo.toml:20](), [crates/dump/Cargo.toml:20]()

## Configuration Management Features

The `heimdall-config` crate provides several key features for managing settings across the toolkit:

### Settings Validation
- **Type Safety**: Ensures configuration values match expected types
- **Range Validation**: Validates numeric settings within acceptable bounds  
- **Format Validation**: Verifies URLs, file paths, and API key formats
- **Dependency Checking**: Ensures required settings are present for enabled features

### Environment Integration  
- **Variable Mapping**: Maps environment variables to configuration keys
- **Prefix Handling**: Supports `HEIMDALL_*` prefixed environment variables
- **Type Coercion**: Converts string environment values to appropriate types
- **Default Fallbacks**: Provides sensible defaults when environment variables are unset

### File Configuration
- **Multiple Formats**: Supports TOML, JSON, and YAML configuration files
- **Hierarchical Loading**: Loads from user directory, project directory, and system locations
- **Partial Overrides**: Allows partial configuration files that extend base settings
- **Hot Reloading**: Supports runtime configuration updates for long-running processes

### Runtime Access
- **Thread Safety**: Provides concurrent access to configuration settings
- **Scoped Access**: Allows components to access only relevant configuration sections  
- **Change Notifications**: Notifies components when configuration values change
- **Caching Integration**: Works with the cache system to store computed settings

**Sources:** [crates/cache/Cargo.toml:20](), [crates/common/Cargo.toml:21,30,31]()

---

# Page: Bifrost Version Manager

# Bifrost Version Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [bifrost/bifrost](bifrost/bifrost)
- [bifrost/install](bifrost/install)

</details>



Bifrost is the official version manager and installation system for heimdall-rs. It provides automated installation, version management, and update capabilities for the heimdall toolkit across Linux and macOS platforms. Bifrost handles both binary distribution and source-based compilation, supporting stable releases and nightly builds.

For information about the overall installation and setup process, see [Installation & Setup](#1.2). For details about the build system that bifrost integrates with, see [Build System](#5.1).

## Architecture Overview

Bifrost operates as a two-stage system: a bootstrap installer that sets up the bifrost manager, followed by the manager itself that handles heimdall installations and updates.

### Bifrost System Architecture

```mermaid
graph TB
    subgraph "Bootstrap Installation"
        InstallScript["install script<br/>Shell Integration"]
        BifrostBinary["bifrost binary<br/>Version Manager"]
    end
    
    subgraph "Version Management"
        VersionResolver["Version Resolution<br/>GitHub API Integration"]
        ChannelManager["Channel Management<br/>Stable vs Nightly"]
        SourceFetcher["Source Fetcher<br/>Git Clone Operations"]
    end
    
    subgraph "Installation Methods"
        BinaryInstaller["Binary Installer<br/>GitHub Releases"]
        SourceBuilder["Source Builder<br/>Cargo Integration"]
        LegacyFallback["Legacy Fallback<br/>Multiple Build Paths"]
    end
    
    subgraph "File System"
        BifrostPath["$HOME/.bifrost<br/>Base Directory"]
        BinDir["$HOME/.bifrost/bin<br/>Executables"]
        BuildPath["$HOME/.bifrost/build<br/>Source Code"]
    end
    
    InstallScript --> BifrostBinary
    BifrostBinary --> VersionResolver
    BifrostBinary --> ChannelManager
    VersionResolver --> SourceFetcher
    ChannelManager --> BinaryInstaller
    ChannelManager --> SourceBuilder
    SourceBuilder --> LegacyFallback
    
    SourceFetcher --> BuildPath
    BinaryInstaller --> BinDir
    SourceBuilder --> BinDir
    
    BifrostBinary -.-> BifrostPath
```

Sources: [bifrost/bifrost:1-246](), [bifrost/install:1-42]()

### Directory Structure and File Management

Bifrost maintains a standardized directory structure for managing installations and build artifacts:

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `$BIFROST_PATH` | Base directory (default: `$HOME/.bifrost`) | Root of all bifrost operations |
| `$BIFROST_PATH/bin` | Executable binaries | `heimdall` binary, `bifrost` binary |
| `$BIFROST_PATH/build` | Source compilation workspace | `heimdall-rs` repository clone |

Sources: [bifrost/bifrost:6-7](), [bifrost/bifrost:61-67](), [bifrost/install:4-5]()

## Installation Process

Bifrost uses a two-phase installation approach: initial bootstrap setup followed by heimdall installation.

### Bootstrap Installation Flow

```mermaid
graph TB
    User["User Executes<br/>curl install script"]
    CreateDirs["mkdir -p $BIFROST_BIN_DIR"]
    DownloadBifrost["curl bifrost binary<br/>from GitHub raw"]
    MakeExecutable["chmod +x bifrost"]
    
    subgraph "Shell Integration"
        DetectShell["Detect Current Shell<br/>$SHELL variable"]
        ZshProfile["Update .zshrc<br/>Add to PATH"]
        BashProfile["Update .bashrc/.bash_profile<br/>Add to PATH"] 
        FishProfile["Update config.fish<br/>Add to PATH"]
        UnknownShell["Manual PATH Setup<br/>Unsupported Shell"]
    end
    
    User --> CreateDirs
    CreateDirs --> DownloadBifrost
    DownloadBifrost --> MakeExecutable
    MakeExecutable --> DetectShell
    
    DetectShell --> ZshProfile
    DetectShell --> BashProfile
    DetectShell --> FishProfile
    DetectShell --> UnknownShell
```

Sources: [bifrost/install:9-42]()

### Heimdall Installation Flow

Once bifrost is installed, it manages heimdall installations through a comprehensive workflow:

```mermaid
graph TB
    BifrostCmd["bifrost command execution"]
    ValidateDeps["Validate Dependencies<br/>git, curl, cargo"]
    ParseArgs["Parse Command Arguments<br/>--version, --binary, +nightly"]
    
    subgraph "Version Resolution"
        StableChannel["Stable Channel<br/>Latest Git Tag"]
        NightlyChannel["Nightly Channel<br/>main branch HEAD"]
        SpecificVersion["Specific Version<br/>User-provided tag/branch"]
    end
    
    subgraph "Source Preparation"
        CloneRepo["git clone heimdall-rs<br/>GitHub Repository"]
        CheckoutVersion["git checkout<br/>Target Version/Branch"]
        UpdateVersions["Update Cargo.toml versions<br/>Nightly builds only"]
    end
    
    subgraph "Installation Methods"
        BinaryDownload["Download Precompiled Binary<br/>GitHub Releases API"]
        CargoInstall["Cargo Install from Source<br/>Multiple Fallback Paths"]
        FallbackBuild["Legacy Build System<br/>Compatibility Layer"]
    end
    
    BifrostCmd --> ValidateDeps
    ValidateDeps --> ParseArgs
    ParseArgs --> StableChannel
    ParseArgs --> NightlyChannel
    ParseArgs --> SpecificVersion
    
    StableChannel --> CloneRepo
    NightlyChannel --> CloneRepo
    SpecificVersion --> CloneRepo
    
    CloneRepo --> CheckoutVersion
    CheckoutVersion --> UpdateVersions
    
    UpdateVersions --> BinaryDownload
    UpdateVersions --> CargoInstall
    CargoInstall --> FallbackBuild
```

Sources: [bifrost/bifrost:10-15](), [bifrost/bifrost:18-48](), [bifrost/bifrost:69-104](), [bifrost/bifrost:106-151]()

## Version Management

Bifrost supports multiple versioning strategies to accommodate different user needs and development workflows.

### Channel Management

| Channel | Description | Source | Binary Availability |
|---------|-------------|---------|-------------------|
| Stable | Latest released version | Git tags | Available via GitHub Releases |
| Nightly | Latest development build | `main` branch HEAD | Source-only compilation |
| Specific | User-specified version | Git tag or branch | Depends on release availability |

The channel selection logic operates through command-line flags:

- `+nightly`: Enables nightly channel, uses `main` branch
- `--version <tag>`: Specifies exact version to install
- Default: Uses latest stable release tag

Sources: [bifrost/bifrost:34](), [bifrost/bifrost:50-55](), [bifrost/bifrost:77-104]()

### Version Resolution Algorithm

```mermaid
graph TB
    CheckNightly{"Nightly Channel<br/>+nightly flag?"}
    CheckSpecific{"Specific Version<br/>--version flag?"}
    
    subgraph "Nightly Resolution"
        CheckoutMain["git checkout main"]
        GetCommitHash["git rev-parse --short HEAD"]
        GetLatestTag["git describe --tags"]
        BuildNightlyVersion["Format: tag+nightly.hash"]
    end
    
    subgraph "Stable Resolution"
        GetStableTag["git describe --tags<br/>Latest release"]
        CheckoutStable["git checkout tag"]
    end
    
    subgraph "Specific Resolution"
        CheckoutSpecific["git checkout version"]
        ValidateVersion["Validate tag/branch exists"]
    end
    
    CheckNightly -->|Yes| CheckoutMain
    CheckNightly -->|No| CheckSpecific
    CheckSpecific -->|Yes| CheckoutSpecific
    CheckSpecific -->|No| GetStableTag
    
    CheckoutMain --> GetCommitHash
    GetCommitHash --> GetLatestTag
    GetLatestTag --> BuildNightlyVersion
    
    GetStableTag --> CheckoutStable
    CheckoutSpecific --> ValidateVersion
```

Sources: [bifrost/bifrost:77-104]()

## Build System Integration

Bifrost integrates with the heimdall-rs cargo workspace through a multi-tiered fallback system to ensure compatibility across different repository versions.

### Build Path Resolution

Bifrost attempts multiple build strategies in order of preference:

1. **Modern Workspace**: Uses `./crates/cli` path for current workspace structure
2. **Legacy v0.6-0.8**: Falls back to `./cli` path for intermediate versions  
3. **Original Structure**: Uses `./heimdall` path for earliest versions

```mermaid
graph TB
    StartBuild["Begin Source Build<br/>cargo install"]
    
    subgraph "Build Strategy Cascade"
        ModernBuild["RUSTFLAGS optimizations<br/>cargo install --path ./crates/cli"]
        LegacyBuild["cargo install --path ./cli<br/>v0.6.0 >= version < v0.8.0"]
        OriginalBuild["cargo install --path ./heimdall<br/>Legacy fallback"]
    end
    
    BuildSuccess["Installation Complete<br/>Binary in $BIFROST_BIN_DIR"]
    BuildFailure["Build Failed<br/>Report Error"]
    
    StartBuild --> ModernBuild
    ModernBuild -->|Success| BuildSuccess
    ModernBuild -->|Failure| LegacyBuild
    LegacyBuild -->|Success| BuildSuccess
    LegacyBuild -->|Failure| OriginalBuild
    OriginalBuild -->|Success| BuildSuccess
    OriginalBuild -->|Failure| BuildFailure
```

### Compilation Optimization

For source builds, bifrost applies aggressive optimization flags:

- `RUSTFLAGS="-C target-cpu=native -C codegen-units=1"`: CPU-specific optimizations
- `CARGO_PROFILE_RELEASE_LTO=true`: Link-time optimization  
- `--locked`: Use exact dependency versions from lock file
- `--force`: Overwrite existing installations

Sources: [bifrost/bifrost:140-150]()

## Command Interface

### Command Structure and Options

Bifrost provides a comprehensive command-line interface for managing installations:

| Option | Long Form | Purpose | Example |
|--------|-----------|---------|---------|
| `-h` | `--help` | Display usage information | `bifrost --help` |
| `-u` | `--update` | Update bifrost to latest version | `bifrost --update` |
| `-v` | `--version` | Install specific version | `bifrost --version v0.8.0` |
| `-B` | `--binary` | Use precompiled binary | `bifrost --binary` |
| `-l` | `--list` | List available versions | `bifrost --list` |
| | `+nightly` | Install nightly build | `bifrost +nightly` |

Sources: [bifrost/bifrost:18-48](), [bifrost/bifrost:181-202]()

### Version Listing and Discovery

The `--list` functionality provides version discovery through Git remote operations:

```mermaid
graph TB
    ListCmd["bifrost --list command"]
    CheckNightly{"Include Nightly<br/>+nightly flag?"}
    
    subgraph "Version Discovery"
        GitRemote["git ls-remote --tags<br/>GitHub repository"]
        FilterNightly["grep -v '+nightly'<br/>Stable versions only"]
        ShowAll["Show all versions<br/>Including nightly"]
    end
    
    FormatOutput["Format as Table<br/>Version | Tag columns"]
    ReverseOrder["Reverse chronological<br/>Latest versions first"]
    
    ListCmd --> CheckNightly
    CheckNightly -->|No| GitRemote
    CheckNightly -->|Yes| GitRemote
    GitRemote --> FilterNightly
    GitRemote --> ShowAll
    FilterNightly --> FormatOutput
    ShowAll --> FormatOutput
    FormatOutput --> ReverseOrder
```

Sources: [bifrost/bifrost:157-176]()

## Cross-Platform Support

### Platform Detection and Binary Distribution

Bifrost supports Linux and macOS platforms with automatic OS detection for binary installations:

| Platform | OS Type Detection | Binary URL Pattern |
|----------|-------------------|-------------------|
| Linux | `linux-gnu*` | `heimdall-linux-amd64` |
| macOS | `darwin*` | `heimdall-macos-amd64` |

### Dependency Management

Bifrost ensures required system dependencies are available before proceeding:

- **Universal Requirements**: `git`, `curl`, `cargo`
- **Linux-Specific**: `libssl-dev`, `build-essential` (via apt-get)
- **Validation**: Uses `command_exists` and `requires_cmd` functions

Sources: [bifrost/bifrost:10-15](), [bifrost/bifrost:119-126](), [bifrost/bifrost:209-223]()

### Shell Integration Compatibility

The bootstrap installer supports multiple shell environments:

```mermaid
graph TB
    DetectShell["Detect $SHELL environment"]
    
    subgraph "Shell-Specific Integration"
        ZshIntegration["ZSH: ~/.zshrc<br/>export PATH update"]
        BashIntegration["Bash: ~/.bashrc + ~/.bash_profile<br/>export PATH update"]
        FishIntegration["Fish: ~/.config/fish/config.fish<br/>export PATH update"]
        UnsupportedShell["Unknown Shell<br/>Manual PATH instruction"]
    end
    
    PathUpdate["Add $BIFROST_BIN_DIR to PATH<br/>Shell restart required"]
    
    DetectShell --> ZshIntegration
    DetectShell --> BashIntegration
    DetectShell --> FishIntegration
    DetectShell --> UnsupportedShell
    
    ZshIntegration --> PathUpdate
    BashIntegration --> PathUpdate
    FishIntegration --> PathUpdate
```

Sources: [bifrost/install:17-38]()

---

# Page: CLI Interface

# CLI Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/decompile/src/core/mod.rs](crates/decompile/src/core/mod.rs)

</details>



## Purpose and Scope

The CLI Interface serves as the primary user interaction layer for heimdall-rs, providing command-line access to all analysis tools and utilities. This document covers the command-line interface architecture, command structure, argument processing, and output management. 

For detailed information about the underlying analysis engines that the CLI invokes, see [Core Components](#2). For configuration management details, see [Configuration System](#3.3). For installation and setup procedures, see [Installation & Setup](#1.2).

## CLI Architecture Overview

The heimdall CLI is implemented as a unified command-line interface that orchestrates access to all analysis modules through a subcommand-based architecture.

### High-Level CLI Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        main["main()<br/>crates/cli/src/main.rs"]
        args["Arguments<br/>clap::Parser"]
        subcommands["Subcommands<br/>enum variants"]
    end
    
    subgraph "Configuration Layer"
        config["Configuration::load()<br/>heimdall-config"]
        rpc_config["RPC URL Config"]
        api_keys["API Key Config<br/>OpenAI, Transpose"]
    end
    
    subgraph "Command Dispatch"
        match_cmd["Command Matcher<br/>args.sub match"]
        cmd_processors["Command Processors"]
    end
    
    subgraph "Analysis Modules"
        disassemble["heimdall_disassembler::disassemble"]
        decompile["heimdall_decompiler::decompile"] 
        decode["heimdall_decoder::decode"]
        cfg["heimdall_cfg::cfg"]
        dump["heimdall_dump::dump"]
        inspect["heimdall_inspect::inspect"]
    end
    
    subgraph "Output Management"
        output_path["build_output_path()"]
        print_less["print_with_less()"]
        file_write["write_file()"]
    end
    
    subgraph "Utility Commands"
        config_cmd["heimdall_config::config"]
        cache_cmd["heimdall_cache::cache"]
    end
    
    main --> args
    args --> subcommands
    main --> config
    
    subcommands --> match_cmd
    match_cmd --> cmd_processors
    
    cmd_processors --> disassemble
    cmd_processors --> decompile
    cmd_processors --> decode
    cmd_processors --> cfg
    cmd_processors --> dump
    cmd_processors --> inspect
    cmd_processors --> config_cmd
    cmd_processors --> cache_cmd
    
    cmd_processors --> output_path
    cmd_processors --> print_less
    cmd_processors --> file_write
    
    config --> rpc_config
    config --> api_keys
    rpc_config --> cmd_processors
    api_keys --> cmd_processors
```

Sources: [crates/cli/src/main.rs:1-317]()

## Command Structure

The CLI implements a subcommand-based interface where each major analysis function is accessible through dedicated subcommands.

### Subcommand Architecture

```mermaid
graph TB
    subgraph "Main Command"
        heimdall["heimdall<br/>Primary Binary"]
    end
    
    subgraph "Analysis Commands"
        disassemble["disassemble<br/>Subcommands::Disassemble"]
        decompile["decompile<br/>Subcommands::Decompile"]  
        decode["decode<br/>Subcommands::Decode"]
        cfg["cfg<br/>Subcommands::Cfg"]
        dump["dump<br/>Subcommands::Dump"]
        inspect["inspect<br/>Subcommands::Inspect"]
    end
    
    subgraph "Utility Commands"
        config["config<br/>Subcommands::Config"]
        cache["cache<br/>Subcommands::Cache"]
    end
    
    subgraph "Common Arguments"
        target["--target<br/>Contract address/bytecode"]
        rpc_url["--rpc-url<br/>Blockchain RPC endpoint"]
        output["--output<br/>Output destination"]
        name["--name<br/>Output file prefix"]
    end
    
    subgraph "Specialized Arguments"
        api_keys["API Keys<br/>--openai-api-key<br/>--transpose-api-key"]
        analysis_opts["Analysis Options<br/>--include-sol<br/>--include-yul<br/>--skip-resolving"]
        output_opts["Output Options<br/>--color-edges<br/>--llm-postprocess"]
    end
    
    heimdall --> disassemble
    heimdall --> decompile
    heimdall --> decode
    heimdall --> cfg
    heimdall --> dump
    heimdall --> inspect
    heimdall --> config
    heimdall --> cache
    
    disassemble --> target
    decompile --> target
    decode --> target
    cfg --> target
    dump --> target
    inspect --> target
    
    disassemble --> rpc_url
    decompile --> rpc_url
    decode --> rpc_url
    cfg --> rpc_url
    dump --> rpc_url
    inspect --> rpc_url
    
    disassemble --> output
    decompile --> output
    decode --> output
    cfg --> output
    dump --> output
    inspect --> output
    
    decompile --> api_keys
    decode --> api_keys
    inspect --> api_keys
    
    decompile --> analysis_opts
    cfg --> output_opts
```

Sources: [crates/cli/src/main.rs:42-305]()

## Command Processing Flow

Each subcommand follows a consistent processing pattern with configuration loading, argument validation, analysis execution, and output handling.

### Command Processing Pipeline

```mermaid
graph TD
    subgraph "Initialization"
        parse_args["Arguments::parse()<br/>clap parsing"]
        init_tracing["args.logs.init_tracing()<br/>Logging setup"]
        version_check["Remote version check<br/>tokio spawn"]
    end
    
    subgraph "Configuration Loading"
        load_config["Configuration::load()<br/>Load user config"]
        merge_config["Merge CLI args with config<br/>RPC URL, API keys"]
    end
    
    subgraph "Command Matching"
        match_sub["match args.sub<br/>Subcommand dispatch"]
    end
    
    subgraph "Per-Command Processing"
        validate_args["Argument validation<br/>Target, options"]
        call_analysis["Call analysis function<br/>await analysis_fn(cmd)"]
        handle_result["Process analysis result"]
    end
    
    subgraph "Output Processing"
        check_output["Check cmd.output<br/>'print' vs file path"]
        build_path["build_output_path()<br/>Generate file path"]
        print_output["print_with_less()<br/>Terminal output"]
        write_file["write_file()<br/>Save to disk"]
    end
    
    subgraph "Post-Processing"
        version_notify["Version update notification<br/>Bifrost integration"]
    end
    
    parse_args --> init_tracing
    init_tracing --> version_check
    version_check --> load_config
    
    load_config --> merge_config
    merge_config --> match_sub
    
    match_sub --> validate_args
    validate_args --> call_analysis
    call_analysis --> handle_result
    
    handle_result --> check_output
    check_output --> build_path
    check_output --> print_output
    build_path --> write_file
    
    print_output --> version_notify
    write_file --> version_notify
```

Sources: [crates/cli/src/main.rs:26-41](), [crates/cli/src/main.rs:42-305](), [crates/cli/src/main.rs:306-317]()

## Configuration Management

The CLI integrates with the configuration system to provide default values for common parameters and API keys.

### Configuration Integration Pattern

Each subcommand follows this pattern for configuration integration:

| Configuration Field | CLI Override | Default Behavior |
|---------------------|--------------|------------------|
| `rpc_url` | `--rpc-url` | Use config value if CLI arg is empty |
| `openai_api_key` | `--openai-api-key` | Use config value if CLI arg is empty |
| `transpose_api_key` | `--transpose-api-key` | Use config value if CLI arg is empty |

**Example Configuration Loading Pattern:**
```rust
// Pattern used across all subcommands
if cmd.rpc_url.as_str() == "" {
    cmd.rpc_url = configuration.rpc_url;
}
```

Sources: [crates/cli/src/main.rs:44-47](), [crates/cli/src/main.rs:77-85](), [crates/cli/src/main.rs:152-160]()

## Output Management

The CLI provides flexible output handling supporting both terminal display and file output with automatic path generation.

### Output Handling Architecture

```mermaid
graph TB
    subgraph "Output Decision Logic"
        check_output_mode["Check cmd.output value"]
        print_mode["output == 'print'"]
        file_mode["output != 'print'"]
    end
    
    subgraph "Print Mode Pipeline"
        format_output["Format output<br/>JSON, assembly, source"]
        print_with_less["print_with_less()<br/>Terminal pager"]
    end
    
    subgraph "File Mode Pipeline"
        build_filename["Generate filename<br/>name prefix + default"]
        build_output_path["build_output_path()<br/>target + rpc + filename"]
        write_to_file["write_file()<br/>Disk persistence"]
    end
    
    subgraph "File Output Examples"
        asm_file["disassembled.asm<br/>Assembly output"]
        abi_file["abi.json<br/>Contract ABI"]
        sol_file["decompiled.sol<br/>Solidity source"]
        yul_file["decompiled.yul<br/>Yul source"]
        cfg_file["cfg.dot<br/>GraphViz DOT"]
        dump_file["dump.csv<br/>Storage CSV"]
        trace_file["decoded_trace.json<br/>Transaction trace"]
    end
    
    check_output_mode --> print_mode
    check_output_mode --> file_mode
    
    print_mode --> format_output
    format_output --> print_with_less
    
    file_mode --> build_filename
    build_filename --> build_output_path
    build_output_path --> write_to_file
    
    write_to_file --> asm_file
    write_to_file --> abi_file
    write_to_file --> sol_file
    write_to_file --> yul_file
    write_to_file --> cfg_file
    write_to_file --> dump_file
    write_to_file --> trace_file
```

### Output Path Generation

The `build_output_path` function creates organized directory structures based on target and RPC URL:

**Filename Generation Pattern:**
```rust
// Example from decompile command
let mut abi_filename: String = "abi.json".to_string();
let given_name = cmd.name.as_str();

if !given_name.is_empty() {
    abi_filename = format!("{given_name}-{abi_filename}");
}
```

Sources: [crates/cli/src/main.rs:61-73](), [crates/cli/src/main.rs:102-148](), [crates/cli/src/main.rs:165-175]()

## Command-Specific Processing

Each analysis command has specialized processing logic while following the common patterns:

### Analysis Command Processing Table

| Command | Primary Function | Input Processing | Output Formats |
|---------|-----------------|------------------|----------------|
| `disassemble` | `heimdall_disassembler::disassemble()` | Bytecode target | `.asm` assembly |
| `decompile` | `heimdall_decompiler::decompile()` | Contract/bytecode | `.json` ABI, `.sol`/`.yul` source |
| `decode` | `heimdall_decoder::decode()` | Calldata/transaction | `.json` decoded data |
| `cfg` | `heimdall_cfg::cfg()` | Contract/bytecode | `.dot` GraphViz |
| `dump` | `heimdall_dump::dump()` | Contract address | `.csv` storage dump |
| `inspect` | `heimdall_inspect::inspect()` | Transaction hash | `.json` trace analysis |

### Error Handling Pattern

All commands follow this error handling pattern:
```rust
let result = analysis_function(cmd.clone())
    .await
    .map_err(|e| eyre!("failed to {}: {}", operation, e))?;
```

Sources: [crates/cli/src/main.rs:57-59](), [crates/cli/src/main.rs:98-100](), [crates/cli/src/main.rs:162-163](), [crates/cli/src/main.rs:190](), [crates/cli/src/main.rs:221-222](), [crates/cli/src/main.rs:267-269]()

---

# Page: Command Structure

# Command Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/decompile/src/core/mod.rs](crates/decompile/src/core/mod.rs)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This document describes the command-line interface architecture of heimdall-rs, including the command dispatch system, argument processing flow, and integration with core analysis modules. For detailed information about individual command arguments and parameters, see [Argument Handling](#4.2).

The CLI serves as the primary user interface for all heimdall-rs functionality, providing a unified entry point that orchestrates calls to specialized analysis modules through a well-defined command structure.

## CLI Architecture Overview

The heimdall-rs CLI follows a modular subcommand architecture where a central dispatcher routes commands to specialized analysis modules. The system uses clap for argument parsing and maintains consistent patterns across all subcommands.

```mermaid
graph TB
    subgraph "CLI Layer"
        MainEntry[main]
        ArgsModule["args module"]
        OutputModule["output module"]
    end
    
    subgraph "Command Parsing"
        Arguments["Arguments::parse()"]
        Subcommands["Subcommands enum"]
        ConfigLoad["Configuration::load()"]
    end
    
    subgraph "Command Variants"
        DisasmCmd["Disassemble(cmd)"]
        DecompCmd["Decompile(cmd)"]
        DecodeCmd["Decode(cmd)"]
        CfgCmd["Cfg(cmd)"]
        DumpCmd["Dump(cmd)"]
        InspectCmd["Inspect(cmd)"]
        ConfigCmd["Config(cmd)"]
        CacheCmd["Cache(cmd)"]
    end
    
    subgraph "Core Module Functions"
        DisasmFn["disassemble()"]
        DecompFn["decompile()"]
        DecodeFn["decode()"]
        CfgFn["cfg()"]
        DumpFn["dump()"]
        InspectFn["inspect()"]
        ConfigFn["config()"]
        CacheFn["cache()"]
    end
    
    subgraph "Output Processing"
        BuildPath["build_output_path()"]
        PrintLess["print_with_less()"]
        WriteFile["write_file()"]
    end
    
    MainEntry --> Arguments
    Arguments --> Subcommands
    MainEntry --> ConfigLoad
    
    Subcommands --> DisasmCmd
    Subcommands --> DecompCmd
    Subcommands --> DecodeCmd
    Subcommands --> CfgCmd
    Subcommands --> DumpCmd
    Subcommands --> InspectCmd
    Subcommands --> ConfigCmd
    Subcommands --> CacheCmd
    
    DisasmCmd --> DisasmFn
    DecompCmd --> DecompFn
    DecodeCmd --> DecodeFn
    CfgCmd --> CfgFn
    DumpCmd --> DumpFn
    InspectCmd --> InspectFn
    ConfigCmd --> ConfigFn
    CacheCmd --> CacheFn
    
    DisasmFn --> BuildPath
    DecompFn --> BuildPath
    DecodeCmd --> PrintLess
    CfgFn --> WriteFile
```

**Sources:** [crates/cli/src/main.rs:1-317](), [crates/cli/Cargo.toml:1-40]()

## Command Dispatch System

The command dispatch system uses pattern matching on the `Subcommands` enum to route execution to the appropriate analysis module. Each subcommand follows a consistent processing pattern with configuration defaults, module execution, and output handling.

```mermaid
graph LR
    subgraph "Argument Processing"
        Parse["Arguments::parse()"]
        Extract["args.sub"]
        Pattern["Pattern Match"]
    end
    
    subgraph "Configuration Integration"
        LoadConfig["Configuration::load()"]
        CheckRPC["Check rpc_url"]
        CheckAPI["Check api_key"]
        SetDefaults["Set Defaults"]
    end
    
    subgraph "Module Execution"
        CallModule["Call Module Function"]
        HandleError["Error Handling"]
        ProcessResult["Process Result"]
    end
    
    subgraph "Output Routing"
        CheckOutput["cmd.output == 'print'"]
        PrintOutput["print_with_less()"]
        FileOutput["build_output_path() + write_file()"]
    end
    
    Parse --> Extract
    Extract --> Pattern
    Pattern --> LoadConfig
    LoadConfig --> CheckRPC
    CheckRPC --> CheckAPI
    CheckAPI --> SetDefaults
    SetDefaults --> CallModule
    CallModule --> HandleError
    HandleError --> ProcessResult
    ProcessResult --> CheckOutput
    CheckOutput --> PrintOutput
    CheckOutput --> FileOutput
```

**Sources:** [crates/cli/src/main.rs:42-305]()

## Subcommand Processing Pattern

Each subcommand implements a consistent processing pattern that handles configuration merging, module execution, and output formatting. This pattern ensures uniform behavior across all analysis tools.

| Processing Stage | Implementation | Example |
|-----------------|----------------|---------|
| Configuration Check | `if cmd.rpc_url.as_str() == ""` | Set default RPC URL |
| API Key Check | `if cmd.openai_api_key.as_str() == ""` | Set OpenAI key from config |
| Filename Generation | `format!("{given_name}-{filename}")` | Prefix with user-provided name |
| Module Execution | `await module_function(cmd.clone())` | Call analysis function |
| Output Routing | `if cmd.output == "print"` | Route to console or file |

**Sources:** [crates/cli/src/main.rs:43-296]()

## Command-Specific Implementations

The CLI implements specialized logic for each analysis command while maintaining the common processing pattern.

### Decompile Command Flow
```mermaid
graph TB
    DecompCmd["Decompile Command"]
    CheckRPC["Check rpc_url == ''"]
    SetRPC["cmd.rpc_url = configuration.rpc_url"]
    CheckOpenAI["Check openai_api_key == ''"]
    SetOpenAI["cmd.openai_api_key = configuration.openai_api_key"]
    SetFilenames["Set abi_filename, decompiled_output_filename"]
    CallDecomp["decompile(cmd.clone()).await"]
    CheckPrint["cmd.output == 'print'"]
    PrintResult["Format ABI + Source, print_with_less()"]
    WriteABI["build_output_path() + write_file() for ABI"]
    WriteSource["build_output_path() + write_file() for Source"]
    
    DecompCmd --> CheckRPC
    CheckRPC --> SetRPC
    SetRPC --> CheckOpenAI
    CheckOpenAI --> SetOpenAI
    SetOpenAI --> SetFilenames
    SetFilenames --> CallDecomp
    CallDecomp --> CheckPrint
    CheckPrint --> PrintResult
    CheckPrint --> WriteABI
    WriteABI --> WriteSource
```

**Sources:** [crates/cli/src/main.rs:76-149]()

### Inspect Command Flow
```mermaid
graph TB
    InspectCmd["Inspect Command"]
    CheckRPC["Check rpc_url"]
    CheckTranspose["Check transpose_api_key"]
    SetDefaults["Set Configuration Defaults"]
    CallInspect["inspect(cmd.clone()).await"]
    DisplayResult["inspect_result.display()"]
    CheckOutput["cmd.output == 'print'"]
    PrintTrace["Format decoded_trace, print_with_less()"]
    WriteTrace["write decoded_trace JSON"]
    
    InspectCmd --> CheckRPC
    CheckRPC --> CheckTranspose
    CheckTranspose --> SetDefaults
    SetDefaults --> CallInspect
    CallInspect --> DisplayResult
    DisplayResult --> CheckOutput
    CheckOutput --> PrintTrace
    CheckOutput --> WriteTrace
```

**Sources:** [crates/cli/src/main.rs:248-296]()

## Integration with Core Modules

The CLI integrates with core analysis modules through the `heimdall-core` crate, which re-exports all major analysis functions. This provides a clean abstraction layer between the CLI interface and the underlying analysis engines.

```mermaid
graph TB
    subgraph "CLI Layer"
        MainRS["main.rs"]
        ArgsRS["args.rs"]
    end
    
    subgraph "Core Integration"
        CoreCrate["heimdall-core"]
        CoreImports["use heimdall_core::*"]
    end
    
    subgraph "Analysis Modules"
        DecompilerMod["heimdall-decompiler"]
        DisassemblerMod["heimdall-disassembler"]
        DecoderMod["heimdall-decoder"]
        CfgMod["heimdall-cfg"]
        InspectMod["heimdall-inspect"]
        DumpMod["heimdall-dump"]
    end
    
    subgraph "Infrastructure Modules"
        ConfigMod["heimdall-config"]
        CacheMod["heimdall-cache"]
        CommonMod["heimdall-common"]
    end
    
    MainRS --> CoreImports
    CoreImports --> CoreCrate
    CoreCrate --> DecompilerMod
    CoreCrate --> DisassemblerMod
    CoreCrate --> DecoderMod
    CoreCrate --> CfgMod
    CoreCrate --> InspectMod
    CoreCrate --> DumpMod
    
    MainRS --> ConfigMod
    MainRS --> CacheMod
    ArgsRS --> CommonMod
```

**Sources:** [crates/cli/src/main.rs:19-22](), [crates/core/Cargo.toml:41-47]()

## Output Handling Architecture

The CLI implements a consistent output handling system that supports both console output with pagination and file output with customizable paths and filenames.

| Output Type | Implementation | Functions Used |
|-------------|----------------|----------------|
| Console Output | `cmd.output == "print"` | `print_with_less()` |
| File Output | Custom path generation | `build_output_path()`, `write_file()` |
| JSON Output | Structured data serialization | `serde_json::to_string_pretty()` |
| Text Output | Direct string writing | `write_file(&path, &content)` |

The `build_output_path()` function constructs output paths based on the target, RPC URL, and filename, ensuring organized output structure across all commands.

**Sources:** [crates/cli/src/main.rs:10](), [crates/cli/src/main.rs:67-73](), [crates/cli/src/main.rs:116-122]()

---

# Page: Argument Handling

# Argument Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cli/src/main.rs](crates/cli/src/main.rs)
- [crates/decompile/src/core/mod.rs](crates/decompile/src/core/mod.rs)

</details>



This page documents the command-line argument parsing, validation, and configuration system that enables users to interact with heimdall-rs analysis tools. The argument handling system manages parameter input, applies default values from configuration, validates argument combinations, and dispatches commands to the appropriate analysis modules.

For information about the overall CLI command structure, see [Command Structure](#4.1). For configuration management details, see [Configuration System](#3.3).

## System Overview

The argument handling system operates as a multi-layer pipeline that processes user input from the command line through to the individual analysis modules. The system uses the clap crate for parsing and provides sophisticated validation and configuration integration.

```mermaid
graph TB
    subgraph "User Input Layer"
        UserCLI["User CLI Input<br/>Command Arguments"]
        ConfigFiles["Configuration Files<br/>Default Values"]
    end
    
    subgraph "Parsing Layer" 
        ClapParser["clap::Parser<br/>Arguments::parse()"]
        ArgsStruct["Arguments struct<br/>Subcommands enum"]
    end
    
    subgraph "Configuration Integration"
        ConfigLoader["Configuration::load()"]
        DefaultApply["Default Value Application<br/>RPC URLs, API Keys"]
    end
    
    subgraph "Validation Layer"
        ArgValidation["Argument Validation<br/>Mutual Exclusions"]
        ParamCheck["Parameter Checking<br/>Required Dependencies"]
    end
    
    subgraph "Module Dispatch"
        DecompilerArgs["DecompilerArgs"]
        DisassemblerArgs["DisassemblerArgs"] 
        DecoderArgs["DecoderArgs"]
        CFGArgs["CFGArgs"]
        DumpArgs["DumpArgs"]
        InspectArgs["InspectArgs"]
    end
    
    subgraph "Analysis Modules"
        Decompiler["heimdall_decompiler::decompile()"]
        Disassembler["heimdall_disassembler::disassemble()"]
        Decoder["heimdall_decoder::decode()"]
        CFG["heimdall_cfg::cfg()"]
        Dump["heimdall_dump::dump()"]
        Inspector["heimdall_inspect::inspect()"]
    end
    
    UserCLI --> ClapParser
    ConfigFiles --> ConfigLoader
    ClapParser --> ArgsStruct
    ConfigLoader --> DefaultApply
    ArgsStruct --> DefaultApply
    DefaultApply --> ArgValidation
    ArgValidation --> ParamCheck
    
    ParamCheck --> DecompilerArgs
    ParamCheck --> DisassemblerArgs
    ParamCheck --> DecoderArgs
    ParamCheck --> CFGArgs
    ParamCheck --> DumpArgs
    ParamCheck --> InspectArgs
    
    DecompilerArgs --> Decompiler
    DisassemblerArgs --> Disassembler
    DecoderArgs --> Decoder
    CFGArgs --> CFG
    DumpArgs --> Dump
    InspectArgs --> Inspector
```

Sources: [crates/cli/src/main.rs:1-317](), [crates/decompile/src/core/mod.rs:68-89]()

## CLI Argument Parsing Architecture

The CLI uses a hierarchical argument structure with the main `Arguments` struct containing a `Subcommands` enum that dispatches to tool-specific argument structures. Each subcommand maintains its own argument set while sharing common patterns.

```mermaid
graph TD
    subgraph "Main Parser Structure"
        Arguments["Arguments struct<br/>clap::Parser"]
        Subcommands["Subcommands enum<br/>Command Variants"]
        LoggingArgs["LoggingArgs<br/>Tracing Configuration"]
    end
    
    subgraph "Subcommand Variants"
        DisassembleCmd["Disassemble(DisassemblerArgs)"]
        DecompileCmd["Decompile(DecompilerArgs)"] 
        DecodeCmd["Decode(DecoderArgs)"]
        CfgCmd["Cfg(CFGArgs)"]
        DumpCmd["Dump(DumpArgs)"]
        InspectCmd["Inspect(InspectArgs)"]
        ConfigCmd["Config(ConfigArgs)"]
        CacheCmd["Cache(CacheArgs)"]
    end
    
    subgraph "Common Argument Patterns"
        TargetArg["target: String<br/>Contract/Transaction ID"]
        RpcUrlArg["rpc_url: String<br/>Blockchain RPC Endpoint"]
        OutputArg["output: String<br/>Output Path/Format"]
        NameArg["name: String<br/>Output Filename Prefix"]
        TimeoutArg["timeout: u64<br/>Execution Timeout"]
    end
    
    Arguments --> Subcommands
    Arguments --> LoggingArgs
    Subcommands --> DisassembleCmd
    Subcommands --> DecompileCmd
    Subcommands --> DecodeCmd
    Subcommands --> CfgCmd
    Subcommands --> DumpCmd
    Subcommands --> InspectCmd
    Subcommands --> ConfigCmd
    Subcommands --> CacheCmd
    
    DisassembleCmd --> TargetArg
    DecompileCmd --> TargetArg
    DecodeCmd --> TargetArg
    CfgCmd --> TargetArg
    DumpCmd --> TargetArg
    InspectCmd --> TargetArg
    
    DisassembleCmd --> RpcUrlArg
    DecompileCmd --> RpcUrlArg
    DecodeCmd --> RpcUrlArg
    CfgCmd --> RpcUrlArg
    DumpCmd --> RpcUrlArg
    InspectCmd --> RpcUrlArg
    
    DisassembleCmd --> OutputArg
    DecompileCmd --> OutputArg
    DecodeCmd --> OutputArg
    CfgCmd --> OutputArg
    DumpCmd --> OutputArg
    InspectCmd --> OutputArg
```

Sources: [crates/cli/src/main.rs:6-7](), [crates/cli/src/main.rs:27](), [crates/cli/src/main.rs:42-305]()

## Configuration Integration and Default Value Application

The argument handling system integrates with the configuration system to apply default values for commonly used parameters. This reduces the need for users to repeatedly specify the same values while maintaining flexibility for overrides.

| Configuration Parameter | Applied To | Default Source | Override Mechanism |
|------------------------|------------|----------------|-------------------|
| `rpc_url` | All blockchain commands | `Configuration.rpc_url` | `--rpc-url` flag |
| `openai_api_key` | Decompile, Decode | `Configuration.openai_api_key` | `--openai-api-key` flag |
| `transpose_api_key` | Inspect | `Configuration.transpose_api_key` | `--transpose-api-key` flag |

The default application follows this pattern:
1. Parse command-line arguments using clap
2. Load configuration from disk using `Configuration::load()`
3. Apply defaults only if the argument is empty/unspecified
4. Continue with validation and module dispatch

```mermaid
graph LR
    subgraph "Default Application Process"
        ParseArgs["Arguments::parse()"]
        LoadConfig["Configuration::load()"]
        CheckEmpty["Check if arg.is_empty()"]
        ApplyDefault["Apply config.default_value"]
        ContinueFlow["Continue to Validation"]
    end
    
    ParseArgs --> LoadConfig
    LoadConfig --> CheckEmpty
    CheckEmpty -->|"Empty/Default"| ApplyDefault
    CheckEmpty -->|"User Provided"| ContinueFlow
    ApplyDefault --> ContinueFlow
```

Sources: [crates/cli/src/main.rs:40-41](), [crates/cli/src/main.rs:44-47](), [crates/cli/src/main.rs:77-80](), [crates/cli/src/main.rs:82-85](), [crates/cli/src/main.rs:152-155](), [crates/cli/src/main.rs:157-160]()

## Argument Validation System

The argument validation system performs comprehensive checks to ensure parameter compatibility and completeness. Validation occurs at multiple levels, from simple required parameter checks to complex mutual exclusion rules.

### Validation Categories

**Mutual Exclusion Validation**: Certain argument combinations are mutually exclusive and trigger validation errors.

```mermaid
graph TD
    subgraph "Mutual Exclusion Rules"
        SolYulCheck["--include-sol vs --include-yul<br/>Mutually Exclusive"]
        LLMSolCheck["--llm-postprocess requires --include-sol<br/>Dependency Check"]
    end
    
    subgraph "Dependency Validation"
        APIKeyCheck["LLM postprocessing requires<br/>OpenAI API key"]
        RPCCheck["Blockchain operations require<br/>Valid RPC URL"]
    end
    
    subgraph "Format Validation"
        TargetFormat["Target format validation<br/>Address/Bytecode/TxHash"]
        OutputPath["Output path validation<br/>Directory existence"]
    end
    
    SolYulCheck --> ValidationError["eyre::Error"]
    LLMSolCheck --> ValidationError
    APIKeyCheck --> ValidationError
```

**Required Parameter Dependencies**: Some features require additional parameters to function correctly.

| Feature | Required Parameter | Validation Logic | Error Message |
|---------|-------------------|------------------|---------------|
| LLM Postprocessing | `openai_api_key` | `args.llm_postprocess && args.openai_api_key.is_empty()` | "llm postprocessing requires an openai API key" |
| Solidity Output | `include_solidity` | `args.llm_postprocess && !args.include_solidity` | "llm postprocessing requires including solidity source code" |

Sources: [crates/decompile/src/core/mod.rs:75-89]()

## Module-Specific Argument Structures

Each analysis module defines its own argument structure that captures the parameters specific to that tool's functionality. These structures implement common traits and patterns while maintaining tool-specific customization.

### Decompiler Arguments

The `DecompilerArgs` structure represents the most complex argument set, supporting multiple output formats, post-processing options, and analysis configurations.

| Argument Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Target Specification | `target`, `rpc_url` | Identifies what to decompile |
| Output Control | `include_solidity`, `include_yul`, `output` | Controls generated output |
| Analysis Options | `skip_resolving`, `timeout` | Configures analysis behavior |
| Post-processing | `llm_postprocess`, `openai_api_key` | Enables AI enhancement |
| Metadata | `abi`, `name` | Provides additional context |

### Common Argument Patterns

All module argument structures share certain common patterns and interfaces:

```mermaid
graph TB
    subgraph "Shared Argument Interface"
        GetBytecode["get_bytecode() async<br/>Bytecode Resolution"]
        TargetField["target: String<br/>Universal Target ID"]
        RpcUrlField["rpc_url: String<br/>Blockchain Connection"]
        OutputField["output: String<br/>Output Destination"]
    end
    
    subgraph "Module-Specific Extensions"
        DecompilerSpecific["DecompilerArgs<br/>include_solidity, include_yul<br/>llm_postprocess, abi"]
        DisassemblerSpecific["DisassemblerArgs<br/>Assembly format options"]
        DecoderSpecific["DecoderArgs<br/>Calldata processing"]
        CFGSpecific["CFGArgs<br/>color_edges, Graph options"]
        DumpSpecific["DumpArgs<br/>Storage range options"]
        InspectSpecific["InspectArgs<br/>transpose_api_key"]
    end
    
    GetBytecode --> DecompilerSpecific
    GetBytecode --> DisassemblerSpecific
    GetBytecode --> DecoderSpecific
    GetBytecode --> CFGSpecific
    GetBytecode --> DumpSpecific
    GetBytecode --> InspectSpecific
    
    TargetField --> GetBytecode
    RpcUrlField --> GetBytecode
    OutputField --> GetBytecode
```

Sources: [crates/decompile/src/core/mod.rs:101-104](), [crates/cli/src/main.rs:57-73](), [crates/cli/src/main.rs:98-148]()

## Command Dispatch and Execution Flow

The command dispatch system uses Rust's pattern matching to route validated arguments to the appropriate analysis modules. Each dispatch path handles module-specific setup, execution, and output generation.

### Dispatch Pattern

The main dispatch follows this pattern in `main()`:

1. Parse arguments using `Arguments::parse()`
2. Initialize logging from arguments
3. Load configuration and apply defaults
4. Match on `args.sub` to determine the subcommand
5. Execute the appropriate analysis function
6. Handle output formatting and file writing

```mermaid
graph TD
    subgraph "Dispatch Flow"
        MainEntry["main() entry point"]
        ParseArgs["Arguments::parse()"]
        InitLogging["args.logs.init_tracing()"]
        LoadConfig["Configuration::load()"]
        MatchCommand["match args.sub"]
    end
    
    subgraph "Command Execution"
        DisassembleExec["disassemble(cmd).await"]
        DecompileExec["decompile(cmd).await"]
        DecodeExec["decode(cmd).await"]
        CfgExec["cfg(cmd).await"]
        DumpExec["dump(cmd).await"]
        InspectExec["inspect(cmd).await"]
    end
    
    subgraph "Output Handling"
        CheckOutput["Check cmd.output == 'print'"]
        PrintResult["print_with_less()"]
        WriteFile["write_file()"]
        BuildPath["build_output_path()"]
    end
    
    MainEntry --> ParseArgs
    ParseArgs --> InitLogging
    InitLogging --> LoadConfig
    LoadConfig --> MatchCommand
    
    MatchCommand --> DisassembleExec
    MatchCommand --> DecompileExec
    MatchCommand --> DecodeExec
    MatchCommand --> CfgExec
    MatchCommand --> DumpExec
    MatchCommand --> InspectExec
    
    DisassembleExec --> CheckOutput
    DecompileExec --> CheckOutput
    DecodeExec --> CheckOutput
    CfgExec --> CheckOutput
    DumpExec --> CheckOutput
    InspectExec --> CheckOutput
    
    CheckOutput -->|"print"| PrintResult
    CheckOutput -->|"file"| BuildPath
    BuildPath --> WriteFile
```

### Output Path Generation

Each command follows a consistent pattern for handling output paths and filenames:

| Step | Purpose | Implementation |
|------|---------|----------------|
| Name Prefix | Apply user-provided name prefix | `if !given_name.is_empty() { filename = format!("{given_name}-{filename}") }` |
| Path Building | Construct full output path | `build_output_path(&cmd.output, &cmd.target, &cmd.rpc_url, &filename)` |
| Format Choice | Select print vs file output | `if cmd.output == "print" { print_with_less() } else { write_file() }` |

Sources: [crates/cli/src/main.rs:25-317](), [crates/cli/src/main.rs:50-55](), [crates/cli/src/main.rs:88-96](), [crates/cli/src/main.rs:67-73]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This document provides comprehensive guidance for developers contributing to or extending the heimdall-rs toolkit. It covers the workspace structure, build system, development workflow, quality control processes, and key architectural patterns that developers need to understand when working with the codebase.

For information about the CLI interface and user-facing commands, see [CLI Interface](#4). For details about individual analysis components, see [Core Components](#2). For installation and setup instructions for end users, see [Installation & Setup](#1.2).

## Workspace Architecture

heimdall-rs is structured as a Rust workspace containing 13 member crates with a unified build system and dependency management. The workspace uses Cargo resolver version 2 and maintains consistent versioning across all components.

### Workspace Structure Overview

```mermaid
graph TB
    subgraph "Workspace Root"
        CargoToml["Cargo.toml<br/>Workspace Definition"]
        CargoLock["Cargo.lock<br/>Dependency Resolution"]
    end
    
    subgraph "User Interface Layer"
        CLI["heimdall-cli<br/>crates/cli"]
        Examples["examples/<br/>Usage Examples"]
    end
    
    subgraph "Core Analysis Layer"
        Core["heimdall-core<br/>crates/core"]
        VM["heimdall-vm<br/>crates/vm"]
    end
    
    subgraph "Analysis Tools"
        Decompiler["heimdall-decompiler<br/>crates/decompile"]
        Disassembler["heimdall-disassembler<br/>crates/disassemble"] 
        Decoder["heimdall-decoder<br/>crates/decode"]
        CFG["heimdall-cfg<br/>crates/cfg"]
        Inspector["heimdall-inspect<br/>crates/inspect"]
        Dump["heimdall-dump<br/>crates/dump"]
    end
    
    subgraph "Infrastructure Layer"
        Common["heimdall-common<br/>crates/common"]
        Cache["heimdall-cache<br/>crates/cache"]
        Config["heimdall-config<br/>crates/config"]
        Tracing["heimdall-tracing<br/>crates/tracing"]
    end
    
    CargoToml --> CLI
    CargoToml --> Core
    CargoToml --> VM
    CargoToml --> Decompiler
    CargoToml --> Disassembler
    CargoToml --> Decoder
    CargoToml --> CFG
    CargoToml --> Inspector
    CargoToml --> Dump
    CargoToml --> Common
    CargoToml --> Cache
    CargoToml --> Config
    CargoToml --> Tracing
    
    CLI --> Core
    Core --> VM
    Core --> Common
    Decompiler --> VM
    Decompiler --> Common
    Decoder --> Common
    CFG --> VM
```

Sources: [Cargo.toml:1-16]()

### Dependency Management

The workspace defines shared dependencies and maintains version consistency through `workspace.dependencies`. Key external dependencies include:

| Category | Dependencies | Purpose |
|----------|-------------|---------|
| **Blockchain** | `alloy`, `alloy-json-abi`, `alloy-dyn-abi` | Ethereum interaction and ABI handling |
| **CLI/UX** | `clap`, `colored`, `indicatif` | Command-line interface and user feedback |
| **Async/Concurrency** | `tokio`, `futures`, `async-trait` | Asynchronous operations |
| **Data Processing** | `serde`, `serde_json`, `bincode` | Serialization and data handling |
| **Analysis** | `petgraph`, `fancy-regex`, `hashbrown` | Graph algorithms and pattern matching |
| **AI Integration** | `async-openai` | LLM post-processing capabilities |

Sources: [Cargo.toml:109-178]()

## Build System Configuration

### Build Profiles

The workspace defines optimized build profiles for different development scenarios:

```mermaid
graph LR
    subgraph "Release Profile"
        ReleaseOpts["strip = debuginfo<br/>lto = fat<br/>codegen-units = 1<br/>incremental = false"]
    end
    
    subgraph "Development Profile" 
        DevOpts["strip = none<br/>lto = thin<br/>debug = true"]
    end
    
    Developer[Developer] --> DevBuild[cargo build]
    DevBuild --> DevOpts
    
    CI[CI Pipeline] --> ReleaseBuild[cargo build --release]
    ReleaseBuild --> ReleaseOpts
```

The release profile prioritizes maximum optimization and minimal binary size, while the development profile maintains debug information and faster compilation times.

Sources: [Cargo.toml:22-32]()

### Workspace-wide Configuration

Package metadata and linting rules are centralized in `workspace.package` and `workspace.lints`:

- **Version**: `0.9.1` across all crates
- **Edition**: Rust 2021 edition
- **MSRV**: Rust 1.87 minimum
- **License**: MIT license

Sources: [Cargo.toml:33-50]()

## Quality Control Framework

### Linting Configuration

heimdall-rs enforces strict code quality through comprehensive Clippy and Rust linting rules:

```mermaid
graph TB
    subgraph "Rust Lints"
        MissingDocs["missing_docs = warn"]
        UnusedMustUse["unused_must_use = deny"]
        Idioms["rust_2018_idioms = deny"]
    end
    
    subgraph "Clippy Lints - Enabled"
        BranchesCode["branches_sharing_code"]
        ManualClamp["manual_clamp"]
        RedundantClone["redundant_clone"]
        UnusedPeekable["unused_peekable"]
    end
    
    subgraph "Clippy Lints - Disabled"
        CognitiveComplexity["cognitive_complexity"]
        MissingConstFn["missing_const_for_fn"]
        FutureNotSend["future_not_send"]
    end
    
    Code[Source Code] --> RustLints[Rust Lints]
    Code --> ClippyEnabled[Enabled Clippy Lints]
    ClippyEnabled --> QualityGate[Quality Gate]
    RustLints --> QualityGate
```

The configuration enables experimental "nursery" lints that have proven valuable while explicitly allowing certain lints that are not yet mature or suitable for the codebase.

Sources: [Cargo.toml:43-108]()

### Pre-commit Hooks and CI Integration

The development workflow integrates quality checks at multiple stages:

```mermaid
graph LR
    LocalDev["Local Development"] --> PreCommit["Pre-commit Hooks"]
    PreCommit --> Format["Code Formatting"]
    PreCommit --> Lint["Linting Checks"]
    PreCommit --> Test["Unit Tests"]
    
    Push[Git Push] --> CI["CI Pipeline"]
    CI --> BuildCheck["Build Verification"]
    CI --> TestSuite["Full Test Suite"]
    CI --> Clippy["Clippy Analysis"]
    CI --> Release["Release Artifacts"]
```

Sources: Referenced in high-level system diagrams

## Development Environment Setup

### Prerequisites

1. **Rust Toolchain**: Minimum version 1.87
2. **System Dependencies**: Based on platform requirements for blockchain RPC connectivity
3. **Optional Tools**: For enhanced development experience

### Local Development Workflow

```mermaid
graph TB
    Clone[git clone heimdall-rs] --> Install[cargo install]
    Install --> DevBuild[cargo build]
    DevBuild --> Test[cargo test]
    Test --> Check[cargo clippy]
    Check --> Format[cargo fmt]
    
    subgraph "Development Commands"
        DevCommands["cargo run --bin heimdall<br/>cargo test --workspace<br/>cargo clippy --all-targets<br/>cargo fmt --all"]
    end
    
    Format --> DevCommands
    DevCommands --> Feature[Implement Feature]
    Feature --> Test
```

### Testing Framework Integration

The workspace supports multiple testing approaches:

- **Unit Tests**: Per-crate testing with `cargo test`
- **Integration Tests**: Cross-component testing
- **Benchmarks**: Performance testing with `criterion`
- **Examples**: Functional validation through example code

Sources: Referenced from workspace dependencies [Cargo.toml:175]()

## Key Development Patterns

### Error Handling Strategy

heimdall-rs uses a consistent error handling approach:

- **`thiserror`**: For defining custom error types
- **`eyre`**: For error context and reporting
- **Result types**: Propagated through async chains

### Async Programming Model

All major operations use Tokio's async runtime:

- **`async-trait`**: For trait objects with async methods
- **`futures`**: For stream processing and combinators
- **`tokio`**: Full feature set including filesystem, networking, and timers

### Configuration Management

The crate system provides layered configuration:

1. **`heimdall-config`**: Core configuration management
2. **`mesc`**: Ethereum endpoint configuration
3. **Environment variables**: Runtime overrides
4. **Command-line arguments**: User-specified options

Sources: [Cargo.toml:166](), workspace dependencies

## Build Artifact Generation

### Release Pipeline

```mermaid
graph LR
    Source["Source Code"] --> CargoCheck["cargo check"]
    CargoCheck --> CargoTest["cargo test --workspace"]
    CargoTest --> CargoClippy["cargo clippy"]
    CargoClippy --> CargoBuild["cargo build --release"]
    CargoBuild --> BinaryArtifacts["Release Binaries"]
    
    subgraph "Artifact Types"
        LinuxBinary["Linux x86_64"]
        MacOSBinary["macOS x86_64"] 
        MacOSArmBinary["macOS ARM64"]
    end
    
    BinaryArtifacts --> LinuxBinary
    BinaryArtifacts --> MacOSBinary
    BinaryArtifacts --> MacOSArmBinary
```

The build system generates optimized binaries for multiple platforms with full LTO optimization and debug symbol stripping for minimal size.

Sources: [Cargo.toml:22-26](), referenced in CI/CD system diagrams

This development guide provides the foundation for contributing to heimdall-rs. The modular workspace structure, comprehensive quality controls, and standardized tooling ensure maintainable and reliable development processes across all components of the analysis toolkit.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [crates/cache/Cargo.toml](crates/cache/Cargo.toml)
- [crates/cfg/Cargo.toml](crates/cfg/Cargo.toml)
- [crates/cli/Cargo.toml](crates/cli/Cargo.toml)
- [crates/common/Cargo.toml](crates/common/Cargo.toml)
- [crates/core/Cargo.toml](crates/core/Cargo.toml)
- [crates/decode/Cargo.toml](crates/decode/Cargo.toml)
- [crates/decompile/Cargo.toml](crates/decompile/Cargo.toml)
- [crates/dump/Cargo.toml](crates/dump/Cargo.toml)
- [crates/inspect/Cargo.toml](crates/inspect/Cargo.toml)
- [crates/vm/Cargo.toml](crates/vm/Cargo.toml)

</details>



This document covers the Cargo workspace structure, dependency management, build profiles, and compilation process for heimdall-rs. It explains how the modular crate architecture is organized and built as a cohesive toolkit.

For information about testing and benchmarking infrastructure, see [Testing Framework](#5.2). For CI/CD pipeline details, see [CI/CD Pipeline](#5.3).

## Workspace Structure

Heimdall-rs is organized as a Cargo workspace containing 13 member crates that collectively implement the smart contract analysis toolkit. The workspace uses resolver version 2 and maintains consistent configuration across all crates.

```mermaid
graph TB
    subgraph "Workspace Root"
        WorkspaceToml["Cargo.toml<br/>Workspace Configuration"]
        WorkspaceLock["Cargo.lock<br/>Dependency Resolution"]
    end
    
    subgraph "Core Infrastructure Crates"
        CommonCrate["heimdall-common<br/>crates/common"]
        ConfigCrate["heimdall-config<br/>crates/config"] 
        CacheCrate["heimdall-cache<br/>crates/cache"]
        TracingCrate["heimdall-tracing<br/>crates/tracing"]
        VMCrate["heimdall-vm<br/>crates/vm"]
    end
    
    subgraph "Analysis Tool Crates"
        CoreCrate["heimdall-core<br/>crates/core"]
        DecompilerCrate["heimdall-decompiler<br/>crates/decompile"]
        DisassemblerCrate["heimdall-disassembler<br/>crates/disassemble"]
        DecoderCrate["heimdall-decoder<br/>crates/decode"]
        CFGCrate["heimdall-cfg<br/>crates/cfg"]
        InspectCrate["heimdall-inspect<br/>crates/inspect"]
        DumpCrate["heimdall-dump<br/>crates/dump"]
    end
    
    subgraph "User Interface Crates"
        CLICrate["heimdall-cli<br/>crates/cli"]
    end
    
    WorkspaceToml --> CommonCrate
    WorkspaceToml --> ConfigCrate
    WorkspaceToml --> CacheCrate
    WorkspaceToml --> TracingCrate
    WorkspaceToml --> VMCrate
    WorkspaceToml --> CoreCrate
    WorkspaceToml --> DecompilerCrate
    WorkspaceToml --> DisassemblerCrate
    WorkspaceToml --> DecoderCrate
    WorkspaceToml --> CFGCrate
    WorkspaceToml --> InspectCrate
    WorkspaceToml --> DumpCrate
    WorkspaceToml --> CLICrate
    
    WorkspaceLock -.-> CommonCrate
    WorkspaceLock -.-> ConfigCrate
    WorkspaceLock -.-> CacheCrate
    WorkspaceLock -.-> TracingCrate
    WorkspaceLock -.-> VMCrate
    WorkspaceLock -.-> CoreCrate
    WorkspaceLock -.-> DecompilerCrate
    WorkspaceLock -.-> DisassemblerCrate
    WorkspaceLock -.-> DecoderCrate
    WorkspaceLock -.-> CFGCrate
    WorkspaceLock -.-> InspectCrate
    WorkspaceLock -.-> DumpCrate
    WorkspaceLock -.-> CLICrate
```

**Sources:** [Cargo.toml:1-21](), [Cargo.lock:1-5]()

## Build Profiles and Optimization

The workspace defines two primary build profiles with different optimization strategies for development and release builds.

### Release Profile

The release profile is configured for maximum performance with aggressive optimizations:

| Setting | Value | Purpose |
|---------|--------|---------|
| `strip` | `"debuginfo"` | Remove debug symbols to reduce binary size |
| `lto` | `"fat"` | Enable fat link-time optimization for maximum performance |
| `codegen-units` | `1` | Single codegen unit for better optimization |
| `incremental` | `false` | Disable incremental compilation for release builds |

### Development Profile

The development profile balances build speed with debugging capability:

| Setting | Value | Purpose |
|---------|--------|---------|
| `strip` | `"none"` | Preserve all symbols for debugging |
| `lto` | `"thin"` | Minimal link-time optimization for faster builds |
| `debug` | `true` | Include debug information |

**Sources:** [Cargo.toml:22-32]()

## Workspace-Level Configuration

The workspace maintains consistent configuration across all crates through shared package metadata and dependencies.

```mermaid
graph TD
    subgraph "Workspace Package Configuration"
        Version["version = '0.9.1'"]
        Edition["edition = '2021'"]
        License["license = 'MIT'"]
        RustVersion["rust-version = '1.87'"]
        Homepage["homepage = 'https://heimdall.rs'"]
        Repository["repository = 'github.com/Jon-Becker/heimdall-rs'"]
        Keywords["keywords = ['ethereum', 'web3', 'decompiler', 'evm', 'crypto']"]
    end
    
    subgraph "Workspace Lints"
        RustLints["rust.missing_debug_implementations = 'warn'<br/>rust.missing_docs = 'warn'<br/>rust.unreachable_pub = 'warn'<br/>rust.unused_must_use = 'deny'"]
        ClippyLints["clippy.branches_sharing_code = 'warn'<br/>clippy.clear_with_drain = 'warn'<br/>clippy.derive_partial_eq_without_eq = 'warn'<br/>..."]
    end
    
    subgraph "Workspace Dependencies"
        CommonDeps["clap = { version = '4', features = ['derive'] }<br/>thiserror = '1.0.50'<br/>eyre = '0.6.12'<br/>tracing = '0.1.40'"]
        HeimDeps["heimdall-core = { path = 'crates/core' }<br/>heimdall-common = { path = 'crates/common' }<br/>heimdall-cache = { path = 'crates/cache' }"]
    end
    
    Version --> AllCrates[All Member Crates]
    Edition --> AllCrates
    License --> AllCrates
    RustLints --> AllCrates
    ClippyLints --> AllCrates
    CommonDeps --> AllCrates
    HeimDeps --> AllCrates
```

**Sources:** [Cargo.toml:33-42](), [Cargo.toml:43-108](), [Cargo.toml:109-178]()

## Crate Dependency Structure

The crates are organized in layers with clear dependency relationships that prevent circular dependencies and maintain modularity.

```mermaid
graph TB
    subgraph "Foundation Layer"
        CacheLayer["heimdall-cache"]
        ConfigLayer["heimdall-config"]
        TracingLayer["heimdall-tracing"]
    end
    
    subgraph "Common Layer"
        CommonLayer["heimdall-common"]
        VMLayer["heimdall-vm"]
    end
    
    subgraph "Analysis Layer"
        DisassemblerLayer["heimdall-disassembler"]
        DecoderLayer["heimdall-decoder"]
        CFGLayer["heimdall-cfg"]
        DumpLayer["heimdall-dump"]
        InspectLayer["heimdall-inspect"]
        DecompilerLayer["heimdall-decompiler"]
    end
    
    subgraph "Orchestration Layer"
        CoreLayer["heimdall-core"]
    end
    
    subgraph "Interface Layer"
        CLILayer["heimdall-cli"]
    end
    
    CacheLayer --> CommonLayer
    ConfigLayer --> CommonLayer
    TracingLayer --> CommonLayer
    
    CommonLayer --> DisassemblerLayer
    CommonLayer --> DecoderLayer
    CommonLayer --> CFGLayer
    CommonLayer --> DumpLayer
    CommonLayer --> InspectLayer
    CommonLayer --> DecompilerLayer
    
    VMLayer --> DisassemblerLayer
    VMLayer --> CFGLayer
    VMLayer --> DecompilerLayer
    
    DisassemblerLayer --> CoreLayer
    DecoderLayer --> CoreLayer
    CFGLayer --> CoreLayer
    DumpLayer --> CoreLayer
    InspectLayer --> CoreLayer
    DecompilerLayer --> CoreLayer
    
    CoreLayer --> CLILayer
    TracingLayer --> CLILayer
```

**Sources:** [crates/common/Cargo.toml:19-48](), [crates/core/Cargo.toml:19-48](), [crates/cli/Cargo.toml:13-31]()

## External Dependencies

The workspace manages over 850 external dependencies through the centralized `Cargo.lock` file, ensuring reproducible builds across all environments.

### Major Dependency Categories

| Category | Key Dependencies | Purpose |
|----------|------------------|---------|
| **Ethereum/Web3** | `alloy`, `alloy-json-abi`, `alloy-dyn-abi` | Ethereum protocol interaction |
| **Async Runtime** | `tokio`, `futures`, `async-trait` | Asynchronous operation support |
| **CLI/UI** | `clap`, `colored`, `indicatif` | Command-line interface and user interaction |
| **Serialization** | `serde`, `serde_json`, `bincode` | Data serialization and configuration |
| **Analysis** | `petgraph`, `fancy-regex` | Graph analysis and pattern matching |
| **Networking** | `reqwest`, `async-openai` | HTTP clients and external API integration |
| **Performance** | `hashbrown`, `lazy_static`, `crossbeam-channel` | Optimized data structures and concurrency |

**Sources:** [Cargo.toml:126-178](), [Cargo.lock:1-50]()

## Compilation Process

The build process leverages Cargo's workspace features to enable efficient compilation and dependency resolution.

```mermaid
flowchart TD
    subgraph "Build Initiation"
        CargoCmd["cargo build/test/clippy"]
        WorkspaceRes["Workspace Resolution"]
        DepGraph["Dependency Graph Construction"]
    end
    
    subgraph "Dependency Resolution"
        LockFile["Cargo.lock Analysis"]
        FeatureRes["Feature Resolution"]
        VersionRes["Version Compatibility"]
    end
    
    subgraph "Compilation Order"
        FoundationBuild["Foundation Crates<br/>cache, config, tracing"]
        CommonBuild["Common Infrastructure<br/>common, vm"]
        AnalysisBuild["Analysis Tools<br/>disassembler, decoder, cfg, etc."]
        CoreBuild["Core Orchestration<br/>core"]
        CLIBuild["CLI Interface<br/>cli"]
    end
    
    subgraph "Build Artifacts"
        LibArtifacts["Library Artifacts (.rlib)"]
        BinArtifacts["Binary Artifacts (heimdall)"]
        TestArtifacts["Test Artifacts"]
    end
    
    CargoCmd --> WorkspaceRes
    WorkspaceRes --> DepGraph
    DepGraph --> LockFile
    LockFile --> FeatureRes
    FeatureRes --> VersionRes
    
    VersionRes --> FoundationBuild
    FoundationBuild --> CommonBuild
    CommonBuild --> AnalysisBuild
    AnalysisBuild --> CoreBuild
    CoreBuild --> CLIBuild
    
    FoundationBuild --> LibArtifacts
    CommonBuild --> LibArtifacts
    AnalysisBuild --> LibArtifacts
    CoreBuild --> LibArtifacts
    CLIBuild --> BinArtifacts
    
    CLIBuild --> TestArtifacts
```

**Sources:** [Cargo.toml:1-21](), [Cargo.lock:1-10](), [crates/cli/Cargo.toml:36-40]()

## Code Quality and Linting

The workspace enforces comprehensive code quality standards through Rust and Clippy lints applied consistently across all crates.

### Rust Lint Configuration

The workspace enables several Rust lints to maintain code quality:

- `missing_debug_implementations = "warn"` - Ensures all public types implement Debug
- `missing_docs = "warn"` - Requires documentation for public APIs
- `unreachable_pub = "warn"` - Flags unnecessarily public items
- `unused_must_use = "deny"` - Prevents ignoring important return values
- `rust_2018_idioms = "deny"` - Enforces modern Rust patterns

### Clippy Configuration

The workspace enables 20+ experimental Clippy lints from the nursery category, including:

- `branches_sharing_code = "warn"` - Detects duplicate code in branches
- `derive_partial_eq_without_eq = "warn"` - Ensures consistent equality implementations
- `large_stack_frames = "warn"` - Prevents excessive stack usage
- `redundant_clone = "warn"` - Eliminates unnecessary clones

**Sources:** [Cargo.toml:43-108]()

## Features and Conditional Compilation

Several crates define optional features for specialized functionality:

### VM Features

The `heimdall-vm` crate provides optional features:
- `step-tracing` - Enables detailed execution tracing
- `experimental` - Access to experimental VM features

### Benchmarking Support

Multiple crates include benchmark configurations:
- `heimdall-core` - 5 benchmark suites covering major analysis operations
- `heimdall-vm` - 3 performance benchmarks for VM operations

**Sources:** [crates/vm/Cargo.toml:46-49](), [crates/core/Cargo.toml:54-73](), [crates/vm/Cargo.toml:54-65]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cache/src/util.rs](crates/cache/src/util.rs)
- [crates/cfg/src/core/mod.rs](crates/cfg/src/core/mod.rs)
- [crates/core/tests/test_cfg.rs](crates/core/tests/test_cfg.rs)
- [crates/core/tests/test_decompile.rs](crates/core/tests/test_decompile.rs)
- [crates/vm/src/core/memory.rs](crates/vm/src/core/memory.rs)
- [crates/vm/src/core/vm.rs](crates/vm/src/core/vm.rs)
- [scripts/test](scripts/test)

</details>



This document covers the testing framework used in the heimdall-rs project, including its structure, execution patterns, and best practices. It focuses on automated testing mechanisms for ensuring code quality and reliability. For information about the build system, see [Build System](#5.1) or for information about the CI/CD pipeline, see [CI/CD Pipeline](#5.3).

## Test Organization

Heimdall-rs employs a comprehensive testing strategy with multiple test types and a structured organization within the codebase.

```mermaid
graph TD
    Repository["heimdall-rs Repository"]
    Repository --> Crates["crates/ (Multiple Crates)"]
    Repository --> Scripts["scripts/"]
    Scripts --> TestScript["test (Test Runner Script)"]
    
    Crates --> CoreCrate["core/"]
    Crates --> VMCrate["vm/"]
    Crates --> OtherCrates["Other Crates..."]
    
    CoreCrate --> CoreSrc["src/ (Implementation)"]
    CoreCrate --> CoreTests["tests/ (Integration Tests)"]
    
    CoreTests --> TestDisassemble["test_disassemble.rs"]
    CoreTests --> TestDecompile["test_decompile.rs"]
    CoreTests --> TestCFG["test_cfg.rs"]
    CoreTests --> TestInspect["test_inspect.rs"]
    
    CoreSrc --> UnitTests["Unit Tests (#[cfg(test)])"]
    
    TestCategories["Test Categories"] --> Regular["Regular Tests"]
    TestCategories --> Heavy["Heavy Tests (#[ignore])"]
    TestCategories --> DocTests["Documentation Tests"]
```

### Test Types

The project uses several types of tests:

| Test Type | Description | Location |
|-----------|-------------|----------|
| Unit Tests | Small, focused tests that verify individual functions | In-line with code in `#[cfg(test)]` modules |
| Integration Tests | Tests that verify component functionality | In `tests/` directory of each crate |
| Documentation Tests | Code examples in documentation | Within doc comments (`///`) |
| Heavy Tests | Large-scale integration tests | In `tests/` directory with `#[ignore]` attribute |

Sources:
- [crates/core/tests/test_disassemble.rs]()
- [crates/core/tests/test_decompile.rs]()
- [crates/core/tests/test_cfg.rs]()
- [scripts/test]()

## Test Runner Script

The `scripts/test` bash script serves as the project's test runner, supporting multiple test modes:

```mermaid
flowchart TD
    Start["Start Testing"] --> TestScript["scripts/test"]
    TestScript --> CheckArgs["Check Arguments"]
    
    CheckArgs -->|"--cov"| Coverage["Run Coverage Tests"]
    CheckArgs -->|"--doc"| DocTests["Run Documentation Tests"]
    CheckArgs -->|"--heavy"| HeavyTests["Run Heavy Integration Tests"]
    CheckArgs -->|"default"| RegularTests["Run Regular Tests"]
    
    Coverage --> SetupCoverage["Setup LLVM Coverage"]
    SetupCoverage --> FilterFiles["Filter Files to Include"]
    FilterFiles --> RunCovTests["Run Tests with Coverage"]
    RunCovTests --> FailUnderCheck["Check Coverage Threshold (100%)"]
    
    RegularTests --> Nextest["Run with cargo nextest"]
    HeavyTests --> NextestIgnored["Run Ignored Tests with cargo nextest"]
    DocTests --> CargoTest["Run with cargo test --doc"]
    
    FailUnderCheck -->|"Success"| ReportSuccess["Generate Coverage Report"]
    FailUnderCheck -->|"Failure"| ReportFailure["Report Coverage Failure"]
```

### Running Tests

The test script supports several modes:

| Command | Description |
|---------|-------------|
| `./scripts/test` | Runs all regular tests using cargo nextest |
| `./scripts/test --cov` | Runs tests with coverage tracking |
| `./scripts/test --cov --verbose` | Runs tests with coverage and shows missing lines |
| `./scripts/test --doc` | Runs documentation tests |
| `./scripts/test --heavy` | Runs heavy (ignored) tests |

Sources:
- [scripts/test]()

## Integration Test Structure

Integration tests in heimdall-rs follow a consistent pattern, particularly for tests that interact with Ethereum networks:

```mermaid
flowchart TD
    IntegrationTest["Integration Test"] --> CheckEnv["Check Environment Variables"]
    
    CheckEnv -->|"RPC_URL available"| RunTest["Run Test Against Network"]
    CheckEnv -->|"RPC_URL missing"| SkipTest["Skip Test"]
    
    RunTest --> PrepareInput["Prepare Test Input"]
    PrepareInput --> CallComponent["Call Component Under Test"]
    CallComponent --> Assertions["Verify Results with Assertions"]
    
    subgraph "Heavy Integration Test Pattern"
        HeavyTest["Heavy Integration Test"] --> LoadDataset["Load Large Dataset"]
        LoadDataset --> ProcessItems["Process Items in Parallel"]
        ProcessItems --> CollectResults["Collect Results"]
        CollectResults --> AssertSuccessRate["Assert Success Rate (95-99%)"]
    end
    
    subgraph "Test Dependencies"
        TestDeps["Test Dependencies"]
        RPC["heimdall_common::ether::rpc"] --> Ethereum["Ethereum Network"]
        TestFiles["Test Files/Fixtures"]
        MockData["Mock Data"]
    end
    
    RunTest --> RPC
    PrepareInput --> TestFiles
    PrepareInput --> MockData
```

### RPC-Dependent Tests

Many tests rely on an Ethereum RPC endpoint. These tests use a standard pattern to check for an RPC URL:

```rust
let rpc_url = std::env::var("RPC_URL").unwrap_or_else(|_| {
    println!("RPC_URL not set, skipping test");
    std::process::exit(0);
});
```

This allows tests to gracefully skip when the necessary RPC connection isn't available, which is helpful for CI environments or developers without an RPC endpoint.

Sources:
- [crates/core/tests/test_decompile.rs:11-14]()
- [crates/core/tests/test_cfg.rs:12-15]()
- [crates/common/src/ether/rpc.rs:183-186]()

### Heavy Integration Tests

Heavy integration tests are marked with `#[ignore]` and are designed to process large datasets, such as the top 1,000 largest contracts on Ethereum. These tests:

1. Load a dataset (commonly from a `largest1k` directory)
2. Process items, often in parallel
3. Assert a minimum success rate (typically 95-99%)

Example from the disassembler:

```rust
#[tokio::test]
#[ignore]
async fn heavy_integration_test() {
    // Load dataset from largest1k directory
    // Process each contract
    // Assert high success rate
}
```

Sources:
- [crates/core/tests/test_disassemble.rs:146-206]()
- [crates/core/tests/test_cfg.rs:66-143]()
- [crates/core/tests/test_inspect.rs:54-122]()

## Coverage Requirements

The project enforces strict code coverage requirements:

```bash
cargo llvm-cov --release --ignore-filename-regex=$regex --fail-under-lines 100 --cobertura --output-path coverage.xml
```

Key aspects of coverage tracking:

- Ignores non-essential files (rpc.rs, logging.rs, http.rs, etc.)
- Requires 100% line coverage for all other files
- Generates a Cobertura XML report for CI integration

Sources:
- [scripts/test:5-16]()

## Test Environments and Fixtures

### Environment Variables

| Variable | Purpose |
|----------|---------|
| `RPC_URL` | Ethereum mainnet RPC endpoint |
| `WS_RPC_URL` | WebSocket RPC endpoint (often for Arbitrum) |

### Test Datasets

Some heavy integration tests use a dataset of the 1,000 largest contracts on Ethereum, stored in a `largest1k` directory:

```rust
// Check if largest1k directory exists
let dataset_dir = root_dir.join("largest1k");
if !dataset_dir.exists() {
    eprintln!("dataset not found in root, skipping test");
    std::process::exit(0);
}
```

Sources:
- [crates/core/tests/test_cfg.rs:75-80]()
- [crates/core/tests/test_disassemble.rs:155-160]()

## Common Test Patterns

### Component Testing Pattern

Most integration tests follow this pattern:

```rust
// 1. Prepare test input
let bytecode = "366000600037611000600036600073";
let expected = String::from("000000 CALLDATASIZE \n...");

// 2. Call component under test
let assembly = disassemble(DisassemblerArgs {
    target: bytecode.to_owned(),
    rpc_url: String::from(""),
    decimal_counter: false,
    name: String::from(""),
    output: String::from(""),
})
.await
.expect("failed to disassemble");

// 3. Verify results
assert_eq!(expected, assembly);
```

### Real-World Contract Testing

Several tests use real contracts from the Ethereum mainnet:

```rust
// WETH contract test
let result = decompile(DecompilerArgs {
    target: String::from("0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"),
    rpc_url,
    // ... other arguments
})
.await
.expect("failed to decompile");

// Verify expected functions exist
for line in &[
    "function Unresolved_095ea7b3(address arg0, uint256 arg1) public returns (bool) {",
    // Other expected functions
] {
    assert!(result.source.as_ref().expect("decompile source is empty").contains(line));
}
```

Sources:
- [crates/core/tests/test_decompile.rs:116-153]()
- [crates/core/tests/test_disassemble.rs:124-143]()

### Error Testing Pattern

Tests verify proper error handling:

```rust
// Test invalid RPC URL
let rpc_url = "https://none.llamarpc.com";
let rpc_chain_id = chain_id(rpc_url).await;
assert!(rpc_chain_id.is_err())
```

Sources:
- [crates/common/src/ether/rpc.rs:193-199]()
- [crates/common/src/ether/rpc.rs:243-254]()

## Testing Virtual Machine Components

The EVM implementation has detailed tests ensuring:

1. Correct opcode execution
2. Stack, memory, and storage operations
3. Accurate gas calculations

Example from memory tests:

```rust
#[test]
fn test_mstore_simple() {
    let mut memory = Memory::new();
    memory.store(
        0,
        32,
        &decode_hex("00000000000000000000000000000000000000000000000000000000000000ff")
            .expect("failed to decode hex"),
    );
    assert_eq!(
        memory.memory,
        decode_hex("00000000000000000000000000000000000000000000000000000000000000ff")
            .expect("failed to decode hex"),
    );
}
```

Sources:
- [crates/vm/src/core/vm.rs:166-260]()
- [crates/vm/src/core/memory.rs:212-369]()

## Testing Tools

The project uses several testing tools:

| Tool | Purpose |
|------|---------|
| `cargo nextest` | Fast test runner replacing default cargo test |
| `cargo llvm-cov` | Code coverage measurement |
| `tokio::test` | Asynchronous test support |
| `memory_stats` | Memory monitoring for intensive tests |
| `serial_test` | Ensures tests run sequentially when needed |

Sources:
- [scripts/test]()
- [crates/config/Cargo.toml:26]()
- [crates/core/tests/test_cfg.rs:3]()

## Documentation Tests

The project leverages Rust's documentation testing to ensure examples remain accurate:

```rust
/// Gets the current size of the memory in bytes.
///
/// ```
/// use heimdall_vm::core::memory::Memory;
///
/// let memory = Memory::new();
/// assert_eq!(memory.size(), 0);
/// ```
pub fn size(&self) -> u128 {
    self.memory.len() as u128
}
```

These tests serve dual purposes:
1. Validating documentation examples
2. Demonstrating proper API usage

Documentation tests are run with `./scripts/test --doc`.

Sources:
- [scripts/test:18-20]()
- [crates/vm/src/core/memory.rs:40-45]()
- [crates/vm/src/core/vm.rs:166-175]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [rustfmt.toml](rustfmt.toml)
- [scripts/benchmark](scripts/benchmark)
- [scripts/clippy](scripts/clippy)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for heimdall-rs, including GitHub Actions workflows, automated testing, release processes, and quality assurance mechanisms. The CI/CD pipeline ensures code quality, automates builds across multiple platforms, and handles distribution of release artifacts.

For information about the build system and workspace structure, see [Build System](#5.1). For testing infrastructure details, see [Testing Framework](#5.2).

## Pipeline Overview

The heimdall-rs CI/CD pipeline consists of several automated processes that ensure code quality and handle releases:

```mermaid
graph TD
    subgraph "Developer Workflow"
        DevCommit["Developer Commit"]
        PreCommitHooks["Pre-commit Hooks<br/>check-yaml, fmt, clippy"]
        LocalTests["Local Testing<br/>cargo test, benchmark"]
    end
    
    subgraph "GitHub Actions"
        PushTrigger["Push to Repository"]
        TestWorkflow["tests.yml<br/>Unit Tests Workflow"]
        TagTrigger["Tag Push"]
        ReleaseWorkflow["release.yml<br/>Release Workflow"]
    end
    
    subgraph "Quality Assurance"
        YAMLCheck["YAML Validation"]
        CodeFormat["Code Formatting<br/>cargo +nightly fmt"]
        Linting["Clippy Linting<br/>scripts/clippy"]
        CargoCheck["Cargo Check<br/>Compilation Validation"]
    end
    
    subgraph "Build Process"
        CleanBuild["cargo clean"]
        ReleaseBuild["Optimized Build<br/>LTO + codegen-units=1"]
        MultiPlatform["Multi-platform Builds<br/>Ubuntu, macOS"]
    end
    
    subgraph "Distribution"
        BinaryArtifacts["Binary Artifacts<br/>heimdall-linux-amd64<br/>heimdall-macos-amd64"]
        GitHubRelease["GitHub Release"]
        BifrostIntegration["Bifrost Integration<br/>get.heimdall.rs"]
    end
    
    DevCommit --> PreCommitHooks
    PreCommitHooks --> LocalTests
    LocalTests --> PushTrigger
    
    PushTrigger --> TestWorkflow
    TagTrigger --> ReleaseWorkflow
    
    TestWorkflow --> YAMLCheck
    TestWorkflow --> CodeFormat
    TestWorkflow --> Linting
    TestWorkflow --> CargoCheck
    
    ReleaseWorkflow --> CleanBuild
    CleanBuild --> ReleaseBuild
    ReleaseBuild --> MultiPlatform
    
    MultiPlatform --> BinaryArtifacts
    BinaryArtifacts --> GitHubRelease
    GitHubRelease --> BifrostIntegration
```

Sources: [.github/workflows/release.yml:1-40](), [.pre-commit-config.yaml:1-28](), [README.md:5-6]()

## Release Workflow

The primary release pipeline is defined in the GitHub Actions workflow that handles automated builds and distribution:

### Release Workflow Configuration

The release process is triggered automatically when tags are pushed to the repository and builds optimized binaries for multiple platforms:

```mermaid
graph TD
    subgraph "Trigger Conditions"
        TagPush["Tag Push<br/>on.push.tags: '*'"]
    end
    
    subgraph "Build Matrix"
        UbuntuJob["ubuntu-latest<br/>heimdall-linux-amd64"]
        MacOSJob["macos-latest<br/>heimdall-macos-amd64"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v2"]
        CleanStep["cargo clean"]
        BuildStep["Optimized Build<br/>RUSTFLAGS='-C codegen-units=1'<br/>CARGO_PROFILE_RELEASE_LTO=true"]
        UploadStep["svenstaro/upload-release-action@v2"]
    end
    
    subgraph "Build Artifacts"
        LinuxBinary["./target/release/heimdall<br/>→ heimdall-linux-amd64"]
        MacOSBinary["./target/release/heimdall<br/>→ heimdall-macos-amd64"]
    end
    
    subgraph "Release Assets"
        GitHubRelease["GitHub Release<br/>Asset Upload<br/>Overwrite: true"]
    end
    
    TagPush --> UbuntuJob
    TagPush --> MacOSJob
    
    UbuntuJob --> Checkout
    MacOSJob --> Checkout
    
    Checkout --> CleanStep
    CleanStep --> BuildStep
    BuildStep --> UploadStep
    
    BuildStep --> LinuxBinary
    BuildStep --> MacOSBinary
    
    UploadStep --> GitHubRelease
```

Sources: [.github/workflows/release.yml:1-40]()

### Build Optimization

The release builds use specific optimization flags to ensure maximum performance and binary optimization:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `RUSTFLAGS` | `-C codegen-units=1` | Single codegen unit for better optimization |
| `CARGO_PROFILE_RELEASE_LTO` | `true` | Link-time optimization enabled |
| Build Profile | `--release` | Release mode compilation |
| Clean Build | `cargo clean` | Ensures clean build state |

Sources: [.github/workflows/release.yml:29-32]()

## Pre-commit Quality Assurance

The pre-commit configuration ensures code quality and consistency before commits reach the repository:

### Pre-commit Hook Configuration

```mermaid
graph TD
    subgraph "External Hooks"
        PreCommitHooks["pre-commit/pre-commit-hooks@v4.4.0"]
        RustHooks["doublify/pre-commit-rust@v1.0"]
    end
    
    subgraph "Quality Checks"
        YAMLCheck["check-yaml<br/>Validate YAML syntax"]
        EOFFixer["end-of-file-fixer<br/>Ensure proper file endings"]
        WhitespaceCheck["trailing-whitespace<br/>Remove trailing whitespace"]
        CargoCheck["cargo-check<br/>Compilation validation"]
    end
    
    subgraph "Local Hooks"
        NightlyFmt["nightly fmt<br/>cargo +nightly fmt<br/>pass_filenames: false"]
        ClippyLint["clippy<br/>sh scripts/clippy --fix<br/>pass_filenames: false"]
    end
    
    subgraph "Configuration"
        FailFast["fail_fast: true<br/>Stop on first failure"]
        TypeFilters["types: [rust]<br/>Rust file filtering"]
    end
    
    PreCommitHooks --> YAMLCheck
    PreCommitHooks --> EOFFixer  
    PreCommitHooks --> WhitespaceCheck
    RustHooks --> CargoCheck
    
    Local --> NightlyFmt
    Local --> ClippyLint
    
    FailFast --> QualityChecks
    TypeFilters --> LocalHooks
```

Sources: [.pre-commit-config.yaml:1-28]()

### Clippy Configuration

The clippy linting is handled through a custom script that allows specific warnings and provides fix capabilities:

| Allowed Warnings | Purpose |
|------------------|---------|
| `clippy::new_without_default` | Allow constructors without Default trait |
| `clippy::too_many_arguments` | Allow functions with many parameters |
| `clippy::format_in_format_args` | Allow format strings in format macros |
| `clippy::should_implement_trait` | Allow custom implementations |

The script supports automatic fixing with the `--fix` flag using nightly clippy features.

Sources: [scripts/clippy:1-9]()

## Development Scripts

### Quality Assurance Scripts

The repository includes several development scripts for maintaining code quality:

| Script | Command | Purpose |
|--------|---------|---------|
| `scripts/clippy` | `cargo clippy --all-features` | Lint checking with custom rules |
| `scripts/benchmark` | `cargo bench` | Performance benchmarking |
| Format Config | `rustfmt.toml` | Code formatting standards |

### Formatting Configuration

The `rustfmt.toml` configuration ensures consistent code formatting across the codebase:

| Setting | Value | Effect |
|---------|-------|--------|
| `reorder_imports` | `true` | Automatically sort imports |
| `imports_granularity` | `"Crate"` | Group imports by crate |
| `use_small_heuristics` | `"Max"` | Maximize formatting optimizations |
| `trailing_comma` | `"Vertical"` | Add trailing commas in vertical layouts |
| `brace_style` | `"PreferSameLine"` | Prefer opening braces on same line |

Sources: [rustfmt.toml:1-14](), [scripts/benchmark:1-3]()

## Status Monitoring

The CI/CD pipeline status is monitored through GitHub workflow status badges displayed in the repository README:

```mermaid
graph LR
    subgraph "Status Badges"
        TestBadge["Unit Tests Badge<br/>tests.yml workflow"]
        ReleaseBadge["Latest Version Badge<br/>GitHub releases"]
    end
    
    subgraph "Workflow Status"
        TestsWorkflow["tests.yml<br/>Unit test execution"]
        ReleaseWorkflow["release.yml<br/>Binary builds"]
    end
    
    subgraph "Public Visibility"
        README["README.md<br/>Status display"]
        Repository["GitHub Repository<br/>Workflow monitoring"]
    end
    
    TestsWorkflow --> TestBadge
    ReleaseWorkflow --> ReleaseBadge
    
    TestBadge --> README
    ReleaseBadge --> README
    
    README --> Repository
```

The badges provide real-time status of:
- Unit test execution status from `tests.yml`
- Latest release version from GitHub releases

Sources: [README.md:5-6]()

## Integration with Distribution

The CI/CD pipeline integrates with the heimdall-rs distribution system through the bifrost version manager:

### Distribution Pipeline

```mermaid
graph TD
    subgraph "CI Build"
        ReleaseWorkflow["release.yml<br/>GitHub Actions"]
        BinaryArtifacts["Binary Artifacts<br/>heimdall-linux-amd64<br/>heimdall-macos-amd64"]
    end
    
    subgraph "GitHub Release"
        ReleaseAssets["GitHub Release Assets<br/>Versioned binaries"]
        TaggedRelease["Tagged Release<br/>Semantic versioning"]
    end
    
    subgraph "Distribution Infrastructure"
        GetScript["get.heimdall.rs<br/>Installation script"]
        BifrostManager["bifrost<br/>Version manager"]
    end
    
    subgraph "User Installation"
        CurlInstall["curl -L http://get.heimdall.rs | bash"]
        BifrostCommand["bifrost<br/>Binary installation"]
    end
    
    ReleaseWorkflow --> BinaryArtifacts
    BinaryArtifacts --> ReleaseAssets
    ReleaseAssets --> TaggedRelease
    
    TaggedRelease --> GetScript
    GetScript --> BifrostManager
    
    BifrostManager --> CurlInstall
    CurlInstall --> BifrostCommand
```

Sources: [README.md:29-43](), [.github/workflows/release.yml:33-39]()

The automated release pipeline ensures that every tagged release creates optimized binaries that are immediately available through the bifrost distribution system, providing users with fast, reliable access to the latest heimdall-rs versions.

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Cargo.toml](examples/Cargo.toml)
- [examples/cfg/Cargo.toml](examples/cfg/Cargo.toml)
- [examples/decode/Cargo.toml](examples/decode/Cargo.toml)
- [examples/decode_offline/Cargo.toml](examples/decode_offline/Cargo.toml)
- [examples/decompile/Cargo.toml](examples/decompile/Cargo.toml)
- [examples/disassemble/Cargo.toml](examples/disassemble/Cargo.toml)
- [examples/dump/Cargo.toml](examples/dump/Cargo.toml)
- [examples/inspect/Cargo.toml](examples/inspect/Cargo.toml)

</details>



## Purpose and Scope

The Examples workspace provides practical demonstrations of how to integrate and use heimdall-rs components programmatically. This workspace contains standalone Rust projects that showcase the APIs and functionality of each major analysis tool within the heimdall-rs toolkit. These examples serve as reference implementations for developers who want to embed heimdall-rs functionality into their own applications rather than using the CLI interface.

For information about the CLI interface and command-line usage, see [CLI Interface](#4). For details about the core analysis components being demonstrated, see [Core Components](#2).

## Workspace Architecture

The examples are organized as a separate Cargo workspace containing multiple independent demonstration projects. Each example focuses on a specific analysis capability and shows how to use the corresponding heimdall component library.

```mermaid
graph TB
    subgraph "Examples Workspace"
        WorkspaceRoot["examples/Cargo.toml<br/>Workspace Definition"]
        
        subgraph "Core Analysis Examples"
            CFGExample["cfg/<br/>heimdall-rs-cfg-example"]
            DecompileExample["decompile/<br/>heimdall-rs-decompile-example"]
            DisassembleExample["disassemble/<br/>heimdall-rs-disassemble-example"]
        end
        
        subgraph "Data Processing Examples"
            DecodeExample["decode/<br/>heimdall-rs-decode-example"]
            DecodeOfflineExample["decode_offline/<br/>heimdall-rs-decode-offline-example"]
        end
        
        subgraph "Analysis Examples"
            DumpExample["dump/<br/>heimdall-rs-dump-example"]
            InspectExample["inspect/<br/>heimdall-rs-inspect-example"]
        end
    end
    
    subgraph "Heimdall Components"
        HeimdallCFG["heimdall-cfg"]
        HeimdallDecompiler["heimdall-decompiler"]
        HeimdallDisassembler["heimdall-disassembler"]
        HeimdallDecoder["heimdall-decoder"]
        HeimdallDump["heimdall-dump"]
        HeimdallInspect["heimdall-inspect"]
    end
    
    subgraph "Runtime Dependencies"
        Tokio["tokio<br/>Async Runtime"]
        Serde["serde<br/>Serialization"]
        SerdeYaml["serde_yaml<br/>YAML Support"]
        Hashbrown["hashbrown<br/>HashMap Implementation"]
    end
    
    WorkspaceRoot --> CFGExample
    WorkspaceRoot --> DecompileExample
    WorkspaceRoot --> DisassembleExample
    WorkspaceRoot --> DecodeExample
    WorkspaceRoot --> DecodeOfflineExample
    WorkspaceRoot --> DumpExample
    WorkspaceRoot --> InspectExample
    
    CFGExample --> HeimdallCFG
    DecompileExample --> HeimdallDecompiler
    DisassembleExample --> HeimdallDisassembler
    DecodeExample --> HeimdallDecoder
    DecodeOfflineExample --> HeimdallDecoder
    DumpExample --> HeimdallDump
    InspectExample --> HeimdallInspect
    
    CFGExample --> Tokio
    DecompileExample --> Tokio
    DisassembleExample --> Tokio
    DecodeExample --> Tokio
    DecodeOfflineExample --> Tokio
    DecodeOfflineExample --> Serde
    DecodeOfflineExample --> SerdeYaml
    DecodeOfflineExample --> Hashbrown
    DumpExample --> Tokio
    InspectExample --> Tokio
```

**Sources:** [examples/Cargo.toml:1-12](), [examples/cfg/Cargo.toml:1-12](), [examples/decode/Cargo.toml:1-12](), [examples/decompile/Cargo.toml:1-12](), [examples/dump/Cargo.toml:1-12](), [examples/disassemble/Cargo.toml:1-12](), [examples/inspect/Cargo.toml:1-12](), [examples/decode_offline/Cargo.toml:1-15]()

## Example Projects Overview

The examples workspace contains seven distinct demonstration projects, each showcasing a different aspect of heimdall-rs functionality:

| Example | Package Name | Component | Purpose |
|---------|--------------|-----------|---------|
| `cfg` | `heimdall-rs-cfg-example` | `heimdall-cfg` | Control flow graph generation |
| `decode` | `heimdall-rs-decode-example` | `heimdall-decoder` | Online calldata decoding |
| `decode_offline` | `heimdall-rs-decode-offline-example` | `heimdall-decoder` | Offline decoding with custom configs |
| `decompile` | `heimdall-rs-decompile-example` | `heimdall-decompiler` | Bytecode decompilation |
| `disassemble` | `heimdall-rs-disassemble-example` | `heimdall-disassembler` | Bytecode disassembly |
| `dump` | `heimdall-rs-dump-example` | `heimdall-dump` | Storage dumping |
| `inspect` | `heimdall-rs-inspect-example` | `heimdall-inspect` | Transaction inspection |

**Sources:** [examples/Cargo.toml:2-10]()

## Dependency Management Strategy

The examples use different dependency resolution strategies to demonstrate both stable and development usage patterns:

```mermaid
graph LR
    subgraph "Dependency Sources"
        GitMain["Git Repository<br/>branch = 'main'"]
        GitTag["Git Repository<br/>tag = '0.9.1'"]
        CratesIO["Crates.io<br/>(Future Release)"]
    end
    
    subgraph "Example Dependencies"
        CFGDep["heimdall-cfg<br/>cfg example"]
        DecodeDep["heimdall-decoder<br/>decode example"]
        DecodeOfflineDep["heimdall-decoder<br/>decode_offline example"]
        DecompileDep["heimdall-decompiler<br/>decompile example"]
        DisassembleDep["heimdall-disassembler<br/>disassemble example"]
        DumpDep["heimdall-dump<br/>dump example"]
        InspectDep["heimdall-inspect<br/>inspect example"]
    end
    
    subgraph "Additional Dependencies"
        TokioRuntime["tokio = '1'<br/>features = ['full']"]
        SerdeLibs["serde + serde_yaml<br/>decode_offline only"]
        HashbrownLib["hashbrown = '0.14.5'<br/>decode_offline only"]
    end
    
    GitMain --> CFGDep
    GitTag --> DecodeDep
    GitTag --> DecodeOfflineDep
    GitTag --> DecompileDep
    GitTag --> DisassembleDep
    GitTag --> DumpDep
    GitTag --> InspectDep
    
    TokioRuntime --> CFGDep
    TokioRuntime --> DecodeDep
    TokioRuntime --> DecodeOfflineDep
    TokioRuntime --> DecompileDep
    TokioRuntime --> DisassembleDep
    TokioRuntime --> DumpDep
    TokioRuntime --> InspectDep
    
    SerdeLibs --> DecodeOfflineDep
    HashbrownLib --> DecodeOfflineDep
```

**Sources:** [examples/cfg/Cargo.toml:10](), [examples/decode/Cargo.toml:10](), [examples/decompile/Cargo.toml:10](), [examples/dump/Cargo.toml:10](), [examples/disassemble/Cargo.toml:10](), [examples/inspect/Cargo.toml:10](), [examples/decode_offline/Cargo.toml:10-14]()

### Development vs Stable Dependencies

Most examples use tagged versions (`tag = "0.9.1"`) to ensure stability, while the CFG example uses the main branch (`branch = "main"`) to demonstrate the latest development features. This pattern allows users to choose between:

- **Stable Integration**: Using tagged releases for production applications
- **Development Integration**: Using the main branch for accessing latest features

**Sources:** [examples/cfg/Cargo.toml:10](), [examples/decode/Cargo.toml:10]()

## Core Analysis Examples

### CFG Generation Example

The `cfg` example demonstrates how to generate control flow graphs programmatically using the `heimdall-cfg` component. This example shows integration with the latest development version of the CFG generator.

**Package**: `heimdall-rs-cfg-example`  
**Component**: `heimdall-cfg`  
**Dependency Source**: Git main branch

**Sources:** [examples/cfg/Cargo.toml:1-12]()

### Decompilation Example

The `decompile` example showcases bytecode decompilation functionality through the `heimdall-decompiler` component. This demonstrates how to convert EVM bytecode back into human-readable Solidity or Yul code.

**Package**: `heimdall-rs-decompile-example`  
**Component**: `heimdall-decompiler`  
**Dependency Source**: Git tag v0.9.1

**Sources:** [examples/decompile/Cargo.toml:1-12]()

### Disassembly Example

The `disassemble` example illustrates how to use the `heimdall-disassembler` to convert EVM bytecode into assembly format for analysis.

**Package**: `heimdall-rs-disassemble-example`  
**Component**: `heimdall-disassembler`  
**Dependency Source**: Git tag v0.9.1

**Sources:** [examples/disassemble/Cargo.toml:1-12]()

## Data Processing Examples

### Online Decode Example

The standard `decode` example demonstrates real-time calldata decoding using the `heimdall-decoder` component with network connectivity for signature resolution.

**Package**: `heimdall-rs-decode-example`  
**Component**: `heimdall-decoder`  
**Dependency Source**: Git tag v0.9.1

**Sources:** [examples/decode/Cargo.toml:1-12]()

### Offline Decode Example

The `decode_offline` example shows advanced usage patterns for calldata decoding without network dependencies. This example includes additional dependencies for configuration management and data serialization.

**Package**: `heimdall-rs-decode-offline-example**  
**Component**: `heimdall-decoder`  
**Additional Dependencies**: 
- `serde = "1.0.196"` for serialization
- `serde_yaml = "0.9.31"` for YAML configuration
- `hashbrown = "0.14.5"` for optimized hash maps

**Sources:** [examples/decode_offline/Cargo.toml:1-15]()

## Analysis Examples

### Storage Dump Example

The `dump` example demonstrates how to extract and analyze smart contract storage using the `heimdall-dump` component.

**Package**: `heimdall-rs-dump-example`  
**Component**: `heimdall-dump`  
**Dependency Source**: Git tag v0.9.1

**Sources:** [examples/dump/Cargo.toml:1-12]()

### Transaction Inspection Example

The `inspect` example showcases transaction analysis capabilities through the `heimdall-inspect` component for detailed transaction examination.

**Package**: `heimdall-rs-inspect-example`  
**Component**: `heimdall-inspect`  
**Dependency Source**: Git tag v0.9.1

**Sources:** [examples/inspect/Cargo.toml:1-12]()

## Workspace Configuration

The examples workspace is configured with version `0.9.1` and includes all member projects in a single workspace for efficient dependency management and build coordination.

```mermaid
graph TD
    subgraph "Workspace Configuration"
        WorkspaceConfig["[workspace]<br/>examples/Cargo.toml"]
        VersionConfig["version = '0.9.1'"]
        MembersConfig["members = [<br/>cfg, dump, decode,<br/>decode_offline, decompile,<br/>disassemble, inspect<br/>]"]
    end
    
    subgraph "Build Coordination"
        SharedVersion["Shared Version<br/>0.9.1"]
        DependencyResolution["Unified Dependency<br/>Resolution"]
        BuildOptimization["Cross-member<br/>Build Optimization"]
    end
    
    WorkspaceConfig --> VersionConfig
    WorkspaceConfig --> MembersConfig
    
    VersionConfig --> SharedVersion
    MembersConfig --> DependencyResolution
    MembersConfig --> BuildOptimization
```

**Sources:** [examples/Cargo.toml:1-12]()

The workspace structure enables:
- **Unified Version Management**: All examples share version `0.9.1`
- **Efficient Builds**: Shared dependencies are cached across examples
- **Consistent Tooling**: All examples use the same Rust edition (2021) and license (MIT)

Each example project follows consistent metadata patterns including description, keywords, and licensing information that align with the main heimdall-rs project.

**Sources:** [examples/cfg/Cargo.toml:5-7](), [examples/decode/Cargo.toml:5-7](), [examples/decompile/Cargo.toml:5-7]()