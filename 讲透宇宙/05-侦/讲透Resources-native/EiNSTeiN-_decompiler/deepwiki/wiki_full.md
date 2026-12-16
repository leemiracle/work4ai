# Page: Overview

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

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler.py](src/decompiler.py)
- [src/graph.py](src/graph.py)
- [src/iterators.py](src/iterators.py)

</details>



This document describes the fundamental components that form the backbone of the decompiler system. It covers the main orchestrating classes, core data structures, and the pipeline-based architecture that drives the decompilation process. For details about the individual transformation steps, see [Decompilation Pipeline](#2.1). For specifics about intermediate representation generation, see [Intermediate Representation System](#2.2).

## System Overview

The decompiler follows a multi-stage pipeline architecture centered around the `decompiler_t` class, which orchestrates a series of transformation steps that progressively convert machine code into structured intermediate representation. The system is built on three foundational data structures: control flow graphs (`graph_t`), function representations (`function_t`), and a comprehensive iterator system for traversing these structures.

### Core Orchestration Architecture

```mermaid
graph TD
    A["decompiler_t"] --> B["step_basic_blocks"]
    A --> C["step_ir_form"] 
    A --> D["step_ssa_form_registers"]
    A --> E["step_stack_propagated"]
    A --> F["step_ssa_form_derefs"]
    A --> G["step_calls"]
    A --> H["step_arguments_renamed"]
    A --> I["step_registers_pruned"]
    A --> J["step_stack_renamed"]
    A --> K["step_stack_pruned"]
    A --> L["step_propagated"]
    A --> M["step_locals_renamed"]
    A --> N["step_ssa_removed"]
    A --> O["step_combined"]
    A --> P["step_decompiled"]

    B --> Q["graph_t.find_control_flow()"]
    C --> R["graph_t.transform_ir()"]
    C --> S["function_t creation"]
    D --> T["ssa_tagger_t.tag_registers()"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:3px
    style Q fill:#e1f5fe,stroke:#333,stroke-width:2px
    style R fill:#e1f5fe,stroke:#333,stroke-width:2px
    style S fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [src/decompiler.py:273-332](), [src/decompiler.py:277-294]()

The `decompiler_t` class serves as the central coordinator, maintaining references to the current step, previous steps, and core data structures including `graph`, `function`, and `ssa_tagger`. The pipeline progresses through predefined steps defined in the `STEPS` list, with each step implemented as a separate class inheriting from `step_t`.

## Core Data Structures

### Function and Block Representation

```mermaid
classDiagram
    class decompiler_t {
        +ea: int
        +disasm: disassembler
        +graph: graph_t
        +function: function_t
        +ssa_tagger: ssa_tagger_t
        +run_step(klass)
        +step_until(stop_step)
        +steps()
    }
    
    class function_t {
        +graph: graph_t
        +arch: architecture
        +ea: int
        +blocks: dict
        +uninitialized_stmt: statement_t
        +arguments: property
        +return_blocks: property
        +entry_block: property
    }
    
    class function_block_t {
        +function: function_t
        +node: node_t
        +ea: int
        +container: container_t
        +jump_to_ea: property
        +jump_to: property
        +jump_from_ea: property
        +jump_from: property
    }
    
    class graph_t {
        +ea: int
        +arch: architecture
        +nodes: dict
        +func_items: list
        +find_control_flow()
        +transform_ir()
        +iternodes()
        +jump_targets()
    }
    
    class node_t {
        +ea: int
        +items: list
        +statements: list
        +jump_from: list
        +jump_to: list
        +falls_into: node_t
        +is_return_node: bool
    }

    decompiler_t --> function_t
    decompiler_t --> graph_t
    function_t --> function_block_t
    function_t --> graph_t
    function_block_t --> node_t
    graph_t --> node_t
```

Sources: [src/decompiler.py:63-94](), [src/decompiler.py:15-62](), [src/graph.py:38-227](), [src/graph.py:8-37]()

The `function_t` class represents a complete function with its control flow structure. It maintains a dictionary of `function_block_t` instances keyed by address, where each block wraps a `node_t` from the underlying control flow graph. The `function_block_t` provides higher-level navigation methods like `jump_to` and `jump_from` properties that resolve address-based jumps to actual block references.

### Control Flow Graph Structure

The `graph_t` class manages the low-level control flow representation before it's wrapped by the function abstraction. It handles the initial disassembly and control flow discovery through the `find_control_flow()` method, which identifies jump targets and creates `node_t` instances for each basic block.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `graph_t` | Control flow discovery and IR transformation | `find_control_flow()`, `transform_ir()`, `iternodes()` |
| `node_t` | Basic block representation | `add_jump_from()`, `add_jump_to()` |
| `function_t` | High-level function interface | `arguments`, `return_blocks`, `entry_block` |
| `function_block_t` | Block wrapper with navigation | `jump_to`, `jump_from` |

Sources: [src/graph.py:83-147](), [src/graph.py:204-226](), [src/decompiler.py:63-94]()

## Pipeline Step Architecture

### Step Execution Framework

```mermaid
graph LR
    A["step_t base class"] --> B["step_basic_blocks"]
    A --> C["step_ir_form"]
    A --> D["step_ssa_form_registers"]
    A --> E["step_stack_propagated"]
    
    F["decompiler_t"] --> G["run_step(klass)"]
    G --> H["step.run()"]
    H --> I["current_step = step"]
    I --> J["previous_steps.append(step)"]
    
    B --> K["graph.find_control_flow()"]
    C --> L["graph.transform_ir()"]
    C --> M["function_t creation"]
    D --> N["ssa_tagger.tag_registers()"]
    
    style A fill:#f0f0f0,stroke:#333,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:3px
```

Sources: [src/decompiler.py:95-107](), [src/decompiler.py:310-315](), [src/decompiler.py:324-331]()

Each transformation step inherits from `step_t`, which provides access to the decompiler's state including `ea`, `disasm`, `function`, `ssa_tagger`, and `calling_convention`. The `decompiler_t.run_step()` method instantiates each step class, executes its `run()` method, and tracks the step in both `current_step` and `previous_steps` for debugging and introspection.

### Step Dependencies and Data Flow

The pipeline maintains strict ordering dependencies where later steps rely on data structures created by earlier ones:

- `step_basic_blocks` creates the `graph` and discovers control flow
- `step_ir_form` transforms the graph to IR and creates the `function` and `ssa_tagger`
- SSA-related steps (`step_ssa_form_registers`, `step_ssa_form_derefs`) depend on the `ssa_tagger`
- Optimization steps rely on the SSA form being established

Sources: [src/decompiler.py:113-126](), [src/decompiler.py:128-132](), [src/decompiler.py:142-149]()

## Iterator System Architecture

### Hierarchical Iterator Pattern

```mermaid
graph TD
    A["iterator_t base"] --> B["block_iterator_t"]
    A --> C["container_iterator_t"] 
    A --> D["statement_iterator_t"]
    A --> E["expression_iterator_t"]
    A --> F["operand_iterator_t"]
    
    B --> G["function.blocks.values()"]
    C --> H["block.container recursion"]
    D --> I["container.statements"]
    E --> J["stmt.expressions"]
    F --> K["expr.iteroperands()"]
    
    L["function_t"] --> B
    M["function_block_t"] --> C
    N["container_t"] --> D
    O["statement_t"] --> E
    P["expr_t"] --> F
    
    style A fill:#f0f0f0,stroke:#333,stroke-width:2px
    style L fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [src/iterators.py:2-56]()

The iterator system provides a consistent traversal interface across all levels of the decompiler's data structures. Each iterator class inherits from `iterator_t` and takes a `function_t` instance as its primary parameter. The `operand_iterator_t` class provides additional filtering capabilities through `depth_first`, `ltr` (left-to-right), `filter`, and `klass` parameters.

### Iterator Usage Patterns

The iterators form a composition hierarchy where higher-level iterators delegate to lower-level ones:

| Iterator | Traverses | Implementation |
|----------|-----------|----------------|
| `block_iterator_t` | Function blocks | `function.blocks.values()` |
| `container_iterator_t` | Statement containers | Recursive container traversal |
| `statement_iterator_t` | All statements | Uses `container_iterator_t` |
| `expression_iterator_t` | Statement expressions | Uses `statement_iterator_t` |
| `operand_iterator_t` | Expression operands | Uses `expression_iterator_t` with filtering |

Sources: [src/iterators.py:7-11](), [src/iterators.py:26-31](), [src/iterators.py:38-55]()

The `container_iterator_t` implements recursive traversal through the `iter_container()` method, which handles nested statement structures. The `operand_iterator_t` provides the most sophisticated filtering, allowing traversal by class type or custom filter functions, making it essential for transformation passes that need to locate specific expression types.

Sources: [src/iterators.py:12-25](), [src/iterators.py:38-55]()

---

# Page: Decompilation Pipeline

# Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/decompiler.py](src/decompiler.py)

</details>



The decompilation pipeline is the core orchestration system that coordinates the transformation of raw machine code into structured, readable C-like code. This system is implemented in the `decompiler_t` class and defines a series of discrete transformation steps that progressively refine the internal representation.

This document covers the sequential execution framework and individual transformation steps. For details on the SSA transformation algorithms, see [SSA Transformation](#3.1). For control flow reconstruction techniques, see [Control Flow Reconstruction](#3.2). For optimization passes, see [Code Optimization](#3.3).

## Pipeline Architecture

The decompilation pipeline is implemented as a sequential series of transformation steps, each represented by a step class inheriting from `step_t`. The `decompiler_t` class manages execution state and coordinates step progression.

### Core Pipeline Flow

```mermaid
flowchart TD
    A[step_nothing_done] --> B[step_basic_blocks]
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
    
    subgraph "Control Flow Analysis"
        B
    end
    
    subgraph "IR Generation"
        C
    end
    
    subgraph "SSA Processing"
        D
        F
        N
    end
    
    subgraph "Function Analysis"
        G
        H
    end
    
    subgraph "Optimization Passes"
        E
        I
        J
        K
        L
    end
    
    subgraph "Structure Recovery"
        O
    end
```

Sources: [src/decompiler.py:277-294]()

### Step Class Hierarchy

```mermaid
classDiagram
    class step_t {
        +decompiler: decompiler_t
        +ea: address
        +disasm: disassembler
        +function: function_t
        +ssa_tagger: ssa_tagger_t
        +calling_convention: string
        +run()
    }
    
    class decompiler_t {
        +STEPS: list
        +ea: address
        +disasm: disassembler
        +current_step: step_t
        +previous_steps: list
        +graph: graph_t
        +function: function_t
        +ssa_tagger: ssa_tagger_t
        +run_step(klass)
        +step_until(stop_step)
        +steps()
    }
    
    step_t <|-- step_basic_blocks
    step_t <|-- step_ir_form
    step_t <|-- step_ssa_form_registers
    step_t <|-- step_stack_propagated
    step_t <|-- step_ssa_form_derefs
    step_t <|-- step_calls
    step_t <|-- step_arguments_renamed
    step_t <|-- step_registers_pruned
    step_t <|-- step_stack_renamed
    step_t <|-- step_stack_pruned
    step_t <|-- step_propagated
    step_t <|-- step_locals_renamed
    step_t <|-- step_ssa_removed
    step_t <|-- step_combined
    step_t <|-- step_decompiled
    
    decompiler_t --> step_t : manages
    decompiler_t --> function_t : creates
    decompiler_t --> graph_t : creates
```

Sources: [src/decompiler.py:95-107](), [src/decompiler.py:273-308]()

## Pipeline Steps Overview

The pipeline consists of 16 sequential steps organized into logical phases. Each step operates on the shared state maintained by `decompiler_t` and performs specific transformations.

### Step Categories

| Category | Steps | Purpose |
|----------|-------|---------|
| **Initialization** | `step_nothing_done` | Initial state setup |
| **Control Flow** | `step_basic_blocks` | Basic block identification and control flow graph construction |
| **IR Generation** | `step_ir_form` | Intermediate representation generation and function object creation |
| **SSA Formation** | `step_ssa_form_registers`, `step_ssa_form_derefs` | Static Single Assignment form conversion |
| **Function Analysis** | `step_calls`, `step_arguments_renamed` | Call site analysis and argument identification |
| **Optimization** | `step_stack_propagated`, `step_registers_pruned`, `step_stack_renamed`, `step_stack_pruned`, `step_propagated` | Dead code elimination, propagation, and renaming |
| **Cleanup** | `step_locals_renamed`, `step_ssa_removed` | Local variable processing and SSA removal |
| **Structure Recovery** | `step_combined` | Control flow reconstruction |
| **Completion** | `step_decompiled` | Final state marker |

Sources: [src/decompiler.py:277-294]()

## Core Pipeline Steps

### Control Flow Analysis Phase

#### step_basic_blocks
Identifies basic blocks and constructs the initial control flow graph using the graph analysis system.

```python
def run(self):
    self.decompiler.graph = graph.graph_t(self.ea, self.disasm)
    self.decompiler.graph.find_control_flow()
```

Sources: [src/decompiler.py:113-118]()

### IR Generation Phase

#### step_ir_form
Transforms the control flow graph into intermediate representation and creates the function object hierarchy.

```python
def run(self):
    self.decompiler.graph.transform_ir()
    self.decompiler.function = function_t(self.decompiler.graph)
    self.decompiler.ssa_tagger = ssa.ssa_tagger_t(self.decompiler.function)
```

This step creates the `function_t` object containing `function_block_t` instances for each basic block, along with the SSA tagger for subsequent transformations.

Sources: [src/decompiler.py:120-126](), [src/decompiler.py:63-73]()

### SSA Transformation Phase

#### step_ssa_form_registers
Converts register assignments to SSA form by tagging register locations with unique identifiers.

```python
def run(self):
    self.ssa_tagger.tag_registers()
```

#### step_ssa_form_derefs
Extends SSA form to memory dereferences and identifies restored/spoiled locations for optimization.

```python
def run(self):
    self.ssa_tagger.tag_derefs()
    self.decompiler.restored_locations = self.ssa_tagger.restored_locations()
    self.decompiler.spoiled_locations = self.ssa_tagger.spoiled_locations()
    self.adjust_returns()
```

Sources: [src/decompiler.py:128-132](), [src/decompiler.py:142-149]()

### Function Analysis Phase

#### step_calls
Analyzes function call sites and resolves calling convention parameters using the `callconv` system.

```python
def solve_call_parameters(self):
    cls = callconv.__conventions__[self.calling_convention]
    resolver = cls(self.function)
    resolver.process()
```

#### step_arguments_renamed
Applies renaming transformations to function arguments using register and stack argument renamers.

Sources: [src/decompiler.py:167-184](), [src/decompiler.py:186-197]()

### Optimization Phases

The pipeline includes multiple optimization passes that eliminate dead code, propagate values, and rename variables:

#### Stack and Register Optimization
- `step_stack_propagated`: Propagates stack variable assignments
- `step_registers_pruned`: Removes unused register assignments  
- `step_stack_pruned`: Removes unused stack assignments

#### Value Propagation
- `step_propagated`: Propagates register and call argument assignments

#### Variable Renaming
- `step_stack_renamed`: Renames stack locations and variables
- `step_locals_renamed`: Handles local variable renaming

Sources: [src/decompiler.py:134-140](), [src/decompiler.py:199-235](), [src/decompiler.py:237-248]()

## Pipeline Execution Control

### Step Execution Methods

The `decompiler_t` class provides several methods for controlling pipeline execution:

```mermaid
flowchart LR
    A[decompiler_t] --> B[run_step]
    A --> C[step_until]
    A --> D[steps]
    
    B --> E["Execute single step"]
    C --> F["Execute until target step"]
    D --> G["Generator for all steps"]
    
    E --> H[step_t.run]
    F --> H
    G --> H
```

#### run_step(klass)
Executes a single step by instantiating the step class and calling its `run()` method. Updates `current_step` and appends to `previous_steps`.

#### step_until(stop_step)
Executes the pipeline until reaching the specified step class, allowing partial decompilation for analysis or debugging.

#### steps()
Generator function that yields each step as it completes, enabling observation of intermediate results.

Sources: [src/decompiler.py:310-330]()

### State Management

The pipeline maintains shared state through the `decompiler_t` instance:

| Attribute | Type | Purpose |
|-----------|------|---------|
| `ea` | address | Function entry point |
| `disasm` | disassembler | Backend disassembler interface |
| `graph` | `graph_t` | Control flow graph |
| `function` | `function_t` | Function representation with blocks |
| `ssa_tagger` | `ssa_tagger_t` | SSA transformation manager |
| `current_step` | `step_t` | Currently executing step |
| `previous_steps` | list | Completed step history |
| `restored_locations` | set | Locations restored by the function |
| `spoiled_locations` | set | Locations modified by the function |

Sources: [src/decompiler.py:296-308]()

## Function Object Structure

The pipeline creates and operates on a hierarchical function representation:

```mermaid
classDiagram
    class function_t {
        +graph: graph_t
        +arch: architecture
        +ea: address
        +blocks: dict
        +uninitialized_stmt: statement_t
        +uninitialized: params_t
        +arguments: property
        +return_blocks: property
        +entry_block: property
    }
    
    class function_block_t {
        +function: function_t
        +node: graph_node
        +ea: address
        +container: container_t
        +jump_to_ea: property
        +jump_to: property
        +jump_from_ea: property
        +jump_from: property
    }
    
    function_t --> function_block_t : contains
    function_block_t --> container_t : statements
```

The `function_t` object provides access to:
- Function arguments through the `arguments` property
- Return blocks via `return_blocks` property  
- Entry point through `entry_block` property
- Block-level control flow through `function_block_t.jump_to` and `jump_from` properties

Sources: [src/decompiler.py:15-93]()

---

# Page: Intermediate Representation System

# Intermediate Representation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph.py](src/graph.py)
- [src/host/ida/ui/graph_test.py](src/host/ida/ui/graph_test.py)
- [src/ir/__init__.py](src/ir/__init__.py)
- [src/ir/generic.py](src/ir/generic.py)
- [src/iterators.py](src/iterators.py)

</details>



The Intermediate Representation (IR) System converts raw machine code into a structured, analyzable format that forms the foundation for all subsequent decompilation phases. This system bridges the gap between architecture-specific machine instructions and the architecture-independent analysis performed by later pipeline stages.

This document covers the IR generation framework, control flow graph construction, basic block management, and traversal mechanisms. For information about the specific expression and statement types that populate the IR, see [Expression and Statement Systems](#2.3). For details about architecture-specific IR implementations, see [Intel Architecture Support](#4.2).

## IR Base Architecture

The IR system is built around the `ir_base` abstract class, which defines the interface that all architecture-specific IR generators must implement. This class separates concerns between architecture-specific instruction analysis and host-specific disassembler integration.

```mermaid
classDiagram
    class ir_base {
        +is_return(ea) bool
        +has_jump(ea) bool
        +next_instruction_ea(ea) address
        +jump_branches(ea) iterator
        +generate_statements(ea) iterator
        +get_ea_name(ea) string
        +get_string(ea) string
        +function_does_return(ea) bool
        +get_function_start(ea) address
        +get_function_items(ea) list
        +get_mnemonic(ea) string
        +get_instruction_size(ea) int
        +get_operand_expression(ea, n) expr_t
        +get_call_expression(ea, insn) expr_t
    }
    
    class ir_intel_x86 {
        +address_size int
        +generate_statements(ea)
        +evaluate_flags(expr, flags)
    }
    
    class ir_intel_x64 {
        +address_size int
        +generate_statements(ea)
        +evaluate_flags(expr, flags)
    }
    
    ir_base <|-- ir_intel_x86
    ir_base <|-- ir_intel_x64
```

**Architecture-Level Methods**

The `ir_base` class defines methods implemented by architecture-specific IR generators at [src/ir/generic.py:14-38]():

- `is_return(ea)` - Identifies return instructions for control flow termination
- `has_jump(ea)` - Detects jump instructions for control flow branching  
- `jump_branches(ea)` - Extracts jump destinations for control flow graph construction
- `generate_statements(ea)` - Converts machine instructions to IR statements

**Host-Level Methods**

Host-specific disassembler backends implement methods at [src/ir/generic.py:44-78]() that provide access to disassembler data:

- `get_operand_expression(ea, n)` - Converts operands to expression objects
- `get_call_expression(ea, insn)` - Handles function call expressions
- `get_function_items(ea)` - Enumerates all addresses within a function

Sources: [src/ir/generic.py:1-79](), [src/ir/__init__.py:1-9]()

## Control Flow Graph System

The control flow graph system represents the program structure as a directed graph of basic blocks. The `graph_t` class orchestrates control flow analysis and IR transformation.

```mermaid
graph TD
    subgraph "Control Flow Discovery"
        A["graph_t.find_control_flow()"] --> B["jump_targets()"]
        B --> C["Create node_t instances"]
        C --> D["Link nodes via jump_to/jump_from"]
    end
    
    subgraph "IR Transformation"
        E["graph_t.transform_ir()"] --> F["iternodes()"]
        F --> G["arch.generate_statements()"]
        G --> H["make_statement()"]
        H --> I["simplify_statement()"]
    end
    
    subgraph "Graph Structure"
        J["graph_t"] --> K["nodes dict"]
        K --> L["node_t instances"]
        L --> M["statements list"]
        L --> N["items list"]
        L --> O["jump_to/jump_from"]
    end
    
    D --> E
    I --> M
```

**Graph Construction Process**

The `graph_t` constructor at [src/graph.py:40-50]() initializes the control flow analysis:

1. **Function Boundary Detection** - Uses `arch.get_function_items()` to determine function scope
2. **Jump Target Analysis** - `jump_targets()` method at [src/graph.py:64-77]() identifies branch destinations
3. **Node Creation** - Creates `node_t` instances for entry point and all jump targets
4. **Control Flow Linking** - `find_control_flow()` method at [src/graph.py:83-147]() traces execution paths

**Basic Block Management**

Each `node_t` represents a basic block with properties defined at [src/graph.py:8-36]():

| Property | Purpose |
|----------|---------|
| `ea` | Starting address of the basic block |
| `items` | List of instruction addresses in this block |
| `statements` | IR statements generated from instructions |
| `jump_from` | Predecessor nodes in control flow |
| `jump_to` | Successor nodes in control flow |
| `falls_into` | Next node when execution falls through |
| `is_return_node` | Indicates function exit points |

Sources: [src/graph.py:38-226]()

## Statement Generation Process

The IR transformation process converts machine instructions into statement objects through a systematic pipeline that handles instruction semantics, expression simplification, and control flow preservation.

```mermaid
flowchart LR
    subgraph "Per-Node Processing"
        A["node.items"] --> B["arch.generate_statements(item)"]
        B --> C["make_statement(item, expr)"]
        C --> D["simplify_statement(stmt)"]
        D --> E["node.statements.append(stmt)"]
    end
    
    subgraph "Statement Types"
        F["expr_t"] --> G["statement_t"]
        H["statement_t"] --> G
        I["goto_t"] --> G
    end
    
    subgraph "Simplification Pipeline"
        J["stmt.expressions"] --> K["simplify_expressions.run()"]
        K --> L["filters.simplify_expressions"]
        L --> M["Combined expressions"]
    end
    
    C --> F
    C --> H
    D --> J
    E --> N["Fall-through goto generation"]
```

**Statement Creation**

The `make_statement()` method at [src/graph.py:192-202]() handles conversion of expressions to statements:

- **Expression Upgrading** - Wraps `expr_t` objects in `statement_t` containers
- **Statement Preservation** - Passes through existing `statement_t` objects unchanged  
- **Error Handling** - Validates input types and provides meaningful error messages

**Expression Simplification**

The `simplify_statement()` method at [src/graph.py:179-190]() applies optimization filters:

- **Recursive Processing** - Handles nested statements in control structures
- **Deep Simplification** - Uses `filters.simplify_expressions.run()` with `deep=True`
- **Expression Combining** - Merges compatible expressions to reduce complexity

**Control Flow Preservation**

The transformation process at [src/graph.py:204-225]() maintains control flow integrity:

- **Fall-through Detection** - Identifies implicit control flow between blocks
- **Explicit Goto Generation** - Inserts `goto_t` statements for clarity
- **Return Node Handling** - Preserves function exit semantics

Sources: [src/graph.py:175-226]()

## Iterator System for IR Traversal

The iterator system provides standardized mechanisms for traversing different levels of the IR hierarchy, from high-level blocks down to individual operands within expressions.

```mermaid
classDiagram
    class iterator_t {
        +function function_t
        +__init__(function)
    }
    
    class block_iterator_t {
        +__iter__() node_t
    }
    
    class container_iterator_t {
        +__iter__() container_t
        +iter_container(container)
    }
    
    class statement_iterator_t {
        +__iter__() statement_t
    }
    
    class expression_iterator_t {
        +__iter__() expr_t
    }
    
    class operand_iterator_t {
        +depth_first bool
        +ltr bool
        +filter callable
        +klass class
        +__iter__() operand
    }
    
    iterator_t <|-- block_iterator_t
    iterator_t <|-- container_iterator_t
    iterator_t <|-- statement_iterator_t
    iterator_t <|-- expression_iterator_t
    iterator_t <|-- operand_iterator_t
```

**Hierarchical Traversal**

The iterator classes at [src/iterators.py:2-56]() provide different granularities of IR access:

- **Block Level** - `block_iterator_t` iterates over `function.blocks.values()`
- **Container Level** - `container_iterator_t` recursively traverses nested statement containers
- **Statement Level** - `statement_iterator_t` visits all statements across containers
- **Expression Level** - `expression_iterator_t` accesses all expressions within statements

**Operand Iterator Features**

The `operand_iterator_t` class at [src/iterators.py:38-56]() provides advanced filtering capabilities:

| Parameter | Purpose |
|-----------|---------|
| `depth_first` | Controls traversal order through expression trees |
| `ltr` | Left-to-right vs right-to-left operand processing |
| `filter` | Custom predicate function for operand selection |
| `klass` | Type-based filtering for specific operand classes |

**Container Recursion**

The `iter_container()` method at [src/iterators.py:18-24]() handles nested control structures:

- **Recursive Descent** - Processes nested containers within statements
- **Statement Container Access** - Uses `stmt.containers` to find nested structures
- **Depth Management** - Prevents infinite recursion through proper traversal

Sources: [src/iterators.py:1-56]()

## Graph Traversal and Analysis

The `graph_t` class provides sophisticated traversal mechanisms that respect control flow relationships and enable systematic analysis of the program structure.

```mermaid
graph TD
    subgraph "Node Traversal Algorithm"
        A["entry_node"] --> B["iternodes()"]
        B --> C["Initialize done[], nodes[]"]
        C --> D["Pop next node"]
        D --> E["Check if already processed"]
        E -->|No| F["Mark as done, yield node"]
        E -->|Yes| D
        F --> G["Add jump_to nodes to queue"]
        G --> H["Queue management"]
        H --> D
        D -->|Empty queue| I["Traversal complete"]
    end
    
    subgraph "Queue Management Strategy"
        J["node.jump_to"] --> K["Check if already done"]
        K -->|No| L["Check if in queue"]
        L -->|Yes| M["Remove and re-add at end"]
        L -->|No| N["Add at end"]
        M --> O["Maintain processing order"]
        N --> O
    end
```

**Logical Ordering**

The `iternodes()` method at [src/graph.py:149-173]() implements a traversal algorithm that prioritizes logical execution flow:

- **Entry Point Start** - Begins traversal from the function's entry node
- **Control Flow Priority** - Processes nodes in execution order when possible
- **Cycle Prevention** - Tracks processed nodes to avoid infinite loops
- **Jump Target Queueing** - Ensures all reachable nodes are eventually processed

**Node Relationship Management**

Node linkage is established during control flow analysis at [src/graph.py:115-147]():

- **Jump Detection** - Uses `arch.has_jump()` to identify branch instructions
- **Destination Analysis** - Extracts jump targets via `arch.jump_branches()`
- **Bidirectional Links** - Maintains both `jump_to` and `jump_from` relationships
- **Fall-through Tracking** - Records implicit control flow via `falls_into`

Sources: [src/graph.py:149-174]()

## Architecture Support Integration

The IR system integrates with architecture-specific implementations through a well-defined interface that separates instruction semantics from the underlying IR framework.

**Architecture Constants**

The IR module defines architecture identifiers at [src/ir/__init__.py:6-8]():

- `IR_INTEL_x86` - 32-bit Intel x86 architecture support
- `IR_INTEL_x64` - 64-bit Intel x86-64 architecture support

**Interface Requirements**

Architecture-specific IR generators must implement the abstract methods defined in `ir_base`:

- **Control Flow Analysis** - `is_return()`, `has_jump()`, `jump_branches()` for basic block construction
- **Statement Generation** - `generate_statements()` for converting instructions to IR
- **Instruction Properties** - `next_instruction_ea()`, `get_instruction_size()` for traversal

**Host Integration Points**

The IR base class defines integration points for host-specific disassembler backends:

- **Symbol Resolution** - `get_ea_name()` for function and variable names
- **Data Access** - `get_string()` for string literal extraction  
- **Function Analysis** - `function_does_return()`, `get_function_start()` for call analysis

Sources: [src/ir/__init__.py:1-9](), [src/ir/generic.py:9-79]()

---

# Page: Expression and Statement Systems

# Expression and Statement Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/expressions.py](src/expressions.py)
- [src/statements.py](src/statements.py)

</details>



This document covers the foundational Abstract Syntax Tree (AST) components that represent program logic and structure within the decompiler. The expression and statement systems form the core intermediate representation used throughout the decompilation pipeline to model computational operations, control flow, and data relationships.

For information about how these components are generated from machine code, see [Intermediate Representation System](#2.2). For details on how expressions and statements are transformed during optimization passes, see [Code Optimization](#3.3).

## Core Architecture Overview

The expression and statement systems implement a hierarchical AST where expressions represent computational operations and data references, while statements represent control flow and expression containers. The system uses a sophisticated parent-child tracking mechanism to enable safe tree transformations.

```mermaid
classDiagram
    class replaceable_t {
        +parent: tuple
        +parent_statement: statement_t
        +replace(new)
        +pluck()
        +is_parent(wanted)
    }
    
    class assignable_t {
        +index: int
        +definition: assignable_t
        +uses: list
        +is_def: bool
        +unlink()
    }
    
    class expr_t {
        +operands: list
        +size: int
        +iteroperands()
        +append(op)
        +remove(op)
    }
    
    class statement_t {
        +ea: address
        +expr: expr_t
        +container: container_t
        +copy()
        +remove()
    }
    
    class container_t {
        +block: function_block_t
        +statements: list
        +add(stmt)
        +remove(stmt)
        +extend(stmts)
    }
    
    replaceable_t <|-- expr_t
    replaceable_t <|-- assignable_t
    assignable_t <|-- regloc_t
    assignable_t <|-- var_t
    assignable_t <|-- deref_t
    expr_t <|-- uexpr_t
    expr_t <|-- bexpr_t
    expr_t <|-- call_t
    expr_t <|-- phi_t
    statement_t <|-- if_t
    statement_t <|-- while_t
    statement_t <|-- return_t
    container_t --> statement_t
    statement_t --> expr_t
```

**Sources:** [src/expressions.py:75-163](), [src/expressions.py:20-74](), [src/expressions.py:366-440](), [src/statements.py:4-81](), [src/statements.py:82-172]()

## Expression System Architecture

The expression system provides a comprehensive set of classes for representing all computational operations, data references, and value types encountered during decompilation.

### Core Expression Classes

#### Replaceable Infrastructure

The `replaceable_t` base class [src/expressions.py:75-163]() implements the parent-child tracking system that enables safe AST transformations:

```mermaid
graph TD
    A["replaceable_t"] --> B["parent tracking"]
    A --> C["replace() method"]
    A --> D["pluck() method"]
    B --> E["enables tree traversal"]
    C --> F["safe node replacement"]
    D --> G["node removal"]
    
    H["Example Usage"] --> I["loc.replace(value(8))"]
    I --> J["updates parent automatically"]
```

#### Assignable Expressions

The `assignable_t` class [src/expressions.py:20-74]() represents any expression that can be the target of an assignment operation, implementing SSA-form definition-use chains:

| Class | Purpose | Example |
|-------|---------|---------|
| `regloc_t` | CPU registers | `<reg eax@1>` |
| `var_t` | Local variables | `<var local_4@2>` |
| `stack_var_t` | Stack variables | `<stack-var arg_0@3>` |
| `arg_t` | Function arguments | `<arg param_1@4>` |
| `deref_t` | Memory dereferences | `<deref_t * <reg eax@1>>` |

#### Literal and Data Types

```mermaid
graph LR
    A["value_t"] --> B["literal constants"]
    C["regloc_t"] --> D["CPU registers"]
    E["flagloc_t"] --> F["status flags"]
    
    B --> G["<value 42>"]
    D --> H["<reg eax@1>"]
    F --> I["<reg eflags@2>"]
```

**Sources:** [src/expressions.py:164-223](), [src/expressions.py:224-262](), [src/expressions.py:263-316](), [src/expressions.py:318-365]()

### Expression Hierarchies

#### Unary Expressions

The `uexpr_t` base class [src/expressions.py:508-540]() provides the foundation for single-operand expressions:

| Expression Type | Operator | Class | Usage |
|----------------|----------|-------|-------|
| Bitwise NOT | `~` | `not_t` | `<not_t ~ <reg eax>>` |
| Boolean NOT | `!` | `b_not_t` | `<b_not_t ! <reg eax>>` |
| Memory deref | `*` | `deref_t` | `<deref_t * <reg eax>>` |
| Address-of | `&` | `address_t` | `<address_t & <var x>>` |
| Negation | `-` | `neg_t` | `<neg_t - <reg eax>>` |

#### Binary Expressions

The `bexpr_t` base class [src/expressions.py:630-666]() handles two-operand expressions covering arithmetic, logical, and comparison operations:

```mermaid
graph TD
    A["bexpr_t"] --> B["Arithmetic"]
    A --> C["Logical"]
    A --> D["Comparison"]
    A --> E["Assignment"]
    
    B --> F["add_t (+)"]
    B --> G["sub_t (-)"]
    B --> H["mul_t (*)"]
    B --> I["div_t (/)"]
    
    C --> J["and_t (&)"]
    C --> K["or_t (|)"]
    C --> L["xor_t (^)"]
    C --> M["shl_t (<<)"]
    
    D --> N["eq_t (==)"]
    D --> O["neq_t (!=)"]
    D --> P["lower_t (<)"]
    D --> Q["above_t (>)"]
    
    E --> R["assign_t (=)"]
```

**Sources:** [src/expressions.py:667-808](), [src/expressions.py:541-624]()

#### Special Expression Types

| Class | Purpose | Operands |
|-------|---------|----------|
| `call_t` | Function calls | `fct`, `stack`, `params` |
| `phi_t` | SSA phi functions | Variable list |
| `params_t` | Parameter lists | Argument expressions |
| `ternary_if_t` | Conditional expressions | `condition`, `then`, `else` |

**Sources:** [src/expressions.py:441-502](), [src/expressions.py:813-859]()

## Statement System Architecture

The statement system provides structured containers for expressions and implements control flow constructs that map to high-level programming language constructs.

### Core Statement Infrastructure

#### Base Statement Class

The `statement_t` class [src/statements.py:4-81]() provides the foundation for all statement types:

```mermaid
graph TD
    A["statement_t"] --> B["ea: address"]
    A --> C["expr: expression"]
    A --> D["container: parent"]
    
    E["Key Methods"] --> F["copy()"]
    E --> G["index()"]
    E --> H["remove()"]
    
    I["Property Access"] --> J["expressions"]
    I --> K["statements"]
    I --> L["containers"]
```

#### Container System

The `container_t` class [src/statements.py:82-172]() manages collections of statements with automatic parent linkage:

```mermaid
graph LR
    A["container_t"] --> B["__list: statements"]
    A --> C["__block: function_block_t"]
    
    D["Operations"] --> E["add(stmt)"]
    D --> F["remove(stmt)"]
    D --> G["insert(key, stmt)"]
    D --> H["extend(stmts)"]
    
    E --> I["automatic parent linkage"]
    F --> J["parent cleanup"]
```

**Sources:** [src/statements.py:4-81](), [src/statements.py:82-172]()

### Control Flow Statements

#### Conditional Statements

The `if_t` class [src/statements.py:173-210]() implements conditional execution with optional else branches:

```mermaid
graph TD
    A["if_t"] --> B["expr: condition"]
    A --> C["then_expr: container_t"]
    A --> D["else_expr: container_t | None"]
    
    E["Structure"] --> F["if (condition)"]
    F --> G["then_container"]
    F --> H["else_container"]
    
    I["Example"] --> J["if (eax == 0)"]
    J --> K["return 1"]
    J --> L["else return 0"]
```

#### Loop Statements

| Statement Type | Class | Structure |
|---------------|-------|-----------|
| While loop | `while_t` | `while(expr) { container }` |
| Do-while loop | `do_while_t` | `do { container } while(expr)` |

#### Transfer Control Statements

```mermaid
graph LR
    A["Control Transfer"] --> B["goto_t"]
    A --> C["branch_t"]
    A --> D["return_t"]
    A --> E["break_t"]
    A --> F["continue_t"]
    
    B --> G["unconditional jump"]
    C --> H["conditional branch"]
    D --> I["function return"]
    E --> J["loop exit"]
    F --> K["loop continue"]
```

**Sources:** [src/statements.py:173-210](), [src/statements.py:211-270](), [src/statements.py:271-357]()

## Parent-Child Relationship System

The expression and statement systems implement a sophisticated parent-child tracking mechanism that enables safe tree transformations while maintaining structural integrity.

### Replaceable Parent Tracking

```mermaid
sequenceDiagram
    participant P as "Parent Expression"
    participant C as "Child Expression"
    participant N as "New Expression"
    
    P->>C: set parent=(self, index)
    C->>C: store parent reference
    N->>C: replace(new_expr)
    C->>P: update parent[index] = new_expr
    C->>C: clear parent reference
    P->>N: set parent=(self, index)
```

### Definition-Use Chains in SSA

The `assignable_t` class implements definition-use tracking for SSA form:

```mermaid
graph TD
    A["assignable_t definition"] --> B["uses_list"]
    B --> C["use1: assignable_t"]
    B --> D["use2: assignable_t"]
    B --> E["use3: assignable_t"]
    
    F["SSA Properties"] --> G["single definition"]
    F --> H["multiple uses"]
    F --> I["def-use chains"]
    
    J["Example"] --> K["eax@1 = 42"]
    K --> L["eax@1 used in add"]
    K --> M["eax@1 used in return"]
```

**Sources:** [src/expressions.py:2-74](), [src/expressions.py:99-163]()

## Integration with Decompilation Pipeline

The expression and statement systems integrate with other decompiler components through well-defined interfaces:

### IR Generation Integration

```mermaid
graph LR
    A["Machine Instructions"] --> B["ir_intel"]
    B --> C["statement_t instances"]
    C --> D["expr_t trees"]
    
    E["Example Flow"] --> F["mov eax, 42"]
    F --> G["assign_t(regloc_t(eax), value_t(42))"]
    G --> H["statement_t(ea, assign_expr)"]
```

### SSA Transformation Integration

The assignable expressions integrate directly with SSA transformation through the `ssa_tagger_t`:

```mermaid
graph TD
    A["ssa_tagger_t"] --> B["tag_registers()"]
    A --> C["tag_derefs()"]
    
    B --> D["regloc_t.index assignment"]
    C --> E["deref_t.index assignment"]
    
    F["Phi Functions"] --> G["phi_t expressions"]
    G --> H["merge point values"]
```

### Code Generation Integration

The structured statement hierarchy maps directly to output code generation:

| Statement Type | C Code Output |
|---------------|---------------|
| `assign_t` | `var = expr;` |
| `if_t` | `if (condition) { ... } else { ... }` |
| `while_t` | `while (condition) { ... }` |
| `return_t` | `return expr;` |

**Sources:** [src/expressions.py:487-502](), [src/statements.py:173-357]()

---

# Page: Transformation Systems

# Transformation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filters/controlflow.py](src/filters/controlflow.py)
- [src/propagator.py](src/propagator.py)
- [src/renamer.py](src/renamer.py)
- [src/ssa.py](src/ssa.py)
- [tests/unit/test_args.py](tests/unit/test_args.py)
- [tests/unit/test_fib.py](tests/unit/test_fib.py)
- [tests/unit/test_loops.py](tests/unit/test_loops.py)

</details>



## Purpose and Scope

The transformation systems form the core algorithmic engine of the decompiler, responsible for converting raw intermediate representation into structured, human-readable code. These systems apply a series of coordinated transformations including Static Single Assignment (SSA) form conversion, control flow reconstruction, and various optimization passes.

For details on the decompilation pipeline that orchestrates these transformations, see [Decompilation Pipeline](#2.1). For information about the underlying data structures being transformed, see [Intermediate Representation System](#2.2) and [Expression and Statement Systems](#2.3).

## Transformation Pipeline Overview

The transformation systems operate through a carefully orchestrated sequence of phases, each building upon the results of previous transformations. The process converts unstructured basic blocks into structured programming constructs while optimizing the representation for readability.

### High-Level Transformation Flow

```mermaid
flowchart TD
    Input["Raw IR Blocks"] --> SSA1["SSA Form: Registers"]
    SSA1 --> Stack["Stack Propagation"]
    Stack --> SSA2["SSA Form: Memory References"]
    SSA2 --> Calls["Call Analysis"]
    Calls --> ArgRename["Argument Renaming"]
    ArgRename --> RegPrune["Register Pruning"]
    RegPrune --> StackRename["Stack Renaming"]
    StackRename --> StackPrune["Stack Pruning"]
    StackPrune --> Propagate["Value Propagation"]
    Propagate --> LocalRename["Local Variable Renaming"]
    LocalRename --> SSARemove["SSA Form Removal"]
    SSARemove --> ControlFlow["Control Flow Reconstruction"]
    ControlFlow --> Output["Structured Code"]

    subgraph "SSA Phase"
        SSA1
        SSA2
        SSARemove
    end

    subgraph "Optimization Phase"
        Stack
        Calls
        ArgRename
        RegPrune
        StackRename
        StackPrune
        Propagate
        LocalRename
    end

    subgraph "Structure Phase"
        ControlFlow
    end
```

Sources: [src/ssa.py:356-360](), [src/filters/controlflow.py:656-662]()

## SSA Transformation System

The SSA transformation system converts the intermediate representation into Static Single Assignment form, where each variable is assigned exactly once. This transformation is essential for enabling sophisticated analysis and optimization passes.

### SSA Components and Workflow

```mermaid
flowchart TB
    subgraph "SSA Tagger System"
        Tagger["ssa_tagger_t"] --> Phase1["ssa_phase1_t"]
        Tagger --> Phase2["ssa_phase2_t"]
        Phase1 --> ExitContexts["Exit Contexts Collection"]
        Phase2 --> PhiInsertion["Phi Function Insertion"]
    end

    subgraph "SSA Context Management"
        Context["ssa_context_t"] --> LocalDef["Local Definitions"]
        Context --> RecursiveDef["Recursive Definition Lookup"]
        Context --> Assignment["Variable Assignment Tracking"]
    end

    subgraph "SSA Optimization"
        PhiProp["phi_propagator_t"] --> SinglePhi["Single-Value Phi Elimination"]
        SelfRef["ssa_self_reference_propagator"] --> SelfLoop["Self-Reference Resolution"]
        Chained["ssa_chained_phi_propagator"] --> ChainMerge["Phi Chain Merging"]
    end

    subgraph "SSA Removal"
        BackTrans["ssa_back_transformer_t"] --> LiveRange["live_range_iterator_t"]
        BackTrans --> Interference["Interference Analysis"]
        LiveRange --> CopyInsertion["Copy Statement Insertion"]
    end

    Tagger --> Context
    ExitContexts --> PhiInsertion
    PhiInsertion --> PhiProp
    PhiProp --> SelfRef
    SelfRef --> Chained
    Chained --> BackTrans
```

The `ssa_tagger_t` class coordinates the entire SSA transformation process through multiple steps:

- **Register SSA**: Converts register locations to SSA form using `tag_registers()`
- **Memory SSA**: Handles memory dereferences through `tag_derefs()` 
- **Argument SSA**: Processes function arguments via `tag_arguments()`
- **Variable SSA**: Transforms local variables using `tag_variables()`

Sources: [src/ssa.py:362-412](), [src/ssa.py:84-230](), [src/ssa.py:542-611]()

## Control Flow Reconstruction System

The control flow reconstruction system analyzes the control flow graph and rebuilds high-level programming constructs like loops and conditionals from low-level basic blocks and jumps.

### Control Flow Analysis Components

```mermaid
flowchart TB
    subgraph "Loop Detection and Reconstruction"
        LoopFinder["loop_t.find()"] --> LoopAnalysis["Loop Structure Analysis"]
        LoopAnalysis --> EntryExit["Entry/Exit Point Detection"]
        EntryExit --> LoopRecon["loop_reconstructor_t"]
        LoopRecon --> WhileLoop["while_t Construction"]
        LoopRecon --> DoWhileLoop["do_while_t Construction"]
    end

    subgraph "Conditional Detection and Reconstruction"
        CondFinder["conditional_t.find()"] --> CondAnalysis["Conditional Pattern Analysis"]
        CondAnalysis --> BranchMerge["Branch Merging"]
        BranchMerge --> CondRecon["conditional_reconstructor_t"]
        CondRecon --> IfConstruct["if_t Construction"]
    end

    subgraph "Assembly and Integration"
        Assembler["assembler_t"] --> ContainerBuild["Container Building"]
        ContainerBuild --> BlockConnect["Block Connection"]
        BlockConnect --> PrioritizeBlocks["Block Prioritization"]
    end

    subgraph "Control Flow Coordination"
        Controller["controlflow_t"] --> LoopFinder
        Controller --> CondFinder
        Controller --> Assembler
        Controller --> Reconstruct["Forward Reconstruction"]
    end

    LoopRecon --> Assembler
    CondRecon --> Assembler
```

The `controlflow_t` class orchestrates the reconstruction process:

- **Loop Detection**: The `loop_t.find()` method identifies loop patterns by analyzing control flow cycles
- **Conditional Detection**: The `conditional_t.find()` method locates if-else patterns in the control graph
- **Reconstruction**: The `reconstruct_forward()` method processes blocks from inside-out, handling loops first, then conditionals
- **Assembly**: The `assembler_t` class combines blocks into structured containers

Sources: [src/filters/controlflow.py:600-650](), [src/filters/controlflow.py:110-175](), [src/filters/controlflow.py:308-469]()

## Code Optimization System

The optimization system applies various propagation, pruning, and renaming passes to simplify and clean up the decompiled code, making it more readable and eliminating redundant operations.

### Optimization Pass Architecture

```mermaid
flowchart LR
    subgraph "Propagation Passes"
        StackProp["stack_propagator_t"] --> StackLocs["Stack Location Propagation"]
        RegProp["registers_propagator_t"] --> RegLocs["Register Propagation"]
        CallProp["call_arguments_propagator_t"] --> CallArgs["Call Argument Propagation"]
        PhiProp["phi_propagator_t"] --> PhiOpt["Phi Function Optimization"]
    end

    subgraph "Renaming Passes"
        ArgRenamer["arguments_renamer_t"] --> ArgNames["Argument Name Assignment"]
        RegArgRenamer["register_arguments_renamer_t"] --> RegArgNames["Register Argument Naming"]
        StackArgRenamer["stack_arguments_renamer_t"] --> StackArgNames["Stack Argument Naming"]
        StackVarRenamer["stack_variables_renamer_t"] --> VarNames["Local Variable Naming"]
    end

    subgraph "Pruning Operations"
        DeadCode["Dead Code Elimination"] --> UnusedDef["Unused Definition Removal"]
        Simplify["Expression Simplification"] --> ConstFold["Constant Folding"]
    end

    StackProp --> ArgRenamer
    RegProp --> RegArgRenamer
    CallProp --> StackArgRenamer
    PhiProp --> StackVarRenamer
    ArgRenamer --> DeadCode
    RegArgRenamer --> Simplify
```

### Propagator System Integration

The `propagator_t` base class provides the foundation for all propagation passes. Each specialized propagator implements `replace_with()` to determine when and how to perform replacements:

- **Stack Propagator**: Identifies stack register references and stack variables for propagation
- **Register Propagator**: Handles register location propagation outside phi functions  
- **Call Arguments Propagator**: Optimizes single-use call arguments
- **Phi Propagator**: Eliminates trivial phi functions with single values

Sources: [src/propagator.py:5-100](), [src/renamer.py:6-175]()

## Integration and Coordination

The transformation systems are tightly integrated through the decompilation pipeline, with each phase building upon previous transformations. The coordination is managed through several key mechanisms:

### Transformation State Management

```mermaid
stateDiagram-v2
    [*] --> BasicBlocks: "Raw IR Input"
    BasicBlocks --> SSARegisters: "ssa_tagger.tag_registers()"
    SSARegisters --> StackProp: "stack_propagator_t.propagate()"
    StackProp --> SSAMemory: "ssa_tagger.tag_derefs()"
    SSAMemory --> CallAnalysis: "Call processing"
    CallAnalysis --> ArgumentRename: "arguments_renamer_t.rename()"
    ArgumentRename --> Pruning: "Dead code elimination"
    Pruning --> Propagation: "Value propagation passes"
    Propagation --> LocalRename: "Variable renaming"
    LocalRename --> SSARemoval: "ssa_back_transformer_t.transform()"
    SSARemoval --> ControlFlow: "controlflow_t.reconstruct()"
    ControlFlow --> [*]: "Structured output"
```

The transformation pipeline maintains coherent state through:

- **SSA Verification**: The `ssa_tagger_t.verify()` method ensures SSA form consistency after each transformation
- **Definition-Use Chains**: All transformations preserve and update definition-use relationships
- **Container Management**: The container system maintains statement organization throughout transformations
- **Index Management**: SSA indices are carefully managed and cleaned up during transformations

Sources: [src/ssa.py:518-540](), [src/ssa.py:712-725](), [src/filters/controlflow.py:614-650]()

---

# Page: SSA Transformation

# SSA Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ssa.py](src/ssa.py)
- [tests/unit/test_ir.py](tests/unit/test_ir.py)
- [tests/unit/test_ssa.py](tests/unit/test_ssa.py)

</details>



The SSA Transformation system converts functions into and out of Static Single Assignment (SSA) form, a crucial intermediate representation where each variable is assigned exactly once and every variable is defined before it is used. This transformation enables sophisticated analyses and optimizations by making data flow explicit through phi functions at control flow merge points.

For information about the broader decompilation pipeline that orchestrates SSA transformation, see [Decompilation Pipeline](#2.1). For details about expression and statement systems that SSA operates on, see [Expression and Statement Systems](#2.3).

## SSA Form Overview

SSA transformation converts regular code where variables can be assigned multiple times into a form where each assignment creates a new versioned variable. At control flow merge points, phi functions select which version of a variable to use based on which path was taken.

**Example Transformation:**
```
Original:           SSA Form:
a = 1;             a@0 = 1;
if (b) {           if (b@1) {
  a = 2;             a@2 = 2;
}                  }
return a;          a@3 = Φ(a@0, a@2);
                   return a@3;
```

**SSA Transformation Class Hierarchy**

```mermaid
classDiagram
    class ssa_tagger_t {
        +function: function_t
        +tagger_step: int
        +index: int
        +exit_contexts: dict
        +tag_registers()
        +tag_derefs()
        +tag_arguments()
        +tag_variables()
        +remove_ssa_form()
        +restored_locations()
        +verify()
    }
    
    class ssa_context_t {
        +block: block_t
        +parent: ssa_context_t
        +defined: list
        +get_local_definition(expr)
        +get_recursive_definition(expr)
        +assign(expr)
    }
    
    class ssa_contextual_iterator_t {
        +function: function_t
        +selector: function
        +done_blocks: list
        +definitions(expr)
        +uses(expr)
        +traverse(context)
        +statement(context, stmt)
    }
    
    class ssa_phase1_t {
        +exit_contexts: dict
        +traverse(context)
    }
    
    class ssa_phase2_t {
        +exit_contexts: dict
        +index: int
        +create_phi(context, use)
        +process_use(context, stmt, use)
        +fetch_recursive_definition(context, use)
    }
    
    class ssa_back_transformer_t {
        +function: function_t
        +live_ranges: list
        +transform()
        +interfere(op1, op2)
        +rename_groups(phi, groups)
    }
    
    ssa_tagger_t --> ssa_phase1_t
    ssa_tagger_t --> ssa_phase2_t
    ssa_tagger_t --> ssa_back_transformer_t
    ssa_contextual_iterator_t <|-- ssa_phase1_t
    ssa_contextual_iterator_t <|-- ssa_phase2_t
    ssa_contextual_iterator_t --> ssa_context_t
```

Sources: [src/ssa.py:13-726]()

## SSA Construction Phases

The SSA construction algorithm operates in two distinct phases, each serving a specific purpose in building the SSA representation.

**Two-Phase SSA Construction Algorithm**

```mermaid
flowchart TD
    A["ssa_tagger_t.tag_step()"] --> B["Phase 1: ssa_phase1_t"]
    B --> C["Traverse control flow"]
    C --> D["Collect live assignments at block exits"]
    D --> E["Build exit_contexts mapping"]
    
    E --> F["Phase 2: ssa_phase2_t"]
    F --> G["Process each use of variables"]
    G --> H["Check if locally defined"]
    H --> I{Locally defined?}
    
    I -->|Yes| J["Use local definition"]
    I -->|No| K["Check entry contexts"]
    K --> L{Multiple entry contexts?}
    
    L -->|No| M["Create uninitialized definition"]
    L -->|Yes| N["create_phi()"]
    N --> O["Insert phi statement"]
    O --> P["Recursively fetch definitions"]
    P --> Q["Populate phi operands"]
    
    J --> R["Assign SSA index"]
    M --> R
    Q --> R
    R --> S["Continue processing"]
    
    S --> T["simplify()"]
    T --> U["Propagate trivial phis"]
```

Sources: [src/ssa.py:84-230](), [src/ssa.py:385-400]()

### Phase 1: Live Assignment Collection

The first phase (`ssa_phase1_t`) traverses the control flow graph to collect live assignments at the end of each basic block. This information is crucial for determining where phi functions need to be inserted.

**Key Phase 1 Operations:**
- Traverse blocks in control flow order using `ssa_contextual_iterator_t`
- Track live definitions in `ssa_context_t` objects
- Build `exit_contexts` mapping from blocks to their exit contexts
- Handle both definitions and uses of `assignable_t` expressions

Sources: [src/ssa.py:84-97]()

### Phase 2: Phi Function Insertion

The second phase (`ssa_phase2_t`) processes variable uses and inserts phi functions where multiple definitions reach a single use point. This is where the core SSA transformation logic resides.

**Phi Function Creation Process:**
1. **Use Processing**: For each variable use, check if it has a local definition
2. **Context Analysis**: If not locally defined, examine entry contexts from predecessor blocks
3. **Phi Insertion**: When multiple paths provide different definitions, create a phi function
4. **Recursive Definition Fetching**: Recursively trace back through the control flow to find all reaching definitions

Sources: [src/ssa.py:99-230]()

## SSA Transformation Steps

The `ssa_tagger_t` applies SSA transformation in distinct steps, each targeting different types of expressions. This staged approach allows for precise control over which program elements are transformed.

**SSA Transformation Step Types**

| Step Constant | Value | Target Expression Type | Purpose |
|---------------|-------|----------------------|---------|
| `SSA_STEP_NONE` | 0 | None | Initial state |
| `SSA_STEP_REGISTERS` | 1 | `regloc_t` | Transform CPU registers |
| `SSA_STEP_DEREFERENCES` | 2 | `deref_t` | Transform memory dereferences |
| `SSA_STEP_ARGUMENTS` | 3 | `arg_t` | Transform function arguments |
| `SSA_STEP_VARIABLES` | 4 | `var_t` | Transform local variables |

**SSA Step Execution Flow**

```mermaid
flowchart LR
    A["tag_registers()"] --> B["tag_derefs()"]
    B --> C["tag_arguments()"]
    C --> D["tag_variables()"]
    
    A --> A1["Filter regloc_t expressions"]
    B --> B1["Filter deref_t expressions"]
    C --> C1["Filter arg_t expressions"]
    D --> D1["Filter var_t expressions"]
    
    A1 --> E["tag_step(SSA_STEP_REGISTERS, selector)"]
    B1 --> F["tag_step(SSA_STEP_DEREFERENCES, selector)"]
    C1 --> G["tag_step(SSA_STEP_ARGUMENTS, selector)"]
    D1 --> H["tag_step(SSA_STEP_VARIABLES, selector)"]
    
    E --> I["Two-phase SSA construction"]
    F --> I
    G --> I
    H --> I
    
    I --> J["simplify() - phi propagation"]
```

Sources: [src/ssa.py:356-412]()

## Live Range Analysis

Live range analysis determines the lifetime of each SSA-form variable, from its definition point to all its use points. This analysis is essential for SSA removal and register allocation.

**Live Range Components:**
- **Definition Statement**: Where the variable is assigned
- **Use Statements**: Where the variable is referenced  
- **Live Blocks**: All basic blocks in the path from definition to use
- **Uninitialized Flag**: Whether the definition comes from outside the function

**Live Range Iterator Algorithm**

```mermaid
flowchart TD
    A["live_range_iterator_t.live_ranges()"] --> B["Traverse all statements"]
    B --> C["Collect all uses and definitions"]
    C --> D["For each use/definition"]
    
    D --> E["live_blocks_for_use()"]
    E --> F["Get parent block"]
    F --> G["Find entry contexts"]
    G --> H["Trace back to definition"]
    
    H --> I{Is uninitialized?}
    I -->|Yes| J["Include all parent blocks"]
    I -->|No| K["Find reaching definition"]
    
    K --> L["Build path from definition to use"]
    J --> M["Create live_range_t object"]
    L --> M
    
    M --> N["live_range_t.statements property"]
    N --> O["Calculate statement range"]
    O --> P{Same block?}
    
    P -->|Yes| Q["Single block range"]
    P -->|No| R["Multi-block range"]
    
    Q --> S["Return live range"]
    R --> S
```

Sources: [src/ssa.py:301-354](), [src/ssa.py:232-300]()

## SSA Removal and Back-Transformation

The `ssa_back_transformer_t` converts functions out of SSA form by replacing phi functions with appropriate copy statements and removing SSA indices from variables.

**Back-Transformation Process:**
1. **Live Range Analysis**: Calculate live ranges for all SSA variables
2. **Interference Analysis**: Determine which variables' live ranges overlap
3. **Group Formation**: Group non-interfering phi operands together
4. **Variable Renaming**: Replace phi functions with temporary variables or direct assignments
5. **Index Removal**: Clear SSA indices from all expressions

**SSA Removal Algorithm**

```mermaid
flowchart TD
    A["ssa_back_transformer_t.transform()"] --> B["For each phi_t expression"]
    B --> C["find_intersection_groups()"]
    C --> D["Group non-interfering operands"]
    
    D --> E["For each operand in phi"]
    E --> F["add_to_appropriate_group()"]
    F --> G{Interferes with group?}
    
    G -->|Yes| H["Create new group"]
    G -->|No| I["Add to existing group"]
    
    H --> J["rename_groups()"]
    I --> J
    
    J --> K{Single group?}
    K -->|Yes| L["Use phi target variable"]
    K -->|No| M["Create temporary variables"]
    
    L --> N["Remove phi statement"]
    M --> O["Insert copy statements"]
    
    N --> P["Clear SSA indices"]
    O --> P
    P --> Q["Remove def-use chains"]
```

Sources: [src/ssa.py:612-725]()

## Restored Location Detection

The SSA system includes sophisticated analysis to detect "restored" locations - variables that are temporarily modified but eventually restored to their original values. This is particularly important for analyzing calling conventions and register usage patterns.

**Restored Location Analysis:**
- **Entry Value Tracking**: Track original values of variables at function entry
- **Multi-Path Analysis**: Ensure restoration occurs on all possible execution paths
- **Phi Function Tracing**: Follow phi functions to trace value flow
- **Return Site Verification**: Verify restoration at all function return points

**Key Methods:**
- `is_restored(expr)`: Checks if an expression resolves to its original entry value
- `restored_locations()`: Returns mapping of restored expressions to their entry values

Sources: [src/ssa.py:414-483]()

## Integration with Decompilation Pipeline

SSA transformation integrates into the broader decompilation pipeline through specific steps in the `decompiler_t` class:

**Pipeline Integration Points:**
- `step_ssa_form_registers`: Transform CPU registers to SSA form
- `step_ssa_form_derefs`: Transform memory dereferences to SSA form  
- `step_ssa_removed`: Remove SSA form before final code generation

The SSA system operates on the intermediate representation created by earlier pipeline steps and provides input for subsequent optimization and code generation phases.

Sources: [src/ssa.py:362-412](), [tests/unit/test_ssa.py:14-16]()

---

# Page: Control Flow Reconstruction

# Control Flow Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filters/controlflow.py](src/filters/controlflow.py)
- [tests/unit/test_loops.py](tests/unit/test_loops.py)

</details>



Control Flow Reconstruction is a critical transformation phase that converts low-level control flow structures (basic blocks connected by jumps and branches) into high-level structured programming constructs such as loops, conditionals, and sequential blocks. This system takes the raw control flow graph produced during the intermediate representation phase and reconstructs it into readable, structured code that resembles natural programming patterns.

For information about the broader decompilation pipeline context, see [Decompilation Pipeline](#2.1). For details about SSA transformation that precedes this phase, see [SSA Transformation](#3.1). For code optimization passes that follow, see [Code Optimization](#3.3).

## Overview

The control flow reconstruction system operates through several coordinated components that work together to identify patterns in the control flow graph and transform them into structured constructs:

### Control Flow Reconstruction Architecture

```mermaid
graph TB
    subgraph "Input"
        A["`function_t with basic blocks`"]
        B["`goto_t and branch_t statements`"]
    end
    
    subgraph "Pattern Detection"
        C["`loop_t.find()`"]
        D["`conditional_t.find()`"]
        E["`conditional_t.merge_conditions()`"]
    end
    
    subgraph "Reconstruction Components"
        F["`loop_reconstructor_t`"]
        G["`conditional_reconstructor_t`"]
        H["`assembler_t`"]
    end
    
    subgraph "Structured Output"
        I["`while_t statements`"]
        J["`do_while_t statements`"]
        K["`if_t statements`"]
        L["`break_t and continue_t`"]
    end
    
    A --> C
    A --> D
    B --> E
    
    C --> F
    D --> G
    
    F --> I
    F --> J
    F --> L
    G --> K
    H --> K
    
    F --> H
    G --> H
```

Sources: [src/filters/controlflow.py:600-663]()

The main entry point `controlflow_t` class orchestrates the entire reconstruction process by first detecting loop and conditional patterns, then applying specialized reconstructors to transform them into structured code.

### Main Control Flow Reconstruction Process

```mermaid
flowchart TD
    A["`controlflow_t.__init__()`"] --> B["`loop_t.find(function)`"]
    B --> C["`conditional_t.merge_conditions()`"]
    C --> D["`conditional_t.find(function)`"]
    D --> E["`reconstruct_forward(blocks)`"]
    
    E --> F{"`Loop detected?`"}
    F -->|Yes| G["`loop_reconstructor_t.run()`"]
    F -->|No| H{"`Conditional detected?`"}
    
    G --> I["`Generate while_t/do_while_t`"]
    I --> J["`Add break_t/continue_t`"]
    
    H -->|Yes| K["`conditional_reconstructor_t.run()`"]
    H -->|No| L["`assembler_t.build_container()`"]
    
    K --> M["`Generate if_t statements`"]
    L --> N["`Sequential block assembly`"]
    
    J --> O["`expand_branches()`"]
    M --> O
    N --> O
    
    O --> P["`Structured code output`"]
```

Sources: [src/filters/controlflow.py:614-617](), [src/filters/controlflow.py:619-650]()

## Loop Detection and Reconstruction

### Loop Detection Algorithm

The `loop_t` class implements a sophisticated loop detection algorithm that identifies back-edges in the control flow graph to discover loop structures:

```mermaid
graph TD
    subgraph "Loop Detection Process"
        A["`loop_t.visit() - DFS traversal`"]
        B["`Detect back-edges in CFG`"]
        C["`Identify loop blocks`"]
        D["`Find loop entries and exits`"]
        E["`Determine condition block`"]
    end
    
    subgraph "Loop Classification"
        F["`while_t - condition at start`"]
        G["`do_while_t - condition at end`"]
        H["`Complex loops with breaks`"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    E --> H
```

Sources: [src/filters/controlflow.py:78-114](), [src/filters/controlflow.py:12-77]()

The loop detection process uses a depth-first search with context tracking to identify when the control flow returns to a previously visited block, indicating a loop structure. Key methods include:

- `find_entries()`: Identifies blocks that lead into the loop from outside
- `find_exits()`: Identifies blocks that the loop can exit to
- `find_condition()`: Determines which block contains the loop condition
- `attach_breaks()`: Identifies blocks that should be treated as break statements

### Loop Reconstruction Types

The `loop_reconstructor_t` class handles different types of loop reconstruction based on the detected pattern:

| Loop Type | Condition Location | Reconstruction Method |
|-----------|-------------------|----------------------|
| `while_t` | At loop start | `reconstruct_while_loop()` |
| `do_while_t` | At loop end | `reconstruct_do_while_loop()` |
| Complex | Multiple exits | Custom break/continue insertion |

Sources: [src/filters/controlflow.py:308-469]()

### While Loop Reconstruction

```mermaid
flowchart TD
    A["`loop.condition_block == loop.start`"] --> B["`Extract condition expression`"]
    B --> C["`Remove original branch_t`"]
    C --> D["`wrap_loop() with while_t`"]
    D --> E["`Add goto_t to exit`"]
    E --> F["`cleanup_loop() - add breaks/continues`"]
```

Sources: [src/filters/controlflow.py:424-454]()

### Do-While Loop Reconstruction

```mermaid
flowchart TD
    A["`is_do_while_loop() check`"] --> B["`Remove condition branch_t`"]
    B --> C["`reconstruct_forward() loop blocks`"]
    C --> D["`wrap_loop() with do_while_t`"]
    D --> E["`cleanup_loop() - add breaks/continues`"]
```

Sources: [src/filters/controlflow.py:401-422](), [src/filters/controlflow.py:316-322]()

## Conditional Detection and Reconstruction

### Conditional Pattern Detection

The `conditional_t` class identifies if-else patterns by detecting control flow divergence and convergence:

```mermaid
graph TD
    subgraph "Conditional Detection"
        A["`conditional_t.visit() - traverse CFG`"]
        B["`Track execution paths`"]
        C["`Detect path convergence`"]
        D["`conditional_t.diff() - analyze paths`"]
    end
    
    subgraph "Conditional Structure"
        E["`top - branch block`"]
        F["`left - true path blocks`"]
        G["`right - false path blocks`"]
        H["`bottom - convergence block`"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources: [src/filters/controlflow.py:144-175](), [src/filters/controlflow.py:116-142]()

### Conditional Merging

Before reconstruction, the system attempts to merge adjacent conditional statements that can be combined into boolean expressions:

```mermaid
flowchart TD
    A["`conditional_t.merge_conditions()`"] --> B["`Find adjacent branch blocks`"]
    B --> C["`Check for common destinations`"]
    C --> D{"`Can combine?`"}
    D -->|Yes| E["`combine_branch_blocks()`"]
    D -->|No| F["`Keep separate`"]
    E --> G["`Create b_and_t or b_or_t`"]
    G --> H["`Update branch destinations`"]
```

Sources: [src/filters/controlflow.py:249-258](), [src/filters/controlflow.py:194-247]()

### If-Else Reconstruction

The `conditional_reconstructor_t` transforms detected conditional patterns into structured if-else statements:

```mermaid
flowchart TD
    A["`conditional_reconstructor_t.run()`"] --> B["`Reconstruct left/right paths`"]
    B --> C["`Extract conditional expression`"]
    C --> D["`Build then_ctn container`"]
    D --> E["`Build else_ctn container`"]
    E --> F["`Create if_t statement`"]
    F --> G["`Remove redundant gotos`"]
```

Sources: [src/filters/controlflow.py:490-534]()

## Code Assembly and Integration

### Block Assembly Process

The `assembler_t` class handles the sequential assembly of basic blocks into coherent container structures:

```mermaid
graph TD
    subgraph "Assembly Process"
        A["`assembler_t.build_container()`"]
        B["`assemble_connected() - merge blocks`"]
        C["`connect_next() - handle jumps`"]
        D["`Remove consumed blocks`"]
    end
    
    subgraph "Connection Types"
        E["`goto_t - direct jumps`"]
        F["`branch_t - conditional jumps`"]
        G["`Fall-through connections`"]
    end
    
    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    C --> G
```

Sources: [src/filters/controlflow.py:536-598]()

### Integration with Pipeline

Control flow reconstruction integrates with the broader decompilation pipeline through the main `run()` function:

```mermaid
flowchart LR
    A["`Basic blocks with jumps`"] --> B["`controlflow_t(function)`"]
    B --> C["`Loop detection`"]
    B --> D["`Conditional detection`"]
    C --> E["`reconstruct()`"]
    D --> E
    E --> F["`expand_branches()`"]
    F --> G["`Structured code with loops/ifs`"]
```

Sources: [src/filters/controlflow.py:656-662]()

## Example Transformations

The test suite demonstrates various transformation patterns:

### Simple While Loop
Input: Basic blocks with conditional jump back to start
Output: `while_t` with condition and break statements

### Do-While Loop  
Input: Loop body followed by condition block at end
Output: `do_while_t` with condition at end

### Nested Loops
Input: Multiple back-edge patterns
Output: Nested `while_t` structures with proper scoping

### Complex Control Flow
Input: Loops with multiple exits and continues
Output: Structured loops with `break_t` and `continue_t` statements

Sources: [tests/unit/test_loops.py:19-379]()

The control flow reconstruction system successfully transforms low-level jump-based control flow into readable, structured programming constructs that closely resemble the original source code patterns, making the decompiled output significantly more understandable.

---

# Page: Code Optimization

# Code Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/objdump-decompiler.py](src/objdump-decompiler.py)
- [src/propagator.py](src/propagator.py)
- [src/pruner.py](src/pruner.py)
- [src/renamer.py](src/renamer.py)
- [tests/unit/test_args.py](tests/unit/test_args.py)
- [tests/unit/test_fib.py](tests/unit/test_fib.py)

</details>



## Purpose and Scope

This document covers the code optimization subsystem within the decompiler, which consists of three main categories of optimization passes: propagation, pruning, and renaming. These transformations operate on the intermediate representation after SSA form conversion to simplify and clean up the decompiled code, making it more readable and closer to the original high-level source.

For information about the broader decompilation pipeline that orchestrates these optimizations, see [Decompilation Pipeline](#2.1). For details about SSA transformation that precedes these optimizations, see [SSA Transformation](#3.1).

## Optimization Pipeline Overview

The code optimization system implements a three-phase approach to cleaning up decompiled code:

```mermaid
flowchart TD
    A["SSA Form IR"] --> B["propagator_t"]
    B --> C["pruner_t"] 
    C --> D["renamer_t"]
    D --> E["Optimized IR"]
    
    subgraph "Propagation Phase"
        B --> B1["phi_propagator_t"]
        B --> B2["stack_propagator_t"]
        B --> B3["registers_propagator_t"] 
        B --> B4["call_arguments_propagator_t"]
    end
    
    subgraph "Pruning Phase"
        C --> C1["unused_registers_pruner_t"]
        C --> C2["restored_locations_pruner_t"]
        C --> C3["unused_call_returns_pruner_t"]
        C --> C4["unused_stack_locations_pruner_t"]
    end
    
    subgraph "Renaming Phase"
        D --> D1["arguments_renamer_t"]
        D --> D2["stack_variables_renamer_t"]
        D --> D3["register_arguments_renamer_t"]
        D --> D4["stack_arguments_renamer_t"]
    end
```

**Sources:** [src/propagator.py:1-100](), [src/pruner.py:1-90](), [src/renamer.py:1-176]()

## Propagation Passes

Propagation passes eliminate redundant assignments by replacing variable uses with their definitions where semantically safe. The base `propagator_t` class provides the core propagation algorithm.

### Base Propagation Algorithm

The `propagator_t` class implements a worklist-based propagation algorithm:

```mermaid
flowchart TD
    A["propagate()"] --> B["propagate_single()"]
    B --> C["Find assignments"]
    C --> D["For each use of assignment target"]
    D --> E["replace_with()"]
    E --> F{"Can replace?"}
    F -->|Yes| G["replace()"]
    F -->|No| H["Skip"]
    G --> I["Simplify expressions"]
    H --> J["Next use"]
    I --> J
    J --> K{"More uses?"}
    K -->|Yes| D
    K -->|No| L{"More assignments?"}
    L -->|Yes| C
    L -->|No| M{"Changes made?"}
    M -->|Yes| B
    M -->|No| N["Done"]
```

The core propagation method iterates until no more changes can be made, calling `propagate_single()` which identifies assignments and attempts to replace uses of the assigned variable with the assigned value.

**Sources:** [src/propagator.py:25-46]()

### Specialized Propagators

#### Phi Function Propagation

The `phi_propagator_t` handles SSA phi functions that alias to a single location:

```mermaid
classDiagram
    class phi_propagator_t {
        +replace_with(defn, value, use)
        +replace(defn, value, use)
    }
    
    class propagator_t {
        +propagate()
        +propagate_single()
        +is_assignment(stmt)
        +replace(defn, value, use)
    }
    
    phi_propagator_t --|> propagator_t
```

This propagator specifically targets phi functions with only one operand, effectively removing redundant phi nodes from the SSA representation.

**Sources:** [src/propagator.py:48-73]()

#### Stack and Register Propagation

The `stack_propagator_t` and `registers_propagator_t` classes handle propagation of stack locations and register values respectively. The stack propagator only propagates expressions that involve stack registers or stack variables, while the register propagator focuses on register-to-register assignments.

**Sources:** [src/propagator.py:75-93](), [src/propagator.py:89-92]()

## Pruning Passes

Pruning passes remove dead code and unused assignments. Each pruner inherits from the base `pruner_t` class and implements specific criteria for what constitutes removable code.

### Pruning Architecture

```mermaid
classDiagram
    class pruner_t {
        +function: function_t
        +dec: decompiler_t
        +is_prunable(stmt) bool
        +remove(stmt)
        +prune()
    }
    
    class unused_registers_pruner_t {
        +is_prunable(stmt) bool
    }
    
    class restored_locations_pruner_t {
        +is_prunable(stmt) bool
    }
    
    class unused_call_returns_pruner_t {
        +is_prunable(stmt) bool
        +remove(stmt)
    }
    
    class unused_stack_locations_pruner_t {
        +is_prunable(stmt) bool
    }
    
    pruner_t <|-- unused_registers_pruner_t
    pruner_t <|-- restored_locations_pruner_t
    pruner_t <|-- unused_call_returns_pruner_t
    pruner_t <|-- unused_stack_locations_pruner_t
```

### Pruning Criteria

Each pruner implements different criteria for identifying dead code:

| Pruner Class | Pruning Criteria |
|--------------|------------------|
| `unused_registers_pruner_t` | Register assignments with no uses and non-call right-hand sides |
| `restored_locations_pruner_t` | Assignments to restored locations with no subsequent uses |
| `unused_call_returns_pruner_t` | Function call results that are never used |
| `unused_stack_locations_pruner_t` | Stack variable assignments with no uses |

The pruning algorithm runs iteratively until no more statements can be removed, ensuring all transitive dead code is eliminated.

**Sources:** [src/pruner.py:19-29](), [src/pruner.py:31-89]()

## Renaming Passes

Renaming passes replace low-level location references (registers, stack offsets) with high-level names (arguments, local variables). The renaming system uses a visitor pattern to traverse the IR and selectively rename expressions.

### Renaming Class Hierarchy

```mermaid
classDiagram
    class renamer_t {
        +function: function_t
        +should_rename(expr) bool
        +rename_with(expr) expr_t
        +rename()
    }
    
    class arguments_renamer_t {
        +dec: decompiler_t
        +ssa_tagger: ssa_tagger_t
        +argn: int
        +argument_locations: dict
        +is_restored(expr) bool
        +rename_with(expr) expr_t
    }
    
    class register_arguments_renamer_t {
        +should_rename(expr) bool
    }
    
    class stack_arguments_renamer_t {
        +should_rename(expr) bool
    }
    
    class stack_variables_renamer_t {
        +varn: int
        +stack_locations: dict
        +should_rename(expr) bool
        +find_stack_location(op) int
        +rename_with(op) expr_t
    }
    
    renamer_t <|-- arguments_renamer_t
    arguments_renamer_t <|-- register_arguments_renamer_t
    arguments_renamer_t <|-- stack_arguments_renamer_t
    renamer_t <|-- stack_variables_renamer_t
```

### Argument Identification

The argument renamers identify function parameters by analyzing uninitialized locations. Register arguments are detected through uninitialized register references, while stack arguments are identified through uninitialized stack dereferences at positive offsets from the stack pointer.

**Sources:** [src/renamer.py:30-87](), [src/renamer.py:88-111]()

### Variable Naming

The `stack_variables_renamer_t` creates local variable names for stack locations by:

1. Identifying stack references (esp-relative addresses)
2. Mapping stack offsets to variable indices
3. Generating names in the format `s{n}` where n is the variable index

**Sources:** [src/renamer.py:113-176]()

## Integration with Decompilation Pipeline

The optimization passes are integrated into specific steps of the decompilation pipeline:

```mermaid
flowchart LR
    A["step_stack_propagated"] --> B["step_ssa_form_derefs"]
    B --> C["step_calls"]
    C --> D["step_arguments_renamed"]
    D --> E["step_registers_pruned"]
    E --> F["step_stack_renamed"]
    F --> G["step_stack_pruned"]
    G --> H["step_propagated"]
    H --> I["step_locals_renamed"]
    
    A -.-> A1["stack_propagator_t"]
    D -.-> D1["arguments_renamer_t"]
    E -.-> E1["unused_registers_pruner_t"]
    F -.-> F1["stack_variables_renamer_t"]
    G -.-> G1["unused_stack_locations_pruner_t"]
    H -.-> H1["propagator_t"]
    I -.-> I1["stack_variables_renamer_t"]
```

Each optimization step is triggered at the appropriate point in the pipeline to maximize effectiveness. For example, argument renaming occurs early to establish parameter names, while final propagation happens after all other transformations to clean up any remaining redundancies.

**Sources:** [tests/unit/test_args.py:18-23](), [src/objdump-decompiler.py:47-49]()

---

# Page: Backend Systems

# Backend Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/filters/simplify_expressions.py](src/filters/simplify_expressions.py)
- [src/host/capstone/dis/intel.py](src/host/capstone/dis/intel.py)
- [src/host/dis.py](src/host/dis.py)
- [src/host/ida/dis/__init__.py](src/host/ida/dis/__init__.py)
- [src/host/ida/dis/intel.py](src/host/ida/dis/intel.py)
- [src/host/ida/ui/browser.py](src/host/ida/ui/browser.py)
- [src/ir/intel.py](src/ir/intel.py)
- [tests/common/disassembler.py](tests/common/disassembler.py)
- [tests/common/ply/ir_parser.py](tests/common/ply/ir_parser.py)
- [tests/data/fib-x86-objdump](tests/data/fib-x86-objdump)
- [tests/unit/test_capstone.py](tests/unit/test_capstone.py)
- [tests/unit/test_prune.py](tests/unit/test_prune.py)

</details>



This document covers the disassembler backend architecture, host environment integration, and platform-specific functionality that enables the decompiler to work with different input sources and target architectures. For information about the intermediate representation generation and instruction semantics, see [Intel Architecture Support](#4.2). For calling convention analysis, see [Calling Convention Analysis](#4.3).

## Overview

The backend systems provide a modular architecture for integrating with different disassembly frameworks and host environments. The system supports multiple input sources including IDA Pro databases, Capstone disassembly engine, and text-based IR for testing, while maintaining a unified interface for the core decompilation pipeline.

**Backend Architecture**
```mermaid
graph TB
    subgraph "Host Discovery"
        A1[available_disassemblers] --> A2[Backend Registration]
        A2 --> A3[Factory Creation]
    end
    
    subgraph "IDA Pro Backend"
        B1[ida.dis.create] --> B2[intel.disassembler]
        B2 --> B3[IDA API Integration]
        B3 --> B4[idaapi.DecodeInstruction]
    end
    
    subgraph "Capstone Backend" 
        C1[capstone.dis.create] --> C2[intel.disassembler]
        C2 --> C3[Capstone API Integration]
        C3 --> C4[md.disasm]
    end
    
    subgraph "Test Backend"
        D1[parser_disassembler] --> D2[ir_parser.parse]
        D2 --> D3[Text-based IR]
    end
    
    subgraph "Architecture Layer"
        E1[ir_intel_x86] --> E2[ir_intel]
        E3[ir_intel_x64] --> E2
        E2 --> E4[Instruction Semantics]
    end
    
    A3 --> B1
    A3 --> C1
    B2 --> E1
    C2 --> E1
    C2 --> E3
    D1 --> E2
    
    E4 --> F1[decompiler_t]
```

Sources: [src/host/dis.py:1-33](), [src/host/ida/dis/__init__.py:8-43](), [src/host/capstone/dis/intel.py:8-118](), [tests/common/disassembler.py:31-163]()

## Backend Discovery and Registration

The backend system uses automatic discovery to detect available disassembly frameworks at runtime. The registry attempts to import each backend module and registers successfully loaded backends in the `available_disassemblers` dictionary.

| Backend | Module | Requirements |
|---------|---------|-------------|
| IDA Pro | `ida.dis` | IDA Python environment |
| Capstone | `capstone.dis` | Capstone Python bindings |
| Parser | `tests.common.disassembler` | Test environment only |

**Backend Discovery Process**
```mermaid
flowchart TD
    A[Module Import] --> B{IDA Available?}
    B -->|Yes| C[Register ida backend]
    B -->|No| D{Capstone Available?}
    C --> D
    D -->|Yes| E[Register capstone backend]
    D -->|No| F[No backend warning]
    E --> G[available_disassemblers dict]
    F --> H[System unusable]
    
    subgraph "Backend Factories"
        I[ida.dis.create]
        J[capstone.dis.create] 
        K[parser_disassembler]
    end
    
    G --> I
    G --> J
    G --> K
```

The discovery mechanism in [src/host/dis.py:5-32]() uses exception handling to gracefully detect missing dependencies:

```python
try:
    import idaapi
    import ida.dis
    available_disassemblers['ida'] = ida.dis
except ImportError:
    pass

try:
    import capstone
    from .capstone import dis
    available_disassemblers['capstone'] = dis
except ImportError:
    pass
```

Sources: [src/host/dis.py:1-33]()

## Multiple Inheritance Architecture

Each backend combines host-specific functionality with architecture-specific IR generation through multiple inheritance. The pattern allows separation of concerns between instruction access (host) and instruction semantics (architecture).

**Class Hierarchy**
```mermaid
classDiagram
    class ir_intel {
        +address_size: int
        +stackreg: regloc_t
        +resultreg: regloc_t
        +generate_statements(ea)
        +evaluate_flags(expr, flags)
    }
    
    class ir_intel_x86 {
        +address_size: 32
        +get_register_size(which)
    }
    
    class ir_intel_x64 {
        +address_size: 64
        +get_register_size(which)
    }
    
    class ida_disassembler {
        +get_operand_expression(ea, n)
        +get_mnemonic(ea)
        +get_instruction_size(ea)
    }
    
    class capstone_disassembler {
        +instructions: dict
        +add_name(ea, name)
        +add_string(ea, string)
    }
    
    class combined_disassembler {
        <<Multiple Inheritance>>
    }
    
    ir_intel <|-- ir_intel_x86
    ir_intel <|-- ir_intel_x64
    ida_disassembler <|-- combined_disassembler
    ir_intel_x86 <|-- combined_disassembler
    capstone_disassembler <|-- combined_disassembler
    ir_intel_x64 <|-- combined_disassembler
```

The factory pattern in [src/host/ida/dis/__init__.py:33-42]() creates the combined class:

```python
class disassembler(dis_cls, ir_cls):
    def __init__(self, ir_id):
        self.ir_id = ir_id
        dis_cls.__init__(self)
        ir_cls.__init__(self)
```

Sources: [src/host/ida/dis/__init__.py:23-43](), [src/ir/intel.py:79-142]()

## Host Environment Integration

### IDA Pro Backend

The IDA Pro backend provides deep integration with IDA's analysis capabilities, leveraging existing function boundaries, operand analysis, and symbol information.

**IDA Integration Components**
```mermaid
graph TB
    subgraph "IDA APIs"
        A1[idautils.DecodeInstruction] --> A2[Operand Analysis]
        A3[idc.GetMnem] --> A4[Mnemonic Access]
        A5[idc.Name] --> A6[Symbol Resolution]
        A7[idaapi.get_func] --> A8[Function Boundaries]
    end
    
    subgraph "IDA Disassembler"
        B1[get_operand_expression] --> B2[Operand Type Mapping]
        B3[get_call_expression] --> B4[Function Call Analysis]
        B5[get_instruction_size] --> B6[Size Calculation]
    end
    
    subgraph "Operand Types"
        C1[o_reg - Register]
        C2[o_mem - Memory Reference]
        C3[o_phrase - Base+Index]
        C4[o_displ - Base+Index+Disp]
        C5[o_imm - Immediate]
        C6[o_near - Address]
    end
    
    A2 --> B2
    A4 --> B1
    A6 --> B4
    A8 --> B5
    
    B2 --> C1
    B2 --> C2
    B2 --> C3
    B2 --> C4
    B2 --> C5
    B2 --> C6
```

The IDA backend in [src/host/ida/dis/intel.py:101-148]() handles complex addressing modes using IDA's operand analysis:

```python
if op.type == idaapi.o_displ:
    addr = self.as_signed(op.addr)
    expr = regloc_t(op.reg, self.get_register_size(op.reg), name=self.get_regname(op.reg))
    expr = add_t(expr, value_t(addr, self.address_size))
    expr = deref_t(expr, self.get_operand_size(op))
```

Sources: [src/host/ida/dis/intel.py:1-198]()

### Capstone Backend

The Capstone backend provides standalone disassembly without requiring IDA Pro, making the decompiler usable in automated environments and custom toolchains.

**Capstone Integration Flow**
```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant D as "capstone_disassembler"
    participant CS as "Capstone Engine"
    participant IR as "IR Generator"
    
    C->>D: create(md, code, ea)
    D->>CS: md.disasm(code, ea)
    CS->>D: instruction objects
    D->>D: build instruction cache
    
    C->>D: get_operand_expression(ea, n)
    D->>D: lookup cached instruction
    D->>IR: convert operand types
    IR->>D: expression tree
    D->>C: expr_t object
```

The Capstone backend maintains a pre-computed instruction cache in [src/host/capstone/dis/intel.py:14]():

```python
self.instructions = {i.address: i for i in self.md.disasm(self.code, self.ea)}
```

And provides extensibility for custom symbol resolution [src/host/capstone/dis/intel.py:17-23]():

```python
def add_name(self, ea, name):
    self.names[ea] = name

def add_string(self, ea, string):
    self.strings[ea] = string
```

Sources: [src/host/capstone/dis/intel.py:1-118](), [README.md:51-70]()

### Test Backend

The test backend enables unit testing by parsing text-based IR expressions instead of binary instructions, allowing precise control over test scenarios.

**Test Backend Architecture**
```mermaid
graph LR
    subgraph "Input Text"
        A1["100: a = 1;<br/>101: if (a > 0) goto 200;<br/>200: return a;"]
    end
    
    subgraph "Parser Components"
        B1[ir_lexer] --> B2[ir_parser]
        B2 --> B3[AST Generation]
    end
    
    subgraph "Test Disassembler"
        C1[parser_disassembler] --> C2[Line to EA Mapping]
        C2 --> C3[Statement Generation]
        C3 --> C4[Branch Analysis]
    end
    
    A1 --> B1
    B3 --> C1
    C4 --> D1[decompiler_t]
```

The test backend in [tests/common/disassembler.py:98-114]() converts parsed statements to the expected backend interface:

```python
def generate_statements(self, ea):
    stmt = self.__stmt(ea)
    if type(stmt) == ir_parser.conditional_goto_t:
        true = value_t(self.__lineno_to_ea(stmt.loc), 32)
        false = value_t(self.next_instruction_ea(ea), 32)
        cond = stmt.cond
        yield branch_t(ea, cond, true, false)
```

Sources: [tests/common/disassembler.py:1-163](), [tests/common/ply/ir_parser.py:1-268]()

## Backend Interface Contracts

All backends must implement a common interface that provides the core decompilation pipeline with instruction access, operand analysis, and control flow information.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `get_operand_expression(ea, n)` | Convert operand to expression tree | `expr_t` |
| `get_mnemonic(ea)` | Get instruction mnemonic | `str` |
| `get_instruction_size(ea)` | Get instruction byte length | `int` |
| `has_jump(ea)` | Check if instruction is jump | `bool` |
| `jump_branches(ea)` | Get jump destinations | `generator[expr_t]` |
| `is_return(ea)` | Check if instruction returns | `bool` |
| `get_call_expression(ea)` | Convert call to expression | `(expr_t, list)` |

**Backend Interface Contract**
```mermaid
classDiagram
    class Backend_Interface {
        <<interface>>
        +get_operand_expression(ea, n) expr_t
        +get_mnemonic(ea) str
        +get_instruction_size(ea) int
        +has_jump(ea) bool
        +jump_branches(ea) generator
        +is_return(ea) bool
        +get_call_expression(ea) tuple
        +get_function_items(ea) list
        +get_ea_name(ea) str
        +get_string(ea) str
    }
    
    class IDA_Backend {
        +registers_32: list
        +registers_64: list
        +get_operand_size(op) int
        +has_sib_byte(op) bool
        +get_sib_scale(op) int
    }
    
    class Capstone_Backend {
        +instructions: dict
        +names: dict
        +strings: dict
        +__reg_index(which) int
    }
    
    class Parser_Backend {
        +tree: list
        +__lineno_to_ea(lineno) int
        +__ea_to_lineno(ea) int
        +__stmt(ea) object
    }
    
    Backend_Interface <|.. IDA_Backend
    Backend_Interface <|.. Capstone_Backend  
    Backend_Interface <|.. Parser_Backend
```

The interface ensures that architectural IR generators can work with any backend implementation, enabling the modular design.

Sources: [src/host/ida/dis/intel.py:26-198](), [src/host/capstone/dis/intel.py:25-118](), [tests/common/disassembler.py:71-163]()

---

# Page: Disassembler Backends

# Disassembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/host/dis.py](src/host/dis.py)
- [src/host/ida/dis/__init__.py](src/host/ida/dis/__init__.py)
- [src/host/ida/dis/intel.py](src/host/ida/dis/intel.py)
- [src/host/ida/ui/browser.py](src/host/ida/ui/browser.py)
- [tests/unit/test_capstone.py](tests/unit/test_capstone.py)
- [tests/unit/test_prune.py](tests/unit/test_prune.py)

</details>



This document covers the disassembler backend system that provides an abstraction layer between different disassembly engines and the core decompiler pipeline. The backend system allows the decompiler to work with multiple disassembly frameworks including IDA Pro and Capstone, while presenting a unified interface to the decompilation engine.

For information about the IR generation specific to Intel architectures, see [Intel Architecture Support](#4.2). For details about the core decompilation pipeline that consumes backend output, see [Decompilation Pipeline](#2.1).

## Backend Architecture Overview

The disassembler backend system implements a plugin-like architecture where different disassembly engines can be dynamically discovered and instantiated based on availability and requirements.

### Backend Discovery System

```mermaid
graph TB
    subgraph "Backend Discovery"
        A[available_disassemblers] --> B["ida backend"]
        A --> C["capstone backend"]
        A --> D["parser backend"]
    end
    
    subgraph "Backend Registration"
        E[host.dis] --> F["ImportError handling"]
        F --> G["Backend module import"]
        G --> H["Registration in available_disassemblers"]
    end
    
    subgraph "Backend Factory"
        I[disassembler_for_arch] --> J["Architecture detection"]
        J --> K["IR class selection"]
        K --> L["Backend class selection"]
        L --> M["Combined disassembler instance"]
    end
    
    E --> A
    A --> I
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:2px
    style M fill:#e1f5fe,stroke:#333,stroke-width:2px
```

The backend discovery system works through dynamic import detection in the `host.dis` module, which attempts to import each backend and registers successful imports in the `available_disassemblers` dictionary.

Sources: [src/host/dis.py:1-33]()

### Backend Interface Hierarchy

```mermaid
classDiagram
    class dis_cls {
        +get_stack_register()
        +get_result_register() 
        +get_ea_name(ea)
        +get_string(ea)
        +get_mnemonic(ea)
        +get_operand_expression(ea, n)
        +get_call_expression(ea)
    }
    
    class ir_cls {
        +address_size: int
        +generate_statements(ea)
        +evaluate_flags(expr, flags)
    }
    
    class combined_disassembler {
        +ir_id: int
        +__init__(ir_id)
    }
    
    class ida_intel_disassembler {
        +registers_32: list
        +registers_64: list
        +get_operand_size(op)
        +has_sib_byte(op)
        +get_sib_scale(op)
    }
    
    class capstone_disassembler {
        +md: Cs
        +code: bytes
        +base_address: int
        +add_string(addr, string)
        +add_name(addr, name)
    }
    
    dis_cls <|-- ida_intel_disassembler
    dis_cls <|-- capstone_disassembler
    ir_cls <|-- combined_disassembler
    dis_cls <|-- combined_disassembler
    combined_disassembler <|-- ida_intel_disassembler
    combined_disassembler <|-- capstone_disassembler
```

The backend interface follows a multiple inheritance pattern where the host-specific disassembler class (`dis_cls`) is combined with an architecture-specific IR generator class (`ir_cls`) to create a complete disassembler instance.

Sources: [src/host/ida/dis/__init__.py:33-42]()

## Backend Registration and Discovery

The backend registration system uses a try-catch pattern to dynamically discover available disassembly frameworks and register them in the global `available_disassemblers` dictionary.

### Dynamic Backend Loading

| Backend | Module | Registration Key | Import Dependency |
|---------|--------|------------------|-------------------|
| IDA Pro | `ida.dis` | `'ida'` | `idaapi` |
| Capstone | `capstone.dis` | `'capstone'` | `capstone` |

The registration process attempts to import each backend module and catches `ImportError` exceptions for unavailable dependencies:

```python
# From src/host/dis.py
try:
  import idaapi # try importing ida's main module.
  import ida.dis
  print 'Using IDA backend.'
  available_disassemblers['ida'] = ida.dis
except ImportError as e:
  pass

try:
  import capstone # try importing capstone.
  from .capstone import dis
  print 'Using Capstone backend.'
  available_disassemblers['capstone'] = dis
except ImportError as e:
  print repr(e)
  pass
```

Sources: [src/host/dis.py:5-32]()

### Architecture-Specific Backend Creation

The `disassembler_for_arch` function maps file type information to the appropriate IR generator and disassembler classes:

```mermaid
flowchart TD
    A["idaapi.get_file_type_name()"] --> B{"Architecture Detection"}
    B -->|"'386' in arch_name"| C["IR_INTEL_x86, ir_intel_x86, intel.disassembler"]
    B -->|"'x86-64' in arch_name"| D["IR_INTEL_x64, ir_intel_x64, intel.disassembler"]
    B -->|"Unknown"| E["RuntimeError"]
    
    C --> F["create() factory function"]
    D --> F
    F --> G["Combined disassembler instance"]
    
    style G fill:#e8f5e8,stroke:#333,stroke-width:2px
```

Sources: [src/host/ida/dis/__init__.py:8-22]()

## IDA Pro Backend Implementation

The IDA Pro backend leverages IDA's built-in disassembly and analysis capabilities to provide rich information about instructions, operands, and function metadata.

### Core IDA Backend Components

The IDA backend consists of several key components:

- **Register Management**: Mapping between IDA register indices and symbolic names
- **Operand Expression Generation**: Converting IDA operand structures to decompiler expressions  
- **Function Analysis Integration**: Leveraging IDA's function analysis for call detection
- **String and Symbol Resolution**: Using IDA's database for named locations and strings

```mermaid
graph TB
    subgraph "IDA Backend Core"
        A["intel.disassembler"] --> B["get_operand_expression"]
        A --> C["get_call_expression"]
        A --> D["get_ea_name / get_string"]
        A --> E["registers_32 / registers_64"]
    end
    
    subgraph "IDA API Integration"
        F["idautils.DecodeInstruction"] --> B
        G["idc.Name / idc.GetString"] --> D
        H["idaapi.get_func"] --> I["get_function_start"]
        J["idautils.FuncItems"] --> K["get_function_items"]
    end
    
    subgraph "Expression Generation"
        B --> L["regloc_t"]
        B --> M["deref_t"]
        B --> N["value_t"]
        B --> O["add_t / mul_t"]
    end
    
    F --> A
    G --> A
    H --> A
    J --> A
    
    style A fill:#fff3e0,stroke:#333,stroke-width:2px
```

Sources: [src/host/ida/dis/intel.py:10-198]()

### IDA Operand Expression Translation

The IDA backend translates IDA's operand types into the decompiler's expression system:

| IDA Operand Type | Expression Type | Description |
|------------------|-----------------|-------------|
| `o_reg` | `regloc_t` | General purpose registers |
| `o_mem` | `deref_t(value_t)` | Direct memory references |
| `o_phrase` | `deref_t(regloc_t)` | Register indirect |
| `o_displ` | `deref_t(add_t)` | Base + displacement |
| `o_imm` | `value_t` | Immediate values |
| `o_near` | `value_t` | Near addresses |

The operand translation handles complex addressing modes including SIB (Scale-Index-Base) encoding for x86:

```python
# From get_operand_expression in src/host/ida/dis/intel.py
if self.has_sib_byte(op):
  reg = self.get_sib_scaled_index_reg(op)
  # *(addr+reg*scale)
  expr = deref_t(add_t(value_t(addr), \
    mul_t(regloc_t(reg, self.get_register_size(reg), name=self.get_regname(reg)), \
      value_t(self.get_sib_scale(op), 8))), self.get_operand_size(op))
```

Sources: [src/host/ida/dis/intel.py:101-148]()

## Capstone Backend Implementation

The Capstone backend provides standalone disassembly capabilities without requiring IDA Pro, making the decompiler usable in environments where IDA is not available.

### Capstone Integration Pattern

```mermaid
sequenceDiagram
    participant User
    participant Backend
    participant Capstone
    participant Decompiler
    
    User->>Backend: Create capstone backend
    Backend->>Capstone: Cs(CS_ARCH_X86, CS_MODE_32)
    Backend->>Backend: Store code bytes and base address
    
    User->>Backend: add_string(addr, name)
    User->>Backend: add_name(addr, name) 
    Backend->>Backend: Store symbol information
    
    Decompiler->>Backend: Request instruction analysis
    Backend->>Capstone: Disassemble bytes
    Backend->>Backend: Convert to expression trees
    Backend->>Decompiler: Return expressions
```

The Capstone backend usage pattern from the README demonstrates the typical workflow:

```python
# Create a Capstone object, which will be used as disassembler
md = Cs(CS_ARCH_X86, CS_MODE_32)

# Create the capstone-specific backend
disasm = dis.available_disassemblers['capstone'].create(md, code, 0x1000)

# Enhance with symbol information
disasm.add_string(134514480, "string")
disasm.add_name(3830, "func_3830")
```

Sources: [README.md:14-70]()

## Architecture Integration

The backend system integrates with architecture-specific IR generators to provide complete disassembly and intermediate representation generation capabilities.

### Backend-IR Integration Flow

```mermaid
graph TD
    subgraph "Backend Factory Process"
        A["disassembler_for_arch()"] --> B["Detect architecture"]
        B --> C["Select IR class (ir_intel_x86/x64)"]
        C --> D["Select disassembler class"]
        D --> E["Create combined class"]
        E --> F["Instantiate with ir_id"]
    end
    
    subgraph "Runtime Operation"
        G["Backend instance"] --> H["generate_statements()"]
        H --> I["get_operand_expression()"]
        I --> J["Expression trees"]
        J --> K["Decompiler pipeline"]
    end
    
    F --> G
    
    style E fill:#e3f2fd,stroke:#333,stroke-width:2px
    style J fill:#f3e5f5,stroke:#333,stroke-width:2px
```

The integration creates a composite class that inherits from both the host-specific disassembler and the architecture-specific IR generator:

```python
# From src/host/ida/dis/__init__.py
class disassembler(dis_cls, ir_cls): # disassembler (host) class must be left-most.
  def __init__(self, ir_id):
    self.ir_id = ir_id
    dis_cls.__init__(self)
    ir_cls.__init__(self)
```

This pattern ensures that the resulting instance has both the host integration capabilities (IDA API access, Capstone interface) and the architecture-specific IR generation logic.

Sources: [src/host/ida/dis/__init__.py:33-42]()

## Usage Patterns and Examples

### Backend Selection and Instantiation

The typical backend usage pattern involves:

1. **Discovery**: Check `available_disassemblers` for available backends
2. **Selection**: Choose appropriate backend based on environment
3. **Creation**: Instantiate backend with target-specific parameters
4. **Enhancement**: Add symbol and string information for better output

```mermaid
flowchart LR
    A["available_disassemblers"] --> B{"Backend Available?"}
    B -->|"IDA Pro"| C["ida.dis.create()"]
    B -->|"Capstone"| D["capstone.dis.create(md, code, base)"]
    B -->|"None"| E["RuntimeError"]
    
    C --> F["Enhanced backend instance"]
    D --> G["backend.add_string() / add_name()"]
    G --> F
    
    F --> H["decompiler_t(backend, ea)"]
    
    style F fill:#e8f5e8,stroke:#333,stroke-width:2px
```

### Testing Integration

The test infrastructure demonstrates backend usage patterns:

```python
# From tests/unit/test_capstone.py
@disasm('capstone-x86')
def test_code32(self):
  d = self.decompile_until(input, decompiler.step_ir_form)
  result = self.tokenize(d.function)
```

The `@disasm` decorator pattern suggests a test helper system that automatically configures the appropriate backend for test scenarios.

Sources: [tests/unit/test_capstone.py:22-73](), [README.md:14-36]()

---

# Page: Intel Architecture Support

# Intel Architecture Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/filters/simplify_expressions.py](src/filters/simplify_expressions.py)
- [src/host/capstone/dis/intel.py](src/host/capstone/dis/intel.py)
- [src/ir/intel.py](src/ir/intel.py)
- [tests/common/disassembler.py](tests/common/disassembler.py)
- [tests/common/ply/ir_parser.py](tests/common/ply/ir_parser.py)
- [tests/data/fib-x86-objdump](tests/data/fib-x86-objdump)

</details>



This document covers the Intel x86/x64-specific components of the decompiler system, including instruction translation to intermediate representation (IR), register handling, flag operations, and memory addressing mode support. The Intel architecture support provides the foundation for converting x86/x64 assembly instructions into the decompiler's internal IR format.

For information about disassembler backend integration, see [Disassembler Backends](#4.1). For details on calling convention handling, see [Calling Convention Analysis](#4.3). For the underlying IR expression system, see [Expression and Statement Systems](#2.3).

## Architecture Overview

The Intel architecture support is implemented through a class hierarchy that provides both 32-bit (x86) and 64-bit (x64) instruction translation capabilities. The system handles register mappings, flag operations, memory addressing modes, and instruction-specific IR generation.

### Class Hierarchy

```mermaid
classDiagram
    class ir_base {
        +address_size: int
        +generate_statements(ea)
        +get_mnemonic(ea)
        +get_operand_expression(ea, n)
    }
    
    class ir_intel {
        +stackreg: regloc_t
        +leavereg: regloc_t
        +resultreg: regloc_t
        +eflags_expr: flagloc_t
        +cf: flagloc_t
        +zf: flagloc_t
        +sf: flagloc_t
        +of: flagloc_t
        +generate_statements(ea)
        +evaluate_flags(expr, flags)
        +is_stackreg(reg)
        +is_stackvar(expr)
    }
    
    class ir_intel_x86 {
        +address_size: 32
        +get_register_size(which)
    }
    
    class ir_intel_x64 {
        +address_size: 64
        +get_register_size(which)
    }
    
    ir_base <|-- ir_intel
    ir_intel <|-- ir_intel_x86
    ir_intel <|-- ir_intel_x64
```

Sources: [src/ir/intel.py:79-642]()

## Register Architecture

The Intel architecture support maintains comprehensive register mappings for both x86 and x64 architectures, including register groupings that represent different access modes to the same physical register.

### Register Definitions

The system defines registers with their names, sizes, and types using a `register_t` namedtuple structure:

| Register Type | Size (bits) | Examples |
|---------------|-------------|----------|
| QWORD | 64 | rax, rbx, rcx, rdx, rsi, rdi, rbp, rsp, r8-r15 |
| DWORD | 32 | eax, ebx, ecx, edx, esi, edi, ebp, esp, r8d-r15d |
| WORD | 16 | ax, bx, cx, dx, si, di, bp, sp, r8w-r15w |
| HIBYTE | 8 | ah, bh, ch, dh |
| LOBYTE | 8 | al, bl, cl, dl, sil, dil, bpl, spl, r8b-r15b |

```mermaid
graph TB
    subgraph "Register Groups"
        RAX["rax (64-bit)"]
        EAX["eax (32-bit)"]
        AX["ax (16-bit)"]
        AH["ah (8-bit high)"]
        AL["al (8-bit low)"]
        
        RAX --> EAX
        EAX --> AX
        AX --> AH
        AX --> AL
    end
    
    subgraph "Special Registers"
        STACK["stackreg (rsp/esp)"]
        LEAVE["leavereg (rbp/ebp)"]
        RESULT["resultreg (rax/eax)"]
    end
    
    subgraph "Flag Registers"
        EFLAGS["eflags_expr"]
        CF["cf (carry)"]
        ZF["zf (zero)"]
        SF["sf (sign)"]
        OF["of (overflow)"]
        PF["pf (parity)"]
        AF["af (adjust)"]
    end
```

Sources: [src/ir/intel.py:42-77](), [src/ir/intel.py:87-102]()

### Register Group Management

Register groups define relationships between different access modes of the same physical register, enabling proper SSA form conversion and register aliasing analysis.

Sources: [src/ir/intel.py:60-77]()

## Instruction Translation

The core functionality translates Intel assembly instructions into IR statements through the `generate_statements()` method. This method handles over 30 different instruction types, from simple data movement to complex conditional operations.

### Instruction Categories

```mermaid
flowchart TD
    subgraph "Data Movement"
        MOV["mov, movzx, movsx"]
        PUSH["push"]
        POP["pop"]
        LEA["lea"]
    end
    
    subgraph "Arithmetic"
        ADD_SUB["add, sub"]
        INC_DEC["inc, dec"]
        MUL["imul"]
        NEG["neg"]
    end
    
    subgraph "Logical"
        AND_OR_XOR["and, or, xor"]
        NOT["not"]
        SHIFT["shl, shr, sal, sar"]
    end
    
    subgraph "Control Flow"
        JMP["jmp"]
        CJMP["conditional jumps"]
        CALL["call"]
        RET["ret, retn"]
        LEAVE["leave"]
    end
    
    subgraph "Comparison"
        CMP["cmp"]
        TEST["test"]
    end
    
    subgraph "Conditional"
        CMOV["cmovxx"]
        SET["setxx"]
    end
    
    MOV --> IR_ASSIGN["assign_t"]
    PUSH --> IR_STACK["stack operations"]
    ADD_SUB --> IR_ARITH["arithmetic IR"]
    CMP --> IR_FLAGS["flag evaluation"]
    JMP --> IR_BRANCH["branch_t"]
    CMOV --> IR_TERNARY["ternary_if_t"]
```

Sources: [src/ir/intel.py:242-623]()

### Stack Operations

Stack operations are handled specially to maintain proper stack pointer tracking and enable stack variable analysis:

```mermaid
sequenceDiagram
    participant Inst as "push instruction"
    participant Stack as "stackreg"
    participant Memory as "Memory"
    
    Inst->>Memory: assign_t(deref_t(stackreg), operand)
    Inst->>Stack: assign_t(stackreg, sub_t(stackreg, 4))
    
    Note over Inst,Stack: Stack pointer decremented after store
```

Sources: [src/ir/intel.py:255-265]()

## Flag Handling

The Intel architecture support implements comprehensive EFLAGS handling through special flag registers and evaluation functions.

### Flag Register System

The system maintains individual flag locations for each EFLAGS bit:

| Flag | Purpose | Set When |
|------|---------|----------|
| CF | Carry Flag | High-order bit carry/borrow |
| ZF | Zero Flag | Result equals zero |
| SF | Sign Flag | Result is negative |
| OF | Overflow Flag | Signed overflow occurs |
| PF | Parity Flag | Even number of 1 bits |
| AF | Adjust Flag | BCD arithmetic carry |

```mermaid
graph LR
    subgraph "Flag Evaluation"
        EXPR["expression result"]
        EFLAGS["eflags_expr"]
        
        EXPR --> EFLAGS
        EFLAGS --> CF_EVAL["carry_t(eflags_expr)"]
        EFLAGS --> ZF_EVAL["eq_t(eflags_expr, 0)"]
        EFLAGS --> SF_EVAL["sign_t(eflags_expr)"]
        EFLAGS --> OF_EVAL["overflow_t(eflags_expr)"]
        
        CF_EVAL --> CF_REG["cf register"]
        ZF_EVAL --> ZF_REG["zf register"]
        SF_EVAL --> SF_REG["sf register"]
        OF_EVAL --> OF_REG["of register"]
    end
```

Sources: [src/ir/intel.py:96-102](), [src/ir/intel.py:211-225]()

### Conditional Jump Translation

Conditional jumps are translated using flag register states to create branch conditions:

```mermaid
graph TD
    subgraph "Jump Conditions"
        JZ["jz/je"] --> ZF_CHECK["zf == 1"]
        JNZ["jnz/jne"] --> ZF_CHECK2["zf == 0"]
        JL["jl"] --> SF_NEQ_OF["sf != of"]
        JGE["jge"] --> SF_EQ_OF["sf == of"]
        JB["jb"] --> CF_CHECK["cf == 1"]
        JAE["jae"] --> CF_CHECK2["cf == 0"]
    end
    
    ZF_CHECK --> BRANCH["branch_t(ea, cond, true_dest, false_dest)"]
    ZF_CHECK2 --> BRANCH
    SF_NEQ_OF --> BRANCH
    SF_EQ_OF --> BRANCH
    CF_CHECK --> BRANCH
    CF_CHECK2 --> BRANCH
```

Sources: [src/ir/intel.py:561-619]()

## Memory Addressing

The Intel architecture support handles complex memory addressing modes through expression tree construction in the disassembler backends.

### Addressing Mode Support

Intel addressing modes are translated into expression trees that represent the effective address calculation:

| Mode | Format | IR Translation |
|------|--------|----------------|
| Direct | `[disp]` | `deref_t(value_t(disp))` |
| Register | `[reg]` | `deref_t(regloc_t(reg))` |
| Base+Displacement | `[reg+disp]` | `deref_t(add_t(reg, disp))` |
| Base+Index | `[reg1+reg2]` | `deref_t(add_t(reg1, reg2))` |
| Base+Index*Scale | `[reg1+reg2*scale]` | `deref_t(add_t(reg1, mul_t(reg2, scale)))` |
| Complex | `[base+index*scale+disp]` | `deref_t(add_t(base, add_t(mul_t(index, scale), disp)))` |

Sources: [src/host/capstone/dis/intel.py:68-104]()

### Stack Variable Detection

The system includes specialized functions to identify stack-relative addressing patterns:

```mermaid
graph TD
    EXPR["memory expression"]
    
    EXPR --> IS_STACK{"is_stackvar()?"}
    IS_STACK -->|Yes| STACK_VAR["stack variable access"]
    IS_STACK -->|No| IS_ALIGNED{"is_aligned_stackvar()?"}
    IS_ALIGNED -->|Yes| ALIGNED_VAR["aligned stack access"]
    IS_ALIGNED -->|No| REGULAR["regular memory access"]
    
    STACK_VAR --> PATTERNS["(esp±offset) or (ebp±offset)"]
    ALIGNED_VAR --> ALIGN_PATTERNS["(esp±offset) & alignment"]
```

Sources: [src/ir/intel.py:150-159]()

## Expression Simplification

Intel-specific expression simplification rules are implemented to improve the readability and accuracy of decompiled code, particularly for flag operations and arithmetic expressions.

### Flag Simplification

Complex flag-based expressions are simplified into more readable comparison operations:

```mermaid
graph LR
    subgraph "Flag Simplification Rules"
        CARRY["CARRY(a - b)"] --> LOWER["a < b"]
        NOT_CARRY["!CARRY(a - b)"] --> ABOVE["a > b"]
        SIGN_NEQ_OF["SIGN(a-b) != OVERFLOW(a-b)"] --> LESS["a < b (signed)"]
        SIGN_EQ_OF["SIGN(a-b) == OVERFLOW(a-b)"] --> GREATER["a > b (signed)"]
    end
```

Sources: [src/filters/simplify_expressions.py:16-76]()

### Arithmetic Simplification

Nested arithmetic expressions with constants are simplified:

```mermaid
graph TD
    INPUT["(a + n1) + n2"]
    PROCESS["add_sub simplifier"]
    OUTPUT["a + (n1 + n2)"]
    
    INPUT --> PROCESS
    PROCESS --> OUTPUT
    
    INPUT2["a + 0"]
    PROCESS2["zero elimination"]
    OUTPUT2["a"]
    
    INPUT2 --> PROCESS2
    PROCESS2 --> OUTPUT2
```

Sources: [src/filters/simplify_expressions.py:78-113]()

## Backend Integration

Intel architecture support integrates with multiple disassembler backends to provide instruction analysis and operand extraction capabilities.

### Capstone Integration

The Capstone backend provides detailed instruction analysis for Intel architectures:

```mermaid
graph LR
    subgraph "Capstone Backend"
        INSN["capstone instruction"]
        OPERANDS["operand analysis"]
        
        INSN --> REG_OP["register operand"]
        INSN --> MEM_OP["memory operand"]
        INSN --> IMM_OP["immediate operand"]
        
        REG_OP --> REG_EXPR["regloc_t"]
        MEM_OP --> MEM_EXPR["deref_t(address_expr)"]
        IMM_OP --> VAL_EXPR["value_t"]
    end
    
    subgraph "IR Generation"
        REG_EXPR --> IR_STMT["IR statements"]
        MEM_EXPR --> IR_STMT
        VAL_EXPR --> IR_STMT
    end
```

Sources: [src/host/capstone/dis/intel.py:60-111]()

### Parser Backend Integration

The system also supports test scenarios through a parser-based disassembler that accepts IR expressions directly:

Sources: [tests/common/disassembler.py:31-163]()

---

# Page: Calling Convention Analysis

# Calling Convention Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/callconv.py](src/callconv.py)
- [tests/data/conditionals-x64-objdump](tests/data/conditionals-x64-objdump)
- [tests/unit/test_conditionals.py](tests/unit/test_conditionals.py)

</details>



## Purpose and Scope

The calling convention analysis system identifies and processes function arguments according to platform-specific calling conventions. This system bridges the gap between raw function calls detected in assembly code and the higher-level parameter passing semantics required for generating readable decompiled code.

The system operates during the decompilation pipeline to identify which registers and stack locations represent function arguments at call sites. For broader decompilation pipeline information, see [Decompilation Pipeline](#2.1). For Intel-specific instruction handling, see [Intel Architecture Support](#4.2).

## Architecture Overview

The calling convention system is built around a registry pattern with pluggable convention implementations. Each convention knows how to identify arguments based on its specific rules.

### Convention Registry System

```mermaid
graph TB
    subgraph "Registry Infrastructure"
        A["__conventions__ dict"]
        B["add_calling_convention decorator"]
    end
    
    subgraph "Base Classes"
        C["convention_t"]
        D["call_iterator_t"]
    end
    
    subgraph "Concrete Implementations"
        E["live_locations"]
        F["systemv_x64_abi_t"]
        G["cdecl"]
    end
    
    subgraph "SSA Integration"
        H["ssa_contextual_iterator_t"]
        I["ssa_tagger_t"]
    end
    
    B --> A
    E --> C
    F --> C
    G --> E
    D --> H
    F --> I
    
    A --> E
    A --> F
    A --> G
```

Sources: [src/callconv.py:10-14](), [src/callconv.py:50-54](), [src/callconv.py:16-19]()

## Call Detection System

The `call_iterator_t` class provides the foundation for locating function calls within the SSA form representation. It extends the SSA contextual iterator to traverse the function and identify call sites along with their SSA contexts.

### Call Iterator Architecture

```mermaid
graph TD
    subgraph "Call Detection Pipeline"
        A["call_iterator_t.__init__"]
        B["ssa_contextual_iterator_t.traverse"]
        C["call_iterator_t.statement"]
        D["is_call check"]
        E["copy_recursive_context"]
        F["contexts list"]
    end
    
    subgraph "SSA Context Management"
        G["ssa_context_t"]
        H["defined locations"]
        I["parent contexts"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    G --> H
    H --> I
    E --> I
```

The iterator identifies calls by detecting `assign_t` expressions where the right operand is a `call_t`. For each call found, it captures the complete SSA context including all definitions that reach that program point.

Sources: [src/callconv.py:16-48](), [src/callconv.py:26-27](), [src/callconv.py:38-42]()

## Calling Convention Implementations

### Live Locations Convention

The `live_locations` class implements a generic approach that identifies arguments by finding live stack locations and registers at call sites. This serves as the base for more specific conventions.

```mermaid
graph LR
    subgraph "live_locations Processing"
        A["process_live_stack_locations"]
        B["process_live_registers"]
        C["Stack traversal"]
        D["Register filtering"]
        E["Argument collection"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> E
```

#### Stack Location Analysis

The stack analysis walks up the stack from the top, looking for definitions that match dereferenced stack locations:

| Step | Action | Implementation |
|------|---------|----------------|
| 1 | Get top of stack | `call.stack.copy()` |
| 2 | Check for definitions | `_def.no_index_eq(deref_t(tos.copy()))` |
| 3 | Collect arguments | `args.append(found)` |
| 4 | Move up stack | `tos.op2.value -= 4` |

Sources: [src/callconv.py:59-79](), [src/callconv.py:93-104]()

### SystemV x64 ABI Implementation

The `systemv_x64_abi_t` implements the standard AMD64 calling convention using the register sequence RDI, RSI, RDX, RCX, R8, R9.

```mermaid
graph TD
    subgraph "SystemV x64 Processing"
        A["systemv_x64_abi_t.process"]
        B["Register sequence: RDI, RSI, RDX, RCX, R8, R9"]
        C["ssa_tagger.has_internal_definition"]
        D["ssa_tagger.has_contextual_definition"]
        E["make_call_arguments"]
        F["comma_t chain construction"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> E
    E --> F
```

The implementation checks each register in sequence, stopping when no definition is found for a register. This respects the convention's rule that arguments fill registers from left to right without gaps.

Sources: [src/callconv.py:107-133](), [src/callconv.py:116-128](), [src/callconv.py:135-146]()

### CDECL Convention

The `cdecl` class extends `live_locations` but focuses specifically on stack-based argument passing, which is characteristic of the cdecl calling convention on x86 platforms.

```mermaid
graph TB
    subgraph "CDECL Implementation"
        A["cdecl inherits live_locations"]
        B["process method override"]
        C["process_live_stack_locations only"]
        D["Stack-based arguments"]
    end
    
    A --> B
    B --> C
    C --> D
```

Sources: [src/callconv.py:149-158]()

## Integration with Decompilation Pipeline

The calling convention system integrates with the broader decompilation process through the test framework's decorator system and the SSA transformation pipeline.

### Test Integration Pattern

```mermaid
graph LR
    subgraph "Test Decorator System"
        A["@callconv('cdecl')"]
        B["@disasm('capstone-x86')"]
        C["test_method"]
        D["Convention application"]
    end
    
    A --> C
    B --> C
    C --> D
```

### SSA Context Integration

The system relies heavily on SSA form analysis to determine which locations are live at call sites:

| Component | Role | SSA Integration |
|-----------|------|-----------------|
| `call_iterator_t` | Call site detection | Extends `ssa_contextual_iterator_t` |
| `live_locations` | Generic argument detection | Uses SSA context definitions |
| `systemv_x64_abi_t` | Register-based analysis | Queries `ssa_tagger` for definitions |

Sources: [tests/unit/test_conditionals.py:19-20](), [src/callconv.py:16-19](), [src/callconv.py:121-128]()

## Convention Registry and Factory

The system uses a simple registry pattern to make calling conventions pluggable:

```mermaid
graph TB
    subgraph "Registration Process"
        A["@add_calling_convention decorator"]
        B["cls.__name__ as key"]
        C["__conventions__ dict storage"]
        D["Convention lookup"]
    end
    
    A --> B
    B --> C
    C --> D
```

The `add_calling_convention` decorator automatically registers new convention classes by their class name, making them available for use throughout the decompilation system.

Sources: [src/callconv.py:12-14]()

---

# Page: Output Generation

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/host/ida/ui/decompiler_form.py](src/host/ida/ui/decompiler_form.py)
- [src/output/c.py](src/output/c.py)

</details>



This section covers the final stage of the decompilation pipeline: converting the optimized intermediate representation into human-readable C-like code and providing user interfaces for interactive analysis. The output generation system transforms the processed syntax trees and control flow structures into formatted code that developers can read and analyze.

For information about the preceding decompilation phases that produce the input to this system, see [Core Architecture](#2) and [Transformation Systems](#3). For details about the specific C code formatting algorithms, see [C Code Generation](#5.1). For information about the interactive user interface components, see [User Interfaces](#5.2).

## Output Generation Architecture

The output generation system consists of two primary components: a token-based C code generator and user interface components for interactive viewing. The system takes the final decompiled function representation and produces both textual C-like code and visual interfaces for analysis.

**Output Generation Pipeline**

```mermaid
flowchart TD
    A["function_t with optimized statements"] --> B["tokenizer"]
    B --> C["Token Stream"]
    C --> D["C-like Code Text"]
    
    A --> E["DecompilerForm UI"]
    E --> F["FlowBrowser Display"]
    E --> G["Phase Selection Controls"]
    
    H["statement_iterator_t"] --> B
    I["expression_tokens()"] --> B
    J["statement_tokens()"] --> B
    
    K["token classes"] --> C
    L["CHARACTER, KEYWORD, VAR, etc."] --> K
    
    style B fill:#e1f5fe
    style E fill:#f3e5f5
```

Sources: [src/output/c.py:113-177](), [src/host/ida/ui/decompiler_form.py:37-99]()

## Token-Based Code Generation System

The core of the output generation is a sophisticated tokenization system that converts the abstract syntax tree representation into a stream of typed tokens. This approach provides flexibility for different output formats and enables features like syntax highlighting and interactive code navigation.

**Token Type System**

| Token Type | Constant | Purpose | Example |
|------------|----------|---------|---------|
| `CHARACTER` | 0 | Punctuation, operators, whitespace | `;`, `+`, `(` |
| `LMATCH`/`RMATCH` | 1/2 | Matching brackets/parentheses | `(` paired with `)` |
| `KEYWORD` | 3 | Language keywords | `if`, `while`, `return` |
| `VAR` | 4 | Variables, registers, arguments | `eax`, `arg1` |
| `STRING` | 5 | String literals | `"hello"` |
| `NUMBER` | 6 | Numeric constants | `42`, `0x1000` |
| `GLOBAL` | 7 | Function names, labels | `main`, `loc_401000` |

Sources: [src/output/c.py:7-16]()

**Tokenizer Architecture**

```mermaid
classDiagram
    class tokenizer {
        +function: function_t
        +arch: architecture
        +indent: str
        +display_labels: list
        +tokens: generator
        +expression_tokens(obj)
        +statement_tokens(obj, indent)
        +parenthesize(obj)
        +matching(lchar, rchar)
    }
    
    class token {
        +id: int
        +__str__()
    }
    
    class token_character {
        +char: str
    }
    
    class token_keyword {
        +kw: str
    }
    
    class token_var {
        +name: str
    }
    
    class token_number {
        +value: int
    }
    
    class token_global {
        +value: str
    }
    
    class token_lmatch {
        +char: str
        +rmatch: token_rmatch
    }
    
    class token_rmatch {
        +char: str
        +lmatch: token_lmatch
    }
    
    token <|-- token_character
    token <|-- token_keyword
    token <|-- token_var
    token <|-- token_number
    token <|-- token_global
    token <|-- token_lmatch
    token <|-- token_rmatch
    
    tokenizer --> token
    tokenizer --> function_t
```

Sources: [src/output/c.py:17-112](), [src/output/c.py:113-126]()

## Expression and Statement Tokenization

The tokenizer provides specialized methods for converting different types of expressions and statements into token streams. This modular approach handles the complexity of C-like syntax while maintaining the semantic information from the decompiled representation.

**Expression Tokenization Process**

```mermaid
flowchart TD
    A["expression_tokens(obj)"] --> B{"obj type?"}
    
    B -->|"regloc_t, flagloc_t"| C["Register/Flag Names"]
    B -->|"deref_t"| D["Dereference Operators"]
    B -->|"value_t"| E["Constants/Addresses"]
    B -->|"var_t, arg_t"| F["Variable Names"]
    B -->|"call_t"| G["Function Calls"]
    B -->|"Binary Ops"| H["Infix Operators"]
    B -->|"Unary Ops"| I["Prefix/Postfix Ops"]
    B -->|"phi_t"| J["SSA Phi Functions"]
    
    C --> K["token_var with index"]
    D --> L["operator + parenthesized operand"]
    E --> M["token_number or token_global"]
    F --> N["token_var with name"]
    G --> O["function name + parameters"]
    H --> P["op1 operator op2"]
    I --> Q["operator operand"]
    J --> R["Φ(operands...)"]
    
    K --> S["Token Stream"]
    L --> S
    M --> S
    N --> S
    O --> S
    P --> S
    Q --> S
    R --> S
```

Sources: [src/output/c.py:205-379]()

The `expression_tokens` method handles a comprehensive set of expression types including registers, memory dereferences, function calls, arithmetic operations, and SSA phi functions. Each expression type is converted to an appropriate sequence of tokens that preserve both syntax and semantic meaning.

**Statement Tokenization Structures**

The `statement_tokens` method generates tokens for control flow structures, converting the optimized statement representations into structured C-like code:

| Statement Type | Generated Structure | Key Features |
|----------------|-------------------|--------------|
| `statement_t` | `expression;` | Basic expression statements |
| `if_t` | `if (condition) { ... } else { ... }` | Conditional blocks with proper nesting |
| `while_t` | `while (condition) { ... }` | Loop structures |
| `do_while_t` | `do { ... } while (condition);` | Post-test loops |
| `goto_t` | `goto label;` | Direct jumps with label resolution |
| `branch_t` | `goto label1 if (condition) else goto label2;` | Conditional branches |
| `return_t` | `return expression;` | Function returns |

Sources: [src/output/c.py:381-564]()

## User Interface Integration

The output generation system integrates with IDA Pro through a Qt-based user interface that provides interactive decompilation viewing and phase selection capabilities.

**IDA Pro UI Architecture**

```mermaid
flowchart TD
    A["DecompilerForm"] --> B["QVBoxLayout"]
    B --> C["QComboBox phase_selection"]
    B --> D["FlowBrowser editor"]
    
    E["decompilation_phase list"] --> C
    F["decompiler_t"] --> G["d.flow"]
    G --> D
    
    C --> H["phase_selected(index)"]
    H --> I["decompile(wanted_step)"]
    I --> J["dis.create()"]
    J --> K["decompiler_t(dis, ea)"]
    K --> L["d.steps()"]
    L --> M["editor.update(d.flow)"]
    
    N["STEP_DECOMPILED default"] --> C
    O["available_disassemblers['ida']"] --> J
    
    style A fill:#e8f5e8
    style D fill:#f0f8ff
```

Sources: [src/host/ida/ui/decompiler_form.py:37-96]()

The `DecompilerForm` class provides a complete IDA Pro plugin interface with the following key features:

- **Phase Selection**: A dropdown menu allowing users to view intermediate decompilation phases
- **Flow Browser**: An interactive viewer for displaying the decompiled code with navigation capabilities  
- **Real-time Updates**: Automatic re-decompilation when phase selection changes
- **Integration Layer**: Seamless connection to the core decompiler pipeline through the IDA Pro disassembler backend

**Decompilation Phase Integration**

The UI provides access to different stages of the decompilation process through a phase selection system:

```python
decompilation_phase = [
  'Nothing done yet',           # 0
  'Basic block information found', # 1  
  'Intermediate representation form', # 2
  'Static Single Assignment form', # 3
  'Call information found',     # 4
  'Locations renamed',          # 5
  'Expressions propagated',     # 6
  'Dead code pruned',           # 7
  'Decompiled',                 # 8
]
```

Users can select any phase to examine the intermediate state of the decompilation, enabling detailed analysis of the transformation process.

Sources: [src/host/ida/ui/decompiler_form.py:25-35](), [src/host/ida/ui/decompiler_form.py:69-81]()

---

# Page: C Code Generation

# C Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/output/c.py](src/output/c.py)

</details>



This document covers the C code generation system, which converts the final decompiled intermediate representation into human-readable C-like source code. The system transforms the structured AST (Abstract Syntax Tree) of expressions and statements into a flat stream of tokens that can be formatted and displayed as C code.

For information about the intermediate representation that feeds into this system, see [Intermediate Representation System](#2.2). For details about the expression and statement AST structures being tokenized, see [Expression and Statement Systems](#2.3).

## Purpose and Scope

The C code generation system serves as the final output stage of the decompilation pipeline. It takes the optimized and restructured function representation and produces formatted C-like code that resembles the original source logic. The system operates through a tokenization approach, breaking down complex AST nodes into atomic tokens that preserve semantic meaning while enabling flexible formatting and display.

## Token System Architecture

The tokenization system defines seven fundamental token types that represent all possible elements in the generated C code:

| Token Type | ID | Purpose | Examples |
|------------|----|---------|---------| 
| `CHARACTER` | 0 | Punctuation and whitespace | `,`, `;`, ` `, `\n` |
| `LMATCH` | 1 | Opening delimiters | `(`, `{`, `[` |
| `RMATCH` | 2 | Closing delimiters | `)`, `}`, `]` |
| `KEYWORD` | 3 | Language keywords | `if`, `while`, `return` |
| `VAR` | 4 | Variable identifiers | Register names, local variables |
| `STRING` | 5 | String literals | `"hello world"` |
| `NUMBER` | 6 | Numeric constants | `42`, `0x1000` |
| `GLOBAL` | 7 | Global symbols | Function names, addresses |

```mermaid
classDiagram
    class token {
        +int id
        +__init__(id)
    }
    
    class token_character {
        +string char
        +__init__(char)
        +__str__()
    }
    
    class token_lmatch {
        +string char
        +token_rmatch rmatch
        +__init__(char)
    }
    
    class token_rmatch {
        +string char
        +token_lmatch lmatch
        +__init__(char)
    }
    
    class token_keyword {
        +string kw
        +__init__(kw)
    }
    
    class token_var {
        +string name
        +__init__(name)
    }
    
    class token_string {
        +string value
        +__init__(value)
    }
    
    class token_number {
        +int value
        +__init__(value)
    }
    
    class token_global {
        +int value
        +__init__(value)
    }
    
    token <|-- token_character
    token <|-- token_lmatch
    token <|-- token_rmatch
    token <|-- token_keyword
    token <|-- token_var
    token <|-- token_string
    token <|-- token_number
    token <|-- token_global
```

Sources: [src/output/c.py:17-112]()

## Tokenizer Architecture

The `tokenizer` class serves as the main entry point for C code generation. It accepts a decompiled `function` object and produces a stream of tokens representing the complete function definition.

```mermaid
flowchart TD
    function_t["function_t"] --> tokenizer["tokenizer.__init__()"]
    tokenizer --> tokens_property["tokens property"]
    tokens_property --> function_header["Function Header Generation"]
    tokens_property --> block_iteration["Block Iteration"]
    
    function_header --> args_tokens["Function Arguments"]
    function_header --> name_resolution["Function Name Resolution"]
    
    block_iteration --> statement_tokens["statement_tokens()"]
    statement_tokens --> expression_tokens["expression_tokens()"]
    
    expression_tokens --> token_stream["Token Stream"]
    statement_tokens --> token_stream
    
    subgraph "Helper Methods"
        parenthesize["parenthesize()"]
        matching["matching()"]
        regname["regname()"]
        adjusted_location["adjusted_location()"]
    end
    
    expression_tokens --> parenthesize
    statement_tokens --> matching
    function_header --> regname
```

Sources: [src/output/c.py:113-176]()

## Expression Tokenization

The `expression_tokens` method handles the conversion of expression AST nodes into token sequences. Each expression type follows specific formatting rules to produce readable C code:

### Variable and Location Handling

```mermaid
flowchart TD
    expr_node["Expression Node"] --> type_check{"Expression Type?"}
    
    type_check -->|"regloc_t, flagloc_t"| register_handling["Register Handling"]
    type_check -->|"deref_t"| deref_handling["Dereference Handling"]
    type_check -->|"value_t"| value_handling["Value Handling"]
    type_check -->|"var_t, arg_t"| variable_handling["Variable Handling"]
    type_check -->|"call_t"| call_handling["Function Call Handling"]
    
    register_handling --> name_resolution["Name Resolution"]
    name_resolution --> ssa_index["SSA Index Append"]
    ssa_index --> token_var["token_var"]
    
    deref_handling --> operator_token["Operator Token"]
    operator_token --> parenthesize_operand["Parenthesize Operand"]
    parenthesize_operand --> ssa_index
    
    value_handling --> string_check{"String Check"}
    string_check -->|"Yes"| token_string["token_string"]
    string_check -->|"No"| global_check{"Global Symbol?"}
    global_check -->|"Yes"| token_global["token_global"]
    global_check -->|"No"| token_number["token_number"]
    
    variable_handling --> var_name["Variable Name"]
    var_name --> ssa_index
    
    call_handling --> function_name["Function Name"]
    function_name --> param_handling["Parameter Handling"]
    param_handling --> token_global
```

The system handles SSA (Static Single Assignment) indices by appending `@index` suffixes to variable names when the `index` field is present. This preserves the SSA form information in the generated code for debugging purposes.

Sources: [src/output/c.py:205-279]()

### Operator Expression Handling

Binary and unary operators are tokenized with appropriate spacing and precedence handling:

| Expression Type | Token Pattern | Example |
|----------------|---------------|---------|
| Binary operators (`add_t`, `sub_t`, etc.) | `operand1 operator operand2` | `a + b` |
| Unary prefix (`not_t`, `neg_t`, etc.) | `operator operand` | `!condition` |
| Unary postfix (`postinc_t`, `postdec_t`) | `operand operator` | `ptr++` |
| Ternary (`ternary_if_t`) | `cond ? true_val : false_val` | `x > 0 ? x : -x` |

Sources: [src/output/c.py:280-316]()

## Statement Tokenization

The `statement_tokens` method converts statement AST nodes into properly formatted and indented token sequences. It handles all control flow constructs and maintains proper nesting through indentation levels.

### Control Flow Statement Generation

```mermaid
flowchart TD
    stmt_node["Statement Node"] --> label_check{"Needs Label?"}
    label_check -->|"Yes"| generate_label["Generate loc_address Label"]
    label_check -->|"No"| stmt_type{"Statement Type?"}
    generate_label --> stmt_type
    
    stmt_type -->|"statement_t"| simple_stmt["Simple Statement"]
    stmt_type -->|"container_t"| container_stmt["Container Iteration"]
    stmt_type -->|"if_t"| if_stmt["If Statement"]
    stmt_type -->|"while_t"| while_stmt["While Loop"]
    stmt_type -->|"do_while_t"| do_while_stmt["Do-While Loop"]
    stmt_type -->|"goto_t"| goto_stmt["Goto Statement"]
    stmt_type -->|"branch_t"| branch_stmt["Branch Statement"]
    stmt_type -->|"return_t"| return_stmt["Return Statement"]
    
    simple_stmt --> indent_tokens["Indentation Tokens"]
    indent_tokens --> expr_tokens["Expression Tokens"]
    expr_tokens --> semicolon["Semicolon Token"]
    
    if_stmt --> if_keyword["'if' Keyword"]
    if_keyword --> condition_parens["Condition in Parentheses"]
    condition_parens --> then_block["Then Block in Braces"]
    then_block --> else_check{"Has Else?"}
    else_check -->|"Yes"| else_block["Else Block"]
    else_check -->|"No"| end_if["End If"]
    
    while_stmt --> while_keyword["'while' Keyword"]
    while_keyword --> while_condition["Condition in Parentheses"]
    while_condition --> loop_body["Loop Body in Braces"]
    
    goto_stmt --> goto_keyword["'goto' Keyword"]
    goto_keyword --> target_label["Target Label"]
    target_label --> semicolon
    
    branch_stmt --> conditional_goto["Conditional Goto Pattern"]
    conditional_goto --> goto_true["goto label_true if (condition)"]
    goto_true --> goto_false["else goto label_false"]
```

Sources: [src/output/c.py:381-564]()

### Label Generation and Management

The tokenizer automatically generates labels for jump targets to maintain control flow semantics:

1. **Label Discovery**: The `display_labels()` method identifies all addresses referenced by `goto_t` and `branch_t` statements
2. **Label Adjustment**: The `adjusted_location()` method finds the nearest actual statement address for each target
3. **Label Output**: Labels are generated as `loc_address` when statements are processed

Sources: [src/output/c.py:127-142]()

## Function Structure Generation

The complete function tokenization follows this structure:

```mermaid
sequenceDiagram
    participant tokenizer
    participant function_t
    participant blocks
    participant statements
    
    tokenizer->>function_t: Get function name
    tokenizer->>tokenizer: Generate function name token
    tokenizer->>function_t: Get argument list
    tokenizer->>tokenizer: Generate argument tokens with parentheses
    tokenizer->>tokenizer: Generate opening brace
    
    loop For each block in sorted order
        tokenizer->>blocks: Get block container
        loop For each statement in container
            tokenizer->>statements: Get statement
            tokenizer->>tokenizer: Generate label if needed
            tokenizer->>tokenizer: Generate statement tokens
            tokenizer->>tokenizer: Generate newline
        end
    end
    
    tokenizer->>tokenizer: Generate closing brace
```

The function generation includes:
- Function name resolution through `arch.get_ea_name()`
- Argument list formatting with comma separation
- Block iteration in sorted address order
- Proper brace matching and indentation

Sources: [src/output/c.py:144-176]()

## Formatting Features

### Parenthesization Rules

The `parenthesize()` method automatically adds parentheses around complex expressions to maintain operator precedence and readability. Simple expressions like variables, constants, and basic locations are not parenthesized.

### Matching Delimiter Tracking

The `matching()` method creates linked pairs of opening and closing delimiters (`token_lmatch` and `token_rmatch`) that maintain relationships for potential syntax highlighting or bracket matching in display systems.

### Indentation Management

The tokenizer uses configurable indentation strings (default: three spaces) and tracks nesting levels throughout the tokenization process to produce properly formatted output.

Sources: [src/output/c.py:182-203]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/host/ida/dis/intel.py](src/host/ida/dis/intel.py)
- [src/host/ida/ui/browser.py](src/host/ida/ui/browser.py)
- [src/host/ida/ui/decompiler_form.py](src/host/ida/ui/decompiler_form.py)
- [tests/unit/test_capstone.py](tests/unit/test_capstone.py)
- [tests/unit/test_prune.py](tests/unit/test_prune.py)

</details>



This document describes the user interface components that provide interactive access to the decompiler system. The decompiler offers both graphical integration with IDA Pro and programmatic command-line interfaces for different usage scenarios.

For information about the underlying output generation and tokenization system, see [C Code Generation](#5.1).

## IDA Pro Integration

The primary graphical user interface is implemented as an IDA Pro plugin system that provides interactive decompilation viewing and analysis capabilities.

### Main Plugin Form

The `DecompilerForm` class serves as the primary interface window within IDA Pro, providing a complete decompilation environment with step-by-step analysis capabilities.

```mermaid
graph TB
    subgraph "IDA Pro Environment"
        A[DecompilerForm] --> B["phase_selection (QComboBox)"]
        A --> C["editor (FlowBrowser)"]
        A --> D["decompiler_t backend"]
    end
    
    subgraph "Decompilation Pipeline"
        D --> E["step_basic_blocks"]
        D --> F["step_ir_form"] 
        D --> G["step_ssa_form_registers"]
        D --> H["step_decompiled"]
    end
    
    subgraph "Display Components"
        C --> I["token highlighting"]
        C --> J["syntax coloring"]
        C --> K["interactive selection"]
    end
    
    B --> D
    E --> C
    F --> C
    G --> C
    H --> C
```

The main form provides a dropdown selector for different decompilation phases, allowing users to examine intermediate representations at each step of the process:

| Phase Index | Description |
|-------------|-------------|
| 0 | Nothing done yet |
| 1 | Basic block information found |
| 2 | Intermediate representation form |
| 3 | Static Single Assignment form |
| 4 | Call information found |
| 5 | Locations renamed |
| 6 | Expressions propagated |
| 7 | Dead code pruned |
| 8 | Decompiled |

*Sources: [src/host/ida/ui/decompiler_form.py:25-35]()*

### Interactive Code Browser

The `FlowBrowser` component provides sophisticated text display capabilities with syntax highlighting and interactive token selection features.

```mermaid
graph TB
    subgraph "FlowBrowser Components"
        A[FlowBrowser] --> B["QTextEdit base"]
        A --> C["token_fragment mapping"]
        A --> D["syntax highlighting"]
        A --> E["cursor tracking"]
    end
    
    subgraph "Token System Integration"
        F["c.tokenizer"] --> G["token_global"]
        F --> H["token_keyword"] 
        F --> I["token_number"]
        F --> J["token_string"]
        F --> K["token_var"]
    end
    
    subgraph "Interactive Features"
        E --> L["select_token()"]
        L --> M["highlight matching tokens"]
        L --> N["bracket matching"]
        L --> O["variable highlighting"]
    end
    
    C --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
```

The browser supports several interactive features:

- **Token-based highlighting**: Different code elements receive distinct colors based on their semantic type
- **Variable tracking**: Clicking on a variable highlights all uses throughout the function
- **Bracket matching**: Selecting opening/closing brackets highlights the matching pair
- **Real-time updates**: The display refreshes when decompilation phases change

*Sources: [src/host/ida/ui/browser.py:23-164]()*

### Token Visualization System

The UI employs a comprehensive token-based rendering system that maps semantic code elements to visual representations.

```mermaid
graph LR
    subgraph "Token Types"
        A["token_global"] --> B["Light Blue (#4aa3ff)"]
        C["token_keyword"] --> D["Dark Blue (#202dae)"] 
        E["token_number"] --> F["Blue-Green (#00ac92)"]
        G["token_string"] --> H["Dark Green (#007000)"]
        I["token_var"] --> J["Brown (#875b4e)"]
        K["default tokens"] --> L["Black (#000000)"]
    end
    
    subgraph "Text Formatting"
        M["Liberation Mono"] --> N["Monospace Font"]
        O["Bold Weight"] --> N
        P["QTextFormat"] --> N
    end
    
    B --> N
    D --> N
    F --> N
    H --> N
    J --> N
    L --> N
```

*Sources: [src/host/ida/ui/browser.py:87-106]()*

## Command Line Interface

For programmatic access and automation, the decompiler provides a Python API that can be used standalone or integrated into other tools.

### Basic Usage Pattern

The command line interface follows a standard workflow pattern:

```mermaid
flowchart TD
    A["Machine Code Input"] --> B["Disassembler Backend Selection"]
    B --> C["available_disassemblers['capstone']"]
    B --> D["available_disassemblers['ida']"]
    
    C --> E["disasm.create(md, code, base_addr)"]
    D --> F["disasm.create()"]
    
    E --> G["decompiler_t(disasm, ea)"]
    F --> G
    
    G --> H["dec.step_until(step_decompiled)"]
    H --> I["c.tokenizer(dec.function)"]
    I --> J["String Output Generation"]
```

The typical usage sequence involves:

1. **Backend Selection**: Choose between Capstone, IDA Pro, or parser backends
2. **Disassembler Creation**: Initialize the selected backend with target code
3. **Decompiler Instantiation**: Create a `decompiler_t` object with the disassembler
4. **Pipeline Execution**: Run decompilation steps until completion  
5. **Output Generation**: Use the tokenizer to produce formatted text output

*Sources: [README.md:14-36]()*

### Enhanced Output Control

Users can improve output quality by providing semantic information to the disassembler backend:

```python
# Add semantic annotations for better output
disasm.add_string(134514480, "string")
disasm.add_name(3830, "func_3830")
```

This transforms raw numeric references into meaningful symbols in the decompiled output.

*Sources: [README.md:51-69]()*

## Integration Architecture

The user interface components integrate with the broader decompiler architecture through well-defined interfaces.

```mermaid
graph TB
    subgraph "UI Layer"
        A[DecompilerForm] --> B[FlowBrowser]
        C["Command Line API"] --> D["Python Scripts"]
    end
    
    subgraph "Interface Adaptation"
        A --> E["host.dis.available_disassemblers"]
        C --> E
        B --> F["c.tokenizer"]
    end
    
    subgraph "Core Decompiler"
        E --> G["decompiler_t"]
        G --> H["function_t"]
        H --> I["graph_t"]
        I --> J["statement_t / expr_t"]
    end
    
    subgraph "Output Generation"
        F --> K["token streams"]
        K --> L["formatted display"]
        K --> M["string output"]
    end
    
    J --> F
```

The UI components maintain loose coupling with the core decompiler through:

- **Backend abstraction**: UI code works with any registered disassembler backend
- **Tokenization interface**: Display components consume standardized token streams
- **Step-based processing**: Interactive forms can halt and resume at any decompilation phase

*Sources: [src/host/ida/ui/decompiler_form.py:83-95](), [src/host/ida/ui/browser.py:127-163]()*

---

# Page: Testing and Development

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)
- [tests/data/Makefile](tests/data/Makefile)
- [tests/data/calls.c](tests/data/calls.c)
- [tests/data/conditionals.c](tests/data/conditionals.c)
- [tests/data/fib.c](tests/data/fib.c)
- [tests/run.py](tests/run.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/test_helper.py](tests/unit/test_helper.py)

</details>



This section covers the testing infrastructure, validation framework, and development tools that support the decompiler system. The testing framework provides comprehensive utilities for validating decompilation steps, supporting multiple disassembler backends, and ensuring code quality through automated testing.

For information about the core decompilation algorithms being tested, see [Core Architecture](#2). For details about the specific transformation systems under test, see [Transformation Systems](#3).

## Testing Framework Architecture

The decompiler's testing infrastructure is built around a comprehensive framework that allows systematic validation of each decompilation step and supports multiple disassembler backends.

### Core Testing Infrastructure

```mermaid
classDiagram
    class TestHelper {
        +disasm: str
        +calling_convention: str
        +maxDiff: None
        +setUp()
        +unindent(text)
        +deep_tokenize(function, input)
        +decompile_until(input, last_step)
        +tokenize(function)
        +objdump_to_hex(input)
        +objdump_load(filename)
        +assert_step(step, input, expected)
        +print_step(step, input)
        +assert_uninitialized(input, expected)
    }
    
    class callconv {
        +callconv: str
        +__call__(test_func)
    }
    
    class disasm {
        +disasm: str
        +__call__(test_func)
    }
    
    class unittest_TestCase {
        +maxDiff
        +assertEqual()
        +assertMultiLineEqual()
    }
    
    TestHelper --|> unittest_TestCase
    TestHelper --> callconv : "uses decorator"
    TestHelper --> disasm : "uses decorator"
    
    TestHelper --> parser_disassembler : "creates"
    TestHelper --> decompiler_t : "creates"
    TestHelper --> c_tokenizer : "uses"
```

**Test Framework Components:**

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `TestHelper` | Base test class providing decompilation utilities | `decompile_until()`, `assert_step()`, `tokenize()` |
| `@callconv` decorator | Sets calling convention for test methods | Applied to test functions |
| `@disasm` decorator | Configures disassembler backend for tests | Supports 'ir-parser', 'capstone-x86', 'capstone-x86-64' |

Sources: [tests/unit/test_helper.py:45-145]()

### Test Execution Flow

```mermaid
flowchart TD
    A["test_run.py"] --> B["unittest.TestLoader"]
    B --> C["discover tests/unit/"]
    C --> D["TestHelper.setUp()"]
    D --> E{"Disassembler Selection"}
    
    E -->|"ir-parser"| F["parser_disassembler"]
    E -->|"capstone-x86"| G["capstone x86-32"]
    E -->|"capstone-x86-64"| H["capstone x86-64"]
    
    F --> I["decompiler_t.step_until()"]
    G --> I
    H --> I
    
    I --> J["c.tokenizer"]
    J --> K["assert_step() comparison"]
    K --> L["Test Result"]
    
    L -->|"Success"| M["Continue"]
    L -->|"Failure"| N["Error Report"]
    
    N --> O["sys.exit(1)"]
    M --> P["Next Test"]
```

Sources: [tests/run.py:1-30](), [tests/unit/test_helper.py:90-145]()

## Test Infrastructure Components

### Disassembler Backend Support

The testing framework supports multiple disassembler backends through a unified interface:

```mermaid
graph TB
    subgraph "Test Configuration"
        A["@disasm decorator"]
        B["TestHelper.disasm"]
    end
    
    subgraph "Backend Selection"
        C["ir-parser"]
        D["capstone-x86"]
        E["capstone-x86-64"]
    end
    
    subgraph "Disassembler Instances"
        F["parser_disassembler"]
        G["capstone.Cs(CS_ARCH_X86, CS_MODE_32)"]
        H["capstone.Cs(CS_ARCH_X86, CS_MODE_64)"]
    end
    
    subgraph "Integration Points"
        I["host.dis.available_disassemblers"]
        J["decompiler.decompiler_t"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    
    C --> F
    D --> G
    E --> H
    
    F --> I
    G --> I
    H --> I
    
    I --> J
```

**Backend Configuration:**

| Backend | Mode | Usage |
|---------|------|-------|
| `ir-parser` | Default | Uses internal parser for simple IR testing |
| `capstone-x86` | 32-bit | Capstone disassembler for x86 validation |
| `capstone-x86-64` | 64-bit | Capstone disassembler for x64 validation |

Sources: [tests/unit/test_helper.py:94-103]()

### Test Data Processing

The framework includes utilities for processing different input formats and generating test data:

**Input Format Support:**

- **Raw bytes**: Direct machine code input for testing
- **objdump output**: Parses objdump disassembly with `objdump_load()` method
- **Hex strings**: Converts hex representations with `objdump_to_hex()`

**Output Processing:**

- **Tokenization**: `deep_tokenize()` method handles complex expression trees
- **Formatting**: `unindent()` normalizes indentation for comparison
- **C code generation**: `tokenize()` produces formatted C-like output

Sources: [tests/unit/test_helper.py:57-89](), [tests/unit/test_helper.py:111-127]()

## Test Data and Examples

The test suite includes comprehensive C test cases that cover various decompilation scenarios:

### Test Case Categories

```mermaid
graph LR
    subgraph "Test Data Structure"
        A["tests/data/"]
        A --> B["C Source Files"]
        A --> C["Compiled Binaries"]
        A --> D["Build System"]
    end
    
    subgraph "Test Categories"
        E["Function Calls"]
        F["Control Flow"]
        G["Algorithms"]
        H["Increments"]
    end
    
    subgraph "File Organization"
        I["calls.c / calls-x32 / calls-x64"]
        J["conditionals.c / conditionals-x32 / conditionals-x64"]
        K["fib.c / fib-x32 / fib-x64"]
        L["loops.c / loops-x32 / loops-x64"]
        M["increments.c / increments-x32 / increments-x64"]
    end
    
    B --> E
    B --> F
    B --> G
    B --> H
    
    E --> I
    F --> J
    G --> K
    F --> L
    H --> M
    
    C --> N["x86-32 binaries"]
    C --> O["x86-64 binaries"]
    
    D --> P["Makefile"]
    P --> N
    P --> O
```

### Test Case Examples

**Function Call Testing** (`calls.c`):
- Basic return values (`call0()`)
- Void functions (`call1()`)
- Multiple arguments and stack spills (`call2()`)
- No-return function calls (`call3()`)
- Tail recursion patterns (`call4()`)

**Control Flow Testing** (`conditionals.c`):
- Basic if statements (`if0()`)
- If-else constructs (`if1()`)
- Multiple else-if chains (`if2()`)
- Logical operators (`if3()`, `if4()`, `if5()`)
- Signed/unsigned comparisons (`if6()`, `if7()`)

**Algorithm Testing** (`fib.c`):
- Recursive function calls
- Mathematical computations
- Loop constructs with function calls

Sources: [tests/data/calls.c:1-54](), [tests/data/conditionals.c:1-120](), [tests/data/fib.c:1-30]()

### Build System Integration

The test data includes a build system that generates test binaries for multiple architectures:

```mermaid
flowchart LR
    A["Makefile"] --> B["gcc -m32"]
    A --> C["gcc -m64"]
    
    B --> D["x86-32 binaries"]
    C --> E["x86-64 binaries"]
    
    D --> F["calls-x32"]
    D --> G["conditionals-x32"]
    D --> H["fib-x32"]
    D --> I["loops-x32"]
    D --> J["increments-x32"]
    
    E --> K["calls-x64"]
    E --> L["conditionals-x64"]
    E --> M["fib-x64"]
    E --> N["loops-x64"]
    E --> O["increments-x64"]
```

Sources: [tests/data/Makefile:1-14]()

## Development Workflow

### Step-by-Step Testing

The framework supports granular testing of individual decompilation steps:

**Key Testing Methods:**

| Method | Purpose | Parameters |
|--------|---------|------------|
| `assert_step()` | Validates output at specific decompilation step | `step`, `input`, `expected` |
| `print_step()` | Debug output for specific step | `step`, `input` |
| `decompile_until()` | Runs decompilation up to specified step | `input`, `last_step` |
| `assert_uninitialized()` | Validates uninitialized variable detection | `input`, `expected` |

**Example Usage Pattern:**
```python
def test_example(self):
    self.assert_step(
        decompiler.step_propagated,
        input_bytes,
        expected_c_output
    )
```

Sources: [tests/unit/test_helper.py:129-144]()

### Decorator-Based Configuration

Test methods can be configured using decorators:

**Calling Convention Configuration:**
```python
@callconv('stdcall')
def test_stdcall_function(self):
    # Test runs with stdcall convention
```

**Disassembler Backend Configuration:**
```python
@disasm('capstone-x86-64')
def test_x64_function(self):
    # Test runs with Capstone x64 backend
```

Sources: [tests/unit/test_helper.py:25-44]()

## Continuous Integration

The project includes automated testing through Travis CI:

### CI Configuration

```mermaid
flowchart TD
    A["GitHub Push"] --> B[".travis.yml"]
    B --> C["Python 2.7 Environment"]
    C --> D["pip install -r requirements.txt"]
    D --> E["Install capstone + ply"]
    E --> F["python tests/run.py"]
    F --> G["unittest.TextTestRunner"]
    G --> H{"Test Results"}
    H -->|"Success"| I["Build Passes"]
    H -->|"Failure"| J["Build Fails"]
    J --> K["Error/Failure Reports"]
```

**CI Environment:**
- **Language**: Python 2.7
- **Dependencies**: Installed via `requirements.txt` (capstone, ply)
- **Test Command**: `python tests/run.py`
- **Result Handling**: Detailed error and failure reporting

Sources: [.travis.yml:1-6](), [tests/run.py:12-29]()

### Dependency Management

**Core Dependencies:**

| Package | Purpose | Usage |
|---------|---------|-------|
| `capstone` | Disassembly engine | Alternative to internal parser |
| `ply` | Python Lex-Yacc | Parser generation for IR |

**Development Files:**
- `.gitignore`: Excludes Python bytecode, parser artifacts, IDA databases
- `requirements.txt`: Specifies runtime dependencies

Sources: [requirements.txt:1-3](), [.gitignore:1-7]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [requirements.txt](requirements.txt)
- [tests/run.py](tests/run.py)
- [tests/unit/__init__.py](tests/unit/__init__.py)
- [tests/unit/test_helper.py](tests/unit/test_helper.py)

</details>



## Purpose and Scope

The Testing Framework provides comprehensive unit testing infrastructure for validating the decompiler's transformation pipeline, expression handling, and output generation. This framework is specifically designed to test decompilation steps at granular levels, from basic block formation through final C code generation.

The framework supports multiple disassembler backends and provides specialized helpers for testing SSA transformations, control flow reconstruction, and code optimization passes. For information about the actual test cases and examples, see [Test Cases and Examples](#6.2).

## Core Testing Infrastructure

The testing framework is built around the `TestHelper` class which extends Python's standard `unittest.TestCase` to provide decompiler-specific testing capabilities.

### TestHelper Class Architecture

```mermaid
classDiagram
    class TestHelper {
        +disasm: str
        +calling_convention: str
        +maxDiff: None
        +setUp()
        +unindent(text)
        +deep_tokenize(function, input)
        +decompile_until(input, last_step)
        +tokenize(function)
        +objdump_to_hex(input)
        +objdump_load(filename)
        +assert_step(step, input, expected)
        +print_step(step, input)
        +assert_uninitialized(input, expected)
    }
    
    class unittest_TestCase {
        +assertEqual()
        +assertMultiLineEqual()
    }
    
    class callconv_decorator {
        +callconv: str
        +__call__(test_func)
    }
    
    class disasm_decorator {
        +disasm: str
        +__call__(test_func)
    }
    
    TestHelper --|> unittest_TestCase
    TestHelper --> callconv_decorator
    TestHelper --> disasm_decorator
```

The `TestHelper` class provides the foundation for all decompiler tests, offering methods to execute decompilation steps and validate outputs against expected results.

Sources: [tests/unit/test_helper.py:45-145]()

### Test Decorators

The framework provides two key decorators for parameterizing tests across different configurations:

| Decorator | Purpose | Usage |
|-----------|---------|-------|
| `@callconv` | Sets calling convention for test | `@callconv('stdcall')` |
| `@disasm` | Specifies disassembler backend | `@disasm('capstone-x86')` |

These decorators modify test methods to run with specific configurations, enabling comprehensive testing across different architectures and calling conventions.

Sources: [tests/unit/test_helper.py:25-43]()

## Test Execution Pipeline

### Decompilation Testing Flow

```mermaid
flowchart TD
    A["Test Input"] --> B["decompile_until()"]
    B --> C{"Disassembler Selection"}
    
    C -->|"ir-parser"| D["parser_disassembler"]
    C -->|"capstone-x86"| E["Capstone x86-32"]
    C -->|"capstone-x86-64"| F["Capstone x86-64"]
    
    D --> G["decompiler_t"]
    E --> G
    F --> G
    
    G --> H["step_until(last_step)"]
    H --> I["tokenize()"]
    I --> J["assert_step()"]
    
    J --> K{"Comparison"}
    K -->|"Match"| L["Test Pass"]
    K -->|"Mismatch"| M["Test Fail"]
    
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
```

The testing pipeline allows tests to execute decompilation up to specific steps and validate intermediate or final results.

Sources: [tests/unit/test_helper.py:90-134]()

### Backend Integration

The framework supports multiple disassembler backends through a unified interface:

```mermaid
graph TB
    subgraph "Test Configuration"
        TC1["@disasm('ir-parser')"]
        TC2["@disasm('capstone-x86')"]
        TC3["@disasm('capstone-x86-64')"]
    end
    
    subgraph "Backend Creation"
        BC1["parser_disassembler"]
        BC2["capstone.Cs(CS_ARCH_X86, CS_MODE_32)"]
        BC3["capstone.Cs(CS_ARCH_X86, CS_MODE_64)"]
    end
    
    subgraph "Decompiler Integration"
        DI1["decompiler_t(dis, 0)"]
        DI2["calling_convention setup"]
        DI3["step_until(last_step)"]
    end
    
    TC1 --> BC1
    TC2 --> BC2
    TC3 --> BC3
    
    BC1 --> DI1
    BC2 --> DI1
    BC3 --> DI1
    
    DI1 --> DI2
    DI2 --> DI3
```

This architecture enables the same test cases to run against different disassembler backends, ensuring consistent decompilation behavior across platforms.

Sources: [tests/unit/test_helper.py:94-109]()

## Test Helper Functionality

### Output Tokenization and Comparison

The framework provides sophisticated methods for converting decompiler output into comparable text formats:

#### Deep Tokenization System

```mermaid
flowchart LR
    A["Input Object"] --> B{"Type Check"}
    
    B -->|"dict"| C["Recursively Tokenize Keys/Values"]
    B -->|"list"| D["Tokenize Each Element"]
    B -->|"assignable_t/expr_t"| E["c.tokenizer"]
    B -->|"value_t"| F["c.tokenizer"]
    B -->|"other"| G["repr()"]
    
    C --> H["Tokenized Dict"]
    D --> I["Tokenized List"]
    E --> J["Expression Tokens"]
    F --> K["Value Tokens"]
    G --> L["String Representation"]
    
    H --> M["Combined Output"]
    I --> M
    J --> M
    K --> M
    L --> M
```

The `deep_tokenize` method recursively processes complex data structures containing expressions and statements, converting them to comparable string representations.

Sources: [tests/unit/test_helper.py:67-88]()

### Test Data Loading

The framework includes utilities for loading test data from objdump output:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `objdump_to_hex()` | Converts objdump text to binary | `bytes` |
| `objdump_load()` | Loads function data from objdump files | `dict` |
| `unindent()` | Normalizes indentation for comparison | `str` |

These methods enable tests to work with real-world assembly code examples extracted from compiled binaries.

Sources: [tests/unit/test_helper.py:116-127]()

## Continuous Integration

### Test Runner Configuration

```mermaid
flowchart TD
    A[".travis.yml"] --> B["Python 2.7 Environment"]
    B --> C["pip install -r requirements.txt"]
    C --> D["python tests/run.py"]
    
    D --> E["unittest.TestLoader"]
    E --> F["discover('tests/unit/', pattern='test_*.py')"]
    F --> G["unittest.TextTestRunner"]
    
    G --> H{"Test Results"}
    H -->|"Success"| I["Exit 0"]
    H -->|"Failure/Error"| J["Print Details"]
    J --> K["Exit 1"]
    
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
```

The CI system automatically discovers and runs all unit tests, providing detailed output for failures and errors.

Sources: [.travis.yml:1-6](), [tests/run.py:1-29]()

### Test Discovery

The test suite uses Python's standard test discovery mechanism with automatic module detection:

```mermaid
graph LR
    A["tests/unit/__init__.py"] --> B["os.listdir()"]
    B --> C["Filter test_*.py files"]
    C --> D["Generate __all__ list"]
    D --> E["unittest.TestLoader.discover()"]
    E --> F["Load test_*.py modules"]
    F --> G["Execute test methods"]
```

This approach ensures all test modules are automatically included without manual registration.

Sources: [tests/unit/__init__.py:9-10](), [tests/run.py:6-7]()

### Dependencies

The testing framework requires specific dependencies for full functionality:

| Dependency | Purpose | Fallback Behavior |
|------------|---------|-------------------|
| `capstone` | Binary disassembly | Warning message, tests skipped |
| `ply` | Parser library | Required for IR parser tests |

The framework gracefully handles missing dependencies by displaying warnings and skipping relevant tests rather than failing completely.

Sources: [requirements.txt:1-2](), [tests/unit/test_helper.py:19-23]()

---

# Page: Test Cases and Examples

# Test Cases and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [tests/data/Makefile](tests/data/Makefile)
- [tests/data/calls.c](tests/data/calls.c)
- [tests/data/conditionals.c](tests/data/conditionals.c)
- [tests/data/fib.c](tests/data/fib.c)
- [tests/data/loops.c](tests/data/loops.c)
- [tests/unit/test_stack.py](tests/unit/test_stack.py)

</details>



This document describes the comprehensive test suite used to validate the decompiler's functionality across different stages of the decompilation pipeline. The test cases range from focused unit tests that validate specific transformation steps to integration tests using complete C programs that exercise end-to-end decompilation scenarios.

For information about the testing framework infrastructure and test helpers, see [Testing Framework](#6.1).

## Overview

The decompiler test suite is organized into two primary categories:

- **Unit Tests**: Focused tests that validate individual transformation steps using simplified intermediate representation inputs
- **Integration Tests**: Complete C programs that test end-to-end decompilation of common programming constructs

The test cases are designed to validate each step of the decompilation pipeline, from basic block formation through final code generation, ensuring that the output maintains semantic equivalence with the original program.

## Unit Test Structure

### Stack Operation Tests

The stack operation tests in [tests/unit/test_stack.py]() validate the `step_stack_propagated`, `step_stack_renamed`, and `step_stack_pruned` transformation steps. These tests use a specialized assertion framework that compares intermediate representation before and after specific pipeline steps.

**Test Organization by Transformation Step**

```mermaid
graph TB
    subgraph "Stack Transformation Pipeline"
        A["test_simple_register"] --> B["step_stack_propagated"]
        C["test_phi_simple"] --> B
        D["test_phi_if_else"] --> B
        E["test_propagate_stack_pushes"] --> B
        
        B --> F["step_stack_renamed"]
        E --> F
        G["test_stack_address_rename"] --> F
        H["test_same_stack_address_get_same_name"] --> F
        
        F --> I["step_stack_pruned"]
        G --> I
    end
    
    subgraph "Test Categories"
        J["Simple Register Tests"]
        K["Phi Function Tests"] 
        L["Stack Push/Pop Tests"]
        M["Address Rename Tests"]
    end
    
    A --> J
    C --> K
    D --> K
    E --> L
    G --> M
    H --> M
```

**Key Test Patterns**

| Test Method | Purpose | Input Pattern | Expected Transformation |
|-------------|---------|---------------|------------------------|
| `test_simple_register` | Basic constant propagation | `esp = 1; return esp;` | Direct constant return |
| `test_phi_simple` | SSA phi function handling | Conditional assignments to same register | Phi function insertion |
| `test_propagate_stack_pushes` | Stack offset calculation | Sequential stack operations | Offset-based memory access |
| `test_stack_address_rename` | Stack variable naming | Stack address computations | Named stack variables |

### Test Input Format

Unit tests use a domain-specific language for specifying intermediate representation:

```
# Example from test_propagate_stack_pushes
input = """
  *(esp) = 1;
  esp = esp - 4;
  *(esp) = 2;
  esp = esp - 4;
  *(esp) = 3;
  esp = esp + 8;
  return eax;
"""
```

The test framework in `test_helper.TestHelper` provides the `assert_step` method that applies a specific decompilation step and validates the transformation result.

Sources: [tests/unit/test_stack.py:85-115]()

## Integration Test Cases

### C Program Test Data

The integration tests use complete C programs that cover fundamental programming constructs. These programs are compiled for both x86-32 and x86-64 architectures to validate architecture-specific behavior.

**Test Program Categories**

```mermaid
graph LR
    subgraph "C Test Programs"
        A["loops.c"]
        B["conditionals.c"]
        C["calls.c"]
        D["fib.c"]
        E["increments.c"]
    end
    
    subgraph "Loop Constructs"
        A --> F["for loops"]
        A --> G["while loops"]
        A --> H["do-while loops"]
        A --> I["nested loops"]
        A --> J["break/continue"]
    end
    
    subgraph "Control Flow"
        B --> K["if statements"]
        B --> L["if-else chains"]
        B --> M["logical operators"]
        B --> N["comparisons"]
    end
    
    subgraph "Function Calls"
        C --> O["simple calls"]
        C --> P["parameter passing"]
        C --> Q["return values"]
        C --> R["tail recursion"]
    end
    
    subgraph "Algorithms"
        D --> S["recursive functions"]
        E --> T["increment operations"]
    end
```

### Loop Test Cases

The [tests/data/loops.c]() file contains 14 different loop patterns that test the decompiler's ability to reconstruct structured control flow:

| Function | Loop Type | Special Features |
|----------|-----------|------------------|
| `loop0` | Infinite while | No termination condition |
| `loop1` | Standard for | Counter-based iteration |
| `loop2` | Standard while | Condition at start |
| `loop3` | Do-while | Condition at end |
| `loop4`-`loop6` | Loops with continue | Control flow jumps |
| `loop7`-`loop9` | Loops with break | Early termination |
| `loop10` | Complex continue | Multiple continue paths |
| `loop11`-`loop13` | Nested loops | Multi-level control flow |

### Conditional Test Cases

The [tests/data/conditionals.c]() file validates if-statement reconstruction across different comparison types:

- **Basic conditionals**: Simple if, if-else patterns
- **Chained conditionals**: else-if sequences  
- **Logical operators**: AND (`&&`) and OR (`||`) combinations
- **Comparison operators**: Signed and unsigned inequalities

### Function Call Test Cases

The [tests/data/calls.c]() file tests calling convention analysis and parameter handling:

- **Simple calls**: Functions with no parameters or return values
- **Parameter passing**: Functions with multiple parameters to test register spilling
- **Special cases**: `noreturn` functions, tail recursion

Sources: [tests/data/loops.c:1-202](), [tests/data/conditionals.c:1-120](), [tests/data/calls.c:1-54]()

## Test Data Compilation

### Build Configuration

The [tests/data/Makefile]() builds each test program for both 32-bit and 64-bit architectures:

```mermaid
graph TB
    subgraph "Source Files"
        A["calls.c"]
        B["conditionals.c"] 
        C["fib.c"]
        D["loops.c"]
        E["increments.c"]
    end
    
    subgraph "x86-32 Binaries"
        F["calls-x32"]
        G["conditionals-x32"]
        H["fib-x32"]
        I["loops-x32"]
        J["increments-x32"]
    end
    
    subgraph "x86-64 Binaries"
        K["calls-x64"]
        L["conditionals-x64"]
        M["fib-x64"]
        N["loops-x64"]
        O["increments-x64"]
    end
    
    A --> F
    A --> K
    B --> G
    B --> L
    C --> H
    C --> M
    D --> I
    D --> N
    E --> J
    E --> O
```

This dual-architecture approach ensures that the decompiler correctly handles:
- Different calling conventions (cdecl vs. fastcall)
- Register usage patterns (8 vs. 16 general-purpose registers)
- Stack frame layouts
- Address size handling

## Test Validation Patterns

### Unit Test Assertions

The unit tests use the `assert_step` method from [tests/unit/test_stack.py:24]() to validate specific pipeline transformations:

```python
self.assert_step(decompiler.step_stack_propagated, input, expected)
```

This pattern allows precise validation of individual transformation steps by:
1. Parsing the input IR representation
2. Applying the specified decompilation step
3. Comparing the result against expected output
4. Reporting specific differences if validation fails

### Multi-Step Validation

Some tests validate multiple consecutive steps to ensure transformation chains work correctly, as seen in [tests/unit/test_stack.py:97-114]():

```python
self.assert_step(decompiler.step_stack_propagated, input, intermediate_result)
self.assert_step(decompiler.step_stack_renamed, input, final_result)
```

This approach validates that the output of one step serves as appropriate input for subsequent steps.

Sources: [tests/unit/test_stack.py:24](), [tests/unit/test_stack.py:97-114](), [tests/data/Makefile:1-14]()