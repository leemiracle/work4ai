<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The OLLVM-unflattener is a specialized tool designed to deobfuscate binary files that have been obfuscated using OLLVM's (Obfuscator-LLVM) control flow flattening technique. This wiki page provides a high-level introduction to the tool's purpose, functionality, and architecture.

For details on installation and setup, see [Installation and Requirements](#1.1). For command-line usage examples, see [Basic Usage](#1.2).

## Purpose and Problem Statement

OLLVM-unflattener addresses the challenge of reverse engineering binaries that have been obfuscated with control flow flattening. This obfuscation technique transforms the original control flow of a function into a flat structure using a state variable and dispatcher mechanism, making it difficult to understand the program's logic.

The tool:
- Reconstructs the original control flow of obfuscated functions
- Generates a deobfuscated binary with the restored control flow
- Supports Windows and Linux binaries (x86 and x64 architectures)
- Enables multi-layered function deobfuscation by following calls made by the target function

Sources: [README.md:3-15]()

## Control Flow Flattening vs. Normal Control Flow

To understand what the tool does, it's essential to visualize the difference between flattened and normal control flow:

```mermaid
graph TD
    subgraph "FlattenedControlFlow"
        P1["Prologue Block"] --> D["Dispatcher Block"]
        D -->|"state_var=1"| B1["Basic Block 1"]
        D -->|"state_var=2"| B2["Basic Block 2"]
        D -->|"state_var=3"| B3["Basic Block 3"]
        D -->|"state_var=4"| B4["Basic Block 4"]
        B1 -->|"state_var=new_value"| D
        B2 -->|"state_var=new_value"| D
        B3 -->|"state_var=new_value"| D
        B4 -->|"state_var=new_value"| D
    end
    
    subgraph "RecoveredControlFlow"
        P2["Prologue Block"] --> BB1["Basic Block 1"]
        BB1 --> BB2["Basic Block 2"]
        BB2 -->|"condition"| BB3["Basic Block 3"]
        BB2 -->|"!condition"| BB4["Basic Block 4"]
        BB3 --> E["Exit Block"]
        BB4 --> E
    end
```

In the flattened control flow (left), all blocks return to a central dispatcher that determines the next block based on a state variable. The original program logic is obscured. After deobfuscation (right), the direct connections between blocks are restored, revealing the original control flow structure.

Sources: [README.md:5-8](), [README.md:74-83]()

## System Architecture

The OLLVM-unflattener consists of several key components that work together to analyze and transform obfuscated binaries:

```mermaid
graph TD
    CLI["__main__.py: CLI Interface"] --> Unflattener["unflattener.py: Unflattener class"]
    Unflattener --> BinaryRewriter["binrewrite.py: BinaryRewriter class"]
    
    Unflattener -->|"symbex_block()"| SymbolicExecution["Symbolic Execution"]
    Unflattener -->|"recover_CFG()"| CFGRecovery["CFG Recovery"]
    
    BinaryRewriter -->|"creates"| RewriteInstruction["RewriteInstruction class"]
    BinaryRewriter -->|"generate_patch()"| PatchGeneration["Patch Generation"]
    
    SymbolicExecution -->|"traces"| StateVariable["State Variable Tracking"]
    StateVariable -->|"feeds into"| CFGRecovery
    
    CFGRecovery -->|"provides structure for"| PatchGeneration
    PatchGeneration -->|"apply_patches()"| OutputBinary["Deobfuscated Binary"]
```

The system consists of three primary components:

1. **CLI Interface** (`__main__.py`): Processes user input and orchestrates the deobfuscation process
2. **Unflattener** (`unflattener.py`): Core engine that performs analysis and recovery of control flow
3. **Binary Rewriter** (`binrewrite.py`): Generates and applies patches to transform the binary

The tool leverages the Miasm framework for disassembly, symbolic execution, and control flow graph analysis, enabling it to trace the values of state variables and recover the original control flow structure.

Sources: [README.md:9-14]()

## Key Classes and Their Relationships

The codebase is organized around several key classes that handle different aspects of the deobfuscation process:

```mermaid
classDiagram
    class Unflattener {
        +unflat(target_address)
        +unflat_follow_calls(target_address, out_filename)
        +recover_CFG(target_address)
        +calc_flattening_score(asm_graph)
        +symbex_block(symbex_engine, loc_key)
        +find_backbone_blocks(predispatcher_loc)
        +apply_patches(patch_data_list, out_filename)
    }
    
    class BinaryRewriter {
        +init_CFF_data(state_order_map, state_to_lockey_map, symbex_engine)
        +reorder_blocks(target_address)
        +generate_patch()
    }
    
    class RewriteInstruction {
        +instruction
        +old_offset
        +new_offset
        +asm
        +fix_RIP_addressing()
    }
    
    class main {
        +parse_arguments()
        +configure_logging()
        +initialize_unflattener()
        +execute_deobfuscation()
    }
    
    main --> Unflattener : creates
    Unflattener --> BinaryRewriter : uses
    BinaryRewriter --> RewriteInstruction : creates
```

- The `Unflattener` class is the central component, coordinating the analysis and recovery process
- The `BinaryRewriter` class handles the transformation of the binary based on the recovered control flow
- The `RewriteInstruction` class represents individual instruction modifications for the patching process

Sources: [README.md:9-14]()

## Deobfuscation Workflow

The complete deobfuscation process follows this workflow:

```mermaid
flowchart TD
    Start["Start"] --> ParseArgs["Parse Arguments"]
    ParseArgs --> LoadBinary["Load Binary"]
    LoadBinary --> InitUnflattener["Initialize Unflattener"]
    InitUnflattener --> TargetMode{"Target Mode?"}
    
    TargetMode -->|"Single"| SingleFunc["Unflatten Single Function"]
    TargetMode -->|"Multiple"| RecursiveFunc["Recursively Unflatten Functions"]
    
    SingleFunc --> GeneratePatch["Generate Patch"]
    RecursiveFunc --> GeneratePatch
    
    GeneratePatch --> ApplyPatches["Apply Patches"]
    ApplyPatches --> WriteOutput["Write Output"]
    WriteOutput --> End["End"]
    
    subgraph "Core Unflattening Process"
        Disassemble["Disassemble Function"] --> Score["Calculate Flattening Score"]
        Score --> ScoreCheck{"Score > 0.9?"}
        ScoreCheck -->|"Yes"| FindDispatcher["Find Dispatcher"]
        ScoreCheck -->|"No"| Skip["Skip Function"]
        
        FindDispatcher --> FindState["Find State Variable"]
        FindState --> SymExec["Symbolic Execution"]
        SymExec --> TraceState["Trace State Values"]
        TraceState --> RecoverCFG["Recover CFG"]
        RecoverCFG --> Rewrite["Rewrite Binary"]
    end
    
    SingleFunc --- Disassemble
    RecursiveFunc --- Disassemble
```

The workflow begins with parsing command-line arguments and loading the binary. The user can choose to deobfuscate a single function or recursively follow calls to deobfuscate multiple functions. The core unflattening process involves:

1. Calculating a "flattening score" to determine if the function is obfuscated
2. Identifying the dispatcher block and state variable
3. Using symbolic execution to trace state variable values
4. Recovering the original control flow graph
5. Generating patches to transform the binary

Sources: [README.md:43-69]()

## Supported Features and Platforms

| Feature | Description |
|---------|-------------|
| Single Function Deobfuscation | Deobfuscate a specific function at a given address |
| Recursive Deobfuscation | Follow all calls made by the target function and deobfuscate them |
| Visualization | Generate visual representations of control flow graphs |
| Binary Patching | Create a new binary file with restored control flow |

The tool supports:
- Windows and Linux binaries
- x86 and x64 architectures

Sources: [README.md:9-13](), [README.md:43-68]()

## Target Audience

OLLVM-unflattener is primarily designed for:
- Reverse engineers analyzing obfuscated binaries
- Security researchers studying control flow obfuscation techniques
- Malware analysts working with obfuscated malicious code
- Security educators and students learning about deobfuscation techniques

Sources: [README.md:3-15]()

## Related Documentation

For more detailed information on specific aspects of the OLLVM-unflattener, refer to these wiki pages:

- [Installation and Requirements](#1.1): Setup instructions and dependencies
- [Basic Usage](#1.2): Command-line examples and use cases
- [Control Flow Flattening](#2): Technical details about the obfuscation technique
- [System Architecture](#3): In-depth look at the system's components
- [Deobfuscation Process](#4): Detailed walkthrough of the recovery process

Sources: [README.md:17-41]()

---

