<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 3 Analysis Engine · fetched 2026-11-16 -->

# Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/datalog/basic_function_inference.dl](src/datalog/basic_function_inference.dl)
- [src/datalog/cfg.dl](src/datalog/cfg.dl)
- [src/datalog/code_inference.dl](src/datalog/code_inference.dl)
- [src/datalog/code_inference_postprocess.dl](src/datalog/code_inference_postprocess.dl)
- [src/datalog/data_access_analysis.dl](src/datalog/data_access_analysis.dl)
- [src/datalog/debug_stats.dl](src/datalog/debug_stats.dl)
- [src/datalog/main.dl](src/datalog/main.dl)
- [src/datalog/relative_jump_tables.dl](src/datalog/relative_jump_tables.dl)
- [src/datalog/self_diagnose.dl](src/datalog/self_diagnose.dl)
- [src/datalog/symbolization.dl](src/datalog/symbolization.dl)
- [src/datalog/use_def_analysis.dl](src/datalog/use_def_analysis.dl)
- [src/datalog/value_analysis.dl](src/datalog/value_analysis.dl)

</details>



## Purpose and Scope

The Analysis Engine is the core intelligence of ddisasm, implemented as a sophisticated multi-phase Datalog analysis system using the Souffle engine. This system transforms raw binary instructions into a comprehensive understanding of program structure, including code blocks, symbolic expressions, control flow graphs, and function boundaries.

