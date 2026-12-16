<!-- source: DeepWiki mcp.deepwiki.com · repo Jon-Becker/heimdall-rs · page 2 Core Components · fetched 2026-11-16 -->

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

