<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/drmemory · page 5 Standalone Tools · fetched 2026-11-16 -->

# Standalone Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [drltrace/CMakeLists.txt](drltrace/CMakeLists.txt)
- [drltrace/drltrace.cpp](drltrace/drltrace.cpp)
- [drltrace/drltrace.dox](drltrace/drltrace.dox)
- [drltrace/drltrace.h](drltrace/drltrace.h)
- [drltrace/drltrace_frontend.cpp](drltrace/drltrace_frontend.cpp)
- [drltrace/drltrace_libcalls.cpp](drltrace/drltrace_libcalls.cpp)
- [drltrace/drltrace_options.cpp](drltrace/drltrace_options.cpp)
- [drltrace/drltrace_options.h](drltrace/drltrace_options.h)
- [drmemory/docs/tools.dox](drmemory/docs/tools.dox)
- [drstrace/CMakeLists.txt](drstrace/CMakeLists.txt)
- [drstrace/drstrace.c](drstrace/drstrace.c)
- [drstrace/drstrace_frontend.c](drstrace/drstrace_frontend.c)
- [drstrace/drstrace_unit_tests.c](drstrace/drstrace_unit_tests.c)

</details>



## Purpose and Scope

This document covers the standalone tools included in the Dr. Memory package that provide specialized tracing and analysis capabilities beyond the core memory debugging functionality. These tools are built on the Dr. Memory Framework (DRMF) and leverage DynamoRIO's dynamic binary instrumentation platform to provide targeted monitoring of application behavior.

