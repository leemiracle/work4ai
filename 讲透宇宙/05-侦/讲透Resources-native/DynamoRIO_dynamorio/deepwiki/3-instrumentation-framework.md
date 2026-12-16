<!-- source: DeepWiki mcp.deepwiki.com · repo DynamoRIO/dynamorio · page 3 Instrumentation Framework · fetched 2026-11-16 -->

# Instrumentation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/arch/aarch64/emit_utils.c](core/arch/aarch64/emit_utils.c)
- [core/arch/aarchxx/mangle.c](core/arch/aarchxx/mangle.c)
- [core/arch/arch.c](core/arch/arch.c)
- [core/arch/arch.h](core/arch/arch.h)
- [core/arch/arch_exports.h](core/arch/arch_exports.h)
- [core/arch/arm/emit_utils.c](core/arch/arm/emit_utils.c)
- [core/arch/emit_utils_shared.c](core/arch/emit_utils_shared.c)
- [core/arch/interp.c](core/arch/interp.c)
- [core/arch/mangle_shared.c](core/arch/mangle_shared.c)
- [core/arch/x86/emit_utils.c](core/arch/x86/emit_utils.c)
- [core/arch/x86/mangle.c](core/arch/x86/mangle.c)
- [core/lib/instrument.c](core/lib/instrument.c)
- [core/lib/instrument.h](core/lib/instrument.h)
- [core/translate.c](core/translate.c)
- [ext/drmgr/drmgr.c](ext/drmgr/drmgr.c)
- [ext/drmgr/drmgr.dox](ext/drmgr/drmgr.dox)
- [ext/drmgr/drmgr.h](ext/drmgr/drmgr.h)
- [ext/drutil/drutil.c](ext/drutil/drutil.c)
- [ext/drutil/drutil.h](ext/drutil/drutil.h)
- [suite/tests/client-interface/drmgr-test.c](suite/tests/client-interface/drmgr-test.c)
- [suite/tests/client-interface/drmgr-test.dll.c](suite/tests/client-interface/drmgr-test.dll.c)
- [suite/tests/client-interface/drmgr-test.templatex](suite/tests/client-interface/drmgr-test.templatex)
- [suite/tests/client-interface/drutil-test.dll.c](suite/tests/client-interface/drutil-test.dll.c)

</details>



The DynamoRIO Instrumentation Framework provides the core infrastructure that enables dynamic binary instrumentation (DBI). It serves as the intermediary layer connecting DynamoRIO's core runtime with client tools (clients). The framework offers a rich, event-driven API allowing clients to observe, analyze, and transform application code as it executes. Additionally, it encapsulates architecture-specific components that abstract instruction representation, decoding, encoding, and code mangling for different ISAs.

---

## Framework Architecture Overview

The instrumentation framework is structured into two main parts:

- **Client API and Event Management**: This side handles client registration for events, manages invocation of callbacks, and supports instrumentation insertion.
- **Architecture-Specific Components**: This part deals with ISA-specific instruction abstractions, decoding, encoding, and code mangling needed for transparent binary instrumentation.

```mermaid
graph TB
    subgraph "Client Tools"
        DRCACHESIM["drcachesim<br/>(Memory Trace Simulator)"]
        DRCOV["drcov<br/>(Code Coverage)"]
        CUSTOM["Custom Client Tools"]
    end
    
    subgraph "Instrumentation Framework"
        CLIENT_API["Client API<br/>dr_register_*_event()<br/>dr_insert_*()"]
        EVENT_MGR["Event Management<br/>callback_list_t<br/>call_all()"]
        CLEAN_CALL["Clean Call Mechanism<br/>prepare_for_clean_call()<br/>cleanup_after_clean_call()"]
        
        CLIENT_API --> EVENT_MGR
        CLIENT_API --> CLEAN_CALL
    end
    
    subgraph "Architecture Abstraction"
        IR["IR Layer<br/>instr_t<br/>opnd_t"]
        DECODE["Decode/Encode<br/>per-ISA"]
        MANGLE["Code Mangling<br/>mangle.c"]
        
        IR --> DECODE
        IR --> MANGLE
    end
    
    subgraph "DynamoRIO Core Runtime"
        DISPATCH["Execution Dispatch<br/>d_r_dispatch"]
        CODECACHE["Code Cache<br/>Fragment Management"]
    end
    
    DRCACHESIM --> CLIENT_API
    DRCOV --> CLIENT_API
    CUSTOM --> CLIENT_API
    
    EVENT_MGR --> DISPATCH
    CLEAN_CALL --> MANGLE
    MANGLE --> CODECACHE
    DECODE --> CODECACHE
    DISPATCH --> CODECACHE
```

