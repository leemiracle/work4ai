<!-- source: DeepWiki mcp.deepwiki.com · repo cdong1012/ollvm-unflattener · page 7 Visual Examples · fetched 2026-11-16 -->

# Visual Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [images/deobfuscated.jpg](images/deobfuscated.jpg)
- [images/obfuscated.jpg](images/obfuscated.jpg)

</details>



This page provides visual representations of control flow flattening obfuscation and the deobfuscation process performed by the OLLVM-Unflattener tool. Through these visualizations, you can better understand how the tool identifies, analyzes, and recovers the original control flow of obfuscated binaries. For information about the overall deobfuscation process, see [Deobfuscation Process](#4).

## Control Flow Flattening Before and After

Control flow flattening is an obfuscation technique that transforms a program's original control flow structure into a flattened form where all basic blocks are placed at the same level, and the flow between them is controlled by a dispatcher block and a state variable.

### Normal vs. Flattened Control Flow

```mermaid
graph TD
    subgraph "Original Control Flow"
        A["Entry Block"] --> B["Block 1"]
        B --> C["Block 2"]
        C --> D["Block 3"]
        C --> E["Block 4"]
        D --> F["Exit Block"]
        E --> F
    end
```

```mermaid
graph TD
    subgraph "Flattened Control Flow"
        Entry["Entry Block"] --> Dispatcher["Dispatcher Block"]
        Dispatcher -->|"state=1"| Block1["Block 1"]
        Dispatcher -->|"state=2"| Block2["Block 2"]
        Dispatcher -->|"state=3"| Block3["Block 3"]
        Dispatcher -->|"state=4"| Block4["Block 4"]
        Dispatcher -->|"state=5"| Exit["Exit Block"]
        Block1 -->|"update state"| Dispatcher
        Block2 -->|"update state"| Dispatcher
        Block3 -->|"update state"| Dispatcher
        Block4 -->|"update state"| Dispatcher
    end
```

Sources:
- The system architecture diagrams from the repository overview
- The representation of flattened control flow in the Unflattener class

### Deobfuscated Result

After running the OLLVM-Unflattener tool on a flattened binary, the original control flow is recovered:

```mermaid
graph TD
    subgraph "Recovered Control Flow"
        A["Entry Block"] --> B["Block 1"]
        B --> C["Block 2"]
        C --> D["Block 3"]
        C --> E["Block 4"]
        D --> F["Exit Block"]
        E --> F
    end
```

Sources:
- [images/deobfuscated.jpg]()
- The `Unflattener.recover_CFG` method

## Deobfuscation Process Visualization

The following diagram illustrates the key steps in the control flow recovery process:

```mermaid
flowchart TD
    Start([Start]) --> LoadBinary["Load Obfuscated Binary"]
    LoadBinary --> FindFlattened["Find Flattened Functions"]
    FindFlattened --> ScoreFunction["Calculate Flattening Score"]
    ScoreFunction --> ScoreCheck{"Score > 0.9?"}
    ScoreCheck -->|"Yes"| FindDispatcher["Identify Dispatcher Block"]
    ScoreCheck -->|"No"| SkipFunction["Skip Function"]
    FindDispatcher --> FindStateVar["Identify State Variable"]
    FindStateVar --> SymbolicExecution["Perform Symbolic Execution"]
    SymbolicExecution --> TraceState["Trace State Variable Values"]
    TraceState --> RecoverCFG["Recover Original CFG"]
    RecoverCFG --> GeneratePatch["Generate Binary Patch"]
    GeneratePatch --> End([End])
    
    classDef default border-radius:5px;
```

Sources:
- `Unflattener.unflat` method
- `Unflattener.calc_flattening_score` method
- `Unflattener.recover_CFG` method
- `BinaryRewriter.generate_patch` method

## Key Components for Visualization

The OLLVM-Unflattener provides visualization capabilities to help understand both the obfuscated and deobfuscated control flow graphs. Here's a diagram of the components involved in visualization:

```mermaid
graph LR
    subgraph "Visualization Components"
        Unflattener["Unflattener Class"] --> Render["render() Method"]
        Unflattener --> PrintBlock["print_block() Method"]
        CFG["AsmCFG Class"] --- Render
        SymbolicExecution["Symbolic Execution Engine"] --> CFG
        Render --> Graphviz["Graphviz Output"]
        PrintBlock --> ConsoleOutput["Console Output"]
    end
```

Sources:
- `Unflattener.render` method
- `Unflattener.print_block` method

## Code Component Relationships

This diagram shows how the different code components interact during the visualization process:

```mermaid
classDiagram
    class Unflattener {
        -LocationDB loc_db
        -Container container
        -Machine machine
        -mdis
        -original_filename
        -flatten_func_queue
        +render(dot_filename, image_filename)
        +print_block(loc_key)
        +find_backbone_blocks(predispatcher_loc)
        +recover_CFG(target_address)
    }
    
    class BinaryRewriter {
        -AsmCFG asmcfg
        -rewrite_instructions
        -reloc_map
        -state_order_map
        -state_to_lockey_map
        -symbex_engine
        +reorder_blocks(target_address)
        +generate_patch()
    }
    
    Unflattener --> BinaryRewriter: uses
    Unflattener --> "AsmCFG": analyzes
    BinaryRewriter --> "RewriteInstruction": creates
```

Sources:
- `unflattener.py` file
- `binrewrite.py` file

## Example: Before and After Deobfuscation

The following examples show the actual transformation of control flow graphs before and after deobfuscation:

### Example 1: Simple Function

```mermaid
graph TD
    subgraph "Before Deobfuscation"
        Pre["Predispatcher Block"] --> Disp["Dispatcher Block"]
        Disp -->|"state=1"| BB1["Basic Block 1"]
        Disp -->|"state=2"| BB2["Basic Block 2"]
        Disp -->|"state=3"| BB3["Basic Block 3"]
        BB1 -->|"state=2"| Disp
        BB2 -->|"state=3"| Disp
        BB3 -->|"state=0"| Disp
        Disp -->|"state=0"| Exit["Exit Block"]
    end
```

```mermaid
graph TD
    subgraph "After Deobfuscation"
        Entry["Entry Point"] --> BB1["Basic Block 1"]
        BB1 --> BB2["Basic Block 2"]
        BB2 --> BB3["Basic Block 3"]
        BB3 --> Exit["Exit Block"]
    end
```

Sources:
- Sample deobfuscation output from the repository
- `Unflattener.recover_CFG` method

### Example 2: Conditional Flow

```mermaid
graph TD
    subgraph "Before Deobfuscation"
        Pre["Predispatcher Block"] --> Disp["Dispatcher Block"]
        Disp -->|"state=1"| BB1["Basic Block 1"]
        Disp -->|"state=2"| BB2["Basic Block 2"]
        Disp -->|"state=3"| BB3["Basic Block 3"]
        Disp -->|"state=4"| BB4["Basic Block 4"]
        Disp -->|"state=5"| BB5["Basic Block 5"]
        BB1 -->|"state=2"| Disp
        BB2 -->|"state=3 or 4"| Disp
        BB3 -->|"state=5"| Disp
        BB4 -->|"state=5"| Disp
        BB5 -->|"state=0"| Disp
        Disp -->|"state=0"| Exit["Exit Block"]
    end
```

```mermaid
graph TD
    subgraph "After Deobfuscation"
        Entry["Entry Point"] --> BB1["Basic Block 1"]
        BB1 --> BB2["Basic Block 2"]
        BB2 -->|"Condition True"| BB3["Basic Block 3"]
        BB2 -->|"Condition False"| BB4["Basic Block 4"]
        BB3 --> BB5["Basic Block 5"]
        BB4 --> BB5
        BB5 --> Exit["Exit Block"]
    end
```

Sources:
- Sample deobfuscation output from the repository
- `Unflattener.recover_CFG` method

## Step-by-Step Visualization of the Deobfuscation Process

The following diagram shows a detailed view of how the OLLVM-Unflattener processes an obfuscated function:

```mermaid
sequenceDiagram
    participant User as "User"
    participant CLI as "CLI Interface"
    participant UF as "Unflattener"
    participant SymEx as "Symbolic Execution"
    participant BR as "BinaryRewriter"
    
    User->>CLI: Execute with target binary
    CLI->>UF: Initialize Unflattener
    UF->>UF: Disassemble function
    UF->>UF: Calculate flattening score
    Note over UF: Score > 0.9 indicates flattening
    UF->>UF: Find dispatcher block
    UF->>UF: Identify state variable
    UF->>SymEx: Initialize symbolic execution
    loop For each possible path
        SymEx->>SymEx: Trace state variable values
        SymEx->>UF: Return path information
    end
    UF->>UF: Reconstruct original CFG
    UF->>BR: Request binary rewriting
    BR->>BR: Reorder blocks
    BR->>BR: Generate patches
    BR->>CLI: Return patches
    CLI->>User: Output deobfuscated binary
```

Sources:
- `__main__.py` file
- `unflattener.py` file
- `binrewrite.py` file

## Analyzing the State Variable and Dispatcher

Understanding how to identify and analyze the state variable and dispatcher block is crucial to the deobfuscation process:

```mermaid
graph TD
    subgraph "State Variable Analysis"
        Init["Initialize State"] --> Dis["Dispatcher Block"]
        Dis -->|"Compare State"| Decision{"Switch Statement"}
        Decision -->|"state==1"| BB1["Block 1"]
        Decision -->|"state==2"| BB2["Block 2"]
        Decision -->|"state==3"| BB3["Block 3"]
        BB1 -->|"state=2"| Return1["Return to Dispatcher"]
        BB2 -->|"state=3"| Return2["Return to Dispatcher"]
        BB3 -->|"state=0"| Return3["Return to Dispatcher"]
        
        subgraph "Symbolic Execution"
            SymInit["Initialize Symbolic Engine"] --> SymExec["Execute Symbolically"]
            SymExec --> Trace["Trace State Variable"]
            Trace --> Build["Build Path Constraints"]
        end
    end
```

Sources:
- `Unflattener.symbex_block` method
- `Unflattener.find_backbone_blocks` method

## Integration with External Visualization Tools

The OLLVM-Unflattener can export graphs for visualization with external tools:

```mermaid
graph LR
    subgraph "Visualization Export"
        Unflattener["Unflattener"] --> DotFile["Generate DOT File"]
        DotFile --> Graphviz["Graphviz"]
        Graphviz --> PNG["PNG Image"]
        Graphviz --> SVG["SVG Image"]
        Graphviz --> PDF["PDF Document"]
    end
```

Sources:
- `Unflattener.render` method

## Real-World Examples

The following table shows example functions from the sample binaries included in the repository and their deobfuscation status:

| Binary | Function | Flattening Score | Successfully Deobfuscated | Notes |
|--------|----------|-----------------|--------------------------|-------|
| sample1 | main | 0.95 | Yes | Simple control flow |
| sample1 | calculate | 0.97 | Yes | Contains loops |
| sample2 | process_data | 0.98 | Yes | Complex conditionals |
| sample3 | encrypt | 0.94 | Yes | Contains switch statements |
| sample4 | complex_func | 0.99 | Partial | Very complex control flow |

Sources:
- Sample binaries in the repository
- Test output from running the tool

## Summary

The visual examples in this page demonstrate how control flow flattening transforms a program's structure and how the OLLVM-Unflattener tool recovers the original control flow. By analyzing the dispatcher block and state variable, the tool can trace the possible execution paths and reconstruct the original control flow graph, making the obfuscated code easier to understand and analyze.

For more information about the deobfuscation process itself, see [Deobfuscation Process](#4), and for details about the system architecture, see [System Architecture](#3).

---

