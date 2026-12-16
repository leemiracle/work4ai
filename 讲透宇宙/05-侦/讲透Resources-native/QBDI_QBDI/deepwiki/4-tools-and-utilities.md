<!-- source: DeepWiki mcp.deepwiki.com · repo QBDI/QBDI · page 4 Tools and Utilities · fetched 2026-11-16 -->

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/llvm/rename_object.py](cmake/llvm/rename_object.py)
- [templates/qbdi_preload_template/qbdi_preload_template.c](templates/qbdi_preload_template/qbdi_preload_template.c)
- [templates/qbdi_template/qbdi_template.c](templates/qbdi_template/qbdi_template.c)
- [tools/QBDIPreload/CMakeLists.txt](tools/QBDIPreload/CMakeLists.txt)
- [tools/QBDIPreload/include/QBDIPreload.h](tools/QBDIPreload/include/QBDIPreload.h)
- [tools/QBDIPreload/src/darwin_preload.c](tools/QBDIPreload/src/darwin_preload.c)
- [tools/QBDIPreload/src/linux_preload.c](tools/QBDIPreload/src/linux_preload.c)
- [tools/validator/CMakeLists.txt](tools/validator/CMakeLists.txt)

</details>



This document provides an overview of the tools and utilities provided with QBDI for dynamic binary instrumentation. These tools facilitate process injection, validation, and development workflows across different platforms.