*Diagram: Instrumentation Framework Architecture*

This layered architecture abstracts the complexity of runtime code transformation, providing a uniform interface for clients while supporting multiple architectures efficiently.

Sources:  
- [core/lib/instrument.c:125-191]()  
- [core/arch/arch_exports.h:45-80]()  

---

## Client API and Event Model (see page 3.1)

The Client API implements an event-driven model, where clients register to be notified of specific runtime events, such as basic block (BB) creation, trace formation, thread lifecycle changes, and system calls.

Clients implement a `dr_client_main()` entrypoint which DynamoRIO calls upon client library load. During this initialization, clients register event callbacks using functions like `dr_register_bb_event()`, `dr_register_trace_event()`, and many others.

Clients receive callback events with detailed application state captured in data structures such as `instrlist_t` (instruction lists) and are given opportunities to insert or modify instrumentation code.

### Event Registration

```mermaid
flowchart TD
    subgraph "Client Initialization"
        Start["DynamoRIO Starts"] --> LoadClient["Load Client Library"]
        LoadClient --> |"Call dr_client_main"| ClientInit["Client Initialization"]
        ClientInit --> RegisterBB["dr_register_bb_event()"]
        ClientInit --> RegisterTrace["dr_register_trace_event()"]
        ClientInit --> RegisterThread["dr_register_thread_init_event()"]
        ClientInit --> RegisterModule["dr_register_module_load_event()"]
        ClientInit --> RegisterSyscall["dr_register_pre_syscall_event()"]
    end
```

*Diagram: Client Event Registration Process*

Callbacks are stored internally in lists and invoked in reverse order of registration, so callbacks registered first have higher priority.

### Callback Execution Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant DR as "DynamoRIO Core"
    participant EventMgr as "Event Manager<br/>instrument.c"
    participant Client as "Client Callback"
    
    App->>DR: Execute application code
    DR->>DR: Translate code to basic block
    DR->>EventMgr: Trigger basic block event
    EventMgr->>Client: invoke all bb_event callbacks (call_all)
    Client->>Client: Analyze/transform instrlist_t
    Client-->>EventMgr: Return DR_EMIT_DEFAULT or DR_EMIT_STORE_TRANSLATIONS
    EventMgr-->>DR: Provide modified instrlist_t
    DR->>DR: Encode modified code into code cache
    DR->>App: Execute instrumented code
