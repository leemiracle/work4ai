<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/tensorflow · page 16 XLA FFI and Custom Calls · fetched 2026-11-19 -->

# XLA FFI and Custom Calls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/xla/xla/backends/gpu/BUILD](third_party/xla/xla/backends/gpu/BUILD)
- [third_party/xla/xla/backends/gpu/ffi.h](third_party/xla/xla/backends/gpu/ffi.h)
- [third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.cc](third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.cc)
- [third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.h](third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.h)
- [third_party/xla/xla/backends/gpu/runtime/custom_call_thunk_test.cc](third_party/xla/xla/backends/gpu/runtime/custom_call_thunk_test.cc)
- [third_party/xla/xla/ffi/BUILD](third_party/xla/xla/ffi/BUILD)
- [third_party/xla/xla/ffi/api/BUILD](third_party/xla/xla/ffi/api/BUILD)
- [third_party/xla/xla/ffi/api/api.h](third_party/xla/xla/ffi/api/api.h)
- [third_party/xla/xla/ffi/api/c_api.h](third_party/xla/xla/ffi/api/c_api.h)
- [third_party/xla/xla/ffi/api/c_api_internal.h](third_party/xla/xla/ffi/api/c_api_internal.h)
- [third_party/xla/xla/ffi/api/ffi.h](third_party/xla/xla/ffi/api/ffi.h)
- [third_party/xla/xla/ffi/api/ffi_test.cc](third_party/xla/xla/ffi/api/ffi_test.cc)
- [third_party/xla/xla/ffi/attribute_map.cc](third_party/xla/xla/ffi/attribute_map.cc)
- [third_party/xla/xla/ffi/attribute_map.h](third_party/xla/xla/ffi/attribute_map.h)
- [third_party/xla/xla/ffi/attribute_map.proto](third_party/xla/xla/ffi/attribute_map.proto)
- [third_party/xla/xla/ffi/attribute_map_test.cc](third_party/xla/xla/ffi/attribute_map_test.cc)
- [third_party/xla/xla/ffi/call_frame.cc](third_party/xla/xla/ffi/call_frame.cc)
- [third_party/xla/xla/ffi/call_frame.h](third_party/xla/xla/ffi/call_frame.h)
- [third_party/xla/xla/ffi/call_frame_test.cc](third_party/xla/xla/ffi/call_frame_test.cc)
- [third_party/xla/xla/ffi/ffi.h](third_party/xla/xla/ffi/ffi.h)
- [third_party/xla/xla/ffi/ffi_api.cc](third_party/xla/xla/ffi/ffi_api.cc)
- [third_party/xla/xla/ffi/ffi_api.h](third_party/xla/xla/ffi/ffi_api.h)
- [third_party/xla/xla/ffi/ffi_internal_api.cc](third_party/xla/xla/ffi/ffi_internal_api.cc)
- [third_party/xla/xla/ffi/ffi_structs.h](third_party/xla/xla/ffi/ffi_structs.h)
- [third_party/xla/xla/ffi/ffi_test.cc](third_party/xla/xla/ffi/ffi_test.cc)
- [third_party/xla/xla/ffi/invoke.cc](third_party/xla/xla/ffi/invoke.cc)
- [third_party/xla/xla/ffi/invoke.h](third_party/xla/xla/ffi/invoke.h)
- [third_party/xla/xla/service/gpu/custom_call_test.cc](third_party/xla/xla/service/gpu/custom_call_test.cc)

</details>



The XLA Foreign Function Interface (FFI) offers a versioned, stable mechanism to register and execute custom operations within the XLA compiler and runtime. It supersedes older, less structured custom call methods by providing a type-safe, extensible API accommodating both internal, statically-linked handlers and external, dynamically loaded libraries.

## Overview of XLA FFI

XLA FFI bridges optimized XLA HLO computations with external C++ or C functions. It exposes a stable C API for binary compatibility, accompanied by a header-only C++ wrapper that facilitates argument decoding and attribute binding[^api_header].

Two primary use cases exist:

- **External FFI**: Defined in `xla/ffi/api/ffi.h`, this supports handlers loaded from dynamic libraries compiled with different toolchains or XLA versions[^api_header].

