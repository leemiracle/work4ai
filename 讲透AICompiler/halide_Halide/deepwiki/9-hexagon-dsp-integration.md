<!-- source: DeepWiki mcp.deepwiki.com · repo halide/Halide · page 9 Hexagon DSP Integration · fetched 2026-11-17 -->

# Hexagon DSP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/HexagonOffload.cpp](src/HexagonOffload.cpp)
- [src/runtime/HalideRuntimeHexagonHost.h](src/runtime/HalideRuntimeHexagonHost.h)
- [src/runtime/errors.cpp](src/runtime/errors.cpp)
- [src/runtime/hexagon_host.cpp](src/runtime/hexagon_host.cpp)
- [src/runtime/hexagon_remote/Makefile](src/runtime/hexagon_remote/Makefile)
- [src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-32-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/arm-64-android/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so](src/runtime/hexagon_remote/bin/host/libhalide_hexagon_host.so)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote.h)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c)
- [src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c](src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c)
- [src/runtime/hexagon_remote/halide_hexagon_remote.idl](src/runtime/hexagon_remote/halide_hexagon_remote.idl)
- [src/runtime/hexagon_remote/sim_host.cpp](src/runtime/hexagon_remote/sim_host.cpp)
- [src/runtime/runtime_api.cpp](src/runtime/runtime_api.cpp)

</details>



## Purpose and Scope

This document describes Halide's support for offloading computation to Qualcomm Hexagon Digital Signal Processors (DSPs). The Hexagon integration enables pipelines to execute on specialized DSP hardware using HVX (Hexagon Vector eXtensions) for high-performance image processing.

The system consists of two major components:
1. **Compilation infrastructure** that transforms Halide IR into Hexagon-executable code and packages it for remote execution
2. **Runtime system** that manages communication between the host CPU and the Hexagon DSP via FastRPC or simulator

