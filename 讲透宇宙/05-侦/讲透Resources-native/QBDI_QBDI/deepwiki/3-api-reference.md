<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 3 API Reference · fetched 2026-11-16 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README-pypi.rst](README-pypi.rst)
- [README.rst](README.rst)
- [docs/source/api_c.rst](docs/source/api_c.rst)
- [docs/source/api_cpp.rst](docs/source/api_cpp.rst)
- [docs/source/api_js.rst](docs/source/api_js.rst)
- [docs/source/api_pyqbdi.rst](docs/source/api_pyqbdi.rst)
- [docs/source/architecture_support.rst](docs/source/architecture_support.rst)
- [package/Readme.txt](package/Readme.txt)

</details>



This page provides an overview of the QuarkslaB Dynamic binary Instrumentation (QBDI) API across different language bindings. QBDI provides a unified API for dynamic binary instrumentation with implementations in C++, C, Python, and JavaScript (via Frida).

For specific implementation details in each language, see:
- [C++ API](#3.1)
- [C API](#3.2)
- [Python API (PyQBDI)](#3.3)
- [Frida JavaScript API](#3.4)

## API Architecture

QBDI follows a layered API approach where the C++ API serves as the foundation, with other language bindings built on top of it.

**QBDI API Architecture**

```mermaid
flowchart TD
    subgraph "Core Implementation"
        QBDI_VM["QBDI::VM"]
        QBDI_Engine["QBDI::Engine"]
    end
    
    subgraph "Language Bindings"
        C_API["C API (qbdi_*)"]
        PyQBDI_VM["pyqbdi.VM"]
        Frida_VM["VM (Frida)"]
    end
    
    QBDI_VM --> C_API
    QBDI_VM --> PyQBDI_VM
    QBDI_VM --> Frida_VM
    
    subgraph "Core Methods"
        getGPRState["getGPRState()"]
        addInstrumentedRange["addInstrumentedRange()"]
        addCodeCB["addCodeCB()"]
        getInstAnalysis["getInstAnalysis()"]
        run["run()"]
    end
    
    C_API -.-> getGPRState
    C_API -.-> addInstrumentedRange
    C_API -.-> addCodeCB
    C_API -.-> getInstAnalysis
    C_API -.-> run
    
    PyQBDI_VM -.-> getGPRState
    PyQBDI_VM -.-> addInstrumentedRange
    PyQBDI_VM -.-> addCodeCB
    PyQBDI_VM -.-> getInstAnalysis
    PyQBDI_VM -.-> run
    
    Frida_VM -.-> getGPRState
    Frida_VM -.-> addInstrumentedRange
    Frida_VM -.-> addCodeCB
    Frida_VM -.-> getInstAnalysis
    Frida_VM -.-> run
```

Sources: [docs/source/api_cpp.rst:12-16](). [docs/source/api_c.rst:8-32](). [docs/source/api_js.rst:18-32](). [docs/source/api_pyqbdi.rst:20-32]().

## Common API Components

All language bindings share the following core components:

### VM (Virtual Machine)

The VM is the central component of QBDI, managing the instrumentation state and execution flow.

```mermaid
classDiagram
    class VM {
        +getGPRState()
        +getFPRState()
        +setGPRState()
        +setFPRState()
        +addInstrumentedRange()
        +removeInstrumentedRange()
        +run()
        +call()
        +addCodeCB()
        +addMemAccessCB()
        +getInstAnalysis()
    }
```

Sources: [docs/source/api_cpp.rst:12-16]().

Each language binding provides access to the VM, but with syntax appropriate to the language:

| API | VM Initialization |
|-----|------------------|
| C++ | `QBDI::VM vm;` |
| C | `VMInstanceRef vm; qbdi_initVM(&vm, NULL, NULL);` |
| Python | `vm = pyqbdi.VM()` |
| JavaScript | `var vm = new VM();` |

Sources: [docs/source/api_cpp.rst:12-16](). [docs/source/api_c.rst:23-32](). [docs/source/api_js.rst:18-25](). [docs/source/api_pyqbdi.rst:20-32]().

### State Management

QBDI provides access to the CPU state through two structures:

1. `GPRState` - General Purpose Registers
2. `FPRState` - Floating Point Registers

```mermaid
flowchart LR
    subgraph "VM State"
        GPR["GPRState\n(General Purpose Registers)"]
        FPR["FPRState\n(Floating Point Registers)"]
    end
    
    subgraph "Access Methods"
        GetGPR["getGPRState()"]
        SetGPR["setGPRState()"]
        GetFPR["getFPRState()"]
        SetFPR["setFPRState()"]
    end
    
    GetGPR --> GPR
    GPR --> SetGPR
    GetFPR --> FPR
    FPR --> SetFPR
```

Sources: [docs/source/api_cpp.rst:25-40](). [docs/source/api_c.rst:42-63](). [docs/source/api_js.rst:33-56](). [docs/source/api_pyqbdi.rst:33-48]().

### Instrumentation Range Management

Methods to define which code ranges should be instrumented:

| Function | Description |
|----------|-------------|
| `addInstrumentedRange` | Add specific address range to instrument |
| `addInstrumentedModule` | Add all executable code in a module |
| `addInstrumentedModuleFromAddr` | Add module containing a specific address |
| `instrumentAllExecutableMaps` | Instrument all executable memory regions |
| `removeInstrumentedRange` | Remove a previously added range |
| `removeAllInstrumentedRanges` | Clear all instrumentation ranges |

Sources: [docs/source/api_cpp.rst:42-68](). [docs/source/api_c.rst:65-99](). [docs/source/api_js.rst:58-83](). [docs/source/api_pyqbdi.rst:50-75]().

### Callback System

Callbacks are the primary mechanism for instrumenting code. QBDI provides several types of callbacks:

**QBDI Callback System**

```mermaid
flowchart TD
    subgraph "Callback Types"
        InstCallback["InstCallback"]
        VMCallback["VMCallback"]
        InstrRuleCallback["InstrRuleCallback"]
    end
    
    subgraph "InstCallback Registration"
        addCodeCB["addCodeCB()"]
        addCodeAddrCB["addCodeAddrCB()"]
        addCodeRangeCB["addCodeRangeCB()"]
        addMnemonicCB["addMnemonicCB()"]
        addMemAccessCB["addMemAccessCB()"]
        addMemAddrCB["addMemAddrCB()"]
        addMemRangeCB["addMemRangeCB()"]
    end
    
    subgraph "Other Callback Registration"
        addVMEventCB["addVMEventCB()"]
        addInstrRule["addInstrRule()"]
        addInstrRuleRange["addInstrRuleRange()"]
    end
    
    subgraph "Callback Positions"
        PREINST["InstPosition.PREINST"]
        POSTINST["InstPosition.POSTINST"]
    end
    
    addCodeCB --> InstCallback
    addCodeAddrCB --> InstCallback
    addCodeRangeCB --> InstCallback
    addMnemonicCB --> InstCallback
    addMemAccessCB --> InstCallback
    addMemAddrCB --> InstCallback
    addMemRangeCB --> InstCallback
    
    addVMEventCB --> VMCallback
    addInstrRule --> InstrRuleCallback
    addInstrRuleRange --> InstrRuleCallback
    
    InstCallback -.-> PREINST
    InstCallback -.-> POSTINST
```

Sources: [docs/source/api_cpp.rst:72-146](). [docs/source/api_c.rst:103-161](). [docs/source/api_js.rst:87-142](). [docs/source/api_pyqbdi.rst:80-126]().

### Instruction Analysis

QBDI provides facilities to analyze instructions:

```mermaid
flowchart LR
    subgraph "Analysis Types"
        INST["ANALYSIS_INSTRUCTION\n(Basic Information)"]
        DISASM["ANALYSIS_DISASSEMBLY\n(Instruction Text)"]
        OP["ANALYSIS_OPERANDS\n(Operand Details)"]
        SYM["ANALYSIS_SYMBOL\n(Symbol Information)"]
    end
    
    subgraph "Access Methods"
        getInst["getInstAnalysis()"]
        getCached["getCachedInstAnalysis()"]
        getJIT["getJITInstAnalysis()"]
    end
    
    getInst --> INST
    getInst --> DISASM
    getInst --> OP
    getInst --> SYM
    getCached --> INST
    getCached --> DISASM
    getCached --> OP
    getCached --> SYM
    getJIT --> INST
```

Sources: [docs/source/api_cpp.rst:165-176](). [docs/source/api_c.rst:186-199](). [docs/source/api_js.rst:173-184](). [docs/source/api_pyqbdi.rst:134-145]().

### Memory Access Tracking

QBDI can track memory accesses made by instructions:

```mermaid
flowchart TD
    subgraph "Memory Access Types"
        READ["MEMORY_READ"]
        WRITE["MEMORY_WRITE"]
    end
    
    subgraph "Tracking Methods"
        recordMem["recordMemoryAccess()"]
        getInstMem["getInstMemoryAccess()"]
        getBBMem["getBBMemoryAccess()"]
    end
    
    recordMem --> READ
    recordMem --> WRITE
    READ --> getInstMem
    WRITE --> getInstMem
    READ --> getBBMem
    WRITE --> getBBMem
```

Sources: [docs/source/api_cpp.rst:177-185](). [docs/source/api_c.rst:200-213](). [docs/source/api_js.rst:185-194](). [docs/source/api_pyqbdi.rst:147-155]().

## Language Binding Details

### C++ API

The C++ API is the primary and most feature-rich interface to QBDI. It provides a modern C++ interface with:

- Object-oriented design with the `VM` class
- Method chaining
- STL container integration
- Lambda support for callbacks

Example usage pattern:

```cpp
// Initialize VM
QBDI::VM vm;
QBDI::GPRState* state = vm.getGPRState();

// Set up instrumentation
vm.addInstrumentedModule("mymodule");

// Add a callback for all instructions
vm.addCodeCB(QBDI::PREINST, [](QBDI::VMInstanceRef vm, QBDI::GPRState* gprState, QBDI::FPRState* fprState) {
    const QBDI::InstAnalysis* analysis = vm->getInstAnalysis(QBDI::ANALYSIS_INSTRUCTION | QBDI::ANALYSIS_DISASSEMBLY);
    printf("Executing 0x%" PRIRWORD ": %s\n", analysis->address, analysis->disassembly);
    return QBDI::VMAction::CONTINUE;
});

// Run the code
vm.run(startAddress, stopAddress);
```

Sources: [docs/source/api_cpp.rst:1-520]().

### C API

The C API provides a procedural interface to the same functionality with explicit VM instance parameters:

```c
// Initialize VM
VMInstanceRef vm;
qbdi_initVM(&vm, NULL, NULL);
GPRState* state = qbdi_getGPRState(vm);

// Set up instrumentation
qbdi_addInstrumentedModule(vm, "mymodule");

// Add a callback for all instructions
qbdi_addCodeCB(vm, QBDI_PREINST, myCallback, userData, QBDI_PRIORITY_DEFAULT);

// Run the code
qbdi_run(vm, startAddress, stopAddress);
```

Sources: [docs/source/api_c.rst:1-576]().

### Python API (PyQBDI)

PyQBDI provides Python bindings with Pythonic interfaces:

```python
# Initialize VM
vm = pyqbdi.VM()
state = vm.getGPRState()

# Set up instrumentation
vm.addInstrumentedModule("mymodule")

# Add a callback for all instructions
def myCallback(vm, gpr, fpr, data):
    analysis = vm.getInstAnalysis(pyqbdi.ANALYSIS_INSTRUCTION | pyqbdi.ANALYSIS_DISASSEMBLY)
    print(f"Executing 0x{analysis.address:x}: {analysis.disassembly}")
    return pyqbdi.VMAction.CONTINUE

vm.addCodeCB(pyqbdi.PREINST, myCallback, None)

# Run the code
vm.run(startAddress, stopAddress)
```

Sources: [docs/source/api_pyqbdi.rst:1-386]().

### JavaScript API (Frida)

The JavaScript API via Frida provides similar functionality for mobile platforms:

```javascript
// Initialize VM
var vm = new VM();
var state = vm.getGPRState();

// Set up instrumentation
vm.addInstrumentedModule("mymodule");

// Add a callback for all instructions
var mycb = vm.newInstCallback(function(vm, gpr, fpr, data) {
    var analysis = vm.getInstAnalysis(AnalysisType.ANALYSIS_INSTRUCTION | AnalysisType.ANALYSIS_DISASSEMBLY);
    console.log("Executing " + analysis.address.toString(16) + ": " + analysis.disassembly);
    return VMAction.CONTINUE;
});
vm.addCodeCB(InstPosition.PREINST, mycb);

// Run the code
vm.run(startAddress, stopAddress);
```

Sources: [docs/source/api_js.rst:1-640]().

## VM Execution Methods

All API bindings provide methods to execute code under instrumentation:

| Method | Description |
|--------|-------------|
| `run` | Run from a start address until a stop address is reached |
| `call` | Call a function with arguments under instrumentation |
| `callA` | Call with arguments as an array |
| `callV` | Call with a variable argument list |
| `switchStackAndCall` | Call a function with a new stack |

Sources: [docs/source/api_cpp.rst:148-163](). [docs/source/api_c.rst:162-184](). [docs/source/api_js.rst:162-172](). [docs/source/api_pyqbdi.rst:127-133]().

## Callback Contexts

QBDI callbacks are executed in one of two contexts:

```mermaid
flowchart LR
    subgraph "Callback Contexts"
        PREINST["PREINST\n(Before Instruction)"]
        POSTINST["POSTINST\n(After Instruction)"]
    end
    
    subgraph "VM Execution"
        EXEC["Instruction\nExecution"]
    end
    
    PREINST --> EXEC --> POSTINST
```

Sources: [docs/source/api_cpp.rst:320-325](). [docs/source/api_c.rst:354-361]().

## API Options and Configuration

All APIs provide access to configuration options:

| Option | Description |
|--------|-------------|
| `NO_OPT` | Default value with no optimizations |
| `OPT_DISABLE_FPR` | Disable floating-point register operations |
| `OPT_DISABLE_OPTIONAL_FPR` | Disable FPR context switch optimization |
| `OPT_DISABLE_MEMORY_ACCESS_VALUE` | Don't load memory access values |
| `OPT_DISABLE_ERRNO_BACKUP` | Don't save and restore errno |
| `OPT_ATT_SYNTAX` | Use AT&T syntax for disassembly (x86/x86_64) |
| `OPT_ENABLE_FS_GS` | Enable FS/GS segment backup/restore (x86_64) |

Architecture-specific options also exist for ARM, AArch64, and X86/X86_64.

Sources: [docs/source/api_cpp.rst:404-483](). [docs/source/api_c.rst:467-546](). [docs/source/api_js.rst:592-601]().

## Cross-Platform Support

The QBDI API is designed to work across multiple architectures and platforms:

```mermaid
flowchart TD
    subgraph "Common API Interface"
        API["QBDI API"]
    end
    
    subgraph "Architectures"
        X86["X86"]
        X86_64["X86_64"]
        ARM["ARM"]
        AARCH64["AArch64"]
    end
    
    subgraph "Platforms"
        LINUX["Linux"]
        WINDOWS["Windows"]
        MACOS["macOS"]
        ANDROID["Android"]
        IOS["iOS"]
    end
    
    API --> X86
    API --> X86_64
    API --> ARM
    API --> AARCH64
    
    X86 -.-> LINUX
    X86 -.-> WINDOWS
    X86 -.-> MACOS
    
    X86_64 -.-> LINUX
    X86_64 -.-> WINDOWS
    X86_64 -.-> MACOS
    
    ARM -.-> LINUX
    ARM -.-> ANDROID
    
    AARCH64 -.-> LINUX
    AARCH64 -.-> ANDROID
    AARCH64 -.-> IOS
```

Sources: [docs/source/api_cpp.rst:204-242](). [docs/source/api_c.rst:236-276]().

## Register State Structure

The structure of `GPRState` and `FPRState` varies by architecture, but each API provides similar access methods. For example, on X86_64:

```mermaid
classDiagram
    class GPRState {
        +rax
        +rbx
        +rcx
        +rdx
        +rsi
        +rdi
        +r8-r15
        +rbp
        +rsp
        +rip
        +eflags
        +fs_base
        +gs_base
    }
    
    class FPRState {
        +ymm0-ymm15
        +stmm0-stmm7
        +fctrl
        +fstat
    }
```

Sources: [docs/source/api_cpp.rst:203-295](). [docs/source/api_c.rst:234-331](). [docs/source/api_js.rst:208-220](). [docs/source/api_pyqbdi.rst:171-186]().

## Memory Management Utilities

All APIs provide memory management utilities for stack allocation and manipulation:

| Function | Description |
|----------|-------------|
| `alignedAlloc` | Allocate aligned memory |
| `alignedFree` | Free aligned memory |
| `allocateVirtualStack` | Allocate a stack for instrumentation |
| `simulateCall` | Simulate a call on a virtual stack |

Sources: [docs/source/api_cpp.rst:372-386](). [docs/source/api_c.rst:421-441](). [docs/source/api_js.rst:144-171](). [docs/source/api_pyqbdi.rst:296-306]().

## Conclusion

The QBDI API provides a consistent instrumentation interface across multiple languages and platforms. The C++ API forms the foundation, with C, Python, and JavaScript bindings providing the same functionality with language-appropriate idioms. This design allows developers to use QBDI in a variety of contexts while maintaining a familiar conceptual model.

For detailed information on each API, refer to the specific language binding documentation:
- [C++ API](#3.1)
- [C API](#3.2)
- [Python API (PyQBDI)](#3.3)
- [Frida JavaScript API](#3.4)

---

