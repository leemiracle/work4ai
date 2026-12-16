<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 5 Advanced Usage · fetched 2026-11-16 -->

# Advanced Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [unflattener/__main__.py](unflattener/__main__.py)
- [unflattener/unflattener.py](unflattener/unflattener.py)

</details>



This document covers advanced usage scenarios for the OLLVM-unflattener tool, focusing on multi-layered deobfuscation, handling complex binaries, and optimizing the deobfuscation process. For basic usage instructions, see [Basic Usage](#1.2).

## Recursive Function Deobfuscation

The OLLVM-unflattener supports recursive deobfuscation of multiple functions through call tracing, which is especially useful for binaries with many obfuscated functions.

### How Recursive Deobfuscation Works

When using recursive deobfuscation, the tool:
1. Deobfuscates the target function
2. Identifies all function calls within the target function
3. Adds those functions to a processing queue
4. Iteratively deobfuscates each function in the queue
5. Continues the process until all reachable functions are processed

```mermaid
flowchart TD
    Start["Start Recursive Deobfuscation"] --> InitQueue["Initialize Queue with Target Address"]
    InitQueue --> ProcessLoop["Begin Processing Loop"]
    ProcessLoop --> Pop["Pop Function Address from Queue"]
    Pop --> CheckProcessed{"Already Processed?"}
    CheckProcessed -->|"Yes"| ProcessLoop
    CheckProcessed -->|"No"| Unflatten["Unflatten Function"]
    Unflatten --> IsFlattened{"Is Function Flattened?"}
    IsFlattened -->|"Yes"| GenPatch["Generate Patch"]
    IsFlattened -->|"No"| Skip["Skip Function"]
    Skip --> ProcessLoop
    GenPatch --> FindCalls["Find Function Calls in Deobfuscated Function"]
    FindCalls --> AddToQueue["Add Called Functions to Queue"]
    AddToQueue --> ProcessLoop
    
    ProcessLoop -->|"Queue Empty"| ApplyPatches["Apply All Patches"]
    ApplyPatches --> End["End Recursive Deobfuscation"]
```

Sources: [unflattener/unflattener.py:117-147](), [unflattener/__main__.py:34-35]()

### Command Line Usage

To recursively deobfuscate all functions called by the target function:

```
python unflattener -i <input-file> -o <output-file> -t <target-address> -a
```

The `-a` (or `--all`) flag activates the recursive deobfuscation mode.

Sources: [unflattener/__main__.py:10](), [unflattener/__main__.py:34-35]()

## Function Call Tracing

The tool automatically traces function calls during symbolic execution to build a complete map of functions that need deobfuscation.

```mermaid
classDiagram
    class "Unflattener" {
        -flatten_func_queue: list
        -flatten_func_encountered: list
        +unflat_follow_calls(target_address, out_filename)
    }
    
    class "SymbolicExecution" {
        +symbex_block(symbex_engine, loc_key)
    }
    
    class "CFGRecovery" {
        +recover_CFG(target_address)
    }
    
    class "BinaryRewriter" {
        +generate_patch()
    }
    
    "Unflattener" --> "SymbolicExecution": uses
    "Unflattener" --> "CFGRecovery": uses
    "Unflattener" --> "BinaryRewriter": uses
    "CFGRecovery" ..> "SymbolicExecution": calls during analysis
```

Sources: [unflattener/unflattener.py:78-80](), [unflattener/unflattener.py:117-147](), [unflattener/unflattener.py:399-413]()

### Call Tracing Implementation

The call tracing functionality is implemented in `recover_CFG()` method. When a CALL instruction is encountered during symbolic execution:

1. The destination address is extracted
2. The system verifies if the call is within the text section (to avoid library calls)
3. If not previously encountered, the destination is added to a queue for later processing

This process is detailed in the code at [unflattener/unflattener.py:399-413]().

## Advanced Binary Analysis

### Flattening Score Calculation

Before attempting deobfuscation, the tool calculates a "flattening score" to determine if a function is actually obfuscated with control flow flattening:

```mermaid
flowchart TD
    Start["Calculate Flattening Score"] --> InitScore["Initialize Score to 0.0"]
    InitScore --> IterateHeads["Iterate Over CFG Entry Nodes"]
    IterateHeads --> SkipCallSeparated["Skip Call-Separated Basic Blocks"]
    SkipCallSeparated --> ComputeDomTree["Compute Dominator Tree"]
    ComputeDomTree --> AnalyzeBlocks["Analyze Each Block in CFG"]
    AnalyzeBlocks --> FindBackEdge["Check for Back Edges to Dominated Blocks"]
    FindBackEdge --> CalculateRatio["Calculate Ratio of Dominated Blocks to Total Blocks"]
    CalculateRatio --> UpdateScore["Update Score if Higher"]
    UpdateScore --> ReturnScore["Return Final Score"]
```

Functions with a score above 0.9 are considered to be flattened and are processed for deobfuscation, while others are skipped.

Sources: [unflattener/unflattener.py:22-60](), [unflattener/unflattener.py:109-112]()

### Handling Different Binary Types

The tool supports both Windows PE and Linux ELF binary formats:

| Binary Type | Format Detection | Section Analysis |
|-------------|------------------|------------------|
| Windows PE  | `isinstance(self.container.executable, PE)` | Uses `NThdr` structure to calculate base address |
| Linux ELF   | `isinstance(self.container.executable, ELF)` | Uses section headers to identify text section |

Sources: [unflattener/unflattener.py:92-104]()

## Visualization Capabilities

The tool includes functionality to generate visual representations of control flow graphs before and after deobfuscation.

### Generating CFG Visualizations

The `render()` method generates both DOT and PNG files representing the control flow graph:

```mermaid
flowchart LR
    AsmCFG["AsmCFG Object"] --> DotGen["Generate DOT Representation"]
    DotGen --> SaveDot["Save DOT File"]
    SaveDot --> Graphviz["Call Graphviz Library"]
    Graphviz --> RenderPNG["Render PNG Image"]
```

Sources: [unflattener/unflattener.py:149-158]()

To generate visualizations after deobfuscation, you would add code like:

```python
# After deobfuscation:
unflat_engine.render("deobfuscated.dot", "deobfuscated.png")
```

## Symbolic Execution Customization

The tool uses symbolic execution to trace the state variable through the obfuscated code. Advanced users may want to customize this process for complex binaries.

### State Variable Tracking

The critical part of the deobfuscation process is identifying and tracking the state variable through symbolic execution:

```mermaid
flowchart TD
    Start["Start Symbolic Execution"] --> FindDispatcher["Identify Dispatcher Block"]
    FindDispatcher --> FindStateVar["Identify State Variable"]
    FindStateVar --> InitSymbols["Initialize Symbolic State"]
    InitSymbols --> ExecuteBlocks["Execute Blocks Symbolically"]
    ExecuteBlocks --> TrackStateVar["Track State Variable Values"]
    TrackStateVar --> MapStates["Map State Values to Original Blocks"]
    MapStates --> ReconstructCFG["Reconstruct Original CFG"]
    ReconstructCFG --> RewriteBinary["Rewrite Binary"]
```

The state variable is identified at [unflattener/unflattener.py:335-337]() and tracked throughout execution.

Sources: [unflattener/unflattener.py:231-315](), [unflattener/unflattener.py:363-454]()

## Working with Multi-Architecture Binaries

The tool supports both 32-bit and 64-bit architectures on Windows and Linux platforms.

### Architecture-Specific Handling

The system detects the architecture and adjusts its behavior accordingly:

```mermaid
flowchart TD
    Start["Symbolic Execution"] --> InstructionType{"Instruction Type?"}
    InstructionType -->|"CALL"| SaveRegs["Save Register State"]
    SaveRegs --> ProcessCall["Process CALL"]
    ProcessCall --> ArchCheck{"Architecture?"}
    ArchCheck -->|"x86_32"| Restore32["Restore ESP/EBP"]
    ArchCheck -->|"x86_64"| Restore64["Restore RSP/RBP"]
    Restore32 --> Continue["Continue Execution"]
    Restore64 --> Continue
    InstructionType -->|"Other"| Continue
```

This architecture-specific handling is particularly important when processing CALL instructions during symbolic execution, as shown in [unflattener/unflattener.py:257-273]().

Sources: [unflattener/unflattener.py:257-273]()

## Processing Complex Obfuscated Patterns

### Condition-Generating Instructions

The tool has special handling for condition-generating instructions like CMOV that are commonly used in obfuscated code:

```mermaid
flowchart TD
    Start["Process Block"] --> HasCMOV{"Contains CMOV?"}
    HasCMOV -->|"Yes"| HasCMP{"Contains CMP/TEST?"}
    HasCMP -->|"Yes"| CheckOrder{"CMP before CMOV?"}
    CheckOrder -->|"Yes"| SimulateIR["Simulate IR Blocks"]
    SimulateIR --> ExtractCond["Extract Condition Expression"]
    ExtractCond --> CheckCondType{"Condition Type?"}
    CheckCondType -->|"CMOVNZ-like"| ReturnCond["Return Original Condition"]
    CheckCondType -->|"CMOVZ-like"| FlipCond["Flip Condition Sources"]
    FlipCond --> ReturnCond
    
    HasCMOV -->|"No"| NormalBlock["Process as Normal Block"]
    HasCMP -->|"No"| NormalBlock
    CheckOrder -->|"No"| NormalBlock
```

Sources: [unflattener/unflattener.py:275-315]()

## Advanced Output Options

### Custom Patch Application

The `apply_patches` method applies the generated patches to create the deobfuscated binary:

```mermaid
flowchart TD
    Start["Apply Patches"] --> OpenFiles["Open Input/Output Files"]
    OpenFiles --> CopyBinary["Copy Original Binary"]
    CopyBinary --> ProcessPatches["Process Each Patch"]
    ProcessPatches --> LocateFunction["Locate Function in Binary"]
    LocateFunction --> NopFunction["NOP Out Function Space"]
    NopFunction --> WritePatch["Write Patch to Function Start"]
    WritePatch --> CloseFiles["Close Files"]
```

Sources: [unflattener/unflattener.py:507-531]()

## Performance Considerations

When working with large binaries containing many obfuscated functions, the recursive deobfuscation process may take significant time. Consider these approaches for optimizing performance:

1. **Targeted deobfuscation**: Focus on critical functions rather than using the `-a` flag on the entire binary
2. **Incremental deobfuscation**: Process the binary in stages, focusing on different modules
3. **Function prioritization**: Consider the calling hierarchy to prioritize important functions

Sources: [unflattener/unflattener.py:117-147](), [unflattener/__main__.py:34-35]()

## Troubleshooting Common Issues

### Handling Failed Deobfuscation

The tool includes error handling for situations where deobfuscation fails:

```mermaid
flowchart TD
    Start["Process Function"] --> CalcScore["Calculate Flattening Score"]
    CalcScore --> CheckScore{"Score > 0.9?"}
    CheckScore -->|"No"| Skip["Skip Function"]
    CheckScore -->|"Yes"| TryUnflat["Try Unflattening"]
    TryUnflat --> CheckSuccess{"Success?"}
    CheckSuccess -->|"Yes"| GeneratePatch["Generate Patch"]
    CheckSuccess -->|"No"| HandleError["Log Error and Continue"]
    Skip --> NextFunction["Process Next Function"]
    GeneratePatch --> NextFunction
    HandleError --> NextFunction
```

Sources: [unflattener/__main__.py:22-35](), [unflattener/unflattener.py:109-112]()

## Summary

The advanced usage features of OLLVM-unflattener provide powerful capabilities for handling complex obfuscated binaries through:

1. Recursive deobfuscation following function calls
2. Automated detection of obfuscated functions
3. Architecture-specific handling for different binary types
4. Visualization capabilities for analysis and verification
5. Flexible patch generation and application

By understanding these advanced features, you can effectively deobfuscate complex binaries with multiple layers of control flow flattening.

---