```

*Diagram: Client Event Callback Flow*

### Key Event Types

| Event Category | Major Events | Description |
|----------------|--------------|-------------|
| Code Transformation | `dr_register_bb_event()`, `dr_register_trace_event()`, `dr_register_delete_event()` | Transform code on translation |
| Process Lifecycle | `dr_client_main()`, `dr_register_exit_event()`, `dr_register_post_attach_event()` | Manage process init/exit and attach/detach |
| Thread Lifecycle | `dr_register_thread_init_event()`, `dr_register_thread_exit_event()` | Notify of thread creation/termination |
| Module Events | `dr_register_module_load_event()`, `dr_register_module_unload_event()` | Track dynamic library loads/unloads |
| System Call Events | `dr_register_pre_syscall_event()`, `dr_register_post_syscall_event()`, `dr_register_filter_syscall_event()` | Intercept system calls |
| Exception Handling | `dr_register_exception_event()`, `dr_register_signal_event()` | Handle signals and exceptions |

For detailed API and callback semantics see child page **3.1 Client API and Event Model**.

Sources:  
- [core/lib/instrument.c:199-304]()  
- [core/lib/instrument.c:440-533]()  

---

## Architecture-Specific Components (see page 3.2)

DynamoRIO supports multiple ISAs through architecture-specific components providing instruction abstraction, decoding, encoding, and code mangling. These components ensure transparent runtime translation and instrumentation regardless of the hardware.

### Instruction Representation (IR)

At the core of the abstraction lies the architecture-independent IR, consisting primarily of:

- `instr_t`: Represents a single instruction, including opcode, operands, and ancillary data.
- `opnd_t`: Encapsulates instruction operands (registers, immediates, memory references).
- `INSTR_CREATE_*` macros: High-level macros simplify the creation of new instructions.

This IR layer is the foundation upon which all architecture-specific decode and encode operations are built.

```mermaid
graph LR
    subgraph "IR Layer"
        INSTR["instr_t<br/>(Instruction)"]
        OPND["opnd_t<br/>(Operands)"]
        INSTR_CREATE["INSTR_CREATE_* Macros"]
        
        INSTR_CREATE --> INSTR
        INSTR --> OPND
    end
    
    subgraph "ISA-Specific Components"
        X86_DEC["x86/decode.c"]
        ARM_DEC["arm/decode.c"]
        A64_CODEC["aarch64/codec.c"]
        
        X86_DEC --> INSTR
        ARM_DEC --> INSTR
        A64_CODEC --> INSTR
    end
    
    subgraph "Client Usage"
        CLIENT["Client Code"] --> INSTR_CREATE
        CLIENT --> INSTR
    end
```

*Diagram: Instruction Representation Architecture*

See child page **3.2.1 Instruction Representation (IR)** for details on `instr_t`, `opnd_t`, and the common IR interface.

Sources:  
- [core/arch/arch_exports.h:45-51]()  
- [core/arch/instr.h]() (not fully listed here)  

### Per-Architecture Support

DynamoRIO currently supports the following architectures with associated components:

| Architecture | Decoding | Mangling | Key Files |
|--------------|----------|----------|-----------|
| **x86/x64** | Table-driven decoder ([core/arch/x86/decode.c]()) | Instruction rewriting; indirect branch mangling ([core/arch/x86/mangle.c]()) | [core/arch/x86/decode.c](), [core/arch/x86/mangle.c]() |
| **ARM (A32/T32)** | Generated tables via Perl scripts ([core/arch/arm/decode.c]()) | IT block handling, exclusive load/store mangling ([core/arch/arm/mangle.c]()) | [core/arch/arm/decode.c](), [core/arch/arm/mangle.c]() |
| **AArch64 (A64)** | Codec generated from Python scripts ([core/arch/aarch64/codec.c]()) | SVE support, exclusive instructions ([core/arch/aarch64/mangle.c]()) | [core/arch/aarch64/codec.c](), [core/arch/aarch64/mangle.c]() |
| **RISC-V** | Generated decoder | LR/SC handling | [core/arch/riscv64/]() |

See child pages **3.2.2 ARM and Thumb Instruction Handling** and **3.2.3 AArch64 Instruction Handling** for in-depth discussion.

Sources:  
- [core/arch/x86/mangle.c:1-50]()  
- [core/arch/aarchxx/mangle.c:1-65]()  
- [core/arch/arch_exports.h:150-258]()  

### Code Mangling and Clean Calls

To maintain correct application semantics during instrumentation, DynamoRIO applies code mangling — transformations to original code such as fixing PC-relative addresses, handling indirect branches, and managing stack state.

The clean call mechanism allows clients to safely call C functions from instrumented code, preserving application state.

```mermaid
graph TD
    subgraph "Code Mangling Pipeline"
        DECODE["Decode<br/>Application Instructions"]
        MANGLE["Code Mangling<br/>(mangle.c)"]
        INSERT["Client Instrumentation"]
        ENCODE["Encode to Code Cache"]
        
        DECODE --> MANGLE
        MANGLE --> INSERT
        INSERT --> ENCODE
    end
    
    subgraph "Mangling Operations"
        PC_REL["PC-relative Fixup"]
        INDIRECT["Indirect Branch Instrumentation"]
        STACK["Stack and Register Adjustments"]
        ISA_SPEC["ISA-specific Transforms"]
        
        MANGLE --> PC_REL
        MANGLE --> INDIRECT
        MANGLE --> STACK
        MANGLE --> ISA_SPEC
    end
    
    subgraph "Clean Calls"
        PREP["prepare_for_clean_call()"]
        CLIENT_CALL["Client Function"]
        CLEANUP["cleanup_after_clean_call()"]
        
        INSERT --> PREP
        PREP --> CLIENT_CALL
        CLIENT_CALL --> CLEANUP
    end