This document covers the overall analysis architecture and pipeline coordination. For specific details on individual analysis phases, see [Code Inference System](#3.1), [Symbolization Process](#3.2), [Control Flow Analysis](#3.3), and [Architecture Support](#3.4). For information about the broader application framework that orchestrates these analyses, see [Application Framework](#5).

## Analysis Pipeline Architecture

The analysis engine operates through a carefully orchestrated multi-phase pipeline where each phase builds upon the results of previous phases. The main coordination occurs in `main.dl`, which defines the overall structure and includes all analysis modules.

### Multi-Phase Analysis Flow

```mermaid
flowchart TD
    INPUT["Binary Instructions<br/>(from GTIRB)"] --> PHASE1
    
    subgraph PHASE1["Phase 1: Code Inference"]
        CI["code_inference.dl<br/>Block Detection"]
        CI --> CIP["code_inference_postprocess.dl<br/>Block Refinement"]
        CIP --> CFG["cfg.dl<br/>Control Flow Graph"]
    end
    
    subgraph PHASE2["Phase 2: Analysis Foundation"]
        UDA["use_def_analysis.dl<br/>Def-Use Chains"]
        VA["value_analysis.dl<br/>Value Propagation"]
        DAA["data_access_analysis.dl<br/>Memory Access Patterns"]
        BDA["boundary_value_analysis.dl<br/>Boundary Detection"]
    end
    
    subgraph PHASE3["Phase 3: Symbolization"]
        SYM["symbolization.dl<br/>Symbol Resolution"]
        PR["pointer_reattribution.dl<br/>Address Analysis"]
        JT["relative_jump_tables.dl<br/>Jump Table Detection"]
    end
    
    subgraph PHASE4["Phase 4: Function Analysis"]
        FI["basic_function_inference.dl<br/>Function Boundaries"]
        STA["register_type_analysis.dl<br/>Type Inference"]
    end
    
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    PHASE3 --> PHASE4
    PHASE4 --> OUTPUT["Enhanced GTIRB<br/>with Analysis Results"]
    
    subgraph ARCH["Architecture Support"]
        ARCHMOD["arch/arch.dl<br/>ISA Abstractions"]
        ARM64["arch/arm64_*.dl"]
        ARM32["arch/arm32_*.dl"] 
        X86["arch/x86_*.dl"]
        MIPS["arch/mips_*.dl"]
    end
    
    ARCH --> PHASE1
    ARCH --> PHASE2
    ARCH --> PHASE3
```

Sources: [src/datalog/main.dl:23-141](), [src/datalog/code_inference.dl:30-49](), [src/datalog/symbolization.dl:24-54]()

### Core Analysis Components

The analysis engine is built around several key Datalog components that work together to understand binary structure:

```mermaid
graph TD
    subgraph CORE["Core Predicates"]
        CODE["code(EA)"]
        BLOCK["block(Block)"]
        CIB["code_in_block(EA,Block)"]
        INST["instruction(EA,Size,...)"]
    end
    
    subgraph USEDEF["Def-Use Analysis"]
        DEF["def(EA,Reg)"]
        USED["used(EA,Reg,Index)"]
        DEFUSED["def_used(EA_def,Reg,EA_used,Index)"]
        REGDEFUSE["reg_def_use"]
    end
    
    subgraph VALUE["Value Analysis"]
        VALREG["value_reg(EA,Reg,...)"]
        BESTVR["best_value_reg(EA,Reg,...)"]
        CONSTVAL["const_value_reg_used(...)"]
    end
    
    subgraph SYMBOL["Symbolization"]
        SYMOP["symbolic_operand(EA,Index,Value,Type)"]
        SYMDATA["symbolic_data(EA,Size,Value)"]
        SYMEXPR["symbolic_expr(EA,Size,Symbol,Offset)"]
    end
    
    subgraph CFG_COMP["Control Flow"]
        CFGEDGE["cfg_edge(Src,Dest,...)"]
        JUMPTBL["jump_table(Src,Memory)"]
        RESOLVED["resolved_transfer(EA,Dest,Type)"]
    end
    
    CORE --> USEDEF
    CORE --> VALUE
    USEDEF --> VALUE
    VALUE --> SYMBOL
    SYMBOL --> CFG_COMP
    CORE --> CFG_COMP
```

Sources: [src/datalog/main.dl:218-224](), [src/datalog/use_def_analysis.dl:390-391](), [src/datalog/value_analysis.dl:66-67](), [src/datalog/symbolization.dl:74-84](), [src/datalog/cfg.dl:30-31]()

## Key Analysis Phases

### Phase 1: Code Inference

Code inference is the foundation of the analysis, responsible for identifying valid instruction sequences and organizing them into basic blocks. The main algorithm uses a multi-step approach:

1. **Invalid Instruction Detection**: Identifies definitely invalid instruction locations
2. **Block Candidate Generation**: Creates potential code blocks through recursive traversal
3. **Conflict Resolution**: Uses weighted interval scheduling to resolve overlapping blocks
4. **Block Refinement**: Post-processes blocks for optimal boundaries

```mermaid
graph TD
    subgraph CI["Code Inference Process"]
        INVALID["invalid(EA,Type)<br/>Invalid Instructions"]
        TARGETS["basic_target(EA)<br/>Entry Points"] 
        CANDIDATES["code_in_block_candidate(EA,Block)<br/>Potential Blocks"]
        REFINED["code_in_block_candidate_refined(EA,Block)<br/>Conflict-Free Blocks"]
        FINAL["code_in_block(EA,Block)<br/>Final Blocks"]
    end
    
    subgraph WIS["Weighted Interval Scheduling"]
        OVERLAP["block_overlap(...)<br/>Overlapping Blocks"]
        POINTS["block_points(...)<br/>Heuristic Scoring"]
        SCHEDULE["wis_schedule(...)<br/>Optimal Selection"]
    end
    
    INVALID --> TARGETS
    TARGETS --> CANDIDATES
    CANDIDATES --> REFINED
    OVERLAP --> POINTS
    POINTS --> SCHEDULE  
    SCHEDULE --> FINAL
    REFINED --> OVERLAP
```

Sources: [src/datalog/code_inference.dl:30-49](), [src/datalog/code_inference.dl:750-769](), [src/datalog/code_inference.dl:982-999]()

### Phase 2: Use-Def and Value Analysis

This phase builds the foundation for understanding data flow by tracking register definitions and uses, then propagating values through the program.

The `RegisterDefUse` component extends `AdvancedDefUsed` to handle register-specific analysis:

```mermaid
graph TD
    subgraph DEFUSE["Def-Use Analysis"]
        BASICDU["BasicDefUse<register>"]
        ADVDU["AdvancedDefUsed<register>"]
        REGDU["RegisterDefUse"]
        STACKDU["StackVarDefUse"]
    end
    
    subgraph VALUECOMP["Value Analysis Components"]
        VALEDGE["value_reg_edge(EA,Reg,EA_prev,Reg_prev,Mult,Offset)"]
        VALREG2["value_reg(EA,Reg,EA_from,Reg_from,Mult,Offset,Steps)"]
        BESTVR2["best_value_reg(EA,Reg,EA_from,Mult,Offset,Type)"]
    end
    
    BASICDU --> ADVDU
    ADVDU --> REGDU
    ADVDU --> STACKDU
    REGDU --> VALEDGE
    VALEDGE --> VALREG2
    VALREG2 --> BESTVR2
```

Sources: [src/datalog/use_def_analysis.dl:118-322](), [src/datalog/use_def_analysis.dl:323-416](), [src/datalog/value_analysis.dl:61-67]()

### Phase 3: Symbolization and Jump Table Detection

Symbolization creates symbolic expressions for addresses and constants, while jump table detection identifies indirect control transfer patterns.

The symbolization process uses multiple heuristics to distinguish between addresses and regular data:

- **Address Array Detection**: Identifies sequences of evenly-spaced pointers
- **Data Access Patterns**: Uses memory access analysis to validate pointer candidates  
- **Relocation Information**: Leverages binary metadata when available

```mermaid
graph TD
    subgraph SYMPROCESS["Symbolization Process"]
        SYMCAND["symbolic_operand_candidate(EA,Index,Dest,Type)"]
        SYMPOINTS["symbolic_operand_point(EA,Index,Points,Reason)"]
        SYMOP2["symbolic_operand(EA,Index,Value,Type)"]
        DATACAND["data_object_candidate(EA,Size,Type)"]
        DATAOBJ["data_object(EA,Size,Type)"]
    end
    
    subgraph JUMPTABLES["Jump Table Detection"]
        JTSTART["jump_table_start(EA,Size,TableStart,Ref,Scale)"]
        RJTE["relative_jump_table_entry(EA,TableStart,Size,Ref,Dest,Scale,Offset)"]
        JTCAND["jump_table_candidate_refined(EA,Size,Dest)"]
    end
    
    SYMCAND --> SYMPOINTS
    SYMPOINTS --> SYMOP2
    DATACAND --> DATAOBJ  
    SYMOP2 --> JTSTART
    DATAOBJ --> JTSTART
    JTSTART --> RJTE
    RJTE --> JTCAND
```

Sources: [src/datalog/symbolization.dl:180-356](), [src/datalog/symbolization.dl:558-880](), [src/datalog/relative_jump_tables.dl:259-294]()

### Phase 4: Control Flow Graph Construction

The final major phase constructs the control flow graph by connecting basic blocks through various types of edges:

- **Fallthrough edges**: Sequential execution between adjacent blocks
- **Direct edges**: Explicit jumps and calls with known targets  
- **Indirect edges**: Resolved through jump table and value analysis
- **Exception edges**: From exception handling metadata

```mermaid
graph TD
    subgraph CFGBUILD["CFG Construction"]
        FALLTHR["Fallthrough Edges<br/>may_fallthrough(From,To)"]
        DIRECT["Direct Transfers<br/>direct_jump/call(EA,Dest)"] 
        INDIRECT["Indirect Resolution<br/>resolved_transfer(EA,Dest,Type)"]
        EXCEPT["Exception Edges<br/>lsda_callsite_addresses(...)"]
    end
    
    subgraph CFGOUTPUT["CFG Output"]
        CFGEDGE2["cfg_edge(Src,Dest,Conditional,Indirect,Type)"]
        CFGSYM["cfg_edge_to_symbol(Src,Symbol,...)"]
        CFGTOP["cfg_edge_to_top(Src,...)"]
    end
    
    FALLTHR --> CFGEDGE2
    DIRECT --> CFGEDGE2
    INDIRECT --> CFGEDGE2
    EXCEPT --> CFGEDGE2
    INDIRECT --> CFGSYM
    INDIRECT --> CFGTOP
```

Sources: [src/datalog/cfg.dl:237-264](), [src/datalog/cfg.dl:111-154](), [src/datalog/cfg.dl:95-101]()

## Architecture Integration

The analysis engine achieves cross-architecture support through a clean abstraction layer defined in the `arch` component. Each supported architecture provides specific implementations of key predicates:

### Architecture-Specific Predicates

| Predicate Category | Purpose | Example Predicates |
|-------------------|---------|-------------------|
| Instruction Classification | Identify instruction types | `arch.call()`, `arch.jump()`, `arch.return()` |
| Register Operations | Abstract register usage | `arch.move_reg_reg()`, `arch.reg_arithmetic_operation()` |
| Memory Operations | Abstract memory access | `arch.load()`, `arch.store()`, `arch.pc_relative_addr()` |
| Control Flow | Architecture control flow | `arch.conditional()`, `arch.delay_slot()` |

```mermaid
graph TD
    subgraph ARCHBASE["Architecture Base"]
        ARCHCORE["arch/arch.dl<br/>Common Abstractions"]
    end
    
    subgraph ARCHIMPL["Architecture Implementations"] 
        ARM64IMPL["arch/arm64_*.dl<br/>ARM64-specific rules"]
        ARM32IMPL["arch/arm32_*.dl<br/>ARM32/Thumb rules"]
        X86IMPL["arch/x86_*.dl<br/>x86/x64 rules"]
        MIPSIMPL["arch/mips_*.dl<br/>MIPS32 rules"]
    end
    
    subgraph ANALYSIS["Analysis Modules"]
        CODINF["code_inference.dl"]
        SYMBOL["symbolization.dl"] 
        VALANA["value_analysis.dl"]
        CFGMOD["cfg.dl"]
    end
    
    ARCHCORE --> ARM64IMPL
    ARCHCORE --> ARM32IMPL
    ARCHCORE --> X86IMPL
    ARCHCORE --> MIPSIMPL
    
    ARM64IMPL --> ANALYSIS
    ARM32IMPL --> ANALYSIS
    X86IMPL --> ANALYSIS
    MIPSIMPL --> ANALYSIS
```

Sources: [src/datalog/main.dl:94-114](), [src/datalog/main.dl:96-113]()

## Error Handling and Diagnostics

The analysis engine includes comprehensive diagnostic capabilities to detect and report analysis issues:

### Analysis Validation

The engine provides several debugging and validation predicates:

- `block_still_overlap()`: Reports unresolved block conflicts
- `missing_relocation_handling()`: Identifies unprocessed relocations  
- `false_negative()` / `false_positive()`: Validates symbolization results
- `missed_jump_table()`: Reports potentially undetected jump tables

These diagnostics help identify analysis limitations and guide improvements to the heuristic system.

Sources: [src/datalog/code_inference.dl:107-109](), [src/datalog/debug_stats.dl:74-83](), [src/datalog/self_diagnose.dl:1-4](), [src/datalog/debug_stats.dl:54-62]()

---

