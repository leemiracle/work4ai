<!-- source: DeepWiki mcp.deepwiki.com · repo EiNSTeiN-/decompiler · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/decompiler.py](src/decompiler.py)
- [src/host/ida/dis/intel.py](src/host/ida/dis/intel.py)
- [src/host/ida/ui/browser.py](src/host/ida/ui/browser.py)
- [tests/unit/test_capstone.py](tests/unit/test_capstone.py)
- [tests/unit/test_prune.py](tests/unit/test_prune.py)

</details>



This document provides a high-level introduction to the decompiler system, covering its architecture, core components, and supported backends. The decompiler is a multi-backend system written in Python that transforms machine code into human-readable C-like source code through a sophisticated multi-step pipeline.

For detailed information about specific transformation algorithms, see [SSA Transformation](#3.1) and [Control Flow Reconstruction](#3.2). For backend-specific implementation details, see [Disassembler Backends](#4.1) and [Intel Architecture Support](#4.2).

## System Architecture

The decompiler follows a modular architecture with clearly separated concerns for input processing, transformation, and output generation:

```mermaid
graph TB
    subgraph "Input_Layer" ["Input Layer"]
        A1[raw_machine_code] 
        A2[objdump_output]
        A3[ida_database]
    end
    
    subgraph "Backend_Layer" ["Disassembler Backend Layer"]
        B1[capstone_backend]
        B2[ida_backend] 
        B3[parser_backend]
    end
    
    subgraph "Core_Engine" ["Core Decompilation Engine"]
        C1[decompiler_t]
        C2[ssa_tagger_t]
        C3[graph_t]
        C4[function_t]
    end
    
    subgraph "Transform_Layer" ["Transformation Layer"]
        D1[propagator_system]
        D2[pruner_system]
        D3[renamer_system]
        D4[controlflow_filters]
    end
    
    subgraph "Output_Layer" ["Output Layer"]
        E1[c_tokenizer]
        E2[ida_ui_components]
        E3[cli_output]
    end
    
    A1 --> B1
    A2 --> B3
    A3 --> B2
    
    B1 --> C1
    B2 --> C1
    B3 --> C1
    
    C1 --> C2
    C1 --> C3
    C1 --> C4
    
    C1 --> D1
    D1 --> D2
    D2 --> D3
    D3 --> D4
    
    D4 --> E1
    D4 --> E2
    D4 --> E3
```

**Sources:** [src/decompiler.py:273-331](), [README.md:1-92](), [src/host/ida/dis/intel.py:10-198]()

## Core Decompilation Pipeline

The heart of the system is the `decompiler_t` class which orchestrates a sequential pipeline of transformation steps. Each step builds upon the previous one to gradually transform raw machine code into structured C-like code:

```mermaid
flowchart TD
    A[decompiler_t] --> B[step_basic_blocks]
    B --> C[step_ir_form]
    C --> D[step_ssa_form_registers]
    D --> E[step_stack_propagated]
    E --> F[step_ssa_form_derefs]
    F --> G[step_calls]
    G --> H[step_arguments_renamed]
    H --> I[step_registers_pruned]
    I --> J[step_stack_renamed]
    J --> K[step_stack_pruned]
    K --> L[step_propagated]
    L --> M[step_locals_renamed]
    M --> N[step_ssa_removed]
    N --> O[step_combined]
    O --> P[step_decompiled]
    
    subgraph "Control_Flow" ["Control Flow Analysis"]
        B --> B1[graph_t.find_control_flow]
    end
    
    subgraph "IR_Generation" ["IR Generation"]
        C --> C1[graph_t.transform_ir]
        C1 --> C2[function_t]
    end
    
    subgraph "SSA_Processing" ["SSA Processing"]
        D --> D1[ssa_tagger_t.tag_registers]
        F --> F1[ssa_tagger_t.tag_derefs]
        N --> N1[ssa_tagger_t.remove_ssa_form]
    end
```

The pipeline is defined as an ordered sequence in the `decompiler_t.STEPS` list, allowing for step-by-step execution and intermediate result inspection.

**Sources:** [src/decompiler.py:273-331](), [src/decompiler.py:95-271](), [src/decompiler.py:277-294]()

## Backend Integration

The system supports multiple disassembler backends through a unified interface, allowing it to work with different input sources and host environments:

| Backend | Purpose | Key Classes | Input Source |
|---------|---------|-------------|--------------|
| Capstone | Standalone disassembly | `capstone_backend` | Raw machine code bytes |
| IDA Pro | Integrated analysis | `ida_backend`, `disassembler` | IDA database |
| Parser | Text-based input | `parser_backend` | objdump output |

Each backend implements a common interface for instruction decoding and operand expression generation, enabling the core pipeline to work independently of the input source.

**Sources:** [README.md:6-37](), [src/host/ida/dis/intel.py:10-198](), [tests/unit/test_capstone.py:15-77]()

## Data Flow Through the System

The decompiler processes data through several distinct representation layers:

```mermaid
flowchart LR
    subgraph "Input_Processing" ["Input Processing"]
        A1[machine_code_bytes] --> A2[disassembler_backend] --> A3[raw_instructions]
    end
    
    subgraph "IR_Layer" ["Intermediate Representation"]
        B1[ir_intel_generator] --> B2[expr_t_trees] --> B3[stmt_t_trees] --> B4[graph_t_structure]
    end
    
    subgraph "SSA_Layer" ["SSA Form"]
        C1[ssa_tagger_t] --> C2[assignable_t_with_ssa] --> C3[phi_functions]
    end
    
    subgraph "Optimization_Layer" ["Optimization"]
        D1[propagator_t] --> D2[pruner_t] --> D3[renamer_t]
    end
    
    subgraph "Output_Layer" ["Structured Output"]
        E1[controlflow_filters] --> E2[c_tokenizer] --> E3[formatted_code]
    end
    
    A3 --> B1
    B4 --> C1
    C3 --> D1
    D3 --> E1
```

1. **Input Processing**: Raw bytes are disassembled into instruction sequences
2. **IR Generation**: Instructions become expression and statement trees within a control flow graph
3. **SSA Transformation**: Variables are converted to static single assignment form for analysis
4. **Optimization**: Dead code elimination, propagation, and variable renaming
5. **Structure Recovery**: Control flow is reconstructed into high-level constructs
6. **Output Generation**: Final C-like code is tokenized and formatted

**Sources:** [src/decompiler.py:113-268](), [README.md:14-49]()

## Key System Components

### Core Classes

- **`decompiler_t`**: Main orchestration class that manages the entire pipeline
- **`function_t`**: Represents a decompiled function with blocks and arguments
- **`graph_t`**: Control flow graph structure with basic blocks
- **`ssa_tagger_t`**: Handles SSA form conversion and variable tracking

### Expression System

- **`expr_t`**: Base class for all expressions with operand trees
- **`assignable_t`**: Variables that can be assigned to, with SSA indexing
- **`statement_t`**: Individual program statements containing expressions

### Transformation Systems

- **`propagator`**: Value propagation across assignments
- **`pruner`**: Dead code elimination for unused variables
- **`renamer`**: Variable and location naming
- **`filters.controlflow`**: High-level control structure reconstruction

**Sources:** [src/decompiler.py:63-94](), [src/decompiler.py:15-62](), [src/decompiler.py:95-331]()

## Usage Example

The system is designed for programmatic use with a simple API:

```python
# Create backend-specific disassembler
disasm = dis.available_disassemblers['capstone'].create(md, code, 0x1000)

# Initialize decompiler
dec = decompiler_t(disasm, 0x1000)

# Run complete pipeline
dec.step_until(step_decompiled)

# Generate output
tokens = c.tokenizer(dec.function).tokens
```

This demonstrates the three-phase usage pattern: backend setup, pipeline execution, and output generation.

**Sources:** [README.md:14-37](), [tests/unit/test_capstone.py:22-27]()

---

