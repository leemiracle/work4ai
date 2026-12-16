# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/version.c](libdecomp/version.c)

</details>



`libdecomp` is a library designed to transform multi-architecture bytecode into high-level source code. It provides a modular pipeline that separates instruction decoding (backends) from the structural reconstruction of logic and the final source code generation (formatters).

The library is written in C and supports X86, X86-64, and ARM64 architectures through built-in integrations with the Capstone and Zydis disassembly frameworks.

### System Architecture

The core of `libdecomp` is the `DCProgram` structure [include/libdecomp/libdecomp.h:226-241](), which manages the lifecycle of a decompilation session. The process is divided into three primary layers:

1.  **Native Layer**: Discovery of routines and basic blocks from raw instructions.
2.  **IL Layer**: Lifting of native instructions into a platform-agnostic Intermediate Language (`DCLangInstruction`) [include/libdecomp/libdecomp.h:153-162]().
3.  **Control Layer**: Reconstruction of high-level control flow structures (IF, WHILE, etc.) into a `DCControlNode` tree [include/libdecomp/libdecomp.h:175-187]().

#### Data Flow and Code Entity Mapping

The following diagram illustrates how high-level decompilation concepts map to specific structures and functions within the codebase.

**Decompilation Pipeline Mapping**
```mermaid
graph TD
    subgraph "Native Space"
        A["Raw Instructions"] --> B["DC_ProgramSetImage"]
        B --> C["split_routines"]
        C --> D["DCNativeRoutine"]
        D --> E["DCNativeBasicBlock"]
    end

    subgraph "Intermediate Representation"
        E --> F["lift_instruction (Backend VTable)"]
        F --> G["DCLangRoutine"]
        G --> H["DCLangBasicBlock"]
        H --> I["DCLangInstruction"]
    end

    subgraph "Structural Analysis"
        I --> J["dc_traverse"]
        J --> K["DCControlNode (CFG)"]
        K --> L["dc_optimizer_copy_propagation"]
    end

    subgraph "Output Generation"
        L --> M["DC_ProgramDecompile"]
        M --> N["DCFormatterImplementation"]
        N --> O["Source Code (C, Zig, etc.)"]
    end
```
Sources: [include/libdecomp/libdecomp.h:226-241](), [include/libdecomp/libdecomp.h:175-187](), [include/libdecomp/libdecomp.h:189-201]().

### Core Components

