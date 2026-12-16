<!-- source: DeepWiki mcp.deepwiki.com · repo dyninst/dyninst · page 7 API Usage · fetched 2026-11-16 -->

# API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dyninstAPI/h/BPatch.h](dyninstAPI/h/BPatch.h)
- [dyninstAPI/h/BPatch_addressSpace.h](dyninstAPI/h/BPatch_addressSpace.h)
- [dyninstAPI/h/BPatch_binaryEdit.h](dyninstAPI/h/BPatch_binaryEdit.h)
- [dyninstAPI/h/BPatch_function.h](dyninstAPI/h/BPatch_function.h)
- [dyninstAPI/h/BPatch_image.h](dyninstAPI/h/BPatch_image.h)
- [dyninstAPI/h/BPatch_instruction.h](dyninstAPI/h/BPatch_instruction.h)
- [dyninstAPI/h/BPatch_memoryAccess_NP.h](dyninstAPI/h/BPatch_memoryAccess_NP.h)
- [dyninstAPI/h/BPatch_module.h](dyninstAPI/h/BPatch_module.h)
- [dyninstAPI/h/BPatch_point.h](dyninstAPI/h/BPatch_point.h)
- [dyninstAPI/h/BPatch_process.h](dyninstAPI/h/BPatch_process.h)
- [dyninstAPI/h/BPatch_thread.h](dyninstAPI/h/BPatch_thread.h)
- [dyninstAPI/src/BPatch.C](dyninstAPI/src/BPatch.C)
- [dyninstAPI/src/BPatch_addressSpace.C](dyninstAPI/src/BPatch_addressSpace.C)
- [dyninstAPI/src/BPatch_binaryEdit.C](dyninstAPI/src/BPatch_binaryEdit.C)
- [dyninstAPI/src/BPatch_edge.C](dyninstAPI/src/BPatch_edge.C)
- [dyninstAPI/src/BPatch_function.C](dyninstAPI/src/BPatch_function.C)
- [dyninstAPI/src/BPatch_image.C](dyninstAPI/src/BPatch_image.C)
- [dyninstAPI/src/BPatch_instruction.C](dyninstAPI/src/BPatch_instruction.C)
- [dyninstAPI/src/BPatch_memoryAccess.C](dyninstAPI/src/BPatch_memoryAccess.C)
- [dyninstAPI/src/BPatch_module.C](dyninstAPI/src/BPatch_module.C)
- [dyninstAPI/src/BPatch_point.C](dyninstAPI/src/BPatch_point.C)
- [dyninstAPI/src/BPatch_process.C](dyninstAPI/src/BPatch_process.C)
- [dyninstAPI/src/BPatch_thread.C](dyninstAPI/src/BPatch_thread.C)
- [dyninstAPI/src/addressSpace.C](dyninstAPI/src/addressSpace.C)
- [dyninstAPI/src/addressSpace.h](dyninstAPI/src/addressSpace.h)
- [dyninstAPI/src/binaryEdit.C](dyninstAPI/src/binaryEdit.C)
- [dyninstAPI/src/binaryEdit.h](dyninstAPI/src/binaryEdit.h)
- [dyninstAPI/src/instPoint.C](dyninstAPI/src/instPoint.C)
- [dyninstAPI/src/instPoint.h](dyninstAPI/src/instPoint.h)

</details>



This page provides an overview of how to use the Dyninst API for binary instrumentation and analysis. The Dyninst API enables programmatic modification of binary programs for debugging, performance analysis, security testing, and other applications. This document covers the core concepts, classes, and typical usage patterns needed to get started with Dyninst.

