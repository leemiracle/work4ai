<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 3 Core Architecture · fetched 2026-11-16 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Architecture/arch/instruction_desc.cpp](VTIL-Architecture/arch/instruction_desc.cpp)
- [VTIL-Architecture/arch/instruction_desc.hpp](VTIL-Architecture/arch/instruction_desc.hpp)
- [VTIL-Architecture/arch/instruction_set.hpp](VTIL-Architecture/arch/instruction_set.hpp)
- [VTIL-Architecture/arch/operands.hpp](VTIL-Architecture/arch/operands.hpp)
- [VTIL-Architecture/arch/register_desc.hpp](VTIL-Architecture/arch/register_desc.hpp)
- [VTIL-Architecture/misc/debug.hpp](VTIL-Architecture/misc/debug.hpp)
- [VTIL-Architecture/routine/basic_block.cpp](VTIL-Architecture/routine/basic_block.cpp)
- [VTIL-Architecture/routine/basic_block.hpp](VTIL-Architecture/routine/basic_block.hpp)
- [VTIL-Architecture/routine/instruction.cpp](VTIL-Architecture/routine/instruction.cpp)
- [VTIL-Architecture/routine/instruction.hpp](VTIL-Architecture/routine/instruction.hpp)
- [VTIL-Architecture/routine/routine.cpp](VTIL-Architecture/routine/routine.cpp)
- [VTIL-Architecture/routine/routine.hpp](VTIL-Architecture/routine/routine.hpp)
- [VTIL-Architecture/routine/routine_helpers.hpp](VTIL-Architecture/routine/routine_helpers.hpp)
- [VTIL-Architecture/routine/serialization.cpp](VTIL-Architecture/routine/serialization.cpp)
- [VTIL-Architecture/routine/serialization.hpp](VTIL-Architecture/routine/serialization.hpp)
- [VTIL-Common/arch/arch_size.hpp](VTIL-Common/arch/arch_size.hpp)

</details>



This document provides a comprehensive overview of the fundamental VTIL intermediate representation (IR) structures and their relationships. The core architecture defines how VTIL represents programs as a graph of basic blocks containing instructions that operate on registers and immediate values.