- **Internal FFI**: Defined in `xla/ffi/ffi.h`, this supports handlers statically linked into the XLA binary, offering access to internal XLA details and ABI-sensitive structures[^api_header].

### System Architecture: FFI Layers

The FFI system is layered, connecting XLA runtime thunks to user-defined custom call handlers through the FFI API. The diagram below highlights this multilayered dispatch pipeline:

```mermaid
graph TD
    subgraph "XLA Runtime Space"
        CustomCallThunk["CustomCallThunk"]
        CallFrame["ffi::CallFrame"]
        Invoke["ffi::Invoke"]

        CustomCallThunk --> CallFrame
        CallFrame --> Invoke
    end

    subgraph "FFI API Layer (C API)"
        Handler["XLA_FFI_Handler"]
        Api["XLA_FFI_Api"]

        Invoke --> Handler
        Handler --> Api
    end

    subgraph "User Code Space (C++ API)"
        DefineHandler["XLA_FFI_DEFINE_HANDLER"]
        CustomFunction["C++ Custom Function"]

        Api --> DefineHandler
        DefineHandler --> CustomFunction
    end

    style CustomCallThunk stroke-dasharray: 5 5
    style CustomFunction stroke-width: 2px
```

This layered design cleanly separates runtime, ABI bridging, and user code for enhanced modularity and versioning safety.

Sources: [third_party/xla/xla/ffi/api/api.h:16-61](), [third_party/xla/xla/ffi/invoke.h:1-20](), [third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.cc:110-165]()

## FFI API and Registration

The FFI API exposes a domain-specific binding framework using C++ templates to decode XLA call frames and bind HLO inputs, outputs, and attributes to handler arguments seamlessly.

- **Handler Definition and Registration**: Handlers are declared with `XLA_FFI_DEFINE_HANDLER`, specifying argument bindings and implementing operations. They are registered to XLA via macros like `XLA_FFI_REGISTER_HANDLER`, supporting platform canonicalization and traits like command buffer compatibility[^ffi_test].

- **Attribute Binding**: The API supports decoding complex hierarchical attribute types (scalars, arrays, dictionaries, structs) into user-defined C++ types via registered decoding hooks and macros such as `XLA_FFI_REGISTER_STRUCT_ATTR_DECODING`[^ffi_api].

- **Buffer Types and Memory Management**: The `Buffer` and `AnyBuffer` classes provide type-safe wrappers over device pointers and tensor metadata (shape, layout, dtype), allowing handlers to safely interact with GPU/CPU memory[^ffi_h].

This robust type and memory model helps avoid errors common in previous custom call systems by enforcing safety at compile and runtime.