For general device interface abstractions, see [Device Interface Abstraction](#7.2). For HVX-specific code generation, see [CPU Architecture Backends](#6.2).

Sources: [src/HexagonOffload.cpp:1-1500](), [src/runtime/hexagon_host.cpp:1-800]()

---

## System Architecture

The Hexagon integration operates as a host-device architecture where the host CPU coordinates with the Hexagon DSP coprocessor. Halide code marked with `DeviceAPI::Hexagon` is automatically offloaded to the DSP.

### High-Level Flow

```mermaid
graph TB
    subgraph "Compilation Time"
        IR["Halide IR with<br/>DeviceAPI::Hexagon loops"]
        INJECT["inject_hexagon_rpc pass<br/>(InjectHexagonRpc)"]
        HOSTIR["Host IR with<br/>RPC calls"]
        DEVICEIR["Device IR<br/>(Hexagon functions)"]
        CODEGEN["CodeGen_Hexagon<br/>HVX code generation"]
        LINK["HexagonLinker<br/>ELF shared object"]
        
        IR --> INJECT
        INJECT --> HOSTIR
        INJECT --> DEVICEIR
        DEVICEIR --> CODEGEN
        CODEGEN --> LINK
    end
    
    subgraph "Runtime"
        HOSTRT["halide_hexagon_host<br/>Host Runtime"]
        FASTRPC["FastRPC or<br/>Simulator"]
        DSP["Hexagon DSP<br/>QuRT OS"]
        
        HOSTIR -.uses.-> HOSTRT
        LINK -.loaded by.-> DSP
        HOSTRT --> FASTRPC
        FASTRPC --> DSP
    end
    
    style INJECT fill:#f9f9f9
    style CODEGEN fill:#f9f9f9
    style LINK fill:#f9f9f9
    style FASTRPC fill:#f9f9f9
```

**Compilation flow**: The `inject_hexagon_rpc` pass splits Hexagon device loops from the main computation. Device code is compiled to HVX assembly and linked into an ELF shared object. Host code contains RPC stubs that invoke the device functions.

**Runtime flow**: The host runtime loads the shared object onto the DSP and executes device functions via FastRPC (on hardware) or the simulator (for development/testing).

Sources: [src/HexagonOffload.cpp:699-934](), [src/runtime/hexagon_host.cpp:261-350]()

---

## Compilation Pipeline

### The inject_hexagon_rpc Pass

The `InjectHexagonRpc` IR mutator transforms loops marked with `DeviceAPI::Hexagon` into RPC calls to the DSP. This pass is invoked during the lowering pipeline.

```mermaid
graph TB
    LOOP["For loop with<br/>DeviceAPI::Hexagon"]
    CLOSURE["Build Closure<br/>capture buffers and scalars"]
    PARAMS["Separate parameters<br/>input/output buffers<br/>scalars"]
    SCALARBUF["Pack scalars into<br/>scalar_indices buffer"]
    DEVICEFUNC["Create LoweredFunc<br/>with _argv signature"]
    RPCCALL["Generate halide_hexagon_run<br/>RPC call"]
    
    LOOP --> CLOSURE
    CLOSURE --> PARAMS
    PARAMS --> SCALARBUF
    SCALARBUF --> DEVICEFUNC
    DEVICEFUNC --> RPCCALL
    
    style CLOSURE fill:#f9f9f9
    style DEVICEFUNC fill:#f9f9f9
```

**Key steps**:

1. **Closure construction** ([src/HexagonOffload.cpp:756-763]()): Identifies all buffers and scalars referenced by the device loop
2. **Scalar packing** ([src/HexagonOffload.cpp:777-803]()): Groups scalar parameters (typically buffer indices) into a single `scalar_indices` buffer to avoid excessive parameter counts
3. **Function generation** ([src/HexagonOffload.cpp:861]()): Creates a `LoweredFunc` with `LinkageType::ExternalPlusArgv` that will be compiled for Hexagon
4. **RPC stub generation** ([src/HexagonOffload.cpp:863-933]()): Replaces the device loop with a call to `halide_hexagon_run`

The generated RPC call passes:
- Module state pointer
- Function name (prefixed with `offload_rpc.`)
- State variable for the function handle
- Arrays of buffer pointers, sizes, and flags (read/write)

Sources: [src/HexagonOffload.cpp:699-934]()

### Hexagon Linker

The `HexagonLinker` class creates position-independent ELF shared objects for loading onto the DSP. It implements the `Linker` interface for Hexagon-specific ELF operations.

```mermaid
graph LR
    OBJ["Object code<br/>(from CodeGen_Hexagon)"]
    LINKER["HexagonLinker"]
    RELOC["Relocation processing<br/>R_HEX_* types"]
    GOT["Global Offset Table<br/>(GOT)"]
    PLT["Procedure Linkage Table<br/>(PLT)"]
    ELF["PIC ELF shared object<br/>.so file"]
    
    OBJ --> LINKER
    LINKER --> RELOC
    RELOC --> GOT
    RELOC --> PLT
    GOT --> ELF
    PLT --> ELF
    
    style RELOC fill:#f9f9f9
```

**Relocation types supported** ([src/HexagonOffload.cpp:424-542]()):
- PC-relative branches: `R_HEX_B22_PCREL`, `R_HEX_B15_PCREL`, `R_HEX_B13_PCREL`, etc.
- GOT accesses: `R_HEX_GOT_32_6_X`, `R_HEX_GOT_16_X`, `R_HEX_GOT_11_X`
- Extended immediates: `R_HEX_B32_PCREL_X`, `R_HEX_6_PCREL_X`

**Key methods**:
- `get_machine()` ([src/HexagonOffload.cpp:567-569]()): Returns `EM_HEXAGON` (164)
- `get_flags()` ([src/HexagonOffload.cpp:570-572]()): Returns Hexagon version flags (V62/V65/V66/V68)
- `relocate()` ([src/HexagonOffload.cpp:643-652]()): Performs relocations using `do_relocation()`
- `add_plt_entry()` ([src/HexagonOffload.cpp:600-641]()): Creates PLT stubs for function calls

The linker generates position-independent code by converting absolute relocations to GOT/PLT-relative forms.

Sources: [src/HexagonOffload.cpp:551-653](), [src/HexagonOffload.cpp:152-549]()

### Module Initialization

At runtime initialization, the compiled modules are loaded onto the DSP:

```mermaid
graph TB
    INIT["halide_hexagon_initialize_kernels"]
    RUNTIME["Load shared runtime<br/>libhalide_shared_runtime.so"]
    MODULE["Load pipeline module<br/>libhalide_kernels*.so"]
    STATE["module_state structure<br/>linked list"]
    REMOTEINIT["remote_load_library<br/>FastRPC call"]
    
    INIT --> RUNTIME
    RUNTIME --> REMOTEINIT
    INIT --> MODULE
    MODULE --> REMOTEINIT
    REMOTEINIT --> STATE
    
    style REMOTEINIT fill:#f9f9f9
```

The initialization ([src/runtime/hexagon_host.cpp:261-350]()) performs:
1. **Runtime initialization** ([src/runtime/hexagon_host.cpp:134-213]()): Loads `libhalide_hexagon_host.so` and resolves RPC symbols
2. **Shared runtime loading** ([src/runtime/hexagon_host.cpp:290-309]()): Loads the Halide runtime library once, shared across all pipelines
3. **Pipeline loading** ([src/runtime/hexagon_host.cpp:322-342]()): Loads pipeline-specific code and stores the handle in a `module_state` linked list

Sources: [src/runtime/hexagon_host.cpp:261-350](), [src/HexagonOffload.cpp:941-957]()

---

## Runtime System Architecture

### Host Runtime Components

The Hexagon host runtime (`hexagon_host.cpp`) implements the device interface and manages DSP communication.

```mermaid
graph TB
    subgraph "Host API Layer"
        DEVINTF["hexagon_device_interface<br/>halide_device_interface_t"]
        MALLOC["halide_hexagon_device_malloc"]
        FREE["halide_hexagon_device_free"]
        COPY["halide_hexagon_copy_to_device/host"]
        RUN["halide_hexagon_run"]
        INIT["halide_hexagon_initialize_kernels"]
    end
    
    subgraph "RPC Layer"
        LOADLIB["remote_load_library"]
        GETSYM["remote_get_symbol"]
        REMOTERUN["remote_run"]
        RELEASELIB["remote_release_library"]
    end
    
    subgraph "Memory Management"
        IONALLOC["ION allocation<br/>host_malloc (>4KB)"]
        HEAPALLOC["Heap allocation<br/>halide_malloc (<4KB)"]
        HANDLE["ion_device_handle<br/>{buffer, size}"]
    end
    
    DEVINTF --> MALLOC
    DEVINTF --> FREE
    DEVINTF --> COPY
    DEVINTF --> RUN
    
    MALLOC --> IONALLOC
    MALLOC --> HEAPALLOC
    IONALLOC --> HANDLE
    HEAPALLOC --> HANDLE
    
    INIT --> LOADLIB
    RUN --> GETSYM
    RUN --> REMOTERUN
    
    style DEVINTF fill:#f9f9f9
    style IONALLOC fill:#f9f9f9
```

**Key runtime functions**:

| Function | Purpose | File Reference |
|----------|---------|----------------|
| `halide_hexagon_device_malloc` | Allocates ION or heap memory | [src/runtime/hexagon_host.cpp:565-641]() |
| `halide_hexagon_device_free` | Frees device memory | [src/runtime/hexagon_host.cpp:643-677]() |
| `halide_hexagon_copy_to_device` | Copies host → device | [src/runtime/hexagon_host.cpp:679-706]() |
| `halide_hexagon_copy_to_host` | Copies device → host | [src/runtime/hexagon_host.cpp:708-730]() |
| `halide_hexagon_run` | Executes pipeline on DSP | [src/runtime/hexagon_host.cpp:401-521]() |

Sources: [src/runtime/hexagon_host.cpp:565-730]()

### ION Buffer Management

Halide uses ION buffers for zero-copy data sharing between the host and DSP. Buffers larger than 4KB use ION; smaller buffers use regular heap allocation.

```mermaid
graph TB
    SIZE{"Buffer size >= 4KB?"}
    ION["host_malloc<br/>ION allocation"]
    HEAP["halide_malloc<br/>Heap allocation"]
    ZEROCOPY["Zero-copy<br/>host == device ptr"]
    WITHCOPY["With copy<br/>host != device ptr"]
    WRAP["halide_hexagon_wrap_device_handle<br/>ion_device_handle"]
    
    SIZE -->|Yes| ION
    SIZE -->|No| HEAP
    ION --> ZEROCOPY
    HEAP --> WITHCOPY
    ZEROCOPY --> WRAP
    WITHCOPY --> WRAP
    
    style ION fill:#f9f9f9
    style ZEROCOPY fill:#f9f9f9
```

**ION allocation** ([src/runtime/hexagon_host.cpp:599-616]()):
- Calls `host_malloc()` from `libhalide_hexagon_host.so`
- Allocates physically contiguous memory accessible by both CPU and DSP
- If `buf->host` is NULL, sets it to the ION buffer pointer for zero-copy

**Heap allocation** ([src/runtime/hexagon_host.cpp:608-616]()):
- Uses standard `halide_malloc()` for small buffers
- Requires explicit copy operations

The `ion_device_handle` structure ([src/runtime/hexagon_host.cpp:13-16]()) wraps the buffer pointer and size, stored in the `halide_buffer_t.device` field.

Sources: [src/runtime/hexagon_host.cpp:565-641](), [src/runtime/hexagon_host.cpp:13-16]()

### FastRPC Communication

FastRPC is Qualcomm's RPC mechanism for host-DSP communication. It provides low-latency function calls across the boundary.

```mermaid
graph LR
    HOST["Host process"]
    STUB["RPC stub functions<br/>halide_hexagon_remote_*"]
    ADSPRPC["/dev/adsprpc-smd<br/>or cdsprpc/adsprpc"]
    KERNEL["Linux kernel<br/>FastRPC driver"]
    QURT["QuRT OS<br/>on Hexagon DSP"]
    SKEL["RPC skeleton<br/>libhalide_hexagon_remote_skel.so"]
    IMPL["Implementation<br/>halide_remote.cpp"]
    
    HOST --> STUB
    STUB --> ADSPRPC
    ADSPRPC --> KERNEL
    KERNEL --> QURT
    QURT --> SKEL
    SKEL --> IMPL
    
    style ADSPRPC fill:#f9f9f9
    style SKEL fill:#f9f9f9
```

**RPC interface** (defined in [src/runtime/hexagon_remote/halide_hexagon_remote.idl:1-53]()):

| RPC Method | Purpose |
|------------|---------|
| `load_library` | Load shared object onto DSP |
| `get_symbol_v4` | Resolve function symbol |
| `run_v2` | Execute pipeline with buffers and scalars |
| `release_library` | Unload shared object |
| `power_hvx_on/off` | Control HVX power state |
| `poll_log` | Retrieve log messages from DSP |

The IDL is compiled by `qaic` ([src/runtime/hexagon_remote/Makefile:38]()) into:
- **Stub** ([src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_stub.c:1-1000]()): Host-side marshaling code
- **Skeleton** ([src/runtime/hexagon_remote/bin/src/halide_hexagon_remote_skel.c:1-1000]()): DSP-side unmarshaling code

Sources: [src/runtime/hexagon_remote/halide_hexagon_remote.idl:1-53](), [src/runtime/hexagon_host.cpp:1-250]()

### Argument Marshaling

When calling `halide_hexagon_run`, arguments are marshaled into the FastRPC protocol:

```mermaid
graph TB
    ARGS["Pipeline arguments"]
    BUFFERS["Buffer arguments<br/>(device, host) pairs"]
    SCALARS["Scalar arguments<br/>packed in array"]
    MAPARGS["map_arguments<br/>separate by flag"]
    INPUTBUF["input_buffers<br/>(flag & 0x1)"]
    OUTPUTBUF["output_buffers<br/>(flag & 0x2)"]
    INPUTSCALAR["input_scalars<br/>(flag == 0)"]
    REMOTEBUF["remote_buffer array"]
    FASTRPC["remote_run<br/>FastRPC call"]
    
    ARGS --> BUFFERS
    ARGS --> SCALARS
    BUFFERS --> MAPARGS
    SCALARS --> MAPARGS
    MAPARGS --> INPUTBUF
    MAPARGS --> OUTPUTBUF
    MAPARGS --> INPUTSCALAR
    INPUTBUF --> REMOTEBUF
    OUTPUTBUF --> REMOTEBUF
    INPUTSCALAR --> REMOTEBUF
    REMOTEBUF --> FASTRPC
    
    style MAPARGS fill:#f9f9f9
```

**Argument mapping** ([src/runtime/hexagon_host.cpp:361-397]()):
- Buffers are passed as `hexagon_device_pointer` structs containing `{dev, host}` fields
- Flags indicate buffer direction: bit 0 = read, bit 1 = write
- Scalars have both bits clear (flag = 0)

The `map_arguments()` function ([src/runtime/hexagon_host.cpp:361-397]()) filters arguments by flag and constructs `remote_buffer` arrays for the RPC call.

Sources: [src/runtime/hexagon_host.cpp:361-521]()

---

## Simulator Support

For development and testing without Hexagon hardware, Halide provides a simulator runtime.

### Simulator Architecture

```mermaid
graph TB
    HOSTLIB["libhalide_hexagon_host.so<br/>(simulator build)"]
    WRAPPER["HexagonWrapper C++ API"]
    SIMREMOTE["hexagon_sim_remote<br/>QuRT executable"]
    PROTOCOL["sim_protocol.h<br/>Message passing"]
    MEMORY["Simulated memory<br/>write_memory/read_memory"]
    
    HOSTLIB --> WRAPPER
    WRAPPER --> SIMREMOTE
    SIMREMOTE --> PROTOCOL
    PROTOCOL --> MEMORY
    
    style WRAPPER fill:#f9f9f9
    style PROTOCOL fill:#f9f9f9
```

**Components**:
1. **sim_host.cpp** ([src/runtime/hexagon_remote/sim_host.cpp:1-500]()): Host-side simulator interface
2. **sim_protocol.h**: Defines message types (LoadLibrary, GetSymbol, Run, etc.)
3. **hexagon_sim_remote**: Runs on the simulator, handles messages

**Simulator initialization** ([src/runtime/hexagon_remote/sim_host.cpp:22-130]()):
- Loads `hexagon_sim_remote` binary from `$HL_HEXAGON_SIM_REMOTE` or working directory
- Configures null pointer behavior, memory fill, timing mode
- Supports tracing via environment variables:
  - `HL_HEXAGON_SIM_MIN_TRACE`: Minimal PC trace
  - `HL_HEXAGON_SIM_TRACE`: Full PC trace
  - `HL_HEXAGON_SIM_MEM_TRACE`: Memory access trace

**Environment variables** ([src/runtime/hexagon_remote/sim_host.cpp:32-113]()):

| Variable | Purpose |
|----------|---------|
| `HL_HEXAGON_SIM_REMOTE` | Path to simulator binary |
| `HL_HEXAGON_MEMFILL` | Memory fill value (default 0x1f) |
| `HL_HEXAGON_TIMING` | Enable timing mode |
| `HL_HEXAGON_SIM_DBG_PORT` | Debugger port number |
| `HL_HEXAGON_PACKET_ANALYZE` | Packet analysis output |

Sources: [src/runtime/hexagon_remote/sim_host.cpp:1-400]()

### Message Protocol

The simulator uses a message-passing protocol for host-simulator communication:

```mermaid
graph LR
    HOST["Host sends message"]
    MSGWRITE["write_memory(rpc_call, msg)"]
    ARGWRITE["write_memory(rpc_arg*, args)"]
    STEP["sim->Step(1000 cycles)"]
    POLL["read_memory(rpc_call, msg)"]
    CHECK{"msg == None?"}
    RETREAD["read_memory(rpc_ret, ret)"]
    RETURN["Return result"]
    
    HOST --> MSGWRITE
    MSGWRITE --> ARGWRITE
    ARGWRITE --> STEP
    STEP --> POLL
    POLL --> CHECK
    CHECK -->|Yes| RETREAD
    CHECK -->|No| STEP
    RETREAD --> RETURN
    
    style STEP fill:#f9f9f9
```

**Message types** (from `sim_protocol.h`):
- `Message::LoadLibrary`: Load shared object
- `Message::GetSymbol`: Resolve symbol
- `Message::Run`: Execute function
- `Message::Alloc/Free`: Memory management
- `Message::Break`: Terminate simulation

The simulator executes in 1000-cycle increments ([src/runtime/hexagon_remote/sim_host.cpp:265-281]()), polling the message status after each step.

Sources: [src/runtime/hexagon_remote/sim_host.cpp:196-285]()

---

## Build System

### Hexagon Remote Build

The Hexagon runtime requires pre-built glue code from the Qualcomm Hexagon SDK. The Makefile builds both host and remote components.

```mermaid
graph TB
    subgraph "Source Files"
        IDL["halide_hexagon_remote.idl"]
        HOSTCPP["android/host_*.cpp"]
        QURTCPP["qurt/*.cpp"]
    end
    
    subgraph "Generated Code"
        QAIC["qaic compiler"]
        STUB["halide_hexagon_remote_stub.c"]
        SKEL["halide_hexagon_remote_skel.c"]
    end
    
    subgraph "Build Products"
        HOSTSO["libhalide_hexagon_host.so<br/>(arm-64/32-android)"]
        SKELSO["libhalide_hexagon_remote_skel.so<br/>(v65)"]
        SIMREMOTE["hexagon_sim_remote<br/>(simulator)"]
    end
    
    IDL --> QAIC
    QAIC --> STUB
    QAIC --> SKEL
    STUB --> HOSTSO
    HOSTCPP --> HOSTSO
    SKEL --> SKELSO
    QURTCPP --> SKELSO
    QURTCPP --> SIMREMOTE
    
    style QAIC fill:#f9f9f9
```

**Makefile targets** ([src/runtime/hexagon_remote/Makefile:84-103]()):

| Target | Description |
|--------|-------------|
| `hosts` | Builds `libhalide_hexagon_host.so` for ARM Android (32/64-bit) |
| `remotes` | Builds `libhalide_hexagon_remote_skel.so` for Hexagon v65 |

**Required environment variables** ([src/runtime/hexagon_remote/Makefile:26-40]()):
- `HEXAGON_SDK_ROOT`: Path to Qualcomm Hexagon SDK
- `HEXAGON_TOOLS_ROOT`: Path to Hexagon compiler tools
- `HEXAGON_QAIC`: Path to qaic IDL compiler
- `ANDROID_NDK_ROOT`: Path to Android NDK

**IDL compilation** ([src/runtime/hexagon_remote/Makefile:105-107]()):
```
$(HEXAGON_QAIC) halide_hexagon_remote.idl -o bin/src/
```

This generates the stub/skeleton C files that marshal/unmarshal RPC arguments.

Sources: [src/runtime/hexagon_remote/Makefile:1-215]()

---

## API Reference

### Public API

The public Hexagon API is defined in `HalideRuntimeHexagonHost.h`:

| Function | Description | Reference |
|----------|-------------|-----------|
| `halide_hexagon_device_interface()` | Returns device interface pointer | [src/runtime/HalideRuntimeHexagonHost.h:23]() |
| `halide_is_hexagon_available()` | Checks if Hexagon runtime is available | [src/runtime/HalideRuntimeHexagonHost.h:27]() |
| `halide_hexagon_wrap_device_handle()` | Wraps existing memory as device buffer | [src/runtime/HalideRuntimeHexagonHost.h:36-37]() |
| `halide_hexagon_detach_device_handle()` | Detaches device handle | [src/runtime/HalideRuntimeHexagonHost.h:46]() |
| `halide_hexagon_get_device_handle()` | Returns device pointer | [src/runtime/HalideRuntimeHexagonHost.h:50]() |
| `halide_hexagon_power_hvx_on/off()` | Controls HVX power | [src/runtime/HalideRuntimeHexagonHost.h:63-64]() |
| `halide_hexagon_set_performance()` | Sets performance parameters | [src/runtime/HalideRuntimeHexagonHost.h:68-70]() |

### Internal API

Internal runtime functions (not part of public API):

| Function | Purpose | Reference |
|----------|---------|-----------|
| `halide_hexagon_initialize_kernels()` | Loads code onto DSP | [src/runtime/hexagon_host.cpp:261-350]() |
| `halide_hexagon_run()` | Executes pipeline | [src/runtime/hexagon_host.cpp:401-521]() |
| `halide_hexagon_device_release()` | Unloads modules | [src/runtime/hexagon_host.cpp:523-554]() |

Sources: [src/runtime/HalideRuntimeHexagonHost.h:1-90](), [src/runtime/runtime_api.cpp:102-117]()

---

## Device Interface Implementation

The Hexagon runtime implements the standard `halide_device_interface_t`:

```mermaid
graph TB
    INTF["hexagon_device_interface"]
    IMPL["hexagon_device_interface_impl"]
    
    MALLOC["device_malloc<br/>→ halide_hexagon_device_malloc"]
    FREE["device_free<br/>→ halide_hexagon_device_free"]
    SYNC["device_sync<br/>→ halide_hexagon_device_sync"]
    COPYTODEV["copy_to_device<br/>→ halide_hexagon_copy_to_device"]
    COPYTOHOST["copy_to_host<br/>→ halide_hexagon_copy_to_host"]
    
    INTF --> IMPL
    IMPL --> MALLOC
    IMPL --> FREE
    IMPL --> SYNC
    IMPL --> COPYTODEV
    IMPL --> COPYTOHOST
    
    style IMPL fill:#f9f9f9
```

**Device handle structure**:
- The `halide_buffer_t.device` field points to an `ion_device_handle` ([src/runtime/hexagon_host.cpp:13-16]())
- Contains buffer pointer and size
- Created by `halide_hexagon_wrap_device_handle()` ([src/runtime/hexagon_host.cpp:739-756]())

**Memory allocation threshold**:
- Buffers ≥ 4096 bytes: ION allocation (zero-copy capable)
- Buffers < 4096 bytes: Heap allocation (requires explicit copy)
- The threshold is defined as `min_ion_allocation_size` ([src/runtime/hexagon_host.cpp:563]())

**Buffer padding**:
- All allocations add 128 bytes ([src/runtime/hexagon_host.cpp:586]())
- Required for clamped ramp loads in HVX code
- Ensures safe access beyond buffer boundaries

Sources: [src/runtime/hexagon_host.cpp:565-756]()

---

