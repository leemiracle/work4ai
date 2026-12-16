<!-- source: DeepWiki mcp.deepwiki.com · repo Jon-Becker/heimdall-rs · page 1 Overview · fetched 2026-11-16 -->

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

