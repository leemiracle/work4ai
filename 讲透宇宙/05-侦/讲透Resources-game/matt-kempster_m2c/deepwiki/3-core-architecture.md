<!-- source: DeepWiki mcp.deepwiki.com · repo matt-kempster/m2c · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [m2c/arch_arm.py](m2c/arch_arm.py)
- [m2c/arch_mips.py](m2c/arch_mips.py)
- [m2c/arch_ppc.py](m2c/arch_ppc.py)
- [m2c/asm_file.py](m2c/asm_file.py)
- [m2c/asm_instruction.py](m2c/asm_instruction.py)
- [m2c/asm_pattern.py](m2c/asm_pattern.py)
- [m2c/evaluate.py](m2c/evaluate.py)
- [m2c/flow_graph.py](m2c/flow_graph.py)
- [m2c/instruction.py](m2c/instruction.py)
- [m2c/ir_pattern.py](m2c/ir_pattern.py)
- [m2c/translate.py](m2c/translate.py)
- [run_tests.py](run_tests.py)

</details>



## Purpose and Scope

This page describes m2c's internal architecture, covering the major components and how they interact to transform assembly code into C. It focuses on the high-level organization of the codebase, the layered architecture design, and the plugin system for supporting multiple target architectures.

For detailed information about specific subsystems:
- Decompilation pipeline stages: see [Decompilation Pipeline](#3.1)
- Assembly parsing details: see [Assembly Parsing](#3.2)
- Type system internals: see [Type System](#3.3)
- Control flow analysis: see [Control Flow Analysis](#3.4)
- Pattern matching systems: see [Pattern Matching](#3.5)
- C code generation: see [Code Generation](#3.6)
- Architecture-specific details: see [Architecture Support](#4)

## Major Components

m2c is organized into several major subsystems that work together to decompile assembly code:

| Component | Primary Files | Purpose |
|-----------|--------------|---------|
| **Assembly Parser** | `m2c/asm_file.py`, `m2c/asm_instruction.py` | Parse assembly files into structured representations |
| **Instruction Layer** | `m2c/instruction.py`, `arch_*.py` (parse methods) | Convert assembly instructions into arch-agnostic Instruction objects |
| **Flow Graph Builder** | `m2c/flow_graph.py` | Build control flow graphs with basic blocks and edges |
| **Pattern Matchers** | `m2c/asm_pattern.py`, `m2c/ir_pattern.py` | Recognize and simplify assembly/IR patterns |
| **Type System** | `m2c/types.py`, `m2c/c_types.py` | Manage type information, inference, and unification |
| **Translator** | `m2c/translate.py`, `m2c/evaluate.py` | Convert instructions to IR expressions and statements |
| **Code Generator** | `m2c/if_statements.py` (via translate.py) | Structure control flow and format C output |

Sources: [m2c/translate.py:1-100](), [m2c/flow_graph.py:1-50](), [m2c/asm_file.py:1-50]()

## System Architecture Overview

```mermaid
graph TB
    subgraph "Input Layer"
        AsmFile["AsmFile<br/>(asm_file.py)"]
        Context["Context<br/>(c_types.py)"]
    end
    
    subgraph "Parsing & Normalization"
        ArchAsm["ArchAsm<br/>(arch_*.py)"]
        AsmInstr["AsmInstruction<br/>(asm_instruction.py)"]
        Instr["Instruction<br/>(instruction.py)"]
    end
    
    subgraph "Analysis Layer"
        FlowGraph["FlowGraph<br/>(flow_graph.py)"]
        AsmPattern["AsmPattern<br/>(asm_pattern.py)"]
        IrPattern["IrPattern<br/>(ir_pattern.py)"]
    end
    
    subgraph "Translation Layer"
        Arch["Arch<br/>(arch_*.py)"]
        StackInfo["StackInfo<br/>(translate.py)"]
        RegInfo["RegInfo<br/>(translate.py)"]
        TypeSystem["Type/TypePool<br/>(types.py)"]
    end
    
    subgraph "IR Layer"
        Expression["Expression<br/>(translate.py)"]
        Statement["Statement<br/>(translate.py)"]
        Condition["Condition<br/>(translate.py)"]
    end
    
    subgraph "Output Layer"
        Formatter["Formatter<br/>(options.py)"]
        CCode["C Source Code"]
    end
    
    AsmFile --> ArchAsm
    Context --> TypeSystem
    ArchAsm --> AsmInstr
    AsmInstr --> Instr
    Instr --> FlowGraph
    FlowGraph --> AsmPattern
    AsmPattern --> IrPattern
    FlowGraph --> Arch
    Arch --> StackInfo
    Arch --> RegInfo
    TypeSystem --> Arch
    Arch --> Expression
    Arch --> Statement
    Expression --> Statement
    Expression --> Condition
    Statement --> Formatter
    Formatter --> CCode
```

**Description:** This diagram shows the major components of m2c and their dependencies. Data flows from top to bottom through distinct layers: input parsing, analysis, translation to IR, and output generation. Each component is labeled with its primary class name and source file.

Sources: [m2c/translate.py:79-124](), [m2c/flow_graph.py:39-43](), [m2c/instruction.py:160-184]()

## Layered Architecture

m2c uses a three-layer architecture abstraction system to support multiple target architectures while maintaining a unified decompilation pipeline:

### Architecture Abstraction Hierarchy

```mermaid
graph LR
    subgraph "Layer 1: Assembly Parsing"
        ArchAsmParsing["ArchAsmParsing<br/>(asm_instruction.py)"]
    end
    
    subgraph "Layer 2: Instruction Parsing"
        ArchAsm["ArchAsm<br/>(instruction.py)"]
    end
    
    subgraph "Layer 3: Flow Graph"
        ArchFlowGraph["ArchFlowGraph<br/>(flow_graph.py)"]
    end
    
    subgraph "Layer 4: Translation"
        Arch["Arch<br/>(translate.py)"]
    end
    
    subgraph "Implementations"
        MipsArch["MipsArch"]
        ArmArch["ArmArch"]
        PpcArch["PpcArch"]
    end
    
    ArchAsmParsing -->|extends| ArchAsm
    ArchAsm -->|extends| ArchFlowGraph
    ArchFlowGraph -->|extends| Arch
    
    Arch -.->|implements| MipsArch
    Arch -.->|implements| ArmArch
    Arch -.->|implements| PpcArch
```

**Description:** Each architecture layer extends the previous one, adding more functionality. Concrete architecture implementations (MIPS, ARM, PowerPC) inherit from all layers through the `Arch` class.

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-43](), [m2c/translate.py:79-124]()

### Layer Responsibilities

| Layer | Base Class | Key Methods | Purpose |
|-------|------------|-------------|---------|
| **Assembly Parsing** | `ArchAsmParsing` | `normalize_instruction()` | Parse and normalize assembly syntax variations |
| **Instruction Parsing** | `ArchAsm` | `parse()`, `missing_return()` | Convert assembly to `Instruction` objects with metadata |
| **Flow Graph** | `ArchFlowGraph` | `asm_patterns`, `simplify_ir()` | Build control flow graphs, apply patterns |
| **Translation** | `Arch` | `function_abi()`, `function_return()`, `arg_name()` | Translate instructions to expressions, handle calling conventions |

Sources: [m2c/asm_instruction.py:163-174](), [m2c/instruction.py:160-184](), [m2c/flow_graph.py:39-43](), [m2c/translate.py:79-124]()

## Data Flow Through the System

The decompilation process transforms data through several representations:

```mermaid
graph TD
    Raw["Raw Assembly Text<br/>.s file"]
    AsmInstr["AsmInstruction<br/>mnemonic + args"]
    Instr["Instruction<br/>+ inputs/outputs/metadata"]
    FG["FlowGraph<br/>Block[] + Node[]"]
    Simplified["Simplified FlowGraph<br/>(patterns applied)"]
    NodeState["NodeState<br/>+ RegInfo + StackInfo"]
    IR["IR: Expression/Statement<br/>(per instruction)"]
    Structured["Structured Statements<br/>(if/while/switch)"]
    CCode["Formatted C Code<br/>(string output)"]
    
    Raw -->|"parse_file()<br/>(asm_file.py)"| AsmInstr
    AsmInstr -->|"normalize_instruction()<br/>parse()<br/>(arch_*.py)"| Instr
    Instr -->|"build_flowgraph()<br/>(flow_graph.py)"| FG
    FG -->|"simplify_patterns()<br/>simplify_ir()<br/>(asm_pattern/ir_pattern)"| Simplified
    Simplified -->|"translate_node()<br/>(translate.py)"| NodeState
    NodeState -->|"evaluate_instruction()<br/>(evaluate.py)"| IR
    IR -->|"structure_control_flow()<br/>(if_statements.py)"| Structured
    Structured -->|"format()<br/>(options.py)"| CCode
```

**Description:** This shows the complete transformation pipeline from raw assembly text to formatted C code. Each arrow is labeled with the key function/method that performs the transformation.

Sources: [m2c/asm_file.py:449-527](), [m2c/arch_mips.py:1-100](), [m2c/flow_graph.py:1-50](), [m2c/translate.py:1-100]()

## Core Data Structures

### Instruction Representation

The `Instruction` class is the central representation of a single assembly instruction after parsing:

```mermaid
classDiagram
    class Instruction {
        +str mnemonic
        +List~Argument~ args
        +InstructionMeta meta
        +List~Location~ inputs
        +List~Location~ clobbers
        +List~Location~ outputs
        +Optional eval_fn
        +Optional jump_target
        +Optional function_target
        +bool is_conditional
        +bool is_return
        +bool has_delay_slot
        +is_jump() bool
    }
    
    class Location {
        <<union>>
    }
    
    class Register {
        +str register_name
        +is_float() bool
    }
    
    class StackLocation {
        +int offset
        +Optional~str~ symbolic_offset
    }
    
    class InstructionMeta {
        +bool emit_goto
        +str filename
        +int lineno
        +bool synthetic
    }
    
    Instruction --> InstructionMeta
    Instruction --> Location
    Location <|-- Register
    Location <|-- StackLocation
```

**Description:** The `Instruction` class tracks not just the mnemonic and arguments, but also register/memory dependencies (inputs/outputs/clobbers) and metadata for error reporting.

Sources: [m2c/instruction.py:106-158](), [m2c/instruction.py:22-77](), [m2c/instruction.py:82-104]()

### Expression and Statement IR

After translation, instructions become expressions and statements:

```mermaid
classDiagram
    class Expression {
        <<abstract>>
        +Type type
    }
    
    class Literal {
        +int value
    }
    
    class BinaryOp {
        +Expression left
        +str op
        +Expression right
    }
    
    class FuncCall {
        +Expression function
        +List~Expression~ args
    }
    
    class StructAccess {
        +Expression struct_var
        +int offset
        +Optional~AccessPath~ field_path
    }
    
    class Statement {
        <<abstract>>
    }
    
    class ExprStmt {
        +Expression expr
    }
    
    class StoreStmt {
        +Expression dest
        +Expression source
    }
    
    class IfStmt {
        +Condition condition
        +Body if_body
        +Optional~Body~ else_body
    }
    
    Expression <|-- Literal
    Expression <|-- BinaryOp
    Expression <|-- FuncCall
    Expression <|-- StructAccess
    Statement <|-- ExprStmt
    Statement <|-- StoreStmt
    Statement <|-- IfStmt
    ExprStmt --> Expression
    StoreStmt --> Expression
```

**Description:** The IR uses `Expression` for values and `Statement` for side-effecting operations. These are defined in translate.py and form the core intermediate representation.

Sources: [m2c/translate.py:227-1000]() (Expression subclasses defined throughout)

## Multi-Architecture Support

Each architecture (MIPS, ARM, PowerPC) provides a concrete implementation of the `Arch` class:

| Architecture | Class | File | Key Features |
|--------------|-------|------|--------------|
| **MIPS** | `MipsArch` | `m2c/arch_mips.py` | Delay slots, branch-likely, IDO/GCC variants |
| **ARM** | `ArmArch` | `m2c/arch_arm.py` | Conditional execution, barrel shifter, Thumb mode |
| **PowerPC** | `PpcArch` | `m2c/arch_ppc.py` | Link register, MWCC support, paired singles |

Sources: [m2c/arch_mips.py:1-50](), [m2c/arch_arm.py:974-1006](), [m2c/arch_ppc.py:421-493]()

### Architecture-Specific Components

```mermaid
graph TB
    subgraph "Common Interface (Arch)"
        ParseMethod["parse(mnemonic, args)<br/>→ Instruction"]
        ABIMethod["function_abi(fn_sig)<br/>→ Abi"]
        ReturnMethod["function_return(expr)<br/>→ Dict"]
        Patterns["asm_patterns: List"]
        IRPatterns["ir_patterns: List"]
    end
    
    subgraph "MIPS (arch_mips.py)"
        MipsPatterns["DivPattern<br/>ModP2Pattern<br/>UtfPattern"]
        MipsInstr["Handle delay slots<br/>Normalize branch-likely"]
    end
    
    subgraph "ARM (arch_arm.py)"
        ArmPatterns["ConditionalInstrPattern<br/>ShiftedRegPattern<br/>AddPcPcPattern"]
        ArmInstr["Handle conditional execution<br/>Parse barrel shifter"]
    end
    
    subgraph "PPC (arch_ppc.py)"
        PpcPatterns["FcmpoCrorPattern<br/>StructCopyPattern<br/>TailCallPattern"]
        PpcIR["SintToDoubleIrPattern<br/>UintToFloatIrPattern"]
    end
    
    ParseMethod -.-> MipsInstr
    ParseMethod -.-> ArmInstr
    Patterns -.-> MipsPatterns
    Patterns -.-> ArmPatterns
    Patterns -.-> PpcPatterns
    IRPatterns -.-> PpcIR
```

**Description:** Each architecture provides concrete implementations of abstract methods and architecture-specific pattern lists to recognize optimized code sequences.

Sources: [m2c/arch_mips.py:175-398](), [m2c/arch_arm.py:448-866](), [m2c/arch_ppc.py:98-418]()

## Translation Context

The translation phase maintains several context objects that track state:

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `StackInfo` | Function-level context | `allocated_stack_size`, `local_vars`, `arguments`, `callee_save_regs`, `unique_type_map` |
| `RegInfo` | Per-node register state | Maps `Register` → `Expression`, tracks phi nodes |
| `NodeState` | Per-instruction state | Current `RegInfo`, pending `Statement` list |
| `GlobalInfo` | Cross-function data | `TypeMap`, `TypePool`, `AsmData`, target configuration |

Sources: [m2c/translate.py:278-574](), [m2c/translate.py:1753-1892]()

### StackInfo Structure

```mermaid
graph TB
    StackInfo["StackInfo"]
    
    StackInfo --> AllocSize["allocated_stack_size: int"]
    StackInfo --> LocalVars["local_vars: List[LocalVar]"]
    StackInfo --> Args["arguments: List[PassedInArg]"]
    StackInfo --> CalleeSave["callee_save_regs: Set[Register]"]
    StackInfo --> TypeMap["unique_type_map: Dict"]
    StackInfo --> PlannedVars["planned_vars: Dict"]
    StackInfo --> ParamNames["param_names: Dict[ArgLoc, str]"]
    
    TypeMap --> StructTypes["('struct', (var, offset)) → Type"]
    TypeMap --> ArgTypes["('arg', loc) → Type"]
    
    PlannedVars --> VarMapping["(Register, Reference) → Var"]
```

**Description:** `StackInfo` maintains all function-level context needed during translation, including stack layout, local variables, and type information indexed by various keys.

Sources: [m2c/translate.py:278-574]()

## Pattern Matching System

m2c uses two pattern matching systems to recognize and simplify assembly patterns:

### ASM Pattern Matching

Operates on sequences of `Instruction` objects before translation:

- Defined in `m2c/asm_pattern.py`
- Patterns use string templates with symbolic registers (`$x`, `$y`) and literals (`N`, `M`)
- Applied during flow graph construction via `simplify_patterns()`
- Examples: division sequences, conditional execution, switch jumps

Sources: [m2c/asm_pattern.py:1-50]()

### IR Pattern Matching

Operates on the flow graph using dependency analysis:

- Defined in `m2c/ir_pattern.py`
- Can match patterns even when instructions are reordered/interleaved
- Uses flow graph's register dependency tracking
- Applied after flow graph construction via `simplify_ir_patterns()`
- Examples: int-to-float conversions, struct copies

Sources: [m2c/ir_pattern.py:1-100](), [m2c/ir_pattern.py:290-400]()

## Control Flow Representation

The flow graph represents program control flow:

```mermaid
graph TB
    FlowGraph["FlowGraph"]
    FlowGraph --> EntryNode["entry_node: BaseNode"]
    FlowGraph --> Nodes["nodes: List[Node]"]
    FlowGraph --> InstrInputs["instr_inputs:<br/>Dict[InstrRef, LocationRefSetDict]"]
    
    Nodes --> BaseNode["BaseNode"]
    Nodes --> BasicNode["BasicNode"]
    Nodes --> ConditionalNode["ConditionalNode"]
    Nodes --> SwitchNode["SwitchNode"]
    Nodes --> ReturnNode["ReturnNode"]
    Nodes --> TerminalNode["TerminalNode"]
    
    BaseNode --> Block1["block: Block"]
    BasicNode --> Block2["block: Block"]
    BasicNode --> Successor["successor: Node"]
    ConditionalNode --> Block3["block: Block"]
    ConditionalNode --> Cond["conditional_edge: Node"]
    ConditionalNode --> Fallthrough["fallthrough_edge: Node"]
    
    Block1 --> InstrRefs["instruction_refs:<br/>List[InstrRef]"]
```

**Description:** The `FlowGraph` contains a list of `Node` objects, each wrapping a `Block` of instructions. Different node types represent different control flow patterns (conditionals, switches, returns).

Sources: [m2c/flow_graph.py:100-180](), [m2c/flow_graph.py:400-600]()

## Type System Integration

The type system is integrated throughout translation:

- **Input:** Context files parsed via `pycparser` → `TypeMap` ([m2c/c_types.py:1-100]())
- **Storage:** `TypePool` manages struct definitions ([m2c/types.py:1-100]())
- **Inference:** `Type` objects use union-find for unification ([m2c/types.py:200-400]())
- **Application:** Types guide struct field access, pointer arithmetic, and casting ([m2c/translate.py:137-223]())

Types are tracked at multiple levels:
1. **Per-expression:** Each `Expression` has a `.type` field
2. **Per-location:** `StackInfo.unique_type_map` tracks types by stack offset, struct field, etc.
3. **Per-variable:** Local variables and arguments have associated types

Sources: [m2c/types.py:1-100](), [m2c/c_types.py:1-100](), [m2c/translate.py:278-574]()

## Summary

m2c's architecture is organized into layers that progressively transform assembly code into structured C:

1. **Parsing Layer:** Converts text to `AsmInstruction` to `Instruction`
2. **Analysis Layer:** Builds `FlowGraph`, applies patterns, tracks dependencies
3. **Translation Layer:** Converts to IR (`Expression`/`Statement`), infers types
4. **Output Layer:** Structures control flow, formats as C code

The architecture is designed to be extensible: adding a new target architecture requires implementing the `Arch` interface and providing architecture-specific patterns and translation logic. The layered design ensures that most of the decompilation logic (control flow analysis, type inference, code structuring) is shared across all architectures.

---