The standalone tools include:
- **drltrace** - Library call tracer that records calls to exported library functions ([5.1](#5.1))
- **drstrace** - System call tracer that monitors system calls on Windows ([5.2](#5.2))

For information about the core Dr. Memory memory debugger, see [Dr. Memory Overview](#1). For details about the underlying framework components, see [Extensions and Framework](#4).

## Architecture Overview

The standalone tools follow a consistent architectural pattern built on the Dr. Memory Framework, as shown below:

### Tool Architecture

```mermaid
graph TB
    subgraph "User Interface"
        drltrace_exe["drltrace.exe<br/>Frontend Process"]
        drstrace_exe["drstrace.exe<br/>Frontend Process"]
    end
    
    subgraph "DynamoRIO Client Libraries"
        drltracelib["drltracelib.dll/so<br/>Library Call Instrumentation"]
        drstracelib["drstracelib.dll<br/>System Call Instrumentation"]
    end
    
    subgraph "DRMF Extensions"
        drsyscall_ext["drmf_drsyscall_static<br/>System Call Framework"]
        drwrap_ext["drwrap_static<br/>Function Wrapping"]
        drmgr_ext["drmgr_static<br/>Manager Framework"]
        drx_ext["drx_static<br/>Utility Extensions"]
    end
    
    subgraph "DynamoRIO Platform"
        dynamorio["dynamorio.dll<br/>Dynamic Binary Instrumentation"]
    end
    
    subgraph "Target Application"
        target_app["Application Process<br/>Under Analysis"]
    end
    
    drltrace_exe --> drltracelib
    drstrace_exe --> drstracelib
    
    drltracelib --> drwrap_ext
    drltracelib --> drsyscall_ext
    drltracelib --> drmgr_ext
    drltracelib --> drx_ext
    
    drstracelib --> drsyscall_ext
    drstracelib --> drmgr_ext
    drstracelib --> drx_ext
    
    drwrap_ext --> dynamorio
    drsyscall_ext --> dynamorio
    drmgr_ext --> dynamorio
    drx_ext --> dynamorio
    
    dynamorio --> target_app
```

Sources: [drstrace/CMakeLists.txt:25-73](), [drltrace/CMakeLists.txt:66-73](), [drstrace/drstrace_frontend.c:1-25](), [drltrace/drltrace_frontend.cpp:1-35]()

### Common Frontend Pattern

Both tools implement a consistent frontend/backend pattern where a standalone executable handles process creation and DynamoRIO configuration, while a separate client library performs the actual instrumentation:

```mermaid
graph LR
    subgraph "Frontend Process"
        frontend_main["main() function"]
        arg_parser["Command Line Parser"]
        dr_config["DR Configuration"]
        process_inject["Process Injection"]
    end
    
    subgraph "Target Process"
        dr_runtime["DynamoRIO Runtime"]
        client_lib["Tool Client Library"]
        app_code["Application Code"]
    end
    
    frontend_main --> arg_parser
    arg_parser --> dr_config
    dr_config --> process_inject
    process_inject --> dr_runtime
    dr_runtime --> client_lib
    client_lib --> app_code
```

Sources: [drstrace/drstrace_frontend.c:236-770](), [drltrace/drltrace_frontend.cpp:269-519]()

## Build System Integration

The tools are integrated into the overall Dr. Memory build system through individual CMakeLists.txt files that define both the frontend executable and client library targets:

### Build Configuration Structure

| Component | drstrace | drltrace |
|-----------|----------|----------|
| Frontend Executable | `drstrace.exe` | `drltrace.exe` |
| Client Library | `drstracelib.dll` | `drltracelib.dll/so` |
| Main Source | [drstrace/drstrace.c]() | [drltrace/drltrace.cpp]() |
| Frontend Source | [drstrace/drstrace_frontend.c]() | [drltrace/drltrace_frontend.cpp]() |
| Options | Command-line parsing | [drltrace/drltrace_options.cpp]() |
| Configuration | Hardcoded | [drltrace/drltrace_libcalls.cpp]() |

### Dependency Management

```mermaid
graph TB
    subgraph "Build Targets"
        drstrace_target["drstrace executable"]
        drstracelib_target["drstracelib shared library"]
        drltrace_target["drltrace executable"] 
        drltracelib_target["drltracelib shared library"]
    end
    
    subgraph "DRMF Dependencies"
        drmf_drsyscall["drmf_drsyscall_static"]
        drmgr_static["drmgr_static"]
        drx_static["drx_static"]
        drwrap_static["drwrap_static"]
        drsyms_static["drsyms_static"]
    end
    
    subgraph "DR Dependencies"
        drinjectlib["drinjectlib"]
        drconfiglib["drconfiglib"]
        drfrontendlib["drfrontendlib"]
    end
    
    drstrace_target --> drinjectlib
    drstrace_target --> drconfiglib
    drstrace_target --> drfrontendlib
    drstrace_target --> drmf_drsyscall
    
    drstracelib_target --> drmf_drsyscall
    drstracelib_target --> drmgr_static
    drstracelib_target --> drx_static
    drstracelib_target --> drsyms_static
    
    drltrace_target --> drinjectlib
    drltrace_target --> drconfiglib
    drltrace_target --> drfrontendlib
    drltrace_target --> drmf_drsyscall
    
    drltracelib_target --> drmgr_static
    drltracelib_target --> drwrap_static
    drltracelib_target --> drx_static
    drltracelib_target --> drmf_drsyscall
```

Sources: [drstrace/CMakeLists.txt:42-73](), [drstrace/CMakeLists.txt:141-143](), [drltrace/CMakeLists.txt:50-73](), [drltrace/CMakeLists.txt:119-124]()

## Runtime Operation

### Instrumentation Flow

Both tools follow a similar runtime pattern for instrumenting target applications:

```mermaid
sequenceDiagram
    participant Frontend as "Frontend Process"
    participant DR as "DynamoRIO"
    participant Client as "Client Library" 
    participant Target as "Target App"
    
    Frontend->>DR: dr_inject_process_create()
    Frontend->>DR: dr_register_process()
    Frontend->>DR: dr_register_client()
    Frontend->>DR: dr_inject_process_run()
    
    DR->>Client: dr_init()
    Client->>DR: Register event callbacks
    
    Target->>DR: Execute instruction
    DR->>Client: Event callback
    Client->>Client: Log/trace operation
    
    Target->>DR: Function call
    DR->>Client: Wrapper callback
    Client->>Client: Record call details
```

Sources: [drstrace/drstrace_frontend.c:670-740](), [drltrace/drltrace_frontend.cpp:471-512](), [drstrace/drstrace.c:658-722](), [drltrace/drltrace.cpp:450-480]()

### Key Differences

While both tools share the same basic architecture, they target different aspects of application behavior:

| Aspect | drstrace | drltrace |
|--------|----------|----------|
| **Target** | System calls | Library function calls |
| **Platform** | Windows-focused | Cross-platform |
| **Instrumentation** | drsyscall events | drwrap function wrapping |
| **Configuration** | Built-in syscall knowledge | External config files |
| **Symbol Support** | Windows PDB symbols | Multiple symbol formats |

### Output Generation

Both tools generate detailed trace output with different focus areas:

- **drstrace** produces system call traces with argument details, return values, and success/failure status
- **drltrace** produces library call traces with function arguments, return addresses, and configurable detail levels

Sources: [drstrace/drstrace.c:511-567](), [drltrace/drltrace.cpp:237-312]()

The tools provide valuable debugging and analysis capabilities by leveraging the robust instrumentation foundation provided by the Dr. Memory Framework and DynamoRIO platform.

---