For detailed information about specific components, see [Instructions and Basic Blocks](#3.1), [Routines and Control Flow](#3.2), and [Registers and Architecture](#3.3).

## Architecture Overview

VTIL's core architecture follows a hierarchical structure where a `routine` contains multiple `basic_block` instances, each containing a sequence of `instruction` objects that operate on `operand` values.

```mermaid
graph TD
    routine["routine<br/>• Architecture identifier<br/>• Entry point<br/>• Block management<br/>• Path analysis"]
    
    bb1["basic_block<br/>entry_vip: 0x1000<br/>• Instruction list<br/>• Stack context<br/>• Control flow links"]
    bb2["basic_block<br/>entry_vip: 0x2000<br/>• Instruction list<br/>• Stack context<br/>• Control flow links"]
    bb3["basic_block<br/>entry_vip: 0x3000<br/>• Instruction list<br/>• Stack context<br/>• Control flow links"]
    
    ins1["instruction<br/>• base: instruction_desc*<br/>• operands: vector<br/>• vip: uint64_t<br/>• stack context"]
    ins2["instruction"]
    ins3["instruction"]
    
    op1["operand<br/>register_desc"]
    op2["operand<br/>immediate_t"]
    op3["operand<br/>register_desc"]
    
    routine --> bb1
    routine --> bb2
    routine --> bb3
    
    bb1 --> ins1
    bb1 --> ins2
    bb2 --> ins3
    
    ins1 --> op1
    ins1 --> op2
    ins1 --> op3
    
    bb1 -.-> bb2
    bb1 -.-> bb3
    bb2 -.-> bb3
```

**Sources:** [VTIL-Architecture/routine/routine.hpp:59-272](), [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/instruction.hpp:49-138]()

## Core Component Relationships

The VTIL architecture centers around several key classes that work together to represent executable code:

```mermaid
classDiagram
    class routine {
        +architecture_identifier arch_id
        +basic_block* entry_point
        +unordered_map explored_blocks
        +path_map path_cache
        +call_convention routine_convention
        +create_block(vip_t) basic_block*
        +get_path(src, dst) path_set
        +for_each(fn) void
    }
    
    class basic_block {
        +routine* owner
        +vip_t entry_vip
        +vector~basic_block*~ prev
        +vector~basic_block*~ next
        +intptr_t sp_offset
        +uint32_t sp_index
        +iterator begin()
        +iterator end()
        +fork(vip_t) basic_block*
        +emplace_back(...) instruction&
    }
    
    class instruction {
        +instruction_desc* base
        +vector~operand~ operands
        +vip_t vip
        +intptr_t sp_offset
        +uint32_t sp_index
        +bool sp_reset
        +is_valid() bool
        +access_size() bitcnt_t
        +memory_location() pair
    }
    
    class operand {
        +variant~immediate_t, register_t~ descriptor
        +is_register() bool
        +is_immediate() bool
        +bit_count() bitcnt_t
        +size() size_t
        +reg() register_desc&
        +imm() immediate_t&
    }
    
    class register_desc {
        +register_flag flags
        +uint64_t combined_id
        +bitcnt_t bit_count
        +bitcnt_t bit_offset
        +is_physical() bool
        +is_virtual() bool
        +is_stack_pointer() bool
        +overlaps(other) bool
    }
    
    class instruction_desc {
        +string name
        +vector~operand_type~ operand_types
        +math::operator_id symbolic_operator
        +bool is_volatile
        +vector~int~ branch_operands_vip
        +int memory_operand_index
        +is_branching() bool
        +accesses_memory() bool
    }
    
    routine ||--o{ basic_block : "explored_blocks"
    basic_block ||--o{ instruction : "instruction list"
    instruction ||--o{ operand : "operands"
    operand ||--|| register_desc : "register_t"
    instruction ||--|| instruction_desc : "base"
    basic_block }o--o{ basic_block : "next/prev"
```

**Sources:** [VTIL-Architecture/routine/routine.hpp:59-272](), [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/instruction.hpp:49-138](), [VTIL-Architecture/arch/operands.hpp:40-149](), [VTIL-Architecture/arch/register_desc.hpp:92-340](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153]()

## Instructions and Operands

Instructions are the fundamental units of computation in VTIL. Each `instruction` references a static `instruction_desc` that defines its behavior and contains a vector of `operand` objects.

### Instruction Structure

- **Base Descriptor**: Points to a static `instruction_desc` defining the instruction's properties
- **Operands**: Vector of `operand` objects that can be registers or immediate values  
- **Virtual Instruction Pointer (VIP)**: Original address this instruction represents
- **Stack Context**: Stack pointer offset and index for tracking stack operations

### Operand Types

Operands use a `std::variant` to represent either:
- **Immediate Values**: Constant integers with specified bit width
- **Register Descriptors**: References to virtual or physical registers

**Sources:** [VTIL-Architecture/routine/instruction.hpp:49-138](), [VTIL-Architecture/arch/operands.hpp:40-149](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153]()

## Basic Blocks

A `basic_block` represents a sequence of instructions with a single entry point and potentially multiple exit points. Basic blocks form the nodes of the control flow graph.

### Key Features

- **Custom Linked List**: Implements a specialized instruction container with modification tracking
- **Control Flow Links**: Maintains `prev` and `next` vectors for graph connectivity  
- **Stack Management**: Tracks stack pointer state and provides stack manipulation helpers
- **Iterator Interface**: Provides bidirectional iteration with path restriction capabilities

### Block Management

The `basic_block` class provides methods for instruction manipulation:
- `emplace_back()`, `push_back()`, `insert()` for adding instructions
- `erase()`, `pop_front()`, `pop_back()` for removing instructions  
- Custom iterators that support cross-block traversal with path restrictions

**Sources:** [VTIL-Architecture/routine/basic_block.hpp:61-516](), [VTIL-Architecture/routine/basic_block.cpp:33-406]()

## Routines

A `routine` represents a complete function or procedure, managing the collection of basic blocks and their relationships. It serves as the top-level container for VTIL IR.

### Routine Responsibilities

- **Block Management**: Creates, stores, and manages basic blocks in `explored_blocks` map
- **Path Analysis**: Maintains path cache for efficient reachability queries
- **Architecture Binding**: Associates the routine with a specific target architecture
- **Calling Conventions**: Manages function call interfaces and parameter passing

### Control Flow Graph

Routines maintain the control flow graph through:
- Path caching system for efficient reachability analysis
- Depth-ordered traversal for optimization passes
- Thread-safe block creation and linking

**Sources:** [VTIL-Architecture/routine/routine.hpp:59-272](), [VTIL-Architecture/routine/routine.cpp:33-529]()

## Instruction Set Architecture

VTIL defines a comprehensive instruction set covering arithmetic, memory, control flow, and special operations. Instructions are categorized into several groups:

```mermaid
graph LR
    subgraph "VTIL Instruction Set"
        mem["Memory Operations<br/>• mov, movsx<br/>• ldd, str"]
        arith["Arithmetic<br/>• add, sub, mul, div<br/>• neg, rem"]
        bitwise["Bitwise<br/>• and, or, xor<br/>• shl, shr, rol, ror<br/>• bsf, bsr, popcnt"]
        compare["Conditional<br/>• tg, tge, te, tne<br/>• tl, tle, tug, tuge<br/>• ifs (conditional select)"]
        control["Control Flow<br/>• jmp, js (conditional)<br/>• vexit, vxcall"]
        special["Special<br/>• nop, vemit<br/>• sfence, lfence<br/>• vpinr, vpinw"]
    end
```

### Instruction Properties

Each instruction descriptor defines:
- **Operand Types**: Expected operand kinds and access patterns
- **Memory Access**: Whether and how the instruction accesses memory
- **Branching Behavior**: Control flow modification characteristics  
- **Symbolic Operator**: Mathematical operation for symbolic execution
- **Volatility**: Whether the instruction has side effects

**Sources:** [VTIL-Architecture/arch/instruction_set.hpp:41-202](), [VTIL-Architecture/arch/instruction_desc.hpp:74-153](), [VTIL-Architecture/arch/instruction_desc.cpp:32-81]()

## Register System

VTIL uses a flexible register system that supports both virtual and physical registers with various special properties:

### Register Categories

- **Virtual Registers**: Unlimited temporary registers for IR generation
- **Physical Registers**: Target architecture registers (x86/AMD64/ARM64)
- **Special Registers**: Stack pointer, flags, image base, undefined values
- **Local Registers**: Temporary registers scoped to a basic block

### Register Properties

Registers are described by `register_desc` with:
- **Architecture Association**: Links to specific target architectures
- **Bit Layout**: Configurable bit count and offset for register aliasing
- **Access Flags**: Read-only, volatile, and special register markings
- **Overlap Detection**: Determines when registers reference the same storage

**Sources:** [VTIL-Architecture/arch/register_desc.hpp:92-340](), [VTIL-Common/arch/arch_size.hpp:43-48]()

## Integration and Serialization

The core architecture supports persistent storage and cross-system communication through a comprehensive serialization system. This enables VTIL routines to be saved, loaded, and transmitted while preserving all structural relationships and metadata.

### Serialization Features

- **Binary Format**: Efficient binary serialization with magic headers and validation
- **Reference Resolution**: Automatic resolution of block and instruction pointers during deserialization  
- **Architecture Preservation**: Maintains target architecture information and calling conventions
- **Integrity Checking**: Validates instruction and operand correctness after loading

**Sources:** [VTIL-Architecture/routine/serialization.hpp:42-236](), [VTIL-Architecture/routine/serialization.cpp:34-333]()

---

