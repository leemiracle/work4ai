<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 8 Samples and Example Workloads · fetched 2026-11-17 -->

# Samples and Example Workloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/README.md](samples/README.md)
- [samples/custom-section/.gitignore](samples/custom-section/.gitignore)
- [samples/custom-section/CMakeLists.txt](samples/custom-section/CMakeLists.txt)
- [samples/custom-section/README.md](samples/custom-section/README.md)
- [samples/custom-section/src/native_impl.c](samples/custom-section/src/native_impl.c)

</details>



The `samples/` directory provides standalone, self-contained example projects demonstrating how to embed the WebAssembly Micro Runtime (WAMR) API, configure `iwasm`, implement custom native libraries, use threading and sockets, and compile complex real-world workloads [samples/README.md:1-5](). 

Each sample functions as an independent CMake project that builds both a host embedding binary and its target Wasm application [samples/README.md:3-5](). Wasm applications are compiled in isolated standalone CMake sub-projects (`wasm-apps/CMakeLists.txt`) driven by helper macros such as `samples_build_wasm_app()` in `samples/samples_common.cmake` [samples/README.md:39-67]().

```mermaid
graph TD
    A["RootSamplesDir"] --> B["samples/README.md"]
    A --> C["samples/samples_common.cmake"]
    C --> D["samples_build_wasm_app()"]
    D --> E["wasm-apps/CMakeLists.txt"]
    E --> F["Wasm Bytecode / AOT Binary"]
    
    style A fill:none,stroke:#000,stroke-width:2px
    style D fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [samples/README.md:1-67]()*

## Embedding Samples

Embedding samples illustrate the core runtime lifecycle operations—such as module loading, instantiation, function invocation, custom sections, instance contexts, and memory management—using `wasm_export.h` [samples/README.md:11-31]().

For detailed implementations of basic embedding, native libraries, multi-module loading, instance contexts (`wasm_runtime_get_module_inst`), shared heaps, termination semantics, and native stack overflow protection, see [Embedding Samples](#8.1).

As an example of custom embedding capabilities, the `custom-section` sample demonstrates embedding read-only binary payloads into Wasm custom sections. The host resolves section identifiers using `wasm_runtime_get_custom_section()` without duplicating data on the Wasm linear heap [samples/custom-section/README.md:23-34]().

```mermaid
graph TD
    subgraph "Host Embedding"
        A["custom_section (main.c)"] -->|calls| B["get_custom_section_handle (native_impl.c)"]
        B -->|invokes| C["wasm_runtime_get_custom_section()"]
        C -->|returns payload| D["CustomSectionHandle[]"]
    end
    subgraph "Wasm Module"
        E[".custom_section.demo"] -->|emitted as| F["Wasm Custom Section 'demo'"]
    end
    C -.->|reads from| F

    style A fill:none,stroke:#000,stroke-width:2px
    style B fill:none,stroke:#000,stroke-width:2px
    style C fill:none,stroke:#000,stroke-width:2px
    style F fill:none,stroke:#000,stroke-width:2px
```
*Sources: [samples/custom-section/README.md:1-35](), [samples/custom-section/src/native_impl.c:27-68]()*

Sources: [samples/README.md:11-31](), [samples/custom-section/README.md:1-62](), [samples/custom-section/src/native_impl.c:1-95]()

## Threading and Socket Samples

Threading and networking samples exercise WAMR's concurrency and I/O primitives. They demonstrate POSIX thread interoperability inside Wasm instances, `wasi-threads` (`thread-spawn`) support, and non-blocking TCP/UDP socket interactions [samples/README.md:16-30]().

For detailed code structures involving multi-threading, mutex/condition variables, spawn-thread primitives, and WASI socket APIs, see [Threading and Socket Samples](#8.2).

Sources: [samples/README.md:16-30]()

## Real-world Workloads

The `samples/workload/` directory holds integration recipes and build scripts for complex, compute-intensive workloads ported to WebAssembly via WAMR [samples/README.md:37](). These include machine learning runtimes and high-performance libraries like XNNPACK, TensorFlow Lite, BWA (Burrows-Wheeler Aligner), meshoptimizer, and `wasm-av1` [samples/README.md:37]().

For step-by-step build configurations, sysroot setups, and execution parameters for these complex packages, see [Real-world Workloads](#8.3).

Sources: [samples/README.md:37]()

---

