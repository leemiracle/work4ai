<!-- source: DeepWiki mcp.deepwiki.com · repo bytecodealliance/wasmtime · page 8 Debugging and Profiling · fetched 2026-11-17 -->

# Debugging and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/cranelift/src/compiled_function.rs](crates/cranelift/src/compiled_function.rs)
- [crates/cranelift/src/debug/gc.rs](crates/cranelift/src/debug/gc.rs)
- [crates/cranelift/src/debug/transform/address_transform.rs](crates/cranelift/src/debug/transform/address_transform.rs)
- [crates/cranelift/src/debug/transform/attr.rs](crates/cranelift/src/debug/transform/attr.rs)
- [crates/cranelift/src/debug/transform/debug_transform_logging.rs](crates/cranelift/src/debug/transform/debug_transform_logging.rs)
- [crates/cranelift/src/debug/transform/expression.rs](crates/cranelift/src/debug/transform/expression.rs)
- [crates/cranelift/src/debug/transform/line_program.rs](crates/cranelift/src/debug/transform/line_program.rs)
- [crates/cranelift/src/debug/transform/mod.rs](crates/cranelift/src/debug/transform/mod.rs)
- [crates/cranelift/src/debug/transform/range_info_builder.rs](crates/cranelift/src/debug/transform/range_info_builder.rs)
- [crates/cranelift/src/debug/transform/simulate.rs](crates/cranelift/src/debug/transform/simulate.rs)
- [crates/cranelift/src/debug/transform/unit.rs](crates/cranelift/src/debug/transform/unit.rs)
- [crates/cranelift/src/debug/transform/utils.rs](crates/cranelift/src/debug/transform/utils.rs)
- [crates/cranelift/src/debug/write_debuginfo.rs](crates/cranelift/src/debug/write_debuginfo.rs)
- [crates/environ/src/compile/frame_table.rs](crates/environ/src/compile/frame_table.rs)
- [crates/environ/src/frame_table.rs](crates/environ/src/frame_table.rs)
- [crates/wasmtime/src/runtime/debug.rs](crates/wasmtime/src/runtime/debug.rs)
- [crates/wasmtime/src/runtime/trap.rs](crates/wasmtime/src/runtime/trap.rs)
- [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs](crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs)
- [tests/all/debug.rs](tests/all/debug.rs)

</details>



Wasmtime provides a comprehensive suite of tools for observing, debugging, and profiling WebAssembly execution. These capabilities range from high-level guest-language debugging using standard native tools like GDB and LLDB, to low-level execution tracing and performance analysis.

## 8.1 DWARF Debug Info and Native Debugging

Wasmtime supports the transformation of DWARF debug information from WebAssembly modules into native DWARF info that corresponds to the JIT-compiled machine code. This allows developers to use native debuggers (GDB/LLDB) to debug WebAssembly code with source-level information (e.g., C/C++/Rust source files, variable names, and line numbers).

Key components include:
*   **DWARF Transformation**: The `cranelift-debug` crate handles the complex mapping of Wasm-relative addresses to native machine code addresses [crates/cranelift/src/debug/transform/mod.rs:130-133]().
*   **Pointer Wrapping**: Wasmtime translates Wasm pointers into native wrappers that account for the Wasm linear memory base [crates/cranelift/src/debug/transform/unit.rs:107-114]().
*   **GDB Integration**: Support for the GDB JIT interface allows the runtime to register generated code objects with the debugger at runtime.