For detailed information about specific tools, see [QBDIPreload](#4.1), [PyQBDI Preload](#4.2), and [Validator](#4.3). For information about building these tools, see [Build System](#5).

## QBDIPreload System

The QBDIPreload system provides early process injection capabilities for instrumenting applications from startup. It uses platform-specific mechanisms to hook into process initialization and redirect execution to instrumented code.

### QBDIPreload Callback Flow

```mermaid
graph TB
    subgraph "Process Startup"
        ProcessStart["Process Start"]
        LibcStart["__libc_start_main()"]
        DyldInit["DYLD_INSERT_LIBRARIES"]
    end
    
    subgraph "QBDIPreload Callbacks"
        OnStart["qbdipreload_on_start()"]
        OnPremain["qbdipreload_on_premain()"]
        OnMain["qbdipreload_on_main()"]
        OnRun["qbdipreload_on_run()"]
        OnExit["qbdipreload_on_exit()"]
    end
    
    subgraph "Internal Functions"
        HookMain["qbdipreload_hook_main()"]
        SetBreakpoint["setEntryBreakpoint()"]
        CatchEntry["catchEntrypoint()"]
        RedirectExec["redirectExec()"]
    end
    
    subgraph "QBDI Integration"
        InitVM["qbdi_initVM()"]
        AddCallbacks["qbdi_addCodeCB()"]
        RunVM["qbdi_run()"]
    end
    
    ProcessStart --> LibcStart
    ProcessStart --> DyldInit
    LibcStart --> OnStart
    DyldInit --> OnStart
    OnStart --> HookMain
    HookMain --> SetBreakpoint
    SetBreakpoint --> RedirectExec
    RedirectExec --> OnPremain
    OnPremain --> CatchEntry
    CatchEntry --> OnMain
    OnMain --> OnRun
    OnRun --> InitVM
    InitVM --> AddCallbacks
    AddCallbacks --> RunVM
    RunVM --> OnExit
```

Sources: [tools/QBDIPreload/include/QBDIPreload.h:124-158](), [tools/QBDIPreload/src/linux_preload.c:108-138](), [tools/QBDIPreload/src/darwin_preload.c:329-375]()

### Platform-Specific Implementation

QBDIPreload uses different mechanisms for process injection depending on the target platform:

| Platform | Mechanism | Key Components |
|----------|-----------|----------------|
| Linux | `LD_PRELOAD` | `__libc_start_main` interception, signal handling |
| macOS | `DYLD_INSERT_LIBRARIES` | Mach exception handling, `DYLD_INTERPOSE` |
| Windows | DLL injection | `DllMain` constructor |

The core callback interface remains consistent across platforms, with platform-specific implementations handling the underlying injection mechanisms.

Sources: [tools/QBDIPreload/src/linux_preload.c:207-231](), [tools/QBDIPreload/src/darwin_preload.c:481-494]()

## Validator System

The Validator provides a comparison framework that runs the same code both natively and under QBDI instrumentation to verify correctness. It uses a multi-process architecture with pipes for communication between the instrumented and native execution contexts.

### Validator Architecture

```mermaid
graph TB
    subgraph "Validator Components"
        ValidatorLib["validator (shared library)"]
        MasterProcess["master.cpp"]
        InstrumentedProcess["instrumented.cpp"]
        ValidatorEngine["validatorengine.cpp"]
        PipesComm["pipes.cpp"]
    end
    
    subgraph "Platform Support"
        LinuxValidator["linux_validator.cpp"]
        LinuxProcess["linux_process.cpp"]
        DarwinValidator["darwin_validator.cpp"]
        DarwinProcess["darwin_process.cpp"]
    end
    
    subgraph "Architecture Support"
        X86Validator["X86/validator_X86.cpp"]
        X86_64Validator["X86_64/validator_X86_64.cpp"]
        ARMValidator["ARM/validator_ARM.cpp"]
        AArch64Validator["AARCH64/validator_AARCH64.cpp"]
    end
    
    subgraph "Dependencies"
        QBDIPreloadDep["QBDIPreload"]
        QBDIStatic["QBDI_static"]
        SpdlogDep["spdlog"]
    end
    
    ValidatorLib --> MasterProcess
    ValidatorLib --> InstrumentedProcess
    ValidatorLib --> ValidatorEngine
    ValidatorLib --> PipesComm
    
    ValidatorLib --> LinuxValidator
    ValidatorLib --> DarwinValidator
    LinuxValidator --> LinuxProcess
    DarwinValidator --> DarwinProcess
    
    ValidatorLib --> X86Validator
    ValidatorLib --> X86_64Validator
    ValidatorLib --> ARMValidator
    ValidatorLib --> AArch64Validator
    
    ValidatorLib --> QBDIPreloadDep
    ValidatorLib --> QBDIStatic
    ValidatorLib --> SpdlogDep
```

Sources: [tools/validator/CMakeLists.txt:1-45]()

## Code Templates

QBDI provides template projects that demonstrate proper usage patterns and serve as starting points for instrumentation projects.

### QBDI Template

The basic QBDI template ([templates/qbdi_template/qbdi_template.c]()) demonstrates:
- VM initialization with `qbdi_initVM()`
- Virtual stack allocation with `qbdi_allocateVirtualStack()`
- Callback registration with `qbdi_addCodeRangeCB()`
- Module instrumentation with `qbdi_addInstrumentedModuleFromAddr()`
- Function execution with `qbdi_call()`

### QBDIPreload Template

The QBDIPreload template ([templates/qbdi_preload_template/qbdi_preload_template.c]()) shows:
- Required callback implementations
- `QBDIPRELOAD_INIT` macro usage
- Instruction analysis with `qbdi_getInstAnalysis()`
- Callback registration patterns
- Return code handling

Sources: [templates/qbdi_template/qbdi_template.c:1-62](), [templates/qbdi_preload_template/qbdi_preload_template.c:1-43]()

## Build Utilities

### Object Renaming Script

The `rename_object.py` script provides functionality for modifying static libraries, particularly for handling universal binaries on macOS. Key capabilities include:

- Universal binary manipulation with `lipo`
- Object file extraction and archiving
- Symbol renaming for conflict resolution
- Multi-architecture support

The script is used during the LLVM integration build process to resolve symbol conflicts when linking multiple versions of LLVM objects.

Sources: [cmake/llvm/rename_object.py:1-167]()

## Integration Patterns

### Callback Return Codes

All QBDIPreload callbacks use a consistent return code system:

| Code | Constant | Meaning |
|------|----------|---------|
| 0 | `QBDIPRELOAD_NO_ERROR` | Operation completed successfully |
| 1 | `QBDIPRELOAD_NOT_HANDLED` | Step not handled, use default behavior |
| 2 | `QBDIPRELOAD_ERR_STARTUP_FAILED` | Error in startup process |

### Context Conversion

Platform-specific context structures are converted to QBDI states using:
- `qbdipreload_threadCtxToGPRState()` for general-purpose registers
- `qbdipreload_floatCtxToFPRState()` for floating-point registers

These functions abstract platform differences in register state representation.

Sources: [tools/QBDIPreload/include/QBDIPreload.h:32-37](), [tools/QBDIPreload/include/QBDIPreload.h:84-94]()

---