#### Disassembler Backends
`libdecomp` uses a pluggable backend system defined by the `DCDisassemblerBackend` interface. This allows the library to remain architecture-agnostic while leveraging specialized disassemblers like Capstone or Zydis for instruction semantics.
*   For details, see [Disassembler Backends](#3).

#### Optimization Pipeline
The library includes an optimizer that operates on the IL layer. It handles tasks such as copy propagation and dead code elimination to produce cleaner, more readable output. The optimization intensity is controlled via `DC_ProgramSetOptimizationLevel` [include/libdecomp/libdecomp.h:303-306]().
*   For details, see [Optimization Passes](#2.4).

#### Formatter System
The final stage of the pipeline uses the `DCFormatterContext` [include/libdecomp/libdecomp.h:255]() to emit code in various programming languages. Built-in support is provided for C, Zig, Python, and a simplified expression format.
*   For details, see [Formatter System](#4).

### Integration Overview

Integrating `libdecomp` into an application typically involves initializing a `DCProgram`, configuring its backend and formatter, and providing a query callback to access instruction data.

**Library Entry Point Association**
```mermaid
graph LR
    subgraph "User Application"
        Init["DC_ProgramCreate"]
        Config["DC_ProgramSetBackend"]
        Image["DC_ProgramSetImage"]
    end

    subgraph "libdecomp Internals"
        Init --> P["DCProgram Struct"]
        Config --> B["DCDisassemblerBackend"]
        Image --> Q["DCProgramQueryInstructionCallback"]
    end

    subgraph "Execution"
        Run["DC_ProgramDecompile"]
        Run --> Pipe["Internal Pipeline"]
    end
```
Sources: [include/libdecomp/libdecomp.h:272-306](), [include/libdecomp/libdecomp.h:11]().

### Next Steps

To begin using or contributing to `libdecomp`, refer to the following child pages:

*   **[Getting Started](#1.1)**: Instructions for building the library and running the provided examples.
*   **[Public API Reference](#1.2)**: Detailed documentation of the `DC_` prefixed functions used to interface with the library.
*   **[Core Architecture and Decompilation Pipeline](#2)**: A deep dive into the transformation pipeline from bytes to nodes.

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [examples/simple/main.c](examples/simple/main.c)
- [examples/simple_capstone/main.c](examples/simple_capstone/main.c)
- [examples/simple_capstone_arm64/main.c](examples/simple_capstone_arm64/main.c)
- [libdecomp/version.c](libdecomp/version.c)

</details>



This guide provides a technical walkthrough for integrating `libdecomp` into your project. It covers the CMake build system, dependency management for disassembler backends, and the initialization sequence required to perform your first decompilation.

## Build System and Configuration

`libdecomp` uses CMake as its primary build system. The project is designed to be flexible, supporting both static and shared library builds and optional inclusion of example programs that demonstrate backend integration.

### Build Options

The following CMake options control the build process:

| Option | Description | Default |
| :--- | :--- | :--- |
| `LIBDECOMP_BUILD_EXAMPLES` | Builds the `decomp-cli` tool and bundled example programs. | `OFF` |
| `LIBDECOMP_BUILD_SHARED_LIB` | Toggles between `STATIC` and `SHARED` library types. | `OFF` |

By default, the project builds a static library named `decomp` [CMakeLists.txt:7-10](). The library version is injected during compilation via `LIBDECOMP_VERSION_MAJOR` and `LIBDECOMP_VERSION_MINOR` [CMakeLists.txt:23-26]().

### Dependency Management

When `LIBDECOMP_BUILD_EXAMPLES` is enabled, the build system utilizes `FetchContent` to automatically retrieve and build the necessary disassembler backends if they are not found on the local system [CMakeLists.txt:39-61]().

*   **Zydis**: Fetched from `https://github.com/zyantific/zydis.git` (v4.1.0) [CMakeLists.txt:43-50]().
*   **Capstone**: Fetched from `https://github.com/capstone-engine/capstone.git` (5.0.6) [CMakeLists.txt:54-61]().

**Build Process Flow**
The following diagram illustrates the relationship between CMake options and the generated artifacts.

"Build Logic Flow"
```mermaid
graph TD
    "Start" --> "CMakeLists.txt"
    "CMakeLists.txt" --> "Option:LIBDECOMP_BUILD_SHARED_LIB"
    "Option:LIBDECOMP_BUILD_SHARED_LIB" -- "ON" --> "LIB_TYPE=SHARED"
    "Option:LIBDECOMP_BUILD_SHARED_LIB" -- "OFF" --> "LIB_TYPE=STATIC"
    "LIB_TYPE" --> "add_library(decomp)"
    "CMakeLists.txt" --> "Option:LIBDECOMP_BUILD_EXAMPLES"
    "Option:LIBDECOMP_BUILD_EXAMPLES" -- "ON" --> "FetchContent(Zydis/Capstone)"
    "FetchContent(Zydis/Capstone)" --> "add_executable(decomp-cli)"
    "FetchContent(Zydis/Capstone)" --> "add_executable(simple)"
```
Sources: [CMakeLists.txt:1-80]()

---

## Integration and Usage

To use `libdecomp`, you must configure a `DCProgram` object, which acts as the central state container for the decompilation session.

### 1. Initialization and Image Setup

The first step is creating the program instance using `DC_ProgramCreate` [examples/simple/main.c:43](). You then provide the binary data through `DC_ProgramSetImage`. This function requires a query callback to allow the decompiler to access instruction data by index.

```c
static void *query(void *ctx, size_t index) {
    cs_insn *i = ctx;
    return &i[index];
}
// ...
DC_ProgramSetImage(program, query, insn_array, count);
```
Sources: [examples/simple_capstone/main.c:7-11](), [examples/simple_capstone/main.c:35-36]()

### 2. Backend Selection

`libdecomp` is backend-agnostic but provides built-in support for Capstone and Zydis. You must define the appropriate macro before including the headers to enable these features:

*   `#define LIBDECOMP_ENABLE_BUILTIN_BACKEND_ZYDIS` [examples/simple/main.c:1]()
*   `#define LIBDECOMP_ENABLE_BUILTIN_BACKEND_CAPSTONE` [examples/simple_capstone/main.c:1]()

The backend is initialized and attached to the program using `DC_ProgramSetBackend` [examples/simple/main.c:46-47]().

### 3. Formatter Configuration

The formatter determines the output language (e.g., C, Python, Zig). You select a formatter (e.g., `DC_FormatterLangC()`) and attach it via `DC_ProgramSetFormatter` [examples/simple/main.c:49-50]().

### 4. Decompilation Execution

The final step is calling `DC_ProgramDecompile`, which populates a provided character buffer with the reconstructed source code [examples/simple/main.c:53-55]().

**Object Association Diagram**
This diagram shows how high-level API calls interact with the underlying data structures.

"API to Code Entity Mapping"
```mermaid
graph LR
    subgraph "Public API"
        "DC_ProgramCreate"
        "DC_ProgramSetBackend"
        "DC_ProgramSetFormatter"
        "DC_ProgramDecompile"
    end

    subgraph "Internal Entities"
        "DCProgram[struct]"
        "DCDisassemblerBackend[vtable]"
        "DCFormatterContext[struct]"
    end

    "DC_ProgramCreate" -- "Allocates" --> "DCProgram[struct]"
    "DC_ProgramSetBackend" -- "Assigns" --> "DCDisassemblerBackend[vtable]"
    "DC_ProgramSetFormatter" -- "Assigns" --> "DCFormatterContext[struct]"
    "DC_ProgramDecompile" -- "Processes" --> "DCProgram[struct]"
```
Sources: [examples/simple/main.c:43-55](), [libdecomp/version.c:3-9]()

---

## Minimal Example (Capstone x86-64)

The following example demonstrates a complete workflow using the Capstone backend to decompile a small x86-64 shellcode snippet into C.

```c
#define LIBDECOMP_ENABLE_BUILTIN_BACKEND_CAPSTONE
#include <libdecomp/libdecomp.h>
#include <libdecomp/formatter/lang_c.h>

static void *query(void *ctx, size_t index) {
    return &((cs_insn *)ctx)[index];
}

int main() {
    uint8_t code[] = { 0x55, 0x48, 0x89, 0xe5, 0x8b, 0x45, 0xec, 0x5d, 0xc3 };
    csh handle;
    cs_insn *insn;
    
    cs_open(CS_ARCH_X86, CS_MODE_64, &handle);
    cs_option(handle, CS_OPT_DETAIL, CS_OPT_ON); 
    size_t count = cs_disasm(handle, code, sizeof(code), 0x1000, 0, &insn);

    DCProgram *program = DC_ProgramCreate();
    DC_ProgramSetImage(program, query, insn, count);

    DCDisassemblerBackend backend = DC_DisassemblerCapstone(CS_ARCH_X86, CS_MODE_64);
    DC_ProgramSetBackend(program, &backend);
    
    DCFormatterContext formatter = DC_FormatterLangC();
    DC_ProgramSetFormatter(program, &formatter);

    char buffer[512];
    DC_ProgramDecompile(program, buffer, sizeof(buffer));
    printf("%s", buffer);

    return 0;
}
```
Sources: [examples/simple_capstone/main.c:1-51]()

---

# Page: Public API Reference

# Public API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/program.c](libdecomp/program.c)
- [libdecomp/version.c](libdecomp/version.c)

</details>



This page provides a comprehensive reference for the public interface of `libdecomp`. All public functions are prefixed with `DC_` and are designed to manage the lifecycle of a decompilation task, from program creation to final code generation.

## Versioning and Initialization

The library uses a major/minor versioning scheme. The version can be retrieved at runtime to ensure compatibility.

### `DC_Version`
Retrieves the current version of the library.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `major` | `int *` | (Optional) Pointer to store the major version. |
| `minor` | `int *` | (Optional) Pointer to store the minor version. |
| **Returns** | `int` | Version encoded as `(major << 8) | minor`. |

**Sources:**
- [include/libdecomp/libdecomp.h:265-265]() (Declaration)
- [libdecomp/version.c:3-9]() (Implementation)

---

## Program Lifecycle Management

The `DCProgram` structure is the central context for all decompilation operations. It maintains the state of the native image, intermediate representation, and configuration for backends and formatters.

### `DC_ProgramCreate`
Allocates and initializes a new `DCProgram` context.

- **Implementation Details**: The function uses `calloc` to ensure all fields are zero-initialized. It specifically allocates the `initial_image` as a `DCNativeBasicBlock` and sets the default `optimization_level` to `1` [libdecomp/program.c:4-11]().
- **Memory Management**: The caller is responsible for freeing the returned pointer using standard `free()` [include/libdecomp/libdecomp.h:272-272]().

### `DC_ProgramSetImage`
Configures the source of native instructions for the decompiler.

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `program` | `DCProgram*` | The program context. |
| `query_callback` | `DCProgramQueryInstructionCallback` | Function to retrieve instructions by index. |
| `ctx` | `void*` | User-defined context passed to the callback. |
| `count` | `size_t` | Total number of instructions in the image. |

- **Data Flow**: This function populates the `query_callback`, `query_ctx`, and `query_len` fields of the `DCProgram` struct [libdecomp/program.c:13-21]().

### `DC_ProgramSetBackend`
Attaches a disassembler backend (e.g., Capstone or Zydis) to the program context [libdecomp/program.c:23-27](). The backend is responsible for lifting native instructions into the library's internal IL [include/libdecomp/libdecomp.h:293-294]().

### `DC_ProgramSetFormatter`
Attaches an output formatter (e.g., C, Zig, Python) to the program context [libdecomp/program.c:29-33](). The formatter defines how the reconstructed control flow and IL are rendered into text [include/libdecomp/libdecomp.h:302-303]().

### `DC_ProgramSetOptimizationLevel`
Sets the aggressiveness of the optimization passes.
- **Level 0**: Minimal processing.
- **Level 1**: Default. Enables copy propagation and dead code elimination [libdecomp/program.c:8-8](), [libdecomp/program.c:35-41]().

**Sources:**
- [include/libdecomp/libdecomp.h:226-242]() (`DCProgram` definition)
- [libdecomp/program.c:1-41]() (Function implementations)

---

## Execution and Error Handling

### `DC_ProgramDecompile`
The primary entry point for the decompilation pipeline. This function triggers the transformation from native instructions to formatted source code.

**Data Flow Overview:**
1. **Routine Discovery**: Scans the image to identify function boundaries.
2. **Lifting**: Uses the `disasm_backend` to convert native instructions to IL.
3. **CFG Reconstruction**: Builds the control flow graph.
4. **Optimization**: Applies passes based on `optimization_level`.
5. **Formatting**: Invokes the `formatter` to generate the final string.

### `DCError` Codes
Functions may return or set error codes defined in the `DCError` enum:

| Error Code | Value | Description |
| :--- | :--- | :--- |
| `DC_ERROR_NONE` | 0 | Success. |
| `DC_ERROR_BAD_DISASM_INSTRUCTION` | 1 | Backend failed to decode an instruction. |
| `DC_ERROR_PROGRAM_MISSING_BACKEND` | 2 | No backend set via `DC_ProgramSetBackend`. |
| `DC_ERROR_PROGRAM_MISSING_FORMATTER` | 3 | No formatter set via `DC_ProgramSetFormatter`. |
| `DC_ERROR_MISSING_QUERY` | 6 | No image/callback set via `DC_ProgramSetImage`. |
| `DC_ERROR_BAD_CONTROL_FLOW` | 7 | Failed to reconstruct valid CFG nodes. |

**Sources:**
- [include/libdecomp/libdecomp.h:13-22]() (`DCError` definition)
- [include/libdecomp/libdecomp.h:313-313]() (`DC_ProgramDecompile` declaration)

---

## The Query Callback Contract

The library does not assume instructions are stored in a flat buffer. Instead, it uses a callback mechanism to abstract the instruction source.

### `DCProgramQueryInstructionCallback`
```c
typedef void*(*DCProgramQueryInstructionCallback)(void *ctx, size_t index);
```
- **`ctx`**: The pointer provided during `DC_ProgramSetImage`.
- **`index`**: The zero-based index of the instruction to retrieve.
- **Returns**: A pointer to the native instruction object (e.g., `cs_insn` for Capstone or `ZydisDecodedInstruction` for Zydis).

**Sources:**
- [include/libdecomp/libdecomp.h:11-11]() (Typedef)
- [include/libdecomp/libdecomp.h:282-285]() (Usage in `DC_ProgramSetImage`)

---

## Architectural Diagrams

### Program Configuration Flow
This diagram maps the natural language setup process to the specific code entities and fields within `DCProgram`.

Title: DCProgram Configuration Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Native Instructions"]
        Logic["Lifting Logic"]
        Output["Language Syntax"]
    end

    subgraph "Code Entity Space (DCProgram)"
        DCProgram["struct DCProgram"]
        
        Input -->|Configures| Callback["query_callback"]
        Input -->|Provides| QCtx["query_ctx"]
        
        Logic -->|Assigned to| Backend["disasm_backend"]
        
        Output -->|Assigned to| Formatter["formatter"]
        
        DCProgram --- Callback
        DCProgram --- QCtx
        DCProgram --- Backend
        DCProgram --- Formatter
    end

    DC_ProgramSetImage["DC_ProgramSetImage()"] -.-> Callback
    DC_ProgramSetBackend["DC_ProgramSetBackend()"] -.-> Backend
    DC_ProgramSetFormatter["DC_ProgramSetFormatter()"] -.-> Formatter
```
**Sources:**
- [include/libdecomp/libdecomp.h:226-241]()
- [libdecomp/program.c:13-33]()

### API Interaction Sequence
This diagram illustrates the typical lifecycle of a `libdecomp` session.

Title: Public API Execution Sequence
```mermaid
sequenceDiagram
    participant User as "User Application"
    participant API as "Public API (program.c)"
    participant State as "DCProgram Instance"

    User->>API: "DC_ProgramCreate()"
    API->>State: "calloc(1, sizeof(DCProgram))"
    State-->>User: "DCProgram*"

    User->>API: "DC_ProgramSetImage(prog, cb, ctx, count)"
    API->>State: "Update query_callback & query_len"

    User->>API: "DC_ProgramSetBackend(prog, &backend)"
    API->>State: "Update disasm_backend"

    User->>API: "DC_ProgramDecompile(prog)"
    Note over API, State: "Internal Pipeline Execution"
    State-->>User: "char* (Decompiled Code)"
```
**Sources:**
- [libdecomp/program.c:4-11]()
- [libdecomp/program.c:13-27]()
- [include/libdecomp/libdecomp.h:313-313]()

---

# Page: Core Architecture and Decompilation Pipeline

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

# Page: Native Layer: Routine and Basic Block Discovery

# Native Layer: Routine and Basic Block Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libdecomp/decompiler.c](libdecomp/decompiler.c)
- [libdecomp/native/basic_block.c](libdecomp/native/basic_block.c)
- [libdecomp/native/basic_block.h](libdecomp/native/basic_block.h)
- [libdecomp/visitor.c](libdecomp/visitor.c)
- [libdecomp/visitor.h](libdecomp/visitor.h)

</details>



The Native Layer is the first phase of the `libdecomp` pipeline. Its primary responsibility is to transform a linear stream of native instructions—provided by the user via a query callback—into a structured graph of routines and basic blocks. This process involves identifying function boundaries and partitioning instruction sequences based on control flow changes (jumps, calls, and returns).

## Routine Identification and Splitting

Before basic blocks can be analyzed, the decompiler must group instructions into routines. The process of identifying these boundaries is facilitated by the `split_routines` logic (invoked during `DC_ProgramDecompile`). 

A routine is defined by the `DCLangRoutine` structure, which tracks the range of instructions it encompasses via `query_begin` and `query_end` indices. These indices refer to the positions in the instruction stream provided by the `DCProgram`'s `query_callback`.

### Routine Discovery Flow
1. **Instruction Scanning**: The system iterates through the instructions provided by the backend.
2. **Boundary Detection**: It identifies "terminal" instructions (like returns) and "entry" points (like call targets or explicit function starts).
3. **Metadata Association**: Each routine maintains its own list of variables (`DCLangVariable`) and native basic blocks (`DCNativeBasicBlock`).

**Sources:**
- [libdecomp/decompiler.c:42-71]() (Variable and routine metadata management)
- [libdecomp/native/basic_block.c:34-35]() (Use of `query_begin` and `query_callback`)

---

## Basic Block Decomposition

Once a routine's instruction range is established, `dc_native_basic_block_decompose` partitions that range into basic blocks. A basic block is a sequence of instructions with exactly one entry point and one exit point.

### The Decomposition Algorithm

The function `dc_native_basic_block_decompose` performs a two-pass analysis:

1. **Leader Identification**:
   - The first instruction of the routine is a leader.
   - Any instruction that is the target of a jump (conditional or unconditional) is a leader.
   - The instruction immediately following a conditional jump is a leader.
   - These addresses are collected using a `DCVisitor` to ensure uniqueness.

2. **Partitioning**:
   - The collected leader addresses are sorted.
   - The instruction stream is traversed again, and new `DCNativeBasicBlock` structures are created whenever a leader address is encountered.
   - Blocks are linked together in a linear list within the `DCNativeRoutine` using the `dynarr` intrusive allocator.

### Data Flow: Native to Block Structure

The following diagram illustrates how raw instruction data is processed into `DCNativeBasicBlock` entities.

**Native Block Discovery Logic**
```mermaid
graph TD
    subgraph "Instruction Source"
        QC["DCProgram.query_callback"]
    end

    subgraph "Phase 1: Leader Discovery"
        DV["DCVisitor (Hash Set)"]
        IS_JMP{"instruction_is_jump?"}
        GET_TGT["instruction_get_jump_target"]
        GET_PAS["instruction_get_jump_passed"]
    end

    subgraph "Phase 2: Partitioning"
        SORT["qsort (Address Order)"]
        NEW_BB["dc_native_routine_create_bb"]
        DYN["dynarr_alloc"]
    end

    QC --> IS_JMP
    IS_JMP -- "Yes" --> GET_TGT
    IS_JMP -- "JCC" --> GET_PAS
    GET_TGT --> DV
    GET_PAS --> DV
    
    DV -- "Compressed Addresses" --> SORT
    SORT --> NEW_BB
    NEW_BB --> DYN
    DYN -- "Result" --> BB_LIST["DCNativeRoutine.basic_blocks"]
```

**Sources:**
- [libdecomp/native/basic_block.c:27-80]() (Implementation of `dc_native_basic_block_decompose`)
- [libdecomp/native/basic_block.c:16-25]() (Implementation of `dc_native_routine_create_bb`)
- [libdecomp/native/basic_block.c:9-14]() (Address sorting for block boundaries)

---

## The Role of DCVisitor

The `DCVisitor` is a specialized utility used during decomposition to track unique addresses without duplicates. It is implemented as an open-addressing hash set.

- **Purpose**: It stores the target addresses of all branch instructions found within a routine to determine where new basic blocks must start.
- **Implementation**: It uses a simple 64-bit hash function to map virtual addresses to slots in a fixed-capacity array.
- **Conflict Resolution**: It employs linear probing if a hash collision occurs.

### Key DCVisitor Operations
| Function | Description |
| :--- | :--- |
| `dc_visitor_create` | Allocates a new visitor with a specified capacity (default 128 in decomposition). |
| `dc_visitor_add` | Adds a new address; returns `false` if the address was already present. |
| `dc_visitor_get_compressed` | Returns a tightly packed array of all unique addresses added. |

**Sources:**
- [libdecomp/visitor.c:25-31]() (Visitor creation)
- [libdecomp/visitor.c:33-53]() (Hashing and collision logic)
- [libdecomp/visitor.c:55-64]() (Extraction of unique addresses)

---

## Entity Mapping: Native Layer Structures

This diagram bridges the gap between the conceptual decomposition process and the actual C structures defined in the codebase.

**Native Layer Code Entity Map**
```mermaid
classDiagram
    class DCProgram {
        +void* query_ctx
        +query_callback_t query_callback
    }
    class DCNativeRoutine {
        +size_t query_begin
        +size_t query_end
        +DCNativeBasicBlock* basic_blocks
        +DCLangVariable* variables
    }
    class DCNativeBasicBlock {
        +uintptr_t start_va
        +uintptr_t end_va
        +size_t query_begin
        +size_t query_end
        +DCNativeBasicBlock* next
    }
    class DCVisitor {
        +size_t capacity
        +size_t count
        +uint64_t[] values
    }

    DCProgram "1" -- "*" DCNativeRoutine : defines ranges in
    DCNativeRoutine "1" -- "*" DCNativeBasicBlock : partitioned into
    DCNativeBasicBlock ..> DCVisitor : uses for discovery
```

### Implementation Details
- **Address Range**: Every `DCNativeBasicBlock` stores both the Virtual Addresses (`start_va`, `end_va`) and the indices into the instruction stream (`query_begin`, `query_end`). This dual tracking allows the decompiler to map back to original binary locations while maintaining an efficient index-based access pattern. [libdecomp/native/basic_block.c:52-74]()
- **Memory Management**: Basic blocks are allocated using `dynarr_alloc`, which places them in a contiguous-like memory region managed by the `DCNativeRoutine`. This reduces allocation overhead during the analysis of large functions. [libdecomp/native/basic_block.c:19-20]()

**Sources:**
- [libdecomp/native/basic_block.c:16-25]() (Allocation logic)
- [libdecomp/visitor.h:8-12]() (Visitor structure)
- [libdecomp/native/basic_block.c:52-74]() (Block initialization)

---

# Page: Intermediate Language (IL) and Instruction Lifting

# Intermediate Language (IL) and Instruction Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/backend.h](include/libdecomp/backend.h)
- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/decompiler.c](libdecomp/decompiler.c)

</details>



This section documents the Intermediate Language (IL) used by `libdecomp` to represent program logic in an architecture-agnostic format. It covers the opcode set, the data structures for instructions and basic blocks, variable tracking, and the lifting process that translates native instructions into IL.

## IL Data Structures and Opcode Set

The IL is a stack-based representation where complex operations are broken down into primitive components. The core of the IL is defined by the `DCLangOpcodeEnum`, which contains 33 opcodes ranging from memory access to arithmetic and control flow [include/libdecomp/libdecomp.h:46-81]().

### DCLangOpcodeEnum
The IL opcodes include:
*   **Data Movement**: `DC_IL_LOAD_IMM`, `DC_IL_LOAD_REG`, `DC_IL_STORE` [include/libdecomp/libdecomp.h:48-50]().
*   **Memory Access**: `DC_IL_READ`, `DC_IL_WRITE` [include/libdecomp/libdecomp.h:51-52]().
*   **Arithmetic/Logic**: `DC_IL_ADD`, `DC_IL_SUB`, `DC_IL_MUL`, `DC_IL_DIV`, `DC_IL_AND`, `DC_IL_OR`, `DC_IL_XOR`, `DC_IL_SHL`, `DC_IL_SHR`, `DC_IL_NEG` [include/libdecomp/libdecomp.h:53-62]().
*   **Control Flow**: `DC_IL_JMP`, `DC_IL_JZ`, `DC_IL_CALL`, `DC_IL_RET` [include/libdecomp/libdecomp.h:64-78]().

### Instruction and Basic Block Structures
IL instructions are encapsulated in `DCLangInstruction`, which uses a union to store either an immediate value or a pointer to a `DCLangVariable` [include/libdecomp/libdecomp.h:153-162](). These instructions are organized into `DCLangBasicBlock` structures, which represent a linear sequence of code ending in a branch [include/libdecomp/libdecomp.h:164-173]().

| Structure | Role | Key Fields |
| :--- | :--- | :--- |
| `DCLangInstruction` | Single IL operation | `opcode`, `size`, `immediate`/`variable` |
| `DCLangVariable` | Represents a register or stack location | `index`, `size`, `is_param`, `native_operand` |
| `DCLangBasicBlock` | Container for instructions | `instructions`, `go_to`, `go_to_true` |
| `DCLangRoutine` | Container for IL blocks and variables | `basic_blocks`, `variables`, `retval` |

**Sources:** [include/libdecomp/libdecomp.h:140-201]()

## Variable Tracking via DCLangVariable

Variables in `libdecomp` are mapped from native operands (registers or memory locations) to `DCLangVariable` instances. The function `il_get_variable` manages this mapping by checking if a variable for a specific native operand already exists in the `DCLangRoutine`; if not, it allocates a new one using the `dynarr` allocator [libdecomp/decompiler.c:42-71]().

The `DCLangVariable` structure also supports Static Single Assignment (SSA) form through `ssa_parent`, `ssa_list`, and `ssa_last` pointers, allowing the decompiler to track different versions of the same native register across the routine [include/libdecomp/libdecomp.h:148-150]().

**Sources:** [libdecomp/decompiler.c:42-71](), [include/libdecomp/libdecomp.h:140-151]()

## Instruction Lifting Process

Lifting is the process of converting native instructions (e.g., x86 `MOV`, `ADD`) into a sequence of `DCLangInstruction` objects. This is performed via the `lift_instruction` callback provided by the `DCDisassemblerBackend` [include/libdecomp/backend.h:169]().

### Lifting Helpers: il_load and il_store
To simplify backend implementation, `libdecomp` provides `il_load` and `il_store` helpers. These functions abstract the complexity of operand types (immediate, register, or memory).

*   **`il_load`**: Generates IL to move a value into the "expression stack". If the operand is memory, it calculates the address (using `il_load_address`) and emits a `DC_IL_READ` [libdecomp/decompiler.c:83-127]().
*   **`il_store`**: Generates IL to move a value from the "expression stack" into a variable or memory location. If the operand is memory, it emits a `DC_IL_WRITE` [libdecomp/decompiler.c:129-170]().

### Lifting Data Flow
The following diagram illustrates how native instructions are transformed into IL entities.

**Instruction Lifting Data Flow**
```mermaid
graph TD
    subgraph "Native Space"
        N_INS["Native Instruction (void* iobj)"]
        N_OP["Native Operand (void* oobj)"]
    end

    subgraph "Code Entity Space"
        BACKEND["DCDisassemblerBackend"]
        LIFT_CB["lift_instruction()"]
        LOAD_H["il_load()"]
        STORE_H["il_store()"]
        GET_VAR["il_get_variable()"]
    end

    subgraph "IL Space"
        IL_INS["DCLangInstruction"]
        IL_BB["DCLangBasicBlock"]
        IL_VAR["DCLangVariable"]
    end

    N_INS --> BACKEND
    BACKEND --> LIFT_CB
    LIFT_CB --> LOAD_H
    LIFT_CB --> STORE_H
    
    LOAD_H --> GET_VAR
    STORE_H --> GET_VAR
    GET_VAR --> IL_VAR
    
    LOAD_H --> IL_INS
    STORE_H --> IL_INS
    IL_INS --> IL_BB
```
**Sources:** [include/libdecomp/backend.h:17-170](), [libdecomp/decompiler.c:36-170]()

## Implementation Details

### Instruction Chaining
Instructions are added to a basic block's linked list using the `add_ins` function. This function uses the internal `dynarr_alloc` utility to manage memory for the instructions [libdecomp/decompiler.c:36-40]().

### Memory Address Calculation
When lifting memory operands, `il_load_address` is called. It retrieves the base register and displacement from the backend and emits `DC_IL_LOAD_REG`, `DC_IL_LOAD_IMM`, and `DC_IL_ADD` instructions to compute the effective address [libdecomp/decompiler.c:73-81]().

**System Component Mapping**
```mermaid
graph LR
    subgraph "Logic"
        L1["DCLangOpcodeEnum"]
        L2["il_load/il_store"]
    end

    subgraph "Data"
        D1["DCLangInstruction"]
        D2["DCLangVariable"]
        D3["DCLangBasicBlock"]
    end

    subgraph "Backend Interface"
        B1["operand_get_type()"]
        B2["operand_get_bitsize()"]
        B3["lift_instruction()"]
    end

    B3 -- "populates" --> D3
    L2 -- "uses" --> B1
    L2 -- "uses" --> B2
    L2 -- "creates" --> D1
    D1 -- "references" --> D2
    D1 -- "uses" --> L1
```
**Sources:** [include/libdecomp/libdecomp.h:46-173](), [libdecomp/decompiler.c:73-170](), [include/libdecomp/backend.h:82-170]()

---

# Page: Control Flow Graph Reconstruction

# Control Flow Graph Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/libdecomp.h](include/libdecomp/libdecomp.h)
- [libdecomp/decompiler.c](libdecomp/decompiler.c)

</details>



The Control Flow Graph (CFG) reconstruction phase is responsible for transforming a flat sequence of Intermediate Language (IL) basic blocks into a structured tree of high-level control flow constructs. This process converts raw jumps and conditional branches into structured `IF`, `IF_ELSE`, and `WHILE` nodes, which are more suitable for high-level language formatting.

## Core Data Structures

The reconstruction process centers around the `DCControlNode` structure, which represents a node in the recovered control tree.

### DCControlNode
The `DCControlNode` is defined in [include/libdecomp/libdecomp.h:175-187](). It tracks the hierarchical relationship between code blocks and their control flow type.

| Field | Description |
| :--- | :--- |
| `type` | The nature of the node: `BODY`, `IF`, `WHILE`, or `IF_ELSE` [include/libdecomp/libdecomp.h:126-132](). |
| `scope` | Indicates if the node belongs to a `TRUE` or `FALSE` branch of a conditional [include/libdecomp/libdecomp.h:134-139](). |
| `bb` | Pointer to the underlying `DCLangBasicBlock` [include/libdecomp/libdecomp.h:184-184](). |
| `parent` | Pointer to the parent node in the hierarchy [include/libdecomp/libdecomp.h:178-178](). |
| `next_in_level` | Sibling pointer for nodes at the same nesting depth [include/libdecomp/libdecomp.h:177-177](). |

### DCControlNodeScope
Scopes are used during traversal to track which branch of a conditional is currently being processed.
* `CONTROL_NODE_SCOPE_NONE`: Default for linear code or loop bodies.
* `CONTROL_NODE_SCOPE_TRUE`: Code executed when a condition is met.
* `CONTROL_NODE_SCOPE_FALSE`: Code executed in an `ELSE` block.
[include/libdecomp/libdecomp.h:134-139]()

## Traversal and Reconstruction Logic

The primary entry point for CFG reconstruction is `dc_traverse`, which initializes the `DCControlNode` tree for a routine.

### dc_traverse
This function iterates through the basic blocks of a `DCLangRoutine` and invokes `dc_traverser` to build the tree [libdecomp/decompiler.c:514-530](). It uses a `DCVisitor` to track visited blocks and prevent infinite loops during reconstruction [libdecomp/decompiler.c:518-518]().

### dc_traverser
`dc_traverser` is the recursive engine of the reconstruction [libdecomp/decompiler.c:378-512](). It analyzes the exit conditions of a basic block to determine the next control structure:

1.  **Linear Flow**: If a block has only one successor (`go_to`), it creates a `CONTROL_NODE_BODY` [libdecomp/decompiler.c:395-403]().
2.  **Conditional Flow**: If a block has two successors (`go_to` and `go_to_true`), it identifies either an `IF` or `IF_ELSE` structure [libdecomp/decompiler.c:425-470]().
3.  **Loop Detection**: It checks if a successor has already been visited in the current path to identify `WHILE` loops [libdecomp/decompiler.c:385-393]().

### Merge Point Discovery
A critical part of reconstruction is identifying where conditional branches converge. This is handled by `find_earliest_merge_point` [libdecomp/decompiler.c:328-360]().

The function identifies the first basic block that is reachable from both the `TRUE` and `FALSE` paths of a conditional. This block marks the end of the `IF/ELSE` scope and the return to the parent scope's linear flow.

## Implementation Flow Diagram

The following diagram illustrates how the `dc_traverser` interacts with the IL layer to produce the `DCControlNode` tree.

### CFG Reconstruction Process
```mermaid
graph TD
    subgraph "Input: IL Layer"
        BB["DCLangBasicBlock"]
    end

    subgraph "Process: dc_traverser"
        START["dc_traverser()"] --> CHECK_VISITED{"Is BB Visited?"}
        CHECK_VISITED -- "Yes" --> LOOP["Identify Loop / STOP_ALREADY_VISITED"]
        CHECK_VISITED -- "No" --> TYPE{"Check BB Exit"}
        
        TYPE -- "One Successor (go_to)" --> BODY["Create CONTROL_NODE_BODY"]
        TYPE -- "Two Successors" --> MERGE["find_earliest_merge_point()"]
        
        MERGE --> IF_TYPE{"Merge Point found?"}
        IF_TYPE -- "Yes" --> IF_ELSE["Create CONTROL_NODE_IF_ELSE"]
        IF_TYPE -- "No" --> IF_ONLY["Create CONTROL_NODE_IF"]
    end

    subgraph "Output: Control Layer"
        CN["DCControlNode Tree"]
    end

    BODY --> CN
    IF_ELSE --> CN
    IF_ONLY --> CN
    LOOP --> CN
```
Sources: [libdecomp/decompiler.c:328-360](), [libdecomp/decompiler.c:378-512](), [include/libdecomp/libdecomp.h:164-187]()

## Data Flow: From IL to Control Nodes

This diagram bridges the "Natural Language Space" of control structures to the "Code Entity Space" of the internal structures.

### Control Flow Mapping
```mermaid
graph LR
    subgraph "IL Basic Blocks"
        IL_BB1["DCLangBasicBlock (Entry)"]
        IL_BB2["DCLangBasicBlock (True Path)"]
        IL_BB3["DCLangBasicBlock (False Path)"]
        IL_BB4["DCLangBasicBlock (Merge)"]
    end

    subgraph "Reconstruction Logic"
        TRAV["dc_traverser"]
        FEMP["find_earliest_merge_point"]
    end

    subgraph "Control Node Tree"
        CN_IF["DCControlNode (TYPE: IF_ELSE)"]
        CN_T["DCControlNode (SCOPE: TRUE)"]
        CN_F["DCControlNode (SCOPE: FALSE)"]
        CN_M["DCControlNode (Linear Follow-up)"]
    end

    IL_BB1 --> TRAV
    TRAV --> FEMP
    FEMP -- "Finds IL_BB4" --> CN_IF
    IL_BB2 --> CN_T
    IL_BB3 --> CN_F
    IL_BB4 --> CN_M
    CN_T --> CN_IF
    CN_F --> CN_IF
    CN_M --> CN_IF
```
Sources: [libdecomp/decompiler.c:378-512](), [include/libdecomp/libdecomp.h:175-187]()

## Summary of Key Functions

| Function | File | Description |
| :--- | :--- | :--- |
| `dc_traverse` | [libdecomp/decompiler.c:514]() | Entry point for CFG recovery; manages the `DCVisitor` and routine root. |
| `dc_traverser` | [libdecomp/decompiler.c:378]() | Recursive function that builds the `DCControlNode` tree by inspecting block successors. |
| `find_earliest_merge_point` | [libdecomp/decompiler.c:328]() | Locates the basic block where two divergent paths meet. |
| `dc_traverser_get_successors` | [libdecomp/decompiler.c:362]() | Helper to retrieve the number of outgoing edges from a basic block. |

Sources: [libdecomp/decompiler.c:328-530]()

---

# Page: Optimization Passes

# Optimization Passes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libdecomp/decompiler.c](libdecomp/decompiler.c)

</details>



The optimization pipeline in `libdecomp` transforms the lifted Intermediate Language (IL) into a more concise and readable form. These passes are designed to eliminate architectural artifacts (like redundant register moves) and simplify logical expressions before the final control-flow reconstruction and formatting phases.

### Optimization Control

The optimization pipeline is toggled via the `optimization_level` field in the `DCProgram` structure. This level is set using the public API function `DC_ProgramSetOptimizationLevel` [libdecomp/decompiler.c:646-649]().

| Level | Description |
| :--- | :--- |
| `0` | No optimization. IL is formatted as lifted. |
| `1+` | Enables Copy Propagation, Dead Code Elimination, and Shift Simplification. |

The main entry point for optimizations is `dc_optimize_routine` [libdecomp/optimizer.c:215-226](), which executes the passes sequentially if the optimization level is greater than zero.

---

### Copy Propagation

Copy propagation is the primary pass for reducing "noise" in the decompiled output. It identifies assignments where a variable is assigned the value of another variable or a constant, and replaces subsequent uses of the destination variable with the source value.

#### Implementation: Variable History Stack
The optimizer uses a "variable history" mechanism to track the state of variables across the IL stream.

1.  **History Tracking**: The `dc_optimizer_copy_propagation` function [libdecomp/optimizer.c:134-213]() iterates through the instructions of a routine.
2.  **State Management**: It maintains a stack of `DCOptimizerVariableHistory` [libdecomp/optimizer.c:127-132]() objects. When a `DC_IL_STORE` is encountered, the optimizer records what is being stored into that variable.
3.  **Substitution**: When a `DC_IL_LOAD_REG` occurs, the optimizer checks the history. If the variable currently holds a known constant or another variable, the `DC_IL_LOAD_REG` instruction is replaced with the corresponding `DC_IL_LOAD_IMM` or a load of the original source variable [libdecomp/optimizer.c:156-174]().

#### Data Flow: Copy Propagation
This diagram illustrates how a redundant move is propagated and eventually cleaned.

**Logic to Code Entity Bridge**
```mermaid
graph TD
    subgraph "Logic Space"
        A["Assignment: x = y"] --> B["Use: z = x + 1"]
        B --> C["Propagated: z = y + 1"]
    end

    subgraph "Code Entity Space"
        direction TB
        OP_CP["dc_optimizer_copy_propagation"] -- "Tracks" --> HIST["DCOptimizerVariableHistory"]
        OP_CP -- "Modifies" --> INS_LOAD["DC_IL_LOAD_REG"]
        INS_LOAD -- "Becomes" --> INS_IMM["DC_IL_LOAD_IMM"]
    end

    A -.-> OP_CP
    B -.-> INS_LOAD
    C -.-> INS_IMM
```
Sources: [libdecomp/optimizer.c:127-132](), [libdecomp/optimizer.c:134-213]()

---

### Dead Code Elimination (DCE)

`libdecomp` implements two levels of dead code removal to clean up the IL after copy propagation has rendered certain instructions obsolete.

#### 1. Removing Dead Instructions
The function `dc_optimizer_remove_dead_code` [libdecomp/optimizer.c:13-75]() performs a liveness-style analysis:
*   It marks instructions that have "side effects" (e.g., `DC_IL_WRITE`, `DC_IL_CALL`, `DC_IL_RET`, or conditional branches).
*   It performs a backward pass: if a variable is stored but never subsequently loaded before being overwritten or the routine ends, the `DC_IL_STORE` and the instructions producing its value are candidates for removal.
*   Instructions marked as `is_dead` are unlinked from the `DCLangBasicBlock` instruction list.

#### 2. Removing Dead Variables
After instructions are removed, the `DCLangVariable` list may contain variables that are no longer referenced by any instruction. The `dc_optimizer_remove_dead_variables` function [libdecomp/optimizer.c:77-105]() iterates through the routine's variable list and removes any that lack an active reference in the IL.

---

### Shift Simplification

The `dc_optimizer_simplify_shifts` pass [libdecomp/optimizer.c:107-125]() targets specific arithmetic patterns often generated during lifting, particularly those involving bitwise shifts used for address calculation or bitfield extraction.

It looks for sequences where a shift amount is immediately preceded by a constant load and collapses them into a single logical operation where possible, reducing the depth of the expression tree.

---

### Optimization Pipeline Flow

The following diagram maps the transformation of a `DCLangRoutine` through the optimization functions defined in `optimizer.c`.

**Optimization Pipeline**
```mermaid
flowchart LR
    START(["DCLangRoutine (Raw)"]) --> CP["dc_optimizer_copy_propagation"]
    CP --> SS["dc_optimizer_simplify_shifts"]
    SS --> DCE_INS["dc_optimizer_remove_dead_code"]
    DCE_INS --> DCE_VAR["dc_optimizer_remove_dead_variables"]
    DCE_VAR --> END(["DCLangRoutine (Optimized)"])

    subgraph "optimizer.c"
        CP
        SS
        DCE_INS
        DCE_VAR
    end
```
Sources: [libdecomp/optimizer.c:215-226](), [libdecomp/optimizer.c:13-213]()

### SSA Infrastructure Notes

While the current optimizer primarily uses a history-stack approach for propagation, the IL structure (`DCLangInstruction`) includes fields that support Single Static Assignment (SSA) form transformation. The `variable` pointers and `index` fields within `DCLangVariable` [libdecomp/libdecomp.h:203-210]() are designed to allow versioning of variables, though the current optimization passes operate on a simplified version of this infrastructure to maintain performance during real-time decompilation.

Sources:
*   **Optimization Entry**: [libdecomp/optimizer.c:215-226]()
*   **Copy Propagation**: [libdecomp/optimizer.c:134-213]()
*   **Dead Code Elimination**: [libdecomp/optimizer.c:13-75]()
*   **Dead Variable Removal**: [libdecomp/optimizer.c:77-105]()
*   **Shift Simplification**: [libdecomp/optimizer.c:107-125]()
*   **Variable History Structure**: [libdecomp/optimizer.c:127-132]()
*   **Optimization Level API**: [libdecomp/decompiler.c:646-649]()

---

# Page: Internal Utilities: DynArr and Visitor

# Internal Utilities: DynArr and Visitor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libdecomp/dynarr.c](libdecomp/dynarr.c)
- [libdecomp/dynarr.h](libdecomp/dynarr.h)
- [libdecomp/visitor.c](libdecomp/visitor.c)
- [libdecomp/visitor.h](libdecomp/visitor.h)

</details>



This page documents the internal utility structures used by `libdecomp` for memory management and state tracking. These utilities provide specialized behavior for the library's specific needs: `dynarr` provides an intrusive linked-list allocator for dynamic objects like basic blocks and variables, while `DCVisitor` implements a high-performance hash set for tracking visited addresses during Control Flow Graph (CFG) traversal.

## DynArr: Intrusive Linked-List Allocator

The `dynarr` utility is a lightweight allocator that manages a linked list of structures. It is "intrusive" because it assumes the first member of any allocated structure is a pointer to the next element in the list. This is used extensively for managing `DCNativeBasicBlock`, `DCLangBasicBlock`, and `DCLangVariable` collections.

### Implementation Details

The allocator works by treating the `root` pointer as a pointer to the first element of the list. Every element allocated via `dynarr_alloc` is appended to the end of the chain.

*   **Allocation**: `dynarr_alloc` iterates through the list until it finds the last element (where the next pointer is `NULL`), then appends a new zero-initialized block of memory [libdecomp/dynarr.c:4-16]().
*   **Deallocation**:
    *   `dynarr_free_element` removes a specific item by updating the `prev->next` pointer to bypass the target element before calling `free` [libdecomp/dynarr.c:18-38]().
    *   `dynarr_free` performs a recursive teardown of the entire list to ensure elements are freed in reverse order [libdecomp/dynarr.c:40-50]().

### Data Flow: DynArr Memory Layout

The following diagram illustrates how `dynarr` treats user-defined structures as nodes in a linked list.

**Diagram: DynArr Intrusive Structure Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        L[Linked List]
        N[Node Data]
    end

    subgraph "Code Entity Space"
        ROOT["void **root"]
        E1["Element 1 (void*)"]
        E2["Element 2 (void*)"]
        DATA["User Fields (size_t size)"]
    end

    ROOT --> E1
    E1 -- "*(void**)(next)" --> E2
    E1 -.-> DATA
    E2 -- "NULL" --> END[End of List]

    style E1 stroke-dasharray: 5 5
    style E2 stroke-dasharray: 5 5
```
Sources: [libdecomp/dynarr.c:12-13](), [libdecomp/dynarr.h:6-8]()

### Key Functions

| Function | Description |
| :--- | :--- |
| `dynarr_alloc` | Allocates `size` bytes and appends the pointer to the end of the `root` chain [libdecomp/dynarr.c:4](). |
| `dynarr_free_element` | Searches the list for `data`, unlinks it, and frees the memory [libdecomp/dynarr.c:18](). |
| `dynarr_free` | Recursively frees every element in the list starting from the root [libdecomp/dynarr.c:40](). |

Sources: [libdecomp/dynarr.c:1-51](), [libdecomp/dynarr.h:1-11]()

---

## DCVisitor: Open-Addressing Hash Set

The `DCVisitor` is a specialized hash set designed to track 64-bit addresses (typically instruction or basic block start addresses). It prevents infinite loops and redundant processing during recursive CFG traversal.

### Architecture

`DCVisitor` uses a flat memory layout where the hash table values are stored immediately following the header in a single allocation [libdecomp/visitor.c:27](). It employs open-addressing with linear probing for collision resolution.

*   **Hashing**: It uses a 64-bit mixing hash function to distribute addresses across the table [libdecomp/visitor.c:9-15]().
*   **Initialization**: The table is initialized with `0xff` (representing `-1`) to indicate empty slots [libdecomp/visitor.c:28]().
*   **Insertion**: `dc_visitor_add` hashes the value, checks for an existing entry, and probes linearly if the slot is occupied by a different value [libdecomp/visitor.c:33-53]().

### Data Flow: Visitor Traversal Tracking

This diagram shows how the `DCVisitor` interacts with the traversal logic to track state.

**Diagram: DCVisitor Address Tracking Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        V[Visited Check]
        H[Hash Calculation]
        P[Linear Probing]
    end

    subgraph "Code Entity Space"
        VA["dc_visitor_add(visitor, addr)"]
        HASH["hash(value) % visitor->capacity"]
        ARRAY["visitor->values[index]"]
        RET_TRUE["return true (New)"]
        RET_FALSE["return false (Visited)"]
    end

    VA --> HASH
    HASH --> ARRAY
    ARRAY -- "== -1" --> RET_TRUE
    ARRAY -- "== addr" --> RET_FALSE
    ARRAY -- "!= addr && != -1" --> P
    P -- "index + 1" --> ARRAY
```
Sources: [libdecomp/visitor.c:33-53](), [libdecomp/visitor.h:8-12]()

### Key Functions and Structures

#### Structure: `DCVisitor`
*   `capacity`: Total slots available in the hash table [libdecomp/visitor.h:9]().
*   `count`: Number of elements currently stored [libdecomp/visitor.h:10]().
*   `values`: A flexible array member containing the 64-bit hashed values [libdecomp/visitor.h:11]().

#### Functions
*   **`dc_visitor_create(int max_capacity)`**: Allocates a visitor with the specified size and initializes all slots to `-1` [libdecomp/visitor.c:25-31]().
*   **`dc_visitor_add(DCVisitor *visitor, uint64_t value)`**: Attempts to add an address. Returns `true` if the address was newly added, or `false` if it was already present or the table is full [libdecomp/visitor.c:33-53]().
*   **`dc_visitor_get_compressed(DCVisitor *visitor)`**: Returns a newly allocated array containing only the valid addresses (skipping the `-1` empty slots). This is useful for finalizing a list of discovered basic block boundaries [libdecomp/visitor.c:55-64]().

Sources: [libdecomp/visitor.c:1-65](), [libdecomp/visitor.h:1-18]()

---

# Page: Disassembler Backends

# Disassembler Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/backend.h](include/libdecomp/backend.h)
- [include/libdecomp/backend/capstone.h](include/libdecomp/backend/capstone.h)
- [include/libdecomp/backend/zydis.h](include/libdecomp/backend/zydis.h)

</details>



libdecomp employs a pluggable architecture for machine code analysis through the `DCDisassemblerBackend` interface. This abstraction allows the decompiler to remain agnostic of the specific disassembly library (e.g., Capstone or Zydis) and the underlying instruction set architecture (ISA). By implementing a standard vtable of function pointers, a backend provides the core logic for control flow detection, operand analysis, and lifting native instructions into the decompiler's Intermediate Language (IL).

### The Backend Interface

The `DCDisassemblerBackend` structure [include/libdecomp/backend.h:17-170]() defines the contract between the core decompiler and the disassembly provider. It operates on opaque instruction (`iobj`) and operand (`oobj`) pointers, which are cast to library-specific types within the implementation.

**Key Responsibilities:**
*   **Control Flow Analysis**: Identifying branches (`instruction_is_jump`), calls (`instruction_is_call`), and returns (`instruction_is_ret`) to reconstruct the Control Flow Graph (CFG) [include/libdecomp/backend.h:26-48]().
*   **Operand Introspection**: Extracting register indices, immediate values, and memory displacements [include/libdecomp/backend.h:98-151]().
*   **Register Normalization**: Mapping sub-registers to their largest enclosing parent (e.g., `EAX` to `RAX`) via `operand_register_largest_enclosing_index` [include/libdecomp/backend.h:106-111]().
*   **IL Lifting**: Translating native instructions into the `DCLangOpcodeEnum` set via the `lift_instruction` callback [include/libdecomp/backend.h:163-169]().

For a full technical breakdown of the vtable and how to implement custom backends, see **[DCDisassemblerBackend Interface](#3.1)**.

### Built-in Implementations

libdecomp includes two primary backends that support common architectures.

#### Capstone Backend
The Capstone backend (`DC_DisassemblerCapstone`) provides multi-architecture support, specifically targeting X86, X86-64, and ARM64 [include/libdecomp/backend/capstone.h:24-31](). It manages state using the `DCCapstoneData` structure [include/libdecomp/backend/capstone.h:11-13]() and includes extensive register aliasing tables for X86 modes [include/libdecomp/backend/capstone.h:183-207]().

For details on ARM64 filtering and Capstone-specific lifting, see **[Capstone Backend](#3.2)**.

#### Zydis Backend
The Zydis backend (`DC_DisassemblerZydis`) is optimized for X86 and X86-64. It leverages Zydis's high-performance decoding and provides deep operand comparison logic in `dc_zy_operand_cmp` [include/libdecomp/backend/zydis.h:125-152](). It handles complex X86 memory addressing and provides a direct mapping from Zydis mnemonics to IL opcodes [include/libdecomp/backend/zydis.h:154-178]().

For details on Zydis machine modes and the lifting pipeline, see **[Zydis Backend](#3.3)**.

### Architecture Overview

The following diagram illustrates how the `DCDisassemblerBackend` bridges the gap between third-party disassembly libraries and the libdecomp IL layer.

**Backend Integration Topology**
```mermaid
graph TD
    subgraph "Native Layer (Third-Party)"
        CAP["Capstone (cs_insn)"]
        ZYD["Zydis (ZydisDisassembledInstruction)"]
    end

    subgraph "Backend Interface Space"
        INT["DCDisassemblerBackend (VTable)"]
        DATA["backend_dependent_data"]
    end

    subgraph "Code Entity Space"
        LIFT["lift_instruction()"]
        OP["operand_get_type()"]
        REG["operand_register_largest_enclosing_index()"]
    end

    CAP -->|Wrapped by| INT
    ZYD -->|Wrapped by| INT
    INT --> DATA
    INT --> LIFT
    INT --> OP
    INT --> REG
    
    LIFT -->|Populates| IL["DCLangBasicBlock"]
```
**Sources:** [include/libdecomp/backend.h:17-170](), [include/libdecomp/backend/capstone.h:11-13](), [include/libdecomp/backend/zydis.h:11-13]()

### Instruction Translation Flow

This diagram tracks the flow of a single instruction through the backend's classification and lifting logic.

**Native to IL Transformation Flow**
```mermaid
flowchart LR
    RAW["Raw Bytes"] --> DIS["Disassembler Engine"]
    DIS --> IOBJ["iobj (Opaque)"]
    
    subgraph "Classification"
        IOBJ --> JMP{"instruction_is_jump()"}
        IOBJ --> CALL{"instruction_is_call()"}
    end
    
    subgraph "Lifting Pipeline"
        IOBJ --> LIFT["lift_instruction()"]
        LIFT --> LOAD["il_load()"]
        LIFT --> STORE["il_store()"]
    end
    
    LOAD --> IL["DCLangInstruction"]
    STORE --> IL
```
**Sources:** [include/libdecomp/backend.h:163-169](), [include/libdecomp/backend/zydis.h:180-194](), [include/libdecomp/backend/capstone.h:275-290]()

### Summary Table

| Backend | Supported Architectures | Dependency | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Capstone** | X86, X86-64, ARM64 | `capstone` | Multi-arch support and ARM64 analysis. |
| **Zydis** | X86, X86-64 | `zydis` | High-fidelity X86/X64 decompilation. |

**Sources:**
*   [include/libdecomp/backend.h]()
*   [include/libdecomp/backend/capstone.h]()
*   [include/libdecomp/backend/zydis.h]()

---

# Page: DCDisassemblerBackend Interface

# DCDisassemblerBackend Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/backend.h](include/libdecomp/backend.h)

</details>



The `DCDisassemblerBackend` is a pluggable vtable interface that abstracts architecture-specific disassembly logic from the core decompilation engine. By implementing this interface, a backend provides the necessary metadata and instruction lifting capabilities required to transform raw machine code into the libdecomp Intermediate Language (IL).

### Interface Definition and Data Flow

The interface relies on a `void *backend_dependent_data` pointer to maintain state (such as handles for Capstone or Zydis) and uses opaque pointers (`void *iobj` for instructions and `void *oobj` for operands) to pass backend-specific structures through the generic API.

**Instruction and Operand Interaction**
The following diagram illustrates how the `DCDisassemblerBackend` bridges the gap between raw binary data and the decompiler's internal structures.

**Backend Abstraction Layer**
```mermaid
graph TD
    subgraph "Native Layer"
        "RawBytes" --> |"Disassemble"| "BackendInstruction(iobj)"
    end

    subgraph "DCDisassemblerBackend VTable"
        "BackendInstruction(iobj)" --> "instruction_get_operand"
        "instruction_get_operand" --> "BackendOperand(oobj)"
        "BackendInstruction(iobj)" --> "lift_instruction"
        "BackendOperand(oobj)" --> "operand_get_type"
        "BackendOperand(oobj)" --> "operand_register_index"
    end

    subgraph "IL Layer"
        "lift_instruction" --> |"Populate"| "DCLangBasicBlock"
        "lift_instruction" --> |"Populate"| "DCLangInstruction"
    end
```
Sources: [include/libdecomp/backend.h:17-170]()

---

### Operand Classification

The backend must map architecture-specific operand types to the unified `DCDisassemblerOperandType` enum. This allows the decompiler to handle memory accesses and register modifications consistently regardless of the underlying ISA.

| Enum Value | Description |
| :--- | :--- |
| `DC_DISASM_OPERAND_INVALID` | Indicates an unknown or unsupported operand type. |
| `DC_DISASM_OPERAND_IMM` | A constant immediate value. |
| `DC_DISASM_OPERAND_REG` | A hardware register. |
| `DC_DISASM_OPERAND_MEM` | A memory reference (usually involving a base register and displacement). |

Sources: [include/libdecomp/backend.h:8-13]()

---

### VTable Function Reference

#### Control Flow Analysis
These functions are used during the "Native Layer" phase to discover routine boundaries and basic block structures.

*   **`instruction_is_jump`**: Returns true if the instruction is an unconditional branch. [include/libdecomp/backend.h:26-26]()
*   **`instruction_is_jcc`**: Returns true if the instruction is a conditional branch. [include/libdecomp/backend.h:34-34]()
*   **`instruction_is_call`**: Returns true if the instruction performs a procedure call. [include/libdecomp/backend.h:41-41]()
*   **`instruction_is_ret`**: Returns true if the instruction is a return. [include/libdecomp/backend.h:48-48]()
*   **`instruction_get_jump_target`**: Retrieves the absolute address of a branch destination. [include/libdecomp/backend.h:55-55]()
*   **`instruction_get_jump_passed`**: Returns the address of the instruction immediately following the branch (the "fall-through" address). [include/libdecomp/backend.h:62-62]()

#### Operand Metadata
These functions extract properties from specific operands within an instruction.

*   **`instruction_get_operand`**: Returns an opaque pointer to the operand at the specified index. [include/libdecomp/backend.h:79-79]()
*   **`operand_get_type`**: Maps the backend operand to `DCDisassemblerOperandType`. [include/libdecomp/backend.h:87-87]()
*   **`operand_get_bitsize`**: Returns the size of the operand in bits (e.g., 8, 32, 64). [include/libdecomp/backend.h:95-95]()
*   **`operand_register_index`**: Returns a unique integer identifier for a register. [include/libdecomp/backend.h:103-103]()
*   **`operand_register_largest_enclosing_index`**: Normalizes sub-registers to their parent (e.g., mapping `EAX` to `RAX`). This is critical for data-flow analysis. [include/libdecomp/backend.h:111-111]()
*   **`operand_memory_base_register_index`**: For memory operands, identifies the base register used for addressing. [include/libdecomp/backend.h:119-119]()
*   **`operand_memory_disp`**: Retrieves the displacement/offset value for memory operands. [include/libdecomp/backend.h:127-127]()
*   **`operand_is_stack_var`**: Heuristic check to determine if a memory operand refers to a stack frame variable. [include/libdecomp/backend.h:135-135]()
*   **`operand_is_ret_val`**: Identifies if the operand represents the architecture's standard return register (e.g., `RAX` on x64). [include/libdecomp/backend.h:143-143]()
*   **`operand_cmp`**: Performs a deep equality check between two operands. [include/libdecomp/backend.h:160-160]()

#### Instruction Lifting
*   **`lift_instruction`**: The core translation function. It takes a backend instruction (`iobj`) and populates the `DCLangBasicBlock` with libdecomp IL instructions (`DCLangInstruction`). This is where the semantics of the machine code are mapped to IL opcodes. [include/libdecomp/backend.h:169-169]()

---

### Implementation Mapping

When implementing a custom backend, the developer must map the `DCDisassemblerBackend` vtable to internal logic. The following diagram shows the relationship between the interface and a typical implementation.

**Interface Implementation Logic**
```mermaid
classDiagram
    class DCDisassemblerBackend {
        +void* backend_dependent_data
        +instruction_is_jump(self, iobj)
        +instruction_is_ret(self, iobj)
        +operand_get_type(self, oobj)
        +lift_instruction(self, iobj, il_routine, il_bb)
    }

    class CustomBackendImplementation {
        -InternalState handle
        +check_is_branch(insn)
        +map_to_dc_type(op)
        +emit_il_ops(insn, bb)
    }

    DCDisassemblerBackend o-- CustomBackendImplementation : "Points to"
```
Sources: [include/libdecomp/backend.h:17-170]()

### Custom Backend Requirements

To implement a new backend (e.g., for a custom RISC architecture):
1.  **State Management**: Allocate a structure to hold your disassembler's context and assign it to `backend_dependent_data`. [include/libdecomp/backend.h:18-18]()
2.  **Register Mapping**: Establish a consistent indexing scheme for registers. Ensure `operand_register_largest_enclosing_index` correctly handles aliasing to prevent broken data-flow chains. [include/libdecomp/backend.h:111-111]()
3.  **IL Translation**: In `lift_instruction`, use the provided `il_basic_block` to append new `DCLangInstruction` objects. This requires mapping your architecture's opcodes to `DCLangOpcodeEnum` values. [include/libdecomp/backend.h:169-169]()

Sources: [include/libdecomp/backend.h:1-172]()

---

# Page: Capstone Backend

# Capstone Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simple_capstone/main.c](examples/simple_capstone/main.c)
- [examples/simple_capstone_arm64/main.c](examples/simple_capstone_arm64/main.c)
- [include/libdecomp/backend/capstone.h](include/libdecomp/backend/capstone.h)

</details>



The Capstone backend provides a robust implementation of the `DCDisassemblerBackend` interface using the Capstone disassembly framework. It enables `libdecomp` to support multiple architectures, specifically X86 (16/32/64-bit) and ARM64, by mapping architecture-specific instruction details to the library's internal Intermediate Language (IL).

### Overview of DC_DisassemblerCapstone

The backend is initialized via the `DC_DisassemblerCapstone` function, which populates a `DCDisassemblerBackend` vtable with Capstone-specific callbacks. It stores its state in a `DCCapstoneData` structure [include/libdecomp/backend/capstone.h:11-13]().

| Feature | Implementation Detail |
| :--- | :--- |
| **Supported Architectures** | X86, X86-64, ARM64 [include/libdecomp/backend/capstone.h:24-28]() |
| **State Structure** | `DCCapstoneData` (stores `cs_arch` and `cs_mode`) [include/libdecomp/backend/capstone.h:11-13]() |
| **Lifting Pipeline** | `dc_cs_lift_instruction` [include/libdecomp/backend/capstone.h:345-345]() |
| **Register Mapping** | Hardcoded aliasing tables for X86 sub-registers [include/libdecomp/backend/capstone.h:183-207]() |

**Sources:** [include/libdecomp/backend/capstone.h:11-345](), [examples/simple_capstone/main.c:38-38]()

---

### Backend State and Multi-Architecture Support

The `DCCapstoneData` structure is the primary state container. The backend uses the `get_arch` helper to retrieve the architecture from the generic backend pointer [include/libdecomp/backend/capstone.h:15-18]().

#### Architecture Identification Mapping
The following diagram illustrates how the Capstone backend bridges the generic `DCDisassemblerBackend` interface to specific Capstone entities.

**Diagram: Capstone Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Backend State"]
        B["Instruction Identification"]
        C["Operand Extraction"]
    end

    subgraph "Code Entity Space"
        A --> D["DCCapstoneData"]
        D --> D1["arch (cs_arch)"]
        D --> D2["mode (cs_mode)"]
        
        B --> E["dc_cs_instruction_is_jump"]
        B --> F["dc_cs_instruction_is_call"]
        
        C --> G["dc_cs_instruction_get_operand"]
        G --> H["cs_x86_op"]
        G --> I["cs_arm64_op"]
    end
```
**Sources:** [include/libdecomp/backend/capstone.h:11-116]()

---

### Register Aliasing and Enclosing Tables

To facilitate accurate data-flow analysis, `libdecomp` must know which registers overlap (e.g., `EAX` is part of `RAX`). The Capstone backend implements this via `dc_cs_operand_register_largest_enclosing_index` [include/libdecomp/backend/capstone.h:181-181]().

*   **X86-64:** Uses `table_x86_64` to map registers like `EAX`, `AX`, `AL` to `X86_REG_RAX` [include/libdecomp/backend/capstone.h:183-194]().
*   **X86-32:** Uses `table_x86_32` to map to 32-bit parents like `X86_REG_EAX` [include/libdecomp/backend/capstone.h:196-207]().
*   **ARM64:** Uses bit-size detection to distinguish between `W` (32-bit) and `X` (64-bit) registers [include/libdecomp/backend/capstone.h:148-158]().

**Sources:** [include/libdecomp/backend/capstone.h:142-207]()

---

### The Lifting Pipeline (`dc_cs_lift_instruction`)

The core of the backend is the `dc_cs_lift_instruction` function. It translates Capstone `cs_insn` objects into one or more `DCLangInstruction` opcodes.

#### Pipeline Stages:
1.  **Filtering:** On ARM64, it uses `arm64_ignore` to skip instructions like `STP` (Store Pair) that are not yet fully supported [include/libdecomp/backend/capstone.h:258-267]().
2.  **Instruction Identification:** Maps `ins->id` to internal IL logic.
3.  **Operand Resolution:** Uses `il_load` and `il_store` helpers to handle register and memory access [include/libdecomp/backend/capstone.h:358-370]().
4.  **Control Flow:** Handles branches (`JMP`, `B`, `Bcc`) by emitting `DC_OP_JUMP` or `DC_OP_JUMPC` [include/libdecomp/backend/capstone.h:429-450]().

**Diagram: dc_cs_lift_instruction Data Flow**
```mermaid
graph TD
    "cs_insn" --> "dc_cs_lift_instruction"
    "dc_cs_lift_instruction" --> "Architecture Switch"
    
    subgraph "X86 Lifting Logic"
        "Architecture Switch" -- "CS_ARCH_X86" --> "X86_INS_MOV"
        "X86_INS_MOV" --> "il_load (src)"
        "il_load (src)" --> "il_store (dst)"
    end
    
    subgraph "ARM64 Lifting Logic"
        "Architecture Switch" -- "CS_ARCH_ARM64" --> "arm64_ignore?"
        "arm64_ignore?" -- "No" --> "ARM64_INS_ADD"
        "ARM64_INS_ADD" --> "DC_OP_ADD"
    end
    
    "il_store (dst)" --> "DCLangBasicBlock"
    "DC_OP_ADD" --> "DCLangBasicBlock"
```
**Sources:** [include/libdecomp/backend/capstone.h:345-450]()

---

### Operand Comparison Logic

The `dc_cs_operand_cmp` function provides deep equality checking for operands, which is critical for optimization passes like copy propagation.

*   **Immediate:** Compares raw values [include/libdecomp/backend/capstone.h:225-226]().
*   **Register:** Compares register indices after resolving the largest enclosing register [include/libdecomp/backend/capstone.h:228-229]().
*   **Memory:** Compares base register, index register, scale, and displacement [include/libdecomp/backend/capstone.h:231-240]().

```c
// Example: Memory operand comparison for X86
if (a_typed->mem.base != b_typed->mem.base ||
    a_typed->mem.index != b_typed->mem.index ||
    a_typed->mem.disp != b_typed->mem.disp ||
    a_typed->mem.scale != b_typed->mem.scale)
    return false;
```
[include/libdecomp/backend/capstone.h:232-237]()

**Sources:** [include/libdecomp/backend/capstone.h:215-256]()

---

# Page: Zydis Backend

# Zydis Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/simple/main.c](examples/simple/main.c)
- [include/libdecomp/backend/zydis.h](include/libdecomp/backend/zydis.h)

</details>



The Zydis backend provides an implementation of the `DCDisassemblerBackend` interface using the Zydis library for x86 and x86-64 instruction decoding. It is responsible for translating native x86 instructions into the libdecomp Intermediate Language (IL), handling machine-specific register logic, and providing metadata about control flow instructions.

## DCZydisData and State Management

The backend maintains internal state through the `DCZydisData` structure, which primarily tracks the CPU mode (e.g., 16-bit, 32-bit, or 64-bit) to ensure correct register and address calculations.

| Entity | Description | Location |
| :--- | :--- | :--- |
| `DCZydisData` | Internal state containing the `ZydisMachineMode`. | [include/libdecomp/backend/zydis.h:11-13]() |
| `DC_DisassemblerZydis` | Constructor function that initializes the vtable and `DCZydisData`. | [include/libdecomp/backend/zydis.h:266-291]() |

### Machine Mode Handling
The `mode` field in `DCZydisData` is used by functions like `dc_zy_operand_register_largest_enclosing_index` to perform architecture-aware register mapping. For example, in 64-bit mode, it ensures that `EAX` is correctly identified as being enclosed by `RAX` [include/libdecomp/backend/zydis.h:90-93]().

## Instruction Pipeline

The Zydis backend implements the standard disassembler vtable to allow the core decompilation engine to query instruction properties without knowing the underlying architecture details.

### Control Flow Identification
The backend identifies various types of jumps and calls by checking the Zydis mnemonic:
*   **Jumps**: `dc_zy_instruction_is_jump` checks if the mnemonic is between `ZYDIS_MNEMONIC_JB` and `ZYDIS_MNEMONIC_JZ` [include/libdecomp/backend/zydis.h:15-19]().
*   **Calls/Returns**: `dc_zy_instruction_is_call` identifies `CALL` instructions [include/libdecomp/backend/zydis.h:27-31](), while `dc_zy_instruction_is_ret` identifies `RET` [include/libdecomp/backend/zydis.h:33-37]().

### Target Calculation
Jump targets are calculated using the runtime address, instruction length, and the immediate value of the first operand:
`target = runtime_address + operand[0].imm + instruction_length` [include/libdecomp/backend/zydis.h:39-43]().

### Data Flow: Native to IL Lifting
The lifting process is handled by `dc_zy_lift_instruction`, which maps Zydis instructions to `DCLangOpcodeEnum` values and populates the IL basic block.

Title: Zydis Lifting Pipeline
```mermaid
graph TD
    subgraph "Native Instruction Space"
        ZINS["ZydisDisassembledInstruction"]
        ZOP["ZydisDecodedOperand"]
    end

    subgraph "Code Logic (dc_zy_lift_instruction)"
        MNEM{"ins->info.mnemonic"}
        TO_IL["dc_zy_to_il_opcode"]
        LOAD["il_load()"]
        STORE["il_store()"]
    end

    subgraph "IL Space"
        IL_OP["DCLangOpcodeEnum"]
        IL_BB["DCLangBasicBlock"]
    end

    ZINS --> MNEM
    MNEM -- "MOV/LEA" --> LOAD
    MNEM -- "ADD/SUB/XOR" --> TO_IL
    TO_IL --> IL_OP
    LOAD --> IL_BB
    STORE --> IL_BB
    IL_OP --> IL_BB
```
Sources: [include/libdecomp/backend/zydis.h:180-264]()

## Operand Handling and Equality

The backend provides deep equality checks and metadata extraction for operands, which is critical for optimization passes like copy propagation.

### Register Enclosing Logic
To handle partial register writes (e.g., writing to `AL` affecting `RAX`), the backend uses `ZydisRegisterGetLargestEnclosing`. This allows the decompiler to track the state of the physical register regardless of the access size [include/libdecomp/backend/zydis.h:90-93]().

### Deep Equality: dc_zy_operand_cmp
The `dc_zy_operand_cmp` function performs a deep comparison of two operands to determine if they refer to the same location. It handles:
*   **Registers**: Direct index comparison [include/libdecomp/backend/zydis.h:132-133]().
*   **Memory**: Compares base register, index register, scale, and displacement [include/libdecomp/backend/zydis.h:134-141]().
*   **Immediates**: Compares signedness and the raw bit pattern [include/libdecomp/backend/zydis.h:145-148]().

## Integration Example

The Zydis backend is typically initialized and passed to the `DCProgram` during the setup phase.

Title: Zydis Backend Initialization Flow
```mermaid
sequenceDiagram
    participant App as "Main Application"
    participant Zydis as "Zydis Library"
    participant BE as "DCDisassemblerBackend (Zydis)"
    participant Prog as "DCProgram"

    App->>Zydis: ZydisDisassembleIntel(mode, ...)
    Zydis-->>App: ZydisDisassembledInstruction[]
    App->>BE: DC_DisassemblerZydis(mode)
    BE-->>App: backend_vtable
    App->>Prog: DC_ProgramSetBackend(program, &backend_vtable)
    App->>Prog: DC_ProgramDecompile(program, ...)
```
Sources: [examples/simple/main.c:25-55]()

## Implementation Details Table

| Function | Purpose | Implementation Note |
| :--- | :--- | :--- |
| `dc_zy_to_il_opcode` | Mnemonic mapping | Converts `ZYDIS_MNEMONIC_ADD` to `DC_IL_ADD`, etc. [include/libdecomp/backend/zydis.h:154-178]() |
| `dc_zy_operand_is_stack_var` | Stack detection | Returns true if the base register is `ZYDIS_REGISTER_RBP` [include/libdecomp/backend/zydis.h:107-111]() |
| `dc_zy_operand_is_ret_val` | Return detection | Checks if the register's largest enclosing register is `RAX` [include/libdecomp/backend/zydis.h:113-117]() |
| `dc_zy_lift_instruction` | IL Generation | Handles `MOV`, `LEA`, arithmetic, `CMP`, and branch lifting [include/libdecomp/backend/zydis.h:180-264]() |

Sources: [include/libdecomp/backend/zydis.h:11-291](), [examples/simple/main.c:1-60]()

---

# Page: Formatter System

# Formatter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/formatter.h](include/libdecomp/formatter.h)
- [libdecomp/formatter.c](libdecomp/formatter.c)

</details>



The **Formatter System** is the final stage of the `libdecomp` pipeline, responsible for translating the reconstructed Control Flow Graph (CFG) and optimized Intermediate Language (IL) into human-readable source code. It uses a provider-consumer model where a generic formatting engine drives a language-specific implementation through a vtable.

### System Architecture

The system is built around the `DCFormatterContext` structure, which holds configuration state (such as indentation rules and naming prefixes), and the `DCFormatterImplementation` vtable, which defines the syntax for high-level language constructs.

#### Formatter Interaction Flow

The following diagram illustrates how the `DCFormatterContext` bridges the internal decompilation state to the final string output.

**Decompilation Output Generation**
```mermaid
graph TD
    subgraph "Natural Language Space (Output)"
        Code["Source Code String"]
    end

    subgraph "Code Entity Space (Internal)"
        Routine["DCLangRoutine"]
        Var["DCLangVariable"]
        Node["DCControlNode"]
    end

    subgraph "Formatter Subsystem"
        Ctx["DCFormatterContext"]
        Impl["DCFormatterImplementation (vtable)"]
        Utils["DC_Format* Utilities"]
    end

    Routine --> Utils
    Var --> Utils
    Node --> Impl
    
    Utils --> Ctx
    Impl --> Ctx
    Ctx --> Code
```
**Sources:** [include/libdecomp/formatter.h:9-47](), [libdecomp/formatter.c:26-35]()

---

### The DCFormatterContext and Implementation

The `DCFormatterContext` acts as the primary interface for customizing the appearance of the generated code. It includes settings for indentation and prefixes for different symbol types.

| Field | Purpose |
| :--- | :--- |
| `indent_char` / `indent_repeat` | Defines the character (e.g., ' ') and count per level. |
| `routine_prefix` | String prepended to function names (e.g., "sub_"). |
| `variable_prefix` | String prepended to local variables (e.g., "v"). |
| `argument_prefix` | String prepended to function arguments (e.g., "a"). |
| `assignment_format` | Printf-style string for assignments (e.g., "%s = %s%s"). |

The `DCFormatterImplementation` structure provides callbacks that the decompiler calls when encountering control structures or memory accesses.

**Formatter Implementation VTable**
```mermaid
classDiagram
    class DCFormatterImplementation {
        +fmt_function_header()
        +fmt_conditional_header()
        +fmt_else_header()
        +fmt_header_epilogue()
        +fmt_memory_location()
    }
    note for DCFormatterImplementation "Handles language-specific\nsyntax like 'if (...) {' vs 'if ... :'"
```
**Sources:** [include/libdecomp/formatter.h:9-15](), [include/libdecomp/formatter.h:17-47]()

For a deep dive into the context structure and utility functions, see [DCFormatterContext Interface](#4.1).

---

### Formatting Utilities

The system provides several `DC_Format*` utility functions to ensure consistent output across different language implementations. These functions handle the boilerplate of string concatenation and buffer management.

*   `DC_FormatAppend`: A variadic wrapper around `vsnprintf` and `strncat` for safe string building [[libdecomp/formatter.c:11-24]]().
*   `DC_FormatAppendRoutine`: Formats a routine name using the context's `routine_prefix` and the routine's virtual address [[libdecomp/formatter.c:26-29]]().
*   `DC_FormatAppendVariable`: Formats a variable name, distinguishing between parameters and locals via `is_param` [[libdecomp/formatter.c:31-35]]().
*   `DC_FormatIndent`: Appends the appropriate number of indentation characters based on the current nesting level [[libdecomp/formatter.c:37-44]]().

**Sources:** [libdecomp/formatter.c:11-44]()

---

### Built-in Language Formatters

`libdecomp` ships with four built-in formatters that demonstrate the flexibility of the system:

1.  **C (`DC_FormatterLangC`)**: Produces standard C code with curly braces, explicit types (`int32_t`), and pointer-based memory access.
2.  **Zig (`DC_FormatterLangZig`)**: Generates Zig code using `pub fn` syntax, strict integer types (`i32`), and `undefined` initialization.
3.  **Python (`DC_FormatterLangPython`)**: Uses whitespace-based indentation, `def` keywords, and `ctypes` for memory manipulation.
4.  **Expr (`DC_FormatterLangExpr`)**: A compact, expression-heavy format designed for quick analysis and debugging.

For details on these implementations and how to create your own, see [Built-in Language Formatters](#4.2).

**Sources:** [include/libdecomp/formatter.h:9-15](), [include/libdecomp/libdecomp.h:35-41]()

---

# Page: DCFormatterContext Interface

# DCFormatterContext Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/formatter.h](include/libdecomp/formatter.h)
- [libdecomp/formatter.c](libdecomp/formatter.c)

</details>



The `DCFormatterContext` is the central interface for converting the internal Control Flow Graph (CFG) and Intermediate Language (IL) structures into human-readable source code. It utilizes a combination of static configuration fields (prefixes and format strings) and a virtual function table (vtable) called `DCFormatterImplementation` to allow for highly customizable language output.

## The DCFormatterContext Structure

The `DCFormatterContext` structure defines the visual style and naming conventions of the decompiled output. It acts as the state container during the code generation phase.

### Configuration Fields
The structure contains several fields that control the naming of identifiers and the basic syntax of assignments and operations:

| Field | Type | Description |
| :--- | :--- | :--- |
| `routine_prefix` | `char[16]` | String prepended to routine names (e.g., "sub_"). |
| `variable_prefix` | `char[16]` | String prepended to local variable indices (e.g., "v"). |
| `argument_prefix` | `char[16]` | String prepended to function argument indices (e.g., "a"). |
| `endline` | `char[8]` | The character sequence used for line endings (e.g., `\n` or `\r\n`). |
| `indent_char` | `char` | The character used for indentation (e.g., `' '` or `'\t'`). |
| `indent_repeat` | `int` | How many times `indent_char` is repeated per indentation level. |
| `n_indents` | `int` | The current depth of indentation during formatting. |

### Format Strings
The context uses `printf`-style format strings for common IL operations. These are currently implemented as fixed-size buffers that expect specific argument counts:

*   **`assignment_format`**: Used for variable assignments. Expects three strings: destination, source, and newline [include/libdecomp/formatter.h:30-30]().
*   **`arithmetic_format`**: Used for binary operations. Expects three strings: left operand, operator, and right operand [include/libdecomp/formatter.h:36-36]().
*   **`return_format`**: Used for return statements. Expects two strings: the return value and a newline [include/libdecomp/formatter.h:42-42]().

**Sources:** [include/libdecomp/formatter.h:17-47](), [libdecomp/formatter.c:37-44]()

---

## DCFormatterImplementation VTable

The `DCFormatterImplementation` structure contains function pointers that the decompilation engine calls to handle language-specific syntax that cannot be captured by simple format strings, such as block headers and memory access patterns.

### Callback Definitions
*   **`fmt_function_header`**: Generates the start of a function definition (e.g., `void sub_401000() {`) [include/libdecomp/formatter.h:10-10]().
*   **`fmt_conditional_header`**: Generates headers for `IF` or `WHILE` blocks. It receives the `DCControlNodeType`, operands, and the operator string [include/libdecomp/formatter.h:11-11]().
*   **`fmt_else_header`**: Generates the transition for `ELSE` blocks (e.g., `} else {`) [include/libdecomp/formatter.h:12-12]().
*   **`fmt_header_epilogue`**: Generates the closing symbol for a block (e.g., `}`) [include/libdecomp/formatter.h:13-13]().
*   **`fmt_memory_location`**: Formats memory access expressions. It takes the address expression and the bit size (e.g., `*(uint32_t*)(expr)`) [include/libdecomp/formatter.h:14-14]().

### Data Flow: IL to Formatted Text

The following diagram illustrates how the `DCFormatterContext` mediates between the internal representation and the final string output.

**Formatter Data Flow**
```mermaid
graph TD
    subgraph "Internal Representation"
        A["DCLangRoutine"]
        B["DCLangVariable"]
        C["DCControlNode"]
    end

    subgraph "DCFormatterContext Configuration"
        D["routine_prefix"]
        E["variable_prefix"]
        F["assignment_format"]
    end

    subgraph "DCFormatterImplementation (vtable)"
        G["fmt_function_header()"]
        H["fmt_conditional_header()"]
    end

    A -->|"DC_FormatAppendRoutine"| OUT["Final Output String"]
    B -->|"DC_FormatAppendVariable"| OUT
    C -->|"vtable callbacks"| OUT
    D -.-> OUT
    E -.-> OUT
    F -.-> OUT
    G -.-> OUT
    H -.-> OUT
```
**Sources:** [include/libdecomp/formatter.h:9-15](), [libdecomp/formatter.c:26-35]()

---

## Utility Functions

Libdecomp provides several utility functions to simplify the implementation of formatters and ensure consistent output.

### String Manipulation
*   **`DC_FormatAppend`**: A wrapper around `vsnprintf` and `strncat` that appends formatted text to a destination buffer. It uses an internal 4096-byte buffer for intermediate processing [libdecomp/formatter.c:11-24]().
*   **`DC_FormatIndent`**: Appends the correct number of indentation characters to the buffer based on the `n_indents`, `indent_char`, and `indent_repeat` settings in the context [libdecomp/formatter.c:37-44]().

### Entity Formatting
*   **`DC_FormatAppendRoutine`**: Constructs a routine name by combining the `routine_prefix` with the hexadecimal virtual address of the routine's first basic block [libdecomp/formatter.c:26-29]().
*   **`DC_FormatAppendVariable`**: Constructs a variable name. If `variable->is_param` is true, it uses `argument_prefix`; otherwise, it uses `variable_prefix`. The prefix is followed by the variable's index [libdecomp/formatter.c:31-35]().

### System Mapping: Code Entities to Output
The following diagram maps the relationship between internal C structures and the resulting formatted output.

**Entity Mapping Diagram**
```mermaid
classDiagram
    class DCFormatterContext {
        +char routine_prefix
        +char variable_prefix
        +char endline
        +DCFormatterImplementation implementation
    }

    class DCLangVariable {
        +int index
        +bool is_param
    }

    class DCLangRoutine {
        +DCLangBasicBlock* basic_blocks
    }

    DCFormatterContext --> DCLangVariable : "Formats via DC_FormatAppendVariable"
    DCFormatterContext --> DCLangRoutine : "Formats via DC_FormatAppendRoutine"
    
    note for DCFormatterContext "Uses 'fmt_function_header' to \nstart routine string generation"
```

**Sources:** [libdecomp/formatter.c:26-35](), [include/libdecomp/formatter.h:17-47]()

---

# Page: Built-in Language Formatters

# Built-in Language Formatters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/libdecomp/formatter/lang_c.h](include/libdecomp/formatter/lang_c.h)
- [include/libdecomp/formatter/lang_expr.h](include/libdecomp/formatter/lang_expr.h)
- [include/libdecomp/formatter/lang_py.h](include/libdecomp/formatter/lang_py.h)
- [include/libdecomp/formatter/lang_zig.h](include/libdecomp/formatter/lang_zig.h)
- [libdecomp/formatter/lang_c.c](libdecomp/formatter/lang_c.c)
- [libdecomp/formatter/lang_expr.c](libdecomp/formatter/lang_expr.c)
- [libdecomp/formatter/lang_py.c](libdecomp/formatter/lang_py.c)
- [libdecomp/formatter/lang_zig.c](libdecomp/formatter/lang_zig.c)

</details>



The Formatter system in `libdecomp` provides a flexible way to translate the high-level Control Flow Graph (CFG) and Intermediate Language (IL) into human-readable source code. This page details the four built-in language formatters: C, Zig, Python, and the compact Expression format.

Each formatter is implemented as a `DCFormatterContext` containing configuration strings and a `DCFormatterImplementation` vtable of callback functions.

## 1. C Formatter (`DC_FormatterLangC`)

The C formatter produces standard C code using fixed-width integer types (e.g., `int32_t`). It follows standard brace-scoping conventions and uses pointer casting for memory access.

### Implementation Details
- **Variable Types**: Uses `intN_t` where `N` is the bit size [libdecomp/formatter/lang_c.c:12-29]().
- **Function Header**: Emits a return type, the routine name, and a comma-separated parameter list. It then declares all local variables at the top of the function scope [libdecomp/formatter/lang_c.c:4-35]().
- **Memory Access**: Implements `fmt_memory_location` by casting the address expression to a pointer: `*(intN_t*)addr` [libdecomp/formatter/lang_c.c:62-65]().
- **Control Flow**: Uses standard `if`, `else`, and `while` keywords with curly braces [libdecomp/formatter/lang_c.c:37-60]().

### Configuration
| Field | Value |
| :--- | :--- |
| `indent_repeat` | 4 spaces [libdecomp/formatter/lang_c.c:74]() |
| `endline` | `; \n` [libdecomp/formatter/lang_c.c:75]() |
| `assignment_format` | `%s = %s%s` [libdecomp/formatter/lang_c.c:76]() |

**Sources:** [libdecomp/formatter/lang_c.c:1-87](), [include/libdecomp/formatter/lang_c.h:1-9]()

---

## 2. Zig Formatter (`DC_FormatterLangZig`)

The Zig formatter produces code compatible with the Zig programming language, utilizing `pub fn` syntax and the `undefined` keyword for variable initialization.

### Implementation Details
- **Function Header**: Prefixes functions with `pub fn`. Return types are placed after the parameter list [libdecomp/formatter/lang_zig.c:12-26]().
- **Variable Initialization**: Local variables are declared with `var name: iN = undefined;` [libdecomp/formatter/lang_zig.c:31-34]().
- **Memory Access**: Uses a stub function `mem_read(addr, bytes)` instead of raw pointer dereferencing [libdecomp/formatter/lang_zig.c:64-68]().
- **Control Flow**: Maintains C-like curly brace structure for `if` and `while` blocks [libdecomp/formatter/lang_zig.c:39-62]().

### Configuration
| Field | Value |
| :--- | :--- |
| `routine_prefix` | `sub_` [libdecomp/formatter/lang_zig.c:74]() |
| `variable_prefix` | `var` [libdecomp/formatter/lang_zig.c:76]() |
| `return_format` | `return %s%s` [libdecomp/formatter/lang_zig.c:81]() |

**Sources:** [libdecomp/formatter/lang_zig.c:1-91](), [include/libdecomp/formatter/lang_zig.h:1-9]()

---

## 3. Python Formatter (`DC_FormatterLangPython`)

The Python formatter generates code that relies on indentation rather than braces and uses the `ctypes` library for memory-mapped access.

### Implementation Details
- **Function Header**: Uses the `def` keyword. Parameters do not have type annotations [libdecomp/formatter/lang_py.c:13-23]().
- **Variable Initialization**: Locals are initialized to `None` at the start of the function [libdecomp/formatter/lang_py.c:25-30]().
- **Memory Access**: Utilizes `ctypes.c_uintN.from_address(addr).value` to simulate raw memory reads [libdecomp/formatter/lang_py.c:60-63]().
- **Indentation**: Uses a single newline as the `endline` and relies on the `fmt_header_epilogue` (which emits a newline) to terminate blocks [libdecomp/formatter/lang_py.c:55-58,73]().

### Configuration
| Field | Value |
| :--- | :--- |
| `indent_repeat` | 4 spaces [libdecomp/formatter/lang_py.c:72]() |
| `endline` | `\n` [libdecomp/formatter/lang_py.c:73]() |
| `assignment_format` | `%s = %s%s` [libdecomp/formatter/lang_py.c:74]() |

**Sources:** [libdecomp/formatter/lang_py.c:1-86](), [include/libdecomp/formatter/lang_py.h:1-9]()

---

## 4. Expression Formatter (`DC_FormatterLangExpr`)

The Expression formatter is a compact, pseudo-code format designed for internal testing and brief inline representations. It minimizes whitespace and uses a custom intrinsic for returns.

### Implementation Details
- **Compact Header**: The function signature includes the return type and the Virtual Address (VA) of the entry point: `uN@addr(...)` [libdecomp/formatter/lang_expr.c:6-7]().
- **Variable Syntax**: Variables are formatted as `name:uN` to indicate bit size [libdecomp/formatter/lang_expr.c:13,28]().
- **Return Intrinsic**: Instead of a keyword, it uses a functional syntax: `__return__(val)` [libdecomp/formatter/lang_expr.c:82]().
- **Structure**: Uses square brackets `[]` for local variable declarations and curly braces `{}` for the function body [libdecomp/formatter/lang_expr.c:16,32]().

### Configuration
| Field | Value |
| :--- | :--- |
| `indent_repeat` | 0 (No indentation) [libdecomp/formatter/lang_expr.c:78]() |
| `endline` | `,` (Comma-separated statements) [libdecomp/formatter/lang_expr.c:79]() |
| `variable_prefix` | `v` [libdecomp/formatter/lang_expr.c:76]() |

**Sources:** [libdecomp/formatter/lang_expr.c:1-92](), [include/libdecomp/formatter/lang_expr.h:1-9]()

---

## Data Flow and Implementation Logic

The following diagram illustrates how the `DC_ProgramDecompile` process interacts with the `DCFormatterImplementation` vtable to generate code.

### Formatter Execution Flow
```mermaid
graph TD
    "DC_ProgramDecompile" --> "dc_traverse"
    "dc_traverse" -- "Iterates Nodes" --> "DCControlNode"
    "DCControlNode" -- "IF/WHILE" --> "fmt_conditional_header"
    "DCControlNode" -- "BODY" --> "DC_FormatAppend"
    "BODY" -- "Assignment" --> "fmt_memory_location"
    "DCControlNode" -- "Scope End" --> "fmt_header_epilogue"

    subgraph "Language Implementations"
        "fmt_conditional_header" --> "lang_c.c:fmt_conditional_header"
        "fmt_conditional_header" --> "lang_py.c:fmt_conditional_header"
        "fmt_memory_location" --> "lang_zig.c:fmt_memory_location"
        "fmt_header_epilogue" --> "lang_expr.c:fmt_header_epilogue"
    end
```
**Sources:** [libdecomp/formatter/lang_c.c:37](), [libdecomp/formatter/lang_py.c:35](), [libdecomp/formatter/lang_zig.c:64](), [libdecomp/formatter/lang_expr.c:55]()

---

## Implementing a Custom Formatter

To implement a new language formatter, one must define a function that returns a populated `DCFormatterContext`.

### Mapping Logic to Code Entities
The following diagram maps the logical components of a language to the specific fields and functions required in a custom implementation.

```mermaid
classDiagram
    class DCFormatterContext {
        +char* argument_prefix
        +char* routine_prefix
        +char* variable_prefix
        +char indent_char
        +int indent_repeat
        +char* endline
        +char* assignment_format
        +char* arithmetic_format
        +char* return_format
        +DCFormatterImplementation implementation
    }

    class DCFormatterImplementation {
        +fmt_function_header(ctx, dst, n, il_routine)
        +fmt_conditional_header(ctx, dst, n, cond, left, right, op)
        +fmt_else_header(ctx, dst, n)
        +fmt_header_epilogue(ctx, dst, n)
        +fmt_memory_location(ctx, dst, n, loc_expr, bitsize)
    }

    DCFormatterContext *-- DCFormatterImplementation : contains
```

### Steps to Implement:
1. **Define Callbacks**: Implement the static functions for the vtable (e.g., `fmt_function_header`). Use `DC_FormatAppend` and `DC_FormatIndent` utilities to write to the destination buffer.
2. **Set Formatting Strings**: Define how basic operations look (e.g., `.assignment_format = "%s := %s%s"` for Pascal-like languages).
3. **Register Context**: Create a public constructor function (e.g., `DC_FormatterLangMyLang()`) that returns the struct.

**Sources:** [libdecomp/formatter/lang_c.c:67-87](), [libdecomp/formatter/lang_py.c:65-85]()

---

# Page: Examples and CLI Tool

# Examples and CLI Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/decomp-cli/main.c](examples/decomp-cli/main.c)
- [examples/simple/main.c](examples/simple/main.c)
- [examples/simple_capstone/main.c](examples/simple_capstone/main.c)

</details>



This section provides an overview of the practical applications of `libdecomp`, ranging from a full-featured command-line utility to minimal code integration examples. The library is designed to be embedded easily into existing tools, and these examples demonstrate the standard initialization and execution flow.

### High-Level Integration Flow

The following diagram illustrates how the example programs bridge the gap between raw binary data and the `libdecomp` API.

**System Integration Mapping**
```mermaid
graph TD
    subgraph "Native Space"
        BIN["Binary Data (uint8_t[])"]
        DIS["Disassembler (Capstone/Zydis)"]
    end

    subgraph "libdecomp Entity Space"
        DCP["DCProgram"]
        DCB["DCDisassemblerBackend"]
        DCF["DCFormatterContext"]
        QRY["Query Callback"]
    end

    BIN --> DIS
    DIS --> QRY
    QRY -- "provides instruction pointers" --> DCP
    DCB -- "vtable" --> DCP
    DCF -- "syntax config" --> DCP
    DCP -- "DC_ProgramDecompile" --> OUT["High-level Source Code"]
```
Sources: [examples/simple/main.c:13-59](), [examples/simple_capstone/main.c:13-51]()

---

### [5.1] decomp-cli: Command-Line Decompiler

The `decomp-cli` utility is a comprehensive tool that demonstrates the full capabilities of the library. It supports multiple architectures and output languages through a unified command-line interface.

**Key Features:**
*   **Architecture Detection**: Includes logic to identify PE and ELF signatures [examples/decomp-cli/main.c:95-103]().
*   **Dynamic Configuration**: Maps CLI flags to library settings such as optimization levels (`-O`) [examples/decomp-cli/main.c:33]() and address base (`-b`) [examples/decomp-cli/main.c:32]().
*   **Syntax Highlighting**: Implements a terminal-based highlighter using the FNV-1a hash algorithm to identify keywords and types for colored output [examples/decomp-cli/main.c:47-81]().
*   **Multi-Backend Support**: Primarily utilizes the Capstone backend to support `arm64`, `x86`, and `x64` architectures [examples/decomp-cli/main.c:127-141]().

For detailed documentation on flags, highlighting logic, and the internal configuration flow, see **[decomp-cli: Command-Line Decompiler](#5.1)**.

Sources: [examples/decomp-cli/main.c:22-34](), [examples/decomp-cli/main.c:171-235]()

---

### [5.2] Code Examples

The repository includes several minimal examples that show how to link `libdecomp` with different disassembler backends and formatters.

| Example | Backend | Formatter | Purpose |
| :--- | :--- | :--- | :--- |
| `simple` | Zydis | C | Demonstrates x86-64 decompilation using Zydis [examples/simple/main.c:46-49](). |
| `simple_capstone` | Capstone | C | Demonstrates x86-64 decompilation using Capstone [examples/simple_capstone/main.c:38-41](). |
| `memory_fmt` | Variable | Multiple | Shows how different formatters handle memory read/write patterns. |
| `expr_test` | Variable | Expr | Validates the compact `lang_expr` output format. |

**Standard Boilerplate Pattern**
The examples typically follow a three-step setup:
1.  **Instruction Query**: A callback function (`query`) is defined to allow the library to access the disassembler's output buffer [examples/simple/main.c:7-11]().
2.  **State Initialization**: Creating a `DCProgram` and attaching the chosen backend and formatter [examples/simple_capstone/main.c:35-42]().
3.  **Execution**: Calling `DC_ProgramDecompile` to generate the final string [examples/simple_capstone/main.c:53-55]().

For a walkthrough of each example and code snippets for minimal integration, see **[Code Examples](#5.2)**.

Sources: [examples/simple/main.c:43-55](), [examples/simple_capstone/main.c:35-47]()

---

### API Usage Mapping

The following diagram maps the logical steps of the example programs to the specific `libdecomp` API calls.

**Decompilation Execution Flow**
```mermaid
sequenceDiagram
    participant User as "main()"
    participant Lib as "libdecomp API"
    participant Qry as "query() callback"

    User->>Lib: DC_ProgramCreate()
    User->>Lib: DC_ProgramSetImage(program, query, ctx, count)
    User->>Lib: DC_ProgramSetBackend(program, &backend)
    User->>Lib: DC_ProgramSetFormatter(program, &formatter)
    User->>Lib: DC_ProgramDecompile(program, buf, size)
    
    activate Lib
    Lib->>Qry: Request instruction at index
    Qry-->>Lib: Return instruction pointer
    deactivate Lib
    
    Lib-->>User: Populated buffer (C/Zig/Py code)
```
Sources: [examples/simple/main.c:43-57](), [examples/simple_capstone/main.c:35-49]()

---

# Page: decomp-cli: Command-Line Decompiler

# decomp-cli: Command-Line Decompiler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/decomp-cli/main.c](examples/decomp-cli/main.c)

</details>



The `decomp-cli` tool is a reference implementation and utility for the `libdecomp` library. It provides a command-line interface to decompile binary files into various high-level languages (C, Zig, Python, Expr) using the Capstone backend. It handles binary format validation, architecture selection, and includes a terminal-based syntax highlighter.

## Command-Line Interface

The tool supports a variety of flags to configure the decompilation pipeline and the output formatting.

| Flag | Argument | Description | Default |
| :--- | :--- | :--- | :--- |
| `-m` | `arm64`, `x86`, `x64` | Target CPU architecture and mode | `x64` |
| `-l` | `c`, `zig`, `python`, `expr` | Output programming language | `c` |
| `-v` | `string` | Variable name prefix | `var` |
| `-a` | `string` | Argument name prefix | `arg` |
| `-s` | `string` | Subroutine name prefix | `sub_` |
| `-b` | `hex_addr` | Base address for the binary image | `0x1000` |
| `-O` | `0` or `1` | Optimization level | `1` |
| `-c` | N/A | Enable colored syntax highlighting in terminal | `false` |

**Sources:** [examples/decomp-cli/main.c:22-34](), [examples/decomp-cli/main.c:158-170]()

## Program Configuration Flow

The `decomp-cli` tool follows a strict initialization sequence to bridge the raw command-line arguments into a functional `DCProgram` instance.

### 1. Signature Validation
Before processing, the tool performs basic signature checks to warn users if they are attempting to decompile headers rather than raw code sections. It identifies PE files via the `MZ` signature [examples/decomp-cli/main.c:95-98]() and ELF files via the `\x7FELF` signature [examples/decomp-cli/main.c:100-103]().

### 2. Capstone Setup
The tool uses the Capstone engine for disassembly. It maps the `-m` flag to specific `cs_arch` and `cs_mode` values:
*   **arm64**: `CS_ARCH_ARM64` / `CS_MODE_ARM` [examples/decomp-cli/main.c:132-134]()
*   **x86**: `CS_ARCH_X86` / `CS_MODE_32` [examples/decomp-cli/main.c:135-137]()
*   **x64**: `CS_ARCH_X86` / `CS_MODE_64` [examples/decomp-cli/main.c:138-140]()

### 3. DCProgram Initialization
The configuration is applied to the library using the following API calls:
1.  **Backend Selection**: `DC_ProgramSetBackend` is called with a backend initialized via `DC_DisassemblerCapstone`.
2.  **Formatter Selection**: The selected language context (e.g., `DC_FormatterLangZig()`) is applied [examples/decomp-cli/main.c:143-155]().
3.  **Prefix Overrides**: If `-v`, `-a`, or `-s` are provided, the `routine_prefix`, `variable_prefix`, and `argument_prefix` fields of the `DCFormatterContext` are updated [examples/decomp-cli/main.c:207-218]().
4.  **Optimization**: `DC_ProgramSetOptimizationLevel` is called with the value from `-O` [examples/decomp-cli/main.c:225-228]().

### Data Flow Diagram: CLI to libdecomp
This diagram illustrates how CLI inputs are transformed into `libdecomp` configuration entities.

```mermaid
graph TD
    subgraph "CLI Input Space"
        ARGS["argv[]"]
        FILE["Input Binary File"]
    end

    subgraph "Code Entity Space (decomp-cli)"
        PARSER["main() Argument Loop"]
        ARCH_MAP["supported_archs[]"]
        LANG_MAP["supported_langs[]"]
    end

    subgraph "libdecomp Core"
        DCP["DCProgram"]
        BACKEND["DCDisassemblerBackend (Capstone)"]
        FMT["DCFormatterContext"]
    end

    ARGS --> PARSER
    PARSER -->|"arch/mode"| ARCH_MAP
    PARSER -->|"lang selection"| LANG_MAP
    
    ARCH_MAP -->|"DC_DisassemblerCapstone"| BACKEND
    LANG_MAP -->|"DC_FormatterLang*"| FMT
    
    FILE -->|"DC_ProgramSetImage"| DCP
    BACKEND -->|"DC_ProgramSetBackend"| DCP
    FMT -->|"DC_ProgramSetFormatter"| DCP
```
**Sources:** [examples/decomp-cli/main.c:122-235](), [examples/decomp-cli/main.c:143-155]()

## Terminal Syntax Highlighting

When the `-c` flag is enabled, `decomp-cli` processes the resulting decompilation string through a custom syntax highlighter before printing to `stdout`.

### FNV-1a Hashing Implementation
To avoid expensive string comparisons during highlighting, the tool uses the **FNV-1a** non-cryptographic hash algorithm to identify keywords and types.

```c
static uint32_t fnv1a(char *s)
{
    uint32_t x = 0x811c9dc5;
    while (*s) {
        x ^= *s++;
        x *= 0x01000193;
    }
    return x;
}
```
**Sources:** [examples/decomp-cli/main.c:47-55]()

### Highlighting Logic
1.  **Keyword/Type Tables**: The tool maintains arrays of known types (`int32_t`, `u32`, etc.) and keywords (`if`, `while`, `pub`, `fn`) [examples/decomp-cli/main.c:36-42]().
2.  **Pre-computation**: On the first check, it hashes all strings in these tables and stores them in `hl_types_h` and `hl_keyws_h` [examples/decomp-cli/main.c:59-62]().
3.  **Tokenization**: It scans the output string, identifying tokens separated by characters like `(`, `)`, `:`, or spaces [examples/decomp-cli/main.c:105-120]().
4.  **Color Injection**:
    *   **Keywords**: Colored with `KCYN` (Cyan) [examples/decomp-cli/main.c:17]().
    *   **Types**: Colored with `KGRN` (Green) [examples/decomp-cli/main.c:13]().
    *   **Numeric Literals**: Identified via `isdigit()` and colored with `KRED` (Red) [examples/decomp-cli/main.c:12]().

### Highlighter Flow Control
The following diagram shows the relationship between the hash-based lookup and the terminal output.

```mermaid
graph LR
    subgraph "Lexical Analysis"
        SCAN["is_seperator()"]
        TOKEN["Extract Token"]
    end

    subgraph "Hash Lookup"
        FNV["fnv1a()"]
        IS_TYPE{"is_type()"}
        IS_KEY{"is_keyword()"}
    end

    subgraph "Terminal Output"
        KCYN["Cyan (Keywords)"]
        KGRN["Green (Types)"]
        KRED["Red (Numbers)"]
        KNRM["Reset (Default)"]
    end

    SCAN --> TOKEN
    TOKEN --> FNV
    FNV --> IS_TYPE
    FNV --> IS_KEY
    
    IS_KEY -->|"True"| KCYN
    IS_TYPE -->|"True"| KGRN
    TOKEN -->|"isdigit"| KRED
    IS_KEY -->|"False"| KNRM
```
**Sources:** [examples/decomp-cli/main.c:47-81](), [examples/decomp-cli/main.c:105-120]()

## Implementation Details

### Capstone Query Callback
The `decomp-cli` implements a `query` callback required by the `DC_ProgramDecompile` interface. This function allows the library to retrieve specific instructions from the disassembler's output buffer by index.

```c
static void *query(void *ctx, size_t index)
{
    cs_insn *i = ctx;
    return &i[index];
}
```
**Sources:** [examples/decomp-cli/main.c:89-93]()

### Memory Management
The tool reads the entire input file into a heap-allocated buffer. It then passes this buffer to `DC_ProgramSetImage`. The decompiler does not take ownership of this buffer; the CLI tool is responsible for freeing it after `DC_ProgramDecompile` returns and the output is printed.

**Sources:** [examples/decomp-cli/main.c:242-250]()

---

# Page: Code Examples

# Code Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/expr_test/main.c](examples/expr_test/main.c)
- [examples/memory_fmt/main.c](examples/memory_fmt/main.c)
- [examples/simple/main.c](examples/simple/main.c)
- [examples/simple_capstone/main.c](examples/simple_capstone/main.c)
- [examples/simple_capstone_arm64/main.c](examples/simple_capstone_arm64/main.c)

</details>



The `libdecomp` repository bundles several example programs designed to demonstrate the minimal integration patterns required to use the library with different disassembler backends (Zydis, Capstone) and various output formatters (C, Zig, Python, Expr).

## Minimal Integration Pattern

Across all examples, the integration follows a consistent lifecycle:
1.  **Disassembly**: Raw bytes are converted into the backend's native instruction format (e.g., `cs_insn` or `ZydisDisassembledInstruction`).
2.  **Program Creation**: A `DCProgram` object is initialized via `DC_ProgramCreate` [examples/simple/main.c:43]().
3.  **Image Mapping**: The disassembler's output is linked to the decompiler using a `query` callback [examples/simple/main.c:7-11]().
4.  **Backend Selection**: A backend structure (Capstone or Zydis) is attached [examples/simple/main.c:46-47]().
5.  **Formatter Selection**: A language-specific formatter context is applied [examples/simple/main.c:49-50]().
6.  **Decompilation**: `DC_ProgramDecompile` is invoked to produce the final string [examples/simple/main.c:53-55]().

### Data Flow: From Bytes to Source

The following diagram illustrates how data moves from the disassembler handle through the `DCProgram` entity to the final output buffer.

**Decompilation Pipeline Flow**
```mermaid
graph TD
    subgraph "Native Space"
        A["raw_bytes (uint8_t[])"] --> B["Disassembler (Zydis/Capstone)"]
        B --> C["Instruction Array (ctx)"]
    end

    subgraph "libdecomp Core"
        C --> D["query() Callback"]
        D --> E["DCProgram"]
        F["DCDisassemblerBackend"] --> E
        G["DCFormatterContext"] --> E
        E --> H["DC_ProgramDecompile()"]
    end

    subgraph "Output Space"
        H --> I["buffer (char[])"]
    end
```
Sources: [examples/simple/main.c:13-58](), [examples/simple_capstone/main.c:13-50]()

---

## 1. simple (Zydis + C Formatter)

This example demonstrates the integration with the **Zydis** backend for x86-64 code. It manually iterates through the byte stream to populate an array of `ZydisDisassembledInstruction` before passing them to the decompiler.

*   **Key Logic**: The `query` function casts the `void *ctx` back to a Zydis instruction pointer: `ZydisDisassembledInstruction *i = ctx;` [examples/simple/main.c:9]().
*   **Initialization**: It uses `DC_DisassemblerZydis(mode)` to initialize the backend vtable [examples/simple/main.c:46]().

Sources: [examples/simple/main.c:1-60]()

## 2. simple_capstone (Capstone x86-64 + C Formatter)

Similar to the Zydis example, but utilizes the **Capstone** engine. A critical requirement for Capstone integration is enabling the `CS_OPT_DETAIL` option, as `libdecomp` relies on detailed operand information for lifting [examples/simple_capstone/main.c:32]().

*   **Architecture**: Configured for `CS_ARCH_X86` and `CS_MODE_64` [examples/simple_capstone/main.c:28-29]().
*   **Memory Management**: Capstone's `cs_disasm` allocates the instruction array, which is then passed as the `ctx` to `DC_ProgramSetImage` [examples/simple_capstone/main.c:33-36]().

Sources: [examples/simple_capstone/main.c:1-52]()

## 3. simple_capstone_arm64 (Capstone ARM64 + C Formatter)

This example highlights the library's cross-architecture capabilities by targeting **ARM64** (AArch64). 

*   **Configuration**: Sets `CS_ARCH_ARM64` and `CS_MODE_ARM` [examples/simple_capstone_arm64/main.c:35-36]().
*   **Backend**: The same `DC_DisassemblerCapstone` function is used, demonstrating the abstraction layer's ability to handle different architectures through the same interface [examples/simple_capstone_arm64/main.c:49]().

Sources: [examples/simple_capstone_arm64/main.c:1-63]()

## 4. memory_fmt (Multiple Formatters)

The `memory_fmt` example focuses on how different language formatters represent memory read and write patterns. It uses preprocessor macros (`#ifdef ZYDIS`, `#ifndef WRITE`) to toggle between backends and instruction sets [examples/memory_fmt/main.c:1-5]().

**Entity Mapping: Formatters to Implementation**
```mermaid
graph LR
    subgraph "Code Entities (Formatters)"
        C_FMT["DC_FormatterLangC()"]
        ZIG_FMT["DC_FormatterLangZig()"]
        PY_FMT["DC_FormatterLangPy()"]
    end

    subgraph "System Representation"
        C_FMT -->|"*((uint32_t*)addr)"| OUT_C["C Syntax"]
        ZIG_FMT -->|"mem_read(addr)"| OUT_ZIG["Zig Syntax"]
        PY_FMT -->|"read_u32(addr)"| OUT_PY["Python Syntax"]
    end
```
Sources: [examples/memory_fmt/main.c:7-9](), [examples/memory_fmt/main.c:82-83]()

## 5. expr_test (Expression Formatter Validation)

The `expr_test` example serves as a functional test for the `lang_expr` formatter. Unlike the C-style formatters, `lang_expr` produces a compact, single-line representation of the logic, which is useful for automated analysis or symbolic execution bridges.

*   **Expected Output**: The test asserts that the decompiled string matches a specific symbolic format: `u32@1000()[v0:u32,v1:u32]{v0=123,v1=321,v0=(v0+v1),__return__(v0)}` [examples/expr_test/main.c:45]().
*   **Usage**: It uses `DC_FormatterLangExpr()` to set the output style [examples/expr_test/main.c:37]().

Sources: [examples/expr_test/main.c:1-51]()

## Comparison of Integration Boilerplate

| Feature | Zydis (simple) | Capstone (simple_capstone) |
| :--- | :--- | :--- |
| **Header** | `lang_c.h` | `lang_c.h` |
| **Instruction Type** | `ZydisDisassembledInstruction` | `cs_insn` |
| **Detail Req.** | N/A (Implicit) | `CS_OPT_DETAIL` required |
| **Backend Init** | `DC_DisassemblerZydis(mode)` | `DC_DisassemblerCapstone(arch, mode)` |
| **Context Casting** | `(ZydisDisassembledInstruction*)ctx` | `(cs_insn*)ctx` |

Sources: [examples/simple/main.c:1-50](), [examples/simple_capstone/main.c:1-42]()

---

# Page: Glossary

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