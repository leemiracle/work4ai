<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 3 System Architecture · fetched 2026-11-16 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [unflattener/__main__.py](unflattener/__main__.py)
- [unflattener/binrewrite.py](unflattener/binrewrite.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the OLLVM-unflattener system architecture, detailing the core components and their interactions. It explains how the system deobfuscates binaries that have been obfuscated using OLLVM's control flow flattening technique. For background information on control flow flattening itself, see [Control Flow Flattening](#2).

## High-Level Architecture

The OLLVM-unflattener follows a pipeline architecture that processes obfuscated binaries through several stages to recover the original control flow.

```mermaid
graph TD
    ObfuscatedBinary["Obfuscated Binary"] --> CLI["CLI Interface"]
    CLI --> Unflattener["Unflattener Class"]
    Unflattener --> SymbexEngine["Symbolic Execution Engine"]
    Unflattener --> CFGRecovery["CFG Recovery"]
    Unflattener --> BinaryRewriter["Binary Rewriter"]
    BinaryRewriter --> PatchGeneration["Patch Generation"]
    PatchGeneration --> DeobfuscatedBinary["Deobfuscated Binary"]
    
    subgraph "Core Components"
        Unflattener
        SymbexEngine
        CFGRecovery
        BinaryRewriter
    end
```

Sources: [unflattener/unflattener.py:62-81](), [unflattener/binrewrite.py:63-92](), [unflattener/__main__.py:5-41]()

## Core Components

### 1. Command Line Interface

The CLI serves as the entry point to the system, parsing user commands and initializing the deobfuscation process.

```mermaid
classDiagram
    class main {
        +parse_arguments()
        +configure_logging()
        +initialize_unflattener()
        +execute_deobfuscation()
    }
```

Key features:
- Accepts input binary path, output binary path, and target function address
- Supports single function deobfuscation or recursive deobfuscation of all called functions
- Manages the entire deobfuscation pipeline

Sources: [unflattener/__main__.py:5-41]()

### 2. Unflattener Engine

The `Unflattener` class is the central component responsible for analyzing the obfuscated binary and recovering the original control flow.

```mermaid
classDiagram
    class Unflattener {
        -LocationDB loc_db
        -Container container
        -Machine machine
        -mdis
        -original_filename
        -flatten_func_queue
        -flatten_func_encountered
        +unflat(target_address)
        +unflat_follow_calls(target_address, out_filename)
        +recover_CFG(target_address)
        +calc_flattening_score(asm_graph)
        +find_backbone_blocks(predispatcher_loc)
        +symbex_block(symbex_engine, loc_key)
        +apply_patches(patch_data_list, out_filename)
    }
```

Key responsibilities:
- Disassembling the target function
- Calculating flattening score to detect obfuscated functions
- Identifying the dispatcher block and state variable
- Performing symbolic execution to trace state variable values
- Recovering the original control flow graph
- Coordinating with the Binary Rewriter to generate patches

Sources: [unflattener/unflattener.py:62-532]()

### 3. Binary Rewriter

The `BinaryRewriter` class handles the transformation of the binary by generating patches based on the recovered control flow.

```mermaid
classDiagram
    class BinaryRewriter {
        -AsmCFG asmcfg
        -rewrite_instructions
        -reloc_map
        -state_order_map
        -state_to_lockey_map
        -symbex_engine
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
    
    BinaryRewriter --> RewriteInstruction : creates
```

Key responsibilities:
- Reordering blocks based on the recovered control flow
- Handling special instructions (jumps, calls)
- Generating binary patches for the deobfuscated code
- Managing instruction relocations

Sources: [unflattener/binrewrite.py:8-256]()

## Component Relationships

The following diagram illustrates how the core components interact during the deobfuscation process:

```mermaid
sequenceDiagram
    participant CLI as "CLI Interface"
    participant UF as "Unflattener"
    participant SE as "SymbolicExecutionEngine"
    participant BR as "BinaryRewriter"
    
    CLI->>UF: initialize(filename)
    CLI->>UF: unflat(target_address)
    
    UF->>UF: calc_flattening_score()
    
    alt score > 0.9
        UF->>UF: identify_dispatcher()
        UF->>UF: find_backbone_blocks()
        UF->>SE: create
        
        loop for each execution path
            UF->>SE: symbex_block()
            SE-->>UF: next_block or condition
        end
        
        UF->>BR: create(asmcfg, arch)
        UF->>BR: init_CFF_data(state_maps, symbex_engine)
        UF->>BR: reorder_blocks(target_address)
        UF->>BR: generate_patch()
        BR-->>UF: patch_data
        
        UF-->>CLI: (patch, interval)
        CLI->>UF: apply_patches(patch_data_list, out_filename)
    else score < 0.9
        UF-->>CLI: (None, None)
    end
```

Sources: [unflattener/unflattener.py:82-117](), [unflattener/__main__.py:22-39]()

## Deobfuscation Workflow

The deobfuscation process follows a pipeline from the obfuscated binary to the deobfuscated output:

```mermaid
graph TD
    subgraph "Initialization"
        A["Load Obfuscated Binary"] --> B["Disassemble Target Function"]
        B --> C["Calculate Flattening Score"]
    end
    
    subgraph "Analysis"
        C -->|score > 0.9| D["Identify Dispatcher Block"]
        D --> E["Find State Variable"]
        E --> F["Identify Backbone Blocks"]
        F --> G["Perform Symbolic Execution"]
        G --> H["Map State Values to Blocks"]
    end
    
    subgraph "Rewriting"
        H --> I["Reorder Blocks"]
        I --> J["Generate Patch"]
        J --> K["Apply Patch to Binary"]
    end
    
    C -->|score < 0.9| L["Skip Function (Not Flattened)"]
```

1. **Initialization**:
   - The binary is loaded using Miasm's Container class
   - The target function is disassembled into an Assembly CFG
   - A flattening score is calculated to determine if the function is obfuscated

2. **Analysis**:
   - The dispatcher (central switch block) is identified
   - The state variable controlling the control flow is located
   - Backbone blocks (original code blocks) are identified
   - Symbolic execution traces all possible execution paths
   - State values are mapped to original block locations

3. **Rewriting**:
   - Blocks are reordered to restore the original control flow
   - A binary patch is generated with the new code
   - The patch is applied to the original binary to create the deobfuscated output

Sources: [unflattener/unflattener.py:82-117](), [unflattener/unflattener.py:317-505]()

## CFG Recovery Process

The control flow graph recovery is a critical part of the deobfuscation process:

```mermaid
graph TD
    A["identify predispatcher block<br>(block with most predecessors)"] --> B["identify dispatcher block<br>(successor of predispatcher)"]
    B --> C["find backbone blocks<br>(original code blocks)"]
    C --> D["identify state variable"]
    D --> E["create symbolic execution engine"]
    E --> F["trace execution paths<br>through symbolic execution"]
    F --> G["map state values to blocks"]
    G --> H["reconstruct original control flow"]
```

The key data structures used during this process are:

| Data Structure | Purpose |
|----------------|---------|
| `state_order_map` | Maps current state values to possible next state values |
| `state_to_lockey_map` | Maps state values to corresponding location keys (blocks) |
| `loc_successors_map` | Maps location keys to their successor location keys |
| `backbone_loc_list` | List of location keys for backbone blocks |

The function `recover_CFG` in the Unflattener class implements this process, using symbolic execution to trace the state variable and reconstruct the original control flow.

Sources: [unflattener/unflattener.py:317-505](), [unflattener/unflattener.py:187-229](), [unflattener/unflattener.py:231-315]()

## Binary Rewriting Process

Once the original control flow is recovered, the binary rewriting process transforms the obfuscated code:

```mermaid
graph TD
    A["initialize BinaryRewriter"] --> B["provide state mapping data"]
    B --> C["reorder blocks based on<br>recovered control flow"]
    C --> D["relocate instructions"]
    D --> E["handle special instructions<br>(jumps, calls, RIP-addressing)"]
    E --> F["generate patch"]
    F --> G["apply patch to binary"]
```

The rewriting process involves:

1. **Block Reordering**: Arranging blocks according to the recovered control flow
2. **Instruction Relocation**: Calculating new offsets for each instruction
3. **Jump Correction**: Updating jump targets to reflect the new layout
4. **Special Case Handling**: 
   - RIP-relative addressing in x64 binaries
   - Conditional jumps (converting CMOVxx to Jxx)
   - Call instructions

The `BinaryRewriter` class generates a patch containing the deobfuscated code, which is then applied to the original binary by the `Unflattener.apply_patches` method.

Sources: [unflattener/binrewrite.py:63-227](), [unflattener/binrewrite.py:8-62](), [unflattener/unflattener.py:507-532]()

## Obfuscated vs. Deobfuscated Control Flow

The following diagrams illustrate the transformation from flattened to recovered control flow:

### Flattened Control Flow (Before)

```mermaid
graph TD
    Entry["Entry"] --> Dispatcher["Dispatcher Block"]
    Dispatcher -->|"state=1"| Block1["Code Block 1"]
    Dispatcher -->|"state=2"| Block2["Code Block 2"] 
    Dispatcher -->|"state=3"| Block3["Code Block 3"]
    Dispatcher -->|"state=4"| Block4["Code Block 4"]
    Dispatcher -->|"state=5"| Exit["Exit Block"]
    
    Block1 -->|"update state"| PreDispatcher["PreDispatcher"]
    Block2 -->|"update state"| PreDispatcher
    Block3 -->|"update state"| PreDispatcher
    Block4 -->|"update state"| PreDispatcher
    
    PreDispatcher --> Dispatcher
```

### Recovered Control Flow (After)

```mermaid
graph TD
    Entry["Entry"] --> Block1["Code Block 1"]
    Block1 --> Block2["Code Block 2"]
    Block2 -->|"condition=true"| Block3["Code Block 3"]
    Block2 -->|"condition=false"| Block4["Code Block 4"]
    Block3 --> Exit["Exit Block"]
    Block4 --> Exit
```

The transformation eliminates the central dispatcher and restores the direct connections between blocks based on the original program logic.

Sources: [unflattener/unflattener.py:317-505](), [unflattener/binrewrite.py:105-220]()

## Integration with External Libraries

The OLLVM-unflattener leverages several external libraries to perform its functions:

```mermaid
graph TD
    subgraph "OLLVM-Unflattener"
        Unflattener["Unflattener"] 
        BinaryRewriter["BinaryRewriter"]
    end
    
    subgraph "Miasm Framework"
        DisEng["Disassembly Engine"]
        SymbEx["Symbolic Execution"]
        CFGAnalysis["CFG Analysis"]
    end
    
    subgraph "Keystone Engine"
        Assembler["Assembler"]
    end
    
    Unflattener --> DisEng
    Unflattener --> SymbEx
    Unflattener --> CFGAnalysis
    BinaryRewriter --> Assembler
```

Key dependencies:
- **Miasm**: Used for disassembly, symbolic execution, and CFG analysis
- **Keystone**: Used for assembly operations when generating patches
- **Graphviz**: Used for visualization of control flow graphs (optional)

Sources: [unflattener/unflattener.py:4-20](), [unflattener/binrewrite.py:4-4]()

## Summary

The OLLVM-unflattener system uses a sophisticated architecture to deobfuscate binaries that have been obfuscated using control flow flattening. It combines static analysis, symbolic execution, and binary rewriting to recover the original control flow graph and transform the binary. The process is fully automated and can handle both individual functions and recursive deobfuscation of multiple functions.

For more details on specific components, please refer to:
- [Unflattener Core](#3.1) for details on the core deobfuscation engine
- [Binary Rewriting](#3.2) for details on the binary transformation process
- [Command Line Interface](#3.3) for details on using the tool

---