For details, see [DWARF Debug Info and Native Debugging](#8.1).

### DWARF Transformation Logic
The following diagram illustrates how Wasmtime bridges the gap between WebAssembly source and native machine code during debugging.

**Wasm-to-Native Debug Mapping**
```mermaid
graph TD
    subgraph "Wasm Entity Space"
        WasmModule["Wasm Module (DWARF)"]
        WasmFunc["DefinedFuncIndex"]
        WasmPC["ModulePC"]
    end

    subgraph "Cranelift Transformation Space"
        AddrTrans["AddressTransform"]
        ExprComp["compile_expression"]
        UnitTrans["clone_unit"]
    end

    subgraph "Native Entity Space"
        NativeObj["Native Object File"]
        NativePC["Native Program Counter"]
        DwarfWrite["gimli::write::Dwarf"]
    end

    WasmModule --> UnitTrans
    WasmPC --> AddrTrans
    AddrTrans --> NativePC
    ExprComp --> DwarfWrite
    UnitTrans --> NativeObj
```
Sources: [crates/cranelift/src/debug/transform/mod.rs:15-25](), [crates/cranelift/src/debug/transform/address_transform.rs:1-10](), [crates/cranelift/src/debug/transform/unit.rs:1-10]()

---

## 8.2 Trap Handling and Backtraces

When WebAssembly execution encounters an error (e.g., out-of-bounds memory access, division by zero), Wasmtime generates a "trap." The runtime manages these traps using platform-specific signal handlers and provides detailed backtraces to identify the failure point.

Key features include:
*   **Signal Interception**: Wasmtime installs handlers for `SIGSEGV`, `SIGILL`, and `SIGFPE` (on Unix) or SEH (on Windows) to catch hardware-level exceptions [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:24-30]().
*   **Backtrace Collection**: The `Backtrace` struct captures the current Wasm stack, skipping over host frames to provide a clean view of guest execution [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:38-40]().
*   **Core Dumps**: Wasmtime can generate standard core dumps upon trapping, which can be analyzed post-mortem [crates/wasmtime/src/runtime/trap.rs:142-153]().

For details, see [Trap Handling and Backtraces](#8.2).

### Trap Architecture
This diagram shows the relationship between hardware signals and Wasmtime's internal trap state.

**Trap Handling Flow**
```mermaid
graph LR
    subgraph "Hardware/OS"
        Signal["Unix Signal / Windows SEH"]
    end

    subgraph "Runtime VM"
        Handler["SignalHandler"]
        TLS["CallThreadState (TLS)"]
        BT["Backtrace::new"]
    end

    subgraph "User Space"
        TrapObj["wasmtime::Trap"]
    end

    Signal --> Handler
    Handler --> TLS
    TLS --> BT
    BT --> TrapObj
```
Sources: [crates/wasmtime/src/runtime/trap.rs:80-128](), [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:73-82]()

---

## 8.3 Profiling and Benchmarking

Wasmtime integrates with industry-standard profiling tools to help developers optimize their WebAssembly applications. It also includes internal benchmarking utilities for tracking runtime performance.

Key capabilities:
*   **External Profilers**: Support for `perf` (Linux), VTune (Intel), and `samply`. Wasmtime can emit map files that allow these tools to resolve JIT-compiled addresses to Wasm function names.
*   **Wizer Pre-initialization**: A tool to instantiate a Wasm module, execute its initialization, and snapshot the state back into a new Wasm module for faster startup [crates/wizer/README.md:33-37]().
*   **Internal Benchmarking**: The `bench-api` and various internal test suites provide standardized metrics for compiler and runtime performance [docs/contributing-testing.md:25-35]().

For details, see [Profiling and Benchmarking](#8.3).

### Debugging API Summary

| Feature | Code Entity | Description |
| :--- | :--- | :--- |
| **Backtraces** | `Backtrace` | Captures Wasm stack frames [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:40]() |
| **Guest Debugging** | `debug_guest` | Tunable to enable DWARF and breakpoint support [crates/wasmtime/src/runtime/debug.rs:138-142]() |
| **Breakpoints** | `BreakpointEdit` | API for managing execution breakpoints in a Store [crates/wasmtime/src/runtime/debug.rs:151-158]() |
| **Stack Walking** | `visit_frames` | Low-level utility for traversing Wasm activations [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:96-107]() |

Sources: [crates/wasmtime/src/runtime/debug.rs:32-72](), [crates/wasmtime/src/runtime/vm/traphandlers/backtrace.rs:1-23]()

---

