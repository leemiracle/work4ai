<!-- source: DeepWiki mcp.deepwiki.com · repo dmaivel/libdecomp · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/backend.h](include/libdecomp/backend.h)
- [include/libdecomp/formatter.h](include/libdecomp/formatter.h)
- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/decompiler.c](libdecomp/decompiler.c)
- [libdecomp/dynarr.c](libdecomp/dynarr.c)
- [libdecomp/native/basic_block.c](libdecomp/native/basic_block.c)
- [libdecomp/visitor.c](libdecomp/visitor.c)

</details>



This page provides definitions for the specialized terminology, data structures, and architectural concepts used within the `libdecomp` codebase. It serves as a reference for engineers to map domain concepts to specific implementation details.

## Core Concepts

### Native Layer
The first stage of decompilation where raw instructions are organized into control flow structures without altering their original semantics.

*   **Native Routine (`DCNativeRoutine`)**: A collection of basic blocks identified as a single functional unit. It tracks the start and end virtual addresses (`start_va`, `end_va`) and the range of instructions in the program query [include/libdecomp/libdecomp.h:34-44]().
*   **Native Basic Block (`DCNativeBasicBlock`)**: A sequence of instructions with exactly one entry point and one exit point. It stores indices into the instruction query array (`query_begin`, `query_end`) [include/libdecomp/libdecomp.h:24-32]().
*   **Decomposition**: The process of partitioning a routine into basic blocks by identifying jump targets and the instructions immediately following branches [libdecomp/native/basic_block.c:27-80]().

### Intermediate Language (IL)
A platform-independent representation of code used for optimization and final code generation.

*   **IL Opcode (`DCLangOpcodeEnum`)**: An enumeration of abstract operations such as `DC_IL_ADD`, `DC_IL_LOAD_IMM`, and `DC_IL_JMP` [include/libdecomp/libdecomp.h:46-81]().
*   **IL Instruction (`DCLangInstruction`)**: A single operation in the IL, containing an opcode and either an immediate value or a pointer to a `DCLangVariable` [include/libdecomp/libdecomp.h:153-162]().
*   **IL Basic Block (`DCLangBasicBlock`)**: A container for a linked list of `DCLangInstruction` objects, representing a node in the IL-level control flow graph [include/libdecomp/libdecomp.h:164-173]().

### Control Flow Reconstruction
The process of transforming a flat graph of IL basic blocks into a hierarchical tree of high-level control structures.

*   **Control Node (`DCControlNode`)**: A node in the high-level tree representing a logical block (BODY), a conditional (IF, IF_ELSE), or a loop (WHILE) [include/libdecomp/libdecomp.h:175-187]().
*   **Scope (`DCControlNodeScope`)**: Defines the logical branch a node belongs to within a conditional structure (e.g., `CONTROL_NODE_SCOPE_TRUE` for the 'then' block) [include/libdecomp/libdecomp.h:134-139]().

### Data Flow and SSA
*   **Variable (`DCLangVariable`)**: Represents a storage location (register or memory). In the IL, variables track their native operand origin and participate in Static Single Assignment (SSA) via `ssa_parent` and `ssa_list` pointers [include/libdecomp/libdecomp.h:140-151]().

---

## Architectural Mapping

The following diagram maps high-level decompilation phases to the specific structures and functions that handle them.

**Decompilation Pipeline Mapping**
```mermaid
graph TD
    subgraph "Native Space"
        A["Program Query"] -- "dc_native_basic_block_decompose()" --> B["DCNativeRoutine"]
        B --> C["DCNativeBasicBlock"]
    end

    subgraph "IL Space"
        C -- "lift_instruction()" --> D["DCLangRoutine"]
        D --> E["DCLangBasicBlock"]
        E --> F["DCLangInstruction"]
        F --> G["DCLangVariable"]
    end

    subgraph "Control Space"
        E -- "dc_traverse()" --> H["DCControlNode"]
        H -- "DC_FormatAppendRoutine()" --> I["High-Level Source"]
    end

    style A stroke-dasharray: 5 5
    style I stroke-dasharray: 5 5
```
**Sources:** [include/libdecomp/libdecomp.h:226-241](), [libdecomp/native/basic_block.c:27-29](), [include/libdecomp/backend.h:163-169](), [include/libdecomp/formatter.h:50-50]()