For detailed usage, see [FFI API and Registration](#16.1).

Sources: [third_party/xla/xla/ffi/api/ffi.h:16-195](), [third_party/xla/xla/ffi/ffi_test.cc:108-135](), [third_party/xla/xla/ffi/ffi.h:130-180]()

## Call Frame Construction and Thunks

At runtime, XLA executes computations through **Thunks**, and custom calls are integrated here by preparing call frames that map HLO arguments to device memory addresses and attributes.

1. **CallFrameBuilder**: A utility class to construct `CallFrame` objects holding raw device pointers (buffers and tokens) and packed attributes. It reserves storage for dimensions and sets up the call data layout required for handler invocation[^call_frame].

2. **CustomCallThunk**: GPU and CPU backends contain `CustomCallThunk` implementations which instantiate `CallFrame`s using placeholders before execution, then update buffer addresses at runtime and invoke custom handlers via the FFI invoke API. The thunk also manages multiple execution stages (`INSTANTIATE`, `PREPARE`, `INITIALIZE`, `RECORD`, `EXECUTE`), communicating state and resources[^custom_call_thunk].

3. **ExecutionState**: To maintain state across invocations (e.g., persistent buffers or initialization parameters), the FFI API provides `ExecutionState` objects passed during the `INSTANTIATE` stage. This enables handlers to store context and optimize repeated executions[^ffi_api].

The following diagram maps key entities from HLO through runtime to the FFI layer, elucidating their relationships:

```mermaid
graph LR
    subgraph "HLO IR"
        HLOInst["HloInstruction (CustomCall)"]
    end

    subgraph "XLA Runtime"
        Thunk["gpu::CustomCallThunk"]
        Builder["ffi::CallFrameBuilder"]
        Frame["ffi::CallFrame"]
    end

    subgraph "FFI Layer"
        Api["XLA_FFI_Api"]
        HandlerBundle["XLA_FFI_Handler_Bundle"]
    end

    HLOInst -->|lowered to| Thunk
    Thunk -->|uses| Builder
    Builder -->|produces| Frame
    Thunk -->|invokes| HandlerBundle
    HandlerBundle -->|calls| Api
```

Sources: [third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.cc:110-188](), [third_party/xla/xla/ffi/call_frame.cc:40-130](), [third_party/xla/xla/ffi/ffi_api.cc:60-120]()

## IFRT and Distributed Runtime

The Interface for Runtime (**IFRT**) abstraction layer further builds on top of the XLA FFI and PJRT runtime interfaces to support distributed and remote execution of XLA computations:

- **PjRt-IFRT Client**: IFRT wraps PJRT clients providing unified abstractions for buffer management and execution dispatch across devices and hosts.

- **IFRT IR Dialect and Transforms**: MLIR dialects define intermediate representations for IFRT operations, easing optimization and lowering to backend runtimes.

- **IFRT Proxy and Remote Execution**: The IFRT proxy transparently manages remote execution across machines, facilitating distributed runtime scenarios.

- **NanoRT**: A lightweight CPU runtime optimized for low-latency inference serving built on IFRT.

- **Serving Executable Pipeline**: Combines compilation, distribution, and execution phases into a complete serving solution.

For comprehensive descriptions and API details, see [IFRT and Distributed Runtime](#16.2).

Sources: [third_party/xla/xla/ffi/api/c_api.h:22-30](), [third_party/xla/xla/ffi/ffi_api.cc:70-85]()

## Summary of Key Files

| File Path                                      | Description                                               |
| ----------------------------------------------| ---------------------------------------------------------|
| `xla/ffi/api/c_api.h`                          | Stable C API entry point for all XLA FFI interactions.   | [third_party/xla/xla/ffi/api/c_api.h:1-100]()             |
| `xla/ffi/api/api.h`                            | Header-only C++ template library decoding call frames and defining API internals. | [third_party/xla/xla/ffi/api/api.h:16-61]()              |
| `xla/ffi/api/ffi.h`                            | Header-only external FFI handler definitions and type bindings for dynamic libraries. | [third_party/xla/xla/ffi/api/ffi.h:1-195]()             |
| `xla/ffi/ffi.h`                                | Internal FFI API for handlers statically linked into XLA, with buffer abstractions and type safety.| [third_party/xla/xla/ffi/ffi.h:130-180]()               |
| `xla/ffi/call_frame.h`                         | Builder and container for call frame arguments and results used in the FFI invoke pipeline. | [third_party/xla/xla/ffi/call_frame.h:40-130]()         |
| `xla/backends/gpu/runtime/custom_call_thunk.cc` | Implementation of GPU CustomCallThunk that integrates XLA runtime with FFI calls.| [third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.cc:110-188]() |

---

[^api_header]: third_party/xla/xla/ffi/api/api.h:16-61  
[^ffi_test]: third_party/xla/xla/ffi/ffi_test.cc:108-135  
[^ffi_api]: third_party/xla/xla/ffi/api/ffi_test.cc:122-130  
[^ffi_h]: third_party/xla/xla/ffi/ffi.h:130-180  
[^call_frame]: third_party/xla/xla/ffi/call_frame.cc:40-130  
[^custom_call_thunk]: third_party/xla/xla/backends/gpu/runtime/custom_call_thunk.cc:110-188  

For full technical details, refer to the child pages:

- [FFI API and Registration](#16.1) — Header-only FFI API, handler registration macros, attribute binding, buffer system, and dispatch.  
- [IFRT and Distributed Runtime](#16.2) — IFRT abstraction, PjRt-IFRT client, IR dialects, proxy remote execution, NanoRT, and serving runtime.

---

