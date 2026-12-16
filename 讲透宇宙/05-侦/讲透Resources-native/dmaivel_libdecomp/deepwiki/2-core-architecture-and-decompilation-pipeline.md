<!-- source: DeepWiki mcp.deepwiki.com · repo dmaivel/libdecomp · page 2 Core Architecture and Decompilation Pipeline · fetched 2026-11-16 -->

# Core Architecture and Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/decompiler.c](libdecomp/decompiler.c)

</details>



The `libdecomp` library utilizes a multi-stage transformation pipeline to convert raw machine instructions into a structured, high-level representation. This process is divided into three primary layers: the **Native Layer**, the **Intermediate Language (IL) Layer**, and the **Control Flow Layer**.

The pipeline is orchestrated by `DC_ProgramDecompile`, which executes these phases sequentially to populate the `DCProgram` structure with decompiled routines [libdecomp/decompiler.c:1343-1375]().

### The Three-Layer Transformation

The architecture separates machine-specific details from logical analysis, allowing the core engine to remain architecture-agnostic while backends handle instruction semantics.

```mermaid
graph TD
    subgraph "Native Layer"
        A["Raw Instructions (Query Callback)"] --> B["split_routines"]
        B --> C["dc_native_basic_block_decompose"]
        C --> D["DCNativeRoutine / DCNativeBasicBlock"]
    end

    subgraph "IL Layer"
        D --> E["lift_instruction (Backend)"]
        E --> F["DCLangBasicBlock / DCLangInstruction"]
        F --> G["Optimization Passes (Copy Prop, DCE)"]
    end

    subgraph "Control Layer"
        G --> H["dc_traverse (CFG Reconstruction)"]
        H --> I["DCControlNode Tree (IF, WHILE, BODY)"]
        I --> J["Formatter (C, Zig, Python)"]
    end

    style A stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:** [include/libdecomp/libdecomp.h:226-241](), [libdecomp/decompiler.c:1343-1375]()

---

### 1. Native Layer: Discovery and Partitioning
The entry point of the pipeline involves identifying function boundaries and partitioning the instruction stream into basic blocks. The `DCNativeRoutine` structure serves as the primary container for this phase [include/libdecomp/libdecomp.h:34-44]().

*   **Routine Splitting**: `split_routines` scans the instruction stream to identify where functions begin and end based on call targets and return instructions.
*   **Block Decomposition**: `dc_native_basic_block_decompose` breaks these routines into `DCNativeBasicBlock` segments, ending at any branch or jump [include/libdecomp/libdecomp.h:24-32]().

For details, see [Native Layer: Routine and Basic Block Discovery](#2.1).

### 2. Intermediate Language (IL) and Lifting
Once the native structure is established, machine instructions are "lifted" into a generic Intermediate Language defined by `DCLangOpcodeEnum` [include/libdecomp/libdecomp.h:46-81](). This layer abstracts registers and memory access into `DCLangVariable` objects [include/libdecomp/libdecomp.h:140-151]().

*   **Lifting**: The backend's `lift_instruction` callback populates `DCLangInstruction` sequences.
*   **Variable Tracking**: Helpers like `il_load` and `il_store` manage the mapping between native operands and IL variables [libdecomp/decompiler.c:83-170]().

For details, see [Intermediate Language (IL) and Instruction Lifting](#2.2).

### 3. Control Flow Graph Reconstruction
The "flat" graph of IL basic blocks is converted into a hierarchical tree of high-level control structures (`DCControlNode`). This process handles the logic for nested conditionals and loops [include/libdecomp/libdecomp.h:175-187]().

*   **Traversal**: `dc_traverse` uses a `dc_traverser` state to walk the block graph [libdecomp/decompiler.c:1018-1035]().
*   **Structure Detection**: The engine identifies `CONTROL_NODE_IF`, `CONTROL_NODE_WHILE`, and `CONTROL_NODE_IF_ELSE` types by finding merge points in the graph [include/libdecomp/libdecomp.h:126-132]().

For details, see [Control Flow Graph Reconstruction](#2.3).

### 4. Optimization Pipeline
Before the final code generation, the IL undergoes several optimization passes to reduce noise (such as stack setup/teardown) and simplify expressions.

*   **Copy Propagation**: `dc_optimizer_copy_propagation` removes redundant variable assignments [libdecomp/decompiler.c:704-705]().
*   **Dead Code Elimination**: `dc_optimizer_remove_dead_code` strips instructions whose results are never used [libdecomp/decompiler.c:930-931]().

For details, see [Optimization Passes](#2.4).

---

### Data Entity Mapping
The following diagram bridges the high-level pipeline concepts to the specific C structures used within `libdecomp`.

```mermaid
classDiagram
    class DCProgram {
        +DCNativeRoutine* native_routines
        +DCLangRoutine* lang_routines
        +DCDisassemblerBackend* disasm_backend
    }
    class DCLangRoutine {
        +DCLangBasicBlock* basic_blocks
        +DCLangVariable* variables
        +DCControlNode* cfg
    }
    class DCLangBasicBlock {
        +DCLangInstruction* instructions
        +DCLangBasicBlock* go_to
        +DCLangBasicBlock* go_to_true
    }
    class DCControlNode {
        +DCControlNodeType type
        +DCControlNode* next_in_level
        +DCLangBasicBlock* bb
    }

    DCProgram "1" *-- "many" DCLangRoutine : manages
    DCLangRoutine "1" *-- "many" DCLangBasicBlock : contains
    DCLangRoutine "1" *-- "1" DCControlNode : roots_cfg
    DCLangBasicBlock "1" *-- "many" DCLangInstruction : owns
```
**Sources:** [include/libdecomp/libdecomp.h:164-201](), [include/libdecomp/libdecomp.h:226-241]()

### Internal Utilities
The pipeline relies on two critical internal utilities for memory and state management:
*   **DynArr**: An intrusive linked-list based allocator used for `DCLangInstruction` and `DCLangVariable` [libdecomp/decompiler.c:36-40]().
*   **DCVisitor**: A hash-set implementation used to track visited addresses during CFG traversal to prevent infinite loops [libdecomp/visitor.c:7-14]().

For details, see [Internal Utilities: DynArr and Visitor](#2.5).

---