---

## Internal Utilities

### DynArr (Dynamic Array/Linked List)
An intrusive linked-list allocator used throughout the library to manage collections of blocks, instructions, and variables. It allows for O(1) or O(N) allocation and recursive freeing.

| Function | Description | Code Pointer |
| :--- | :--- | :--- |
| `dynarr_alloc` | Allocates a new element and appends it to the tail of the list. | [libdecomp/dynarr.c:4-16]() |
| `dynarr_free_element` | Removes a specific element from the list and frees its memory. | [libdecomp/dynarr.c:18-38]() |
| `dynarr_free` | Recursively frees all elements in a list. | [libdecomp/dynarr.c:40-50]() |

### Visitor
A specialized hash set used to track visited addresses during routine discovery and CFG traversal to prevent infinite loops and redundant processing.

*   **Implementation**: Uses an open-addressing hash table with linear probing [libdecomp/visitor.c:33-53]().
*   **`dc_visitor_add`**: Inserts a 64-bit value (usually a VA) into the set [libdecomp/visitor.c:33-33]().
*   **`dc_visitor_get_compressed`**: Returns a flat array of all unique values stored in the visitor [libdecomp/visitor.c:55-64]().

---

## Backend and Formatter Interfaces

The library uses a vtable-based provider model to support multiple architectures and output languages.

**Interface Entity Relationship**
```mermaid
classDiagram
    class DCProgram {
        +DCDisassemblerBackend* disasm_backend
        +DCFormatterContext* formatter
        +DCNativeRoutine* native_routines
        +DCLangRoutine* lang_routines
    }

    class DCDisassemblerBackend {
        +instruction_is_jump()
        +operand_get_type()
        +lift_instruction()
    }

    class DCFormatterContext {
        +DCFormatterImplementation implementation
        +char routine_prefix[16]
        +char variable_prefix[16]
    }

    class DCFormatterImplementation {
        +fmt_function_header()
        +fmt_conditional_header()
        +fmt_memory_location()
    }

    DCProgram *-- DCDisassemblerBackend
    DCProgram *-- DCFormatterContext
    DCFormatterContext *-- DCFormatterImplementation
```
**Sources:** [include/libdecomp/libdecomp.h:226-241](), [include/libdecomp/backend.h:17-170](), [include/libdecomp/formatter.h:17-47]()

### Key Terms & Abbreviations

| Term | Definition |
| :--- | :--- |
| **VA** | Virtual Address. The memory address of an instruction in the original binary. |
| **Lifting** | The process of converting native instructions (e.g., X86 `MOV`) into IL operations (e.g., `DC_IL_STORE`). |
| **JCC** | Jump if Condition Met. A conditional branch instruction [include/libdecomp/backend.h:29-34](). |
| **Basic Block (BB)** | A straight-line code sequence with no branches in except to the entry and no branches out except from the exit. |
| **Merge Point** | A location in the CFG where multiple paths of execution converge, used to identify the end of `IF` or `WHILE` blocks. |
| **Query Callback** | A user-provided function (`DCProgramQueryInstructionCallback`) that returns opaque instruction objects by index [include/libdecomp/libdecomp.h:11-11](). |

**Sources:** [include/libdecomp/libdecomp.h:1-241](), [include/libdecomp/backend.h:1-170](), [include/libdecomp/formatter.h:1-55](), [libdecomp/decompiler.c:36-170](), [libdecomp/native/basic_block.c:1-80](), [libdecomp/dynarr.c:1-50](), [libdecomp/visitor.c:1-65]()