For information about the underlying components and architecture of Dyninst, see [Dyninst Overview](#1). For implementation details about process control, see [Process Control](#2).

## Core Concepts and Classes

Dyninst provides a structured API for binary program analysis and modification:

```mermaid
classDiagram
    direction TB
    class BPatch["BPatch"] {
        +createProcess()
        +attachProcess()
        +registerCallback()
        +getProcesses()
    }
    
    class BPatch_addressSpace["BPatch_addressSpace"] {
        +findFunction()
        +insertSnippet()
        +findOrCreateBPFunc()
        +malloc()
    }
    
    class BPatch_process["BPatch_process"] {
        +continueExecution()
        +stopExecution()
        +oneTimeCode()
        +getImage()
    }
    
    class BPatch_binaryEdit["BPatch_binaryEdit"] {
        +openFile()
        +writeFile()
    }
    
    class BPatch_image["BPatch_image"] {
        +findFunction()
        +getModules()
        +getProcedures()
    }
    
    class BPatch_module["BPatch_module"] {
        +findFunction()
        +getName()
        +getSourceObj()
    }
    
    class BPatch_function["BPatch_function"] {
        +findPoint()
        +getModule()
        +getCFG()
    }
    
    class BPatch_point["BPatch_point"] {
        +getFunction()
        +getAddress()
        +getPointType()
    }
    
    class BPatch_snippet["BPatch_snippet"] {
        +BPatch_arithExpr
        +BPatch_boolExpr
        +BPatch_funcCallExpr
    }
    
    BPatch --> BPatch_addressSpace
    BPatch_addressSpace <|-- BPatch_process
    BPatch_addressSpace <|-- BPatch_binaryEdit
    BPatch_addressSpace --> BPatch_image
    BPatch_image --> BPatch_module
    BPatch_module --> BPatch_function
    BPatch_function --> BPatch_point
    BPatch_addressSpace ..> BPatch_snippet
```

Sources: [dyninstAPI/h/BPatch.h](), [dyninstAPI/h/BPatch_addressSpace.h](), [dyninstAPI/h/BPatch_process.h](), [dyninstAPI/h/BPatch_binaryEdit.h](), [dyninstAPI/h/BPatch_function.h](), [dyninstAPI/h/BPatch_module.h](), [dyninstAPI/h/BPatch_point.h]()

## Getting Started with Dyninst

### Initializing the API

To use Dyninst, you first need to create a `BPatch` object, which serves as the entry point to the API:

```cpp
BPatch bpatch;
```

The `BPatch` object is a singleton that manages the overall Dyninst environment and provides access to processes and binaries.

Sources: [dyninstAPI/src/BPatch.C:96-183]()

### Process Instrumentation vs. Binary Rewriting

Dyninst supports two main modes of operation:

```mermaid
graph TB
    subgraph "Process Instrumentation"
        createProcess["createProcess()\nor\nattachProcess()"]
        run["Run & Instrument\nProcess"]
        running["Dynamic Instrumentation\nOn Running Process"]
        createProcess --> run
        run --> running
    end
    
    subgraph "Binary Rewriting"
        openBinary["BPatch_binaryEdit::openFile()"]
        modifyBinary["Modify Binary"]
        writeBinary["writeFile()"]
        openBinary --> modifyBinary
        modifyBinary --> writeBinary
    end
```

Sources: [dyninstAPI/src/BPatch_process.C:109-234](), [dyninstAPI/src/binaryEdit.C](), [dyninstAPI/src/BPatch_binaryEdit.C]()

## Working with Processes

### Creating a Process

To create a new process for instrumentation:

```cpp
const char *argv[] = {"program_name", "arg1", "arg2", NULL};
BPatch_process *proc = bpatch.createProcess("path/to/executable", argv);
```

Sources: [dyninstAPI/src/BPatch_process.C:109-234]()

### Attaching to an Existing Process

To attach to a running process:

```cpp
BPatch_process *proc = bpatch.attachProcess("path/to/executable", pid);
```

Sources: [dyninstAPI/src/BPatch_process.C:245-297]()

### Process Control

```cpp
// Start or continue a process
proc->continueExecution();

// Stop a process
proc->stopExecution();

// Terminate a process
proc->terminateExecution();

// Check process state
if (proc->isStopped()) {
    // Process is stopped
}

// Detach from a process
proc->detach(true);  // true to continue execution after detach
```

Sources: [dyninstAPI/src/BPatch_process.C:416-585]()

## Working with Binaries

### Opening a Binary for Modification

```cpp
BPatch_binaryEdit *binedit = BPatch_binaryEdit::openFile("path/to/binary");
```

Sources: [dyninstAPI/src/binaryEdit.C:294-361]()

### Saving a Modified Binary

```cpp
binedit->writeFile("path/to/output_binary");
```

Sources: [dyninstAPI/src/BPatch_binaryEdit.C]()

## Program Discovery and Navigation

### Accessing Program Structure

The program structure is represented as a hierarchy:

```mermaid
graph TB
    BPatch_addressSpace["BPatch_addressSpace\n(proc or binedit)"] --> BPatch_image["BPatch_image"]
    BPatch_image --> BPatch_module["BPatch_module\n(e.g., library)"]
    BPatch_module --> BPatch_function["BPatch_function"]
    BPatch_function --> BPatch_point["BPatch_point\n(instrumentation points)"]
```

Sources: [dyninstAPI/src/BPatch_image.C](), [dyninstAPI/src/BPatch_module.C](), [dyninstAPI/src/BPatch_function.C]()

### Finding Modules

```cpp
// Get the program image
BPatch_image *image = proc->getImage();

// Get all modules
BPatch_Vector<BPatch_module*> *modules = image->getModules();

// Find a specific module
BPatch_module *module = image->findModule("module_name");
```

Sources: [dyninstAPI/src/BPatch_image.C:298-313]()

### Finding Functions

```cpp
// Find a function by name
BPatch_Vector<BPatch_function*> functions;
image->findFunction("function_name", functions);

// Find a function in a specific module
module->findFunction("function_name", functions);

// Find a function by address
image->findFunctionByAddress(address, functions);
```

Sources: [dyninstAPI/src/BPatch_module.C:377-516](), [dyninstAPI/src/BPatch_module.C:518-552]()

### Finding Variables

```cpp
// Find a global variable
BPatch_variableExpr *var = image->findVariable("variable_name");

// Get all global variables
BPatch_Vector<BPatch_variableExpr*> *vars = image->getGlobalVariables();

// Find a variable in a specific module
BPatch_variableExpr *var = module->findVariable("variable_name");
```

Sources: [dyninstAPI/src/BPatch_image.C:235-270](), [dyninstAPI/src/BPatch_module.C:624-659]()

## Instrumentation

### Types of Instrumentation Points

Dyninst provides various types of instrumentation points:

| Point Type | Description | Access Method |
|------------|-------------|---------------|
| Entry | Function entry | `function->findPoint(BPatch_entry)` |
| Exit | Function exit | `function->findPoint(BPatch_exit)` |
| Call | Function call site | `function->findPoint(BPatch_subroutine)` |
| Pre-instruction | Before a specific instruction | `function->findPoint(BPatch_instruction)` |
| Post-instruction | After a specific instruction | Special case of instruction point |
| Loop | Loop entry/exit | `function->findPoint(BPatch_loop)` |

Sources: [dyninstAPI/src/BPatch_function.C:464-527]()

### Creating Code Snippets

Code snippets are used to define the instrumentation code:

```cpp
// Create a constant expression
BPatch_constExpr cexpr(42);

// Create a variable expression
BPatch_variableExpr *vexpr = proc->malloc(*image->findType("int"));

// Create an assignment expression
BPatch_arithExpr assign(BPatch_assign, *vexpr, cexpr);

// Create a function call expression
BPatch_Vector<BPatch_snippet*> args;
args.push_back(&cexpr);
BPatch_function *func = ...;  // Get a function
BPatch_funcCallExpr call(*func, args);
```

Sources: [dyninstAPI/h/BPatch_snippet.h]()

### Inserting Instrumentation

```cpp
// Find instrumentation points
BPatch_Vector<BPatch_point*> *points = function->findPoint(BPatch_entry);

// Insert instrumentation at points
BPatchSnippetHandle *handle = proc->insertSnippet(snippet, *points);
```

Sources: [dyninstAPI/src/BPatch_addressSpace.C]()

### Batch Instrumentation

For efficiency when inserting multiple snippets:

```cpp
// Begin batch insertion
proc->beginInsertionSet();

// Insert multiple snippets
proc->insertSnippet(snippet1, *points1);
proc->insertSnippet(snippet2, *points2);
// ...

// Finalize and apply all changes
proc->finalizeInsertionSet();
```

Sources: [dyninstAPI/src/BPatch_process.C:716-769]()

## Dynamic Code Execution

### One-Time Code

Execute code in the target process once:

```cpp
// Create a snippet to execute
BPatch_snippet snippet = ...;

// Execute synchronously (wait for completion)
void *result = proc->oneTimeCode(snippet);

// Execute asynchronously
proc->oneTimeCodeAsync(snippet, userData, callback);
```

Sources: [dyninstAPI/src/BPatch_process.C:784-924](), [dyninstAPI/src/BPatch_thread.C:162-197]()

## Memory Operations

### Creating and Accessing Variables

```cpp
// Allocate memory in the target process
BPatch_variableExpr *var = proc->malloc(*image->findType("int"));

// Write to the variable
int value = 42;
var->writeValue(&value);

// Read from the variable
int readValue;
var->readValue(&readValue);
```

Sources: [dyninstAPI/src/addressSpace.C:399-475]()

### Memory Model

The memory model for process instrumentation vs. binary rewriting:

```mermaid
graph TB
    subgraph "Process Memory"
        procMem["Process Virtual Memory"]
        procAlloc["inferiorMalloc()"]
        procRead["readDataSpace()"]
        procWrite["writeDataSpace()"]
        procMem --> procAlloc
        procMem --> procRead
        procMem --> procWrite
    end
    
    subgraph "Binary Memory"
        binMem["Memory Emulation"]
        binAlloc["inferiorMalloc()"]
        binRead["readDataSpace()"]
        binWrite["writeDataSpace()"]
        binMem --> binAlloc
        binMem --> binRead
        binMem --> binWrite
    end
```

Sources: [dyninstAPI/src/addressSpace.C:302-475](), [dyninstAPI/src/binaryEdit.C:55-159]()

## Function Replacement and Call Redirection

### Replacing Function Calls

```cpp
// Find the original function
BPatch_Vector<BPatch_function*> funcs;
image->findFunction("original_function", funcs);
BPatch_function *origFunc = funcs[0];

// Find the replacement function
BPatch_Vector<BPatch_function*> replacements;
image->findFunction("replacement_function", replacements);
BPatch_function *replaceFunc = replacements[0];

// Replace all calls to original with replacement
proc->replaceFunction(*origFunc, *replaceFunc);
```

Sources: [dyninstAPI/src/BPatch_addressSpace.C]()

## Event Handling

### Registering Callbacks

```cpp
// Error callback
bpatch.registerErrorCallback(errorHandler);

// Thread creation callback
bpatch.registerThreadEventCallback(BPatch_threadCreateEvent, threadCreateCallback);

// Dynamic library callback
bpatch.registerDynLibraryCallback(libraryCallback);

// Exit callback
bpatch.registerExitCallback(exitCallback);
```

Sources: [dyninstAPI/src/BPatch.C:345-461]()

## Workflow Example

Typical workflow for instrumenting a program:

```mermaid
sequenceDiagram
    participant User as User Code
    participant BPatch as BPatch
    participant Process as BPatch_process
    participant Image as BPatch_image
    participant Function as BPatch_function
    participant Point as BPatch_point
    
    User->>BPatch: BPatch bpatch
    User->>BPatch: createProcess(binary, args)
    BPatch-->>User: BPatch_process* proc
    User->>Process: getImage()
    Process-->>User: BPatch_image* img
    User->>Image: findFunction(name)
    Image-->>User: BPatch_function* func
    User->>Function: findPoint(BPatch_entry)
    Function-->>User: BPatch_Vector<BPatch_point*>* points
    User->>User: Create BPatch_snippet
    User->>Process: insertSnippet(snippet, points)
    User->>Process: continueExecution()
    Process-->>User: Instrumented process runs
```

Sources: [dyninstAPI/h/BPatch.h](), [dyninstAPI/h/BPatch_process.h](), [dyninstAPI/h/BPatch_function.h](), [dyninstAPI/h/BPatch_point.h]()

## Platform-Specific Considerations

Dyninst supports multiple platforms and architectures, with some platform-specific differences:

| Platform | Special Considerations |
|----------|------------------------|
| Linux | Full support for process control and binary rewriting |
| Windows | Some limitations in process control features |
| x86/x86_64 | Full instruction support |
| ARM | Growing support, some limitations |
| Power | Supported with some specific considerations |

Sources: [dyninstAPI/src/binaryEdit.C:364-372]()

## Common Use Cases

### Performance Analysis

```cpp
// Insert timing code around function execution
BPatch_function *timerStart = findFunction("timer_start");
BPatch_function *timerStop = findFunction("timer_stop");

// Create function call snippets
BPatch_Vector<BPatch_snippet*> noArgs;
BPatch_funcCallExpr startCall(*timerStart, noArgs);
BPatch_funcCallExpr stopCall(*timerStop, noArgs);

// Find entry and exit points
BPatch_Vector<BPatch_point*> *entries = function->findPoint(BPatch_entry);
BPatch_Vector<BPatch_point*> *exits = function->findPoint(BPatch_exit);

// Insert the snippets
proc->insertSnippet(startCall, *entries);
proc->insertSnippet(stopCall, *exits);
```

### Bug Detection

```cpp
// Insert memory access checking code
BPatch_Vector<BPatch_point*> *memoryAccesses = function->findPoint(BPatch_memoryAccess);
BPatch_function *checkMemory = findFunction("check_memory_access");

// Create function call for each memory access
for (unsigned i = 0; i < memoryAccesses->size(); i++) {
    BPatch_Vector<BPatch_snippet*> args;
    // Add address and size information
    // ...
    BPatch_funcCallExpr checkCall(*checkMemory, args);
    proc->insertSnippet(checkCall, *(*memoryAccesses)[i]);
}
```

Sources: [dyninstAPI/h/BPatch_memoryAccess_NP.h]()

## Error Handling

Dyninst provides mechanisms for error handling and reporting:

```cpp
// Register an error callback
bpatch.registerErrorCallback(errorHandlerFunction);

// Error handler function
void errorHandlerFunction(BPatchErrorLevel level, int number, const char* const* params) {
    if (level == BPatchSerious || level == BPatchFatal) {
        // Handle serious or fatal errors
    }
}
```

Sources: [dyninstAPI/src/BPatch.C:486-504]()

## Best Practices

1. **Process Control**: Always check if a process is running or stopped before performing operations.
2. **Error Handling**: Register error callbacks to catch and handle Dyninst errors.
3. **Memory Management**: Clean up allocated resources, especially for long-running applications.
4. **Batch Instrumentation**: Use batch insertion for multiple instrumentation points for better performance.
5. **Platform Awareness**: Consider platform-specific differences in your instrumentation code.

Sources: [dyninstAPI/src/BPatch_process.C](), [dyninstAPI/src/BPatch.C]()

---