```

*Diagram: Code Mangling and Clean Call Pipeline*

**Clean Call State Preservation** is carefully implemented to save and restore registers, flags, and stack pointers in architecture-appropriate order, for example in `prepare_for_clean_call()` and `cleanup_after_clean_call()` found in [core/arch/mangle_shared.c](), which also handles SIMD register preservation and alignment concerns.

See child page **3.2.4 Code Mangling and Clean Calls** for details.

Sources:  
- [core/arch/mangle_shared.c:59-130]()  
- [core/arch/mangle_shared.c:191-386]()  
- [core/arch/emit_utils_shared.c:50-170]()  

---

## Summary for Clients and Developers

- Clients implement `dr_client_main()` as their entrypoint.
- At initialization, clients register event callbacks using `dr_register_*_event()` APIs.
- Instrumentation is inserted during callbacks on basic blocks, traces, system calls, etc.
- The IR layer (`instr_t`, `opnd_t`) is used for instruction manipulation.
- Architecture-specific components automatically handle decoding, encoding, and mangling complexities.
- The clean call mechanism enables safe calls to client code via preserved application state.
- Thread safety and synchronization are maintained internally by the framework when registering and calling callbacks.

This page serves as a top-level overview of the Instrumentation Framework. For details on the client API and event model, refer to page 3.1. For architecture-specific instruction and mangling details, see page 3.2 and its child pages.

---

## Key Implementation Files

| Component | Filename | Description |
|-----------|----------|-------------|
| Client API and Event Model | core/lib/instrument.c | Event registration, callback management, clean call APIs |
| Instruction Abstractions | core/arch/instr.h, core/arch/opnd.h | IR layer: `instr_t`, `opnd_t` |
| x86/x64 Architecture | core/arch/x86/decode.c, mangle.c | Instruction decoding and mangling |
| ARM Architecture | core/arch/arm/decode.c, mangle.c | ARM-specific decoding and instrumentation |
| AArch64 Architecture | core/arch/aarch64/codec.c, mangle.c | AArch64 decoding and mangling |
| Clean Call Implementation | core/arch/mangle_shared.c | Common clean call stack and register save/restore |
| Instruction Emit Utilities | core/arch/emit_utils_shared.c, core/arch/*/emit_utils.c | Exit stubs, linking, and instrumentation utilities |

Sources:  
- [core/lib/instrument.c:1-100]()  
- [core/arch/arch_exports.h:1-80]()  
- [core/arch/arch.c:1-150]()  
- [core/arch/mangle_shared.c:1-130]()  
- [core/arch/emit_utils_shared.c:30-190]()  

---

# References to Child Pages

- **3.1 Client API and Event Model** — Complete documentation of client initialization, event registration APIs, basic block and trace events, callback ordering, and client_main semantics.

- **3.2 Architecture-Specific Components** — Detailed overview of architecture abstraction layers, instruction representation, per-ISA decode/mangle/emit handling, and clean call mechanisms.  
  - 3.2.1 Instruction Representation (instr_t, opnd_t and macros)  
  - 3.2.2 ARM and Thumb Instruction Handling  
  - 3.2.3 AArch64 Instruction Handling  
  - 3.2.4 Code Mangling and Clean Calls  

For full technical details on client usage and architecture internals, refer to these pages.

---

This high-level description bridges the "Natural Language Space" of concepts like "Instrumentation Events" and "Architecture Abstraction" to the "Code Entity Space" of functions, files, and data structures, preparing developers for in-depth exploration and client development.

Sources:  
- [core/lib/instrument.c]()  
- [core/arch/arch_exports.h]()  
- [core/arch/mangle_shared.c]()  
- [core/arch/emit_utils_shared.c]()  
- [core/arch/x86/mangle.c]()  
- [core/arch/aarchxx/mangle.c]()

---

