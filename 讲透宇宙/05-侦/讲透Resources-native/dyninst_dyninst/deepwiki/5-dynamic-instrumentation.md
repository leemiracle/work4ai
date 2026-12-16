<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 5 Dynamic Instrumentation · fetched 2026-11-16 -->

# Dynamic Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_snippet.h](dyninstAPI/h/BPatch_snippet.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_snippet.C](dyninstAPI/src/BPatch_snippet.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C)
- [dyninstAPI/src/ast.h](dyninstAPI/src/ast.h)
- [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)
- [dyninstAPI/src/baseTramp.h](dyninstAPI/src/baseTramp.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/emit-power.h](dyninstAPI/src/emit-power.h)
- [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)
- [dyninstAPI/src/emit-x86.h](dyninstAPI/src/emit-x86.h)
- [dyninstAPI/src/emitter.h](dyninstAPI/src/emitter.h)
- [dyninstAPI/src/inst-power.C](dyninstAPI/src/inst-power.C)
- [dyninstAPI/src/inst-x86.C](dyninstAPI/src/inst-x86.C)
- [dyninstAPI/src/inst-x86.h](dyninstAPI/src/inst-x86.h)
- [dyninstAPI/src/inst.C](dyninstAPI/src/inst.C)
- [dyninstAPI/src/inst.h](dyninstAPI/src/inst.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

</details>



Dynamic instrumentation is a core capability of the Dyninst library that enables the insertion of code into running programs without requiring recompilation. This page describes the architecture and implementation of Dyninst's dynamic instrumentation system, explaining how it modifies executables at runtime, manages program state, and ensures correct execution flow. For information about related topics like binary analysis, see [Binary Analysis](#3) or stack analysis, see [Stack Analysis](#5.4).

## Overview of Dynamic Instrumentation

Dynamic instrumentation in Dyninst enables users to insert arbitrary code (called "snippets") at specific points in a target program's execution. This is accomplished through a sophisticated system that:

1. Identifies locations in the code where instrumentation can be inserted
2. Generates machine code for the instrumentation
3. Creates trampolines to redirect execution flow
4. Manages program state (registers, stack, etc.) during instrumentation

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant BPatch as "Dyninst API"
    participant Parser as "Binary Parser"
    participant Codegen as "Code Generator"
    participant Target as "Target Process"
    
    User->>BPatch: findFunction()
    BPatch->>Parser: parse binary code
    Parser-->>BPatch: function & points
    User->>BPatch: insertSnippet(point, snippet)
    BPatch->>Codegen: generateCode(snippet)
    Codegen-->>BPatch: machine code
    BPatch->>Target: insert trampoline
    BPatch->>Target: write instrumentation code
    Target-->>BPatch: execution results
    BPatch-->>User: instrumentation completed
```

Sources: [dyninstAPI/src/inst.C](dyninstAPI/src/inst.C), [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)

## Architecture Components

The dynamic instrumentation system consists of several interrelated components:

```mermaid
classDiagram
    class BPatch_snippet {
        +AST wrapper
        +getType()
    }
    class AstNode {
        +generateCode()
        +setUseCount()
    }
    class baseTramp {
        +generateSaves()
        +generateRestores()
        +initialize()
    }
    class instPoint {
        +address
        +function
        +getPointType()
    }
    class RegisterSpace {
        +allocateRegister()
        +freeRegister()
        +initialize()
    }
    class AddressSpace {
        +inferiorMalloc()
        +writeTextSpace()
    }
    
    BPatch_snippet --> AstNode: contains
    AstNode --> baseTramp: generates code for
    instPoint --> baseTramp: has
    baseTramp --> RegisterSpace: uses
    baseTramp --> AddressSpace: modifies
```

Sources: [dyninstAPI/src/ast.h](dyninstAPI/src/ast.h), [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C), [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

### Instrumentation Points

Instrumentation points are locations in the code where snippets can be inserted. Dyninst identifies several types of instrumentation points:

- **Function Entry**: The beginning of a function
- **Function Exit**: Any return point in a function
- **Call Sites**: Locations where functions are called
- **Arbitrary Points**: Specific instructions within a function

Each instrumentation point is represented by an `instPoint` object, which contains information about the location, including the address, the function it belongs to, and the type of point.

Sources: [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C), [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)

### Snippets and AST Representation

Snippets are represented internally using an Abstract Syntax Tree (AST). The AST system provides a way to represent code in a platform-independent manner. It includes nodes for:

- Arithmetic operations
- Memory accesses
- Function calls
- Control flow constructs
- Constants and variables

The AST is then used to generate platform-specific machine code that can be inserted into the target process.

```mermaid
flowchart TD
    A["BPatch_snippet"] --> B["AstNode"]
    B --> C["AstOperatorNode\n(operations)"]
    B --> D["AstOperandNode\n(values)"]
    B --> E["AstCallNode\n(function calls)"]
    B --> F["AstSequenceNode\n(statements)"]
    B --> G["AstMemoryNode\n(memory access)"]
```

Sources: [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C), [dyninstAPI/src/BPatch_snippet.C](dyninstAPI/src/BPatch_snippet.C)

### Code Generation

The AST is converted to machine code through a code generation process. The code generation involves:

1. Setting use counts for AST nodes to identify shared subexpressions
2. Allocating registers for variables and intermediate results
3. Generating architecture-specific instructions
4. Handling architecture-specific details such as calling conventions

The code generator produces a sequence of machine instructions that implement the functionality specified by the snippet.

Sources: [dyninstAPI/src/ast.C:564-565](dyninstAPI/src/ast.C:564-565), [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)

## Trampolines and Control Flow

At the heart of Dyninst's dynamic instrumentation is the trampoline mechanism. A trampoline is a piece of code that:

1. Redirects execution from the original code to the instrumentation code
2. Saves the program state (registers, flags, etc.)
3. Executes the instrumentation code
4. Restores the program state
5. Returns to the original code

This mechanism ensures that the instrumentation code can execute without interfering with the normal operation of the target program.

```mermaid
flowchart LR
    A["Original Code"] -->|"Jump to\ntrampoline"| B["Base Trampoline"]
    B -->|"Save\nregisters"| C["Register\nSaving"]
    C -->|"Execute\nsnippet"| D["Instrumentation\nCode"]
    D -->|"Restore\nregisters"| E["Register\nRestoration"]
    E -->|"Return to\noriginal code"| F["Original Code\nContinuation"]
```

Sources: [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C), [dyninstAPI/src/inst-x86.C:588-595](dyninstAPI/src/inst-x86.C:588-595)

### Base Trampoline Structure

The base trampoline is responsible for:

- Saving registers that might be modified by the instrumentation code
- Setting up the execution environment for the instrumentation code
- Executing the instrumentation code
- Restoring the saved registers
- Returning to the original code

The `baseTramp` class handles the creation and management of trampolines. It includes methods for generating register saves and restores, and for initializing the trampoline environment.

Sources: [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C), [dyninstAPI/src/inst-x86.C:588-595](dyninstAPI/src/inst-x86.C:588-595)

## Register Management

Register management is a critical aspect of dynamic instrumentation. The instrumentation code needs to use registers without interfering with the target program's register usage. Dyninst handles this through:

1. **Register Analysis**: Determining which registers are live at the instrumentation point
2. **Register Allocation**: Allocating registers for the instrumentation code
3. **Register Spilling**: Saving and restoring registers as needed

The `registerSpace` class manages register allocation and usage. It maintains information about register states (live, dead, etc.) and provides methods for allocating and freeing registers.

```mermaid
flowchart TD
    A["Instrumentation Point"] --> B["Register Analysis"]
    B --> C{"Register Live?"}
    C -->|"Yes"| D["Save Register"]
    C -->|"No"| E["Use Register\nDirectly"]
    D --> F["Execute\nInstrumentation"]
    E --> F
    F --> G["Restore Saved\nRegisters"]
    G --> H["Return to\nOriginal Code"]
```

Sources: [dyninstAPI/src/inst-x86.C:92-196](dyninstAPI/src/inst-x86.C:92-196), [dyninstAPI/src/registerSpace.h](dyninstAPI/src/registerSpace.h)

## Memory Access and Address Space

Dynamic instrumentation requires the ability to read from and write to the target process's memory. The `AddressSpace` class provides this functionality, enabling Dyninst to:

1. Allocate memory in the target process
2. Write code to the allocated memory
3. Modify existing code to install trampolines
4. Read memory to analyze code and data

For memory allocation, Dyninst uses the `inferiorMalloc` system, which manages memory allocations in the target process.

Sources: [dyninstAPI/src/addressSpace.C:279-469](dyninstAPI/src/addressSpace.C:279-469), [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)

## Architecture-Specific Implementation

Dyninst supports multiple architectures, including x86, x86_64, PowerPC, and AArch64. Each architecture has specific implementations for:

- Instruction encoding and decoding
- Register saving and restoring
- Stack frame management
- Calling conventions

The architecture-specific code is encapsulated in files like `inst-x86.C`, `inst-power.C`, etc. These files provide implementations of the common interfaces defined by the higher-level components.

| Architecture | Register Initialization | Trampoline Handling |
|--------------|------------------------|---------------------|
| x86          | registerSpace::initialize32() | EmitterIA32::emitBTSaves/emitBTRestores |
| x86_64       | registerSpace::initialize64() | EmitterAMD64::emitBTSaves/emitBTRestores |
| PowerPC      | registerSpace::initialize()   | saveSPR/restoreSPR |
| AArch64      | registerSpace::initialize()   | Architecture-specific implementation |

Sources: [dyninstAPI/src/inst-x86.C](dyninstAPI/src/inst-x86.C), [dyninstAPI/src/inst-power.C](dyninstAPI/src/inst-power.C), [dyninstAPI/src/emit-x86.C](dyninstAPI/src/emit-x86.C)

## Dynamic Instrumentation Process Flow

The complete dynamic instrumentation process involves several steps, coordinated across multiple components:

```mermaid
flowchart TD
    A["User creates snippet"] --> B["User inserts snippet at point"]
    B --> C["Snippet converted to AST"]
    C --> D["AST analyzed for shared subexpressions"]
    D --> E["Machine code generated from AST"]
    E --> F["Memory allocated in target process"]
    F --> G["Trampoline code generated"]
    G --> H["Original code modified with jump"]
    H --> I["Target process executes modified code"]
    I --> J["Execution jumps to trampoline"]
    J --> K["Trampoline saves program state"]
    K --> L["Instrumentation code executes"]
    L --> M["Trampoline restores program state"]
    M --> N["Execution returns to original code"]
```

Sources: [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C), [dyninstAPI/src/ast.C](dyninstAPI/src/ast.C), [dyninstAPI/src/baseTramp.C](dyninstAPI/src/baseTramp.C)

## API Usage

The Dyninst API provides a relatively simple interface for dynamic instrumentation, hiding much of the complexity described above. Here's a simple example of how to use the API:

```cpp
// Create a BPatch object
BPatch bpatch;

// Attach to a running process
BPatch_process *proc = bpatch.attachProcess("target_program");

// Get the image of the target process
BPatch_image *image = proc->getImage();

// Find a function to instrument
BPatch_function *func = image->findFunction("target_function");

// Find the entry point of the function
BPatch_point *entryPoint = func->findPoint(BPatch_entry);

// Create a snippet to insert
BPatch_snippet *snippet = createSnippet(); // User-defined function

// Insert the snippet at the entry point
proc->insertSnippet(snippet, entryPoint);
```

This simple API hides the complex machinery that handles AST creation, code generation, trampolines, register management, and memory allocation.

Sources: [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h), [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h), [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)

## Conclusion

Dynamic instrumentation in Dyninst is a sophisticated system that enables the insertion of code into running programs. It involves complex mechanisms for code analysis, generation, and insertion, but provides a relatively simple API for users. The system handles the details of register management, control flow, and architecture-specific considerations, allowing users to focus on the instrumentation logic.

This document has provided an overview of the key components and processes involved in dynamic instrumentation in Dyninst. For more detailed information on specific aspects, refer to the related pages on Binary Analysis, Stack Analysis, and other components of the Dyninst system.

---

