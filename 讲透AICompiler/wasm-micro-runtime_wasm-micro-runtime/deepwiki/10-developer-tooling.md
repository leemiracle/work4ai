<!-- source: DeepWiki mcp.deepwiki.com · repo wasm-micro-runtime/wasm-micro-runtime · page 10 Developer Tooling · fetched 2026-11-17 -->

# Developer Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [samples/debug-tools/CMakeLists.txt](samples/debug-tools/CMakeLists.txt)
- [samples/debug-tools/README.md](samples/debug-tools/README.md)
- [samples/debug-tools/wasm-apps/CMakeLists.txt](samples/debug-tools/wasm-apps/CMakeLists.txt)
- [samples/debug-tools/wasm-apps/trap.c](samples/debug-tools/wasm-apps/trap.c)
- [samples/file/CMakeLists.txt](samples/file/CMakeLists.txt)
- [samples/linux-perf/CMakeLists.txt](samples/linux-perf/CMakeLists.txt)
- [samples/multi-module/wasm-apps/CMakeLists.txt](samples/multi-module/wasm-apps/CMakeLists.txt)
- [samples/wasi-threads/CMakeLists.txt](samples/wasi-threads/CMakeLists.txt)
- [samples/wasi-threads/README.md](samples/wasi-threads/README.md)
- [samples/wasi-threads/wasm-apps/CMakeLists.txt](samples/wasi-threads/wasm-apps/CMakeLists.txt)
- [test-tools/addr2line/README.md](test-tools/addr2line/README.md)
- [test-tools/addr2line/addr2line.py](test-tools/addr2line/addr2line.py)

</details>



## Purpose and Scope

Developer tooling within the WebAssembly Micro Runtime (WAMR) project encompasses utilities for debugging, symbolication, binary analysis, and integrated development environments. Located primarily under the `test-tools/` directory and supported by sample workflows, these tools help developers diagnose runtime failures, map binary execution offsets back to high-level source code, and inspect compiled artifacts [test-tools/addr2line/addr2line.py:14-65](), [test-tools/addr2line/README.md:1-22]().

This page provides a high-level overview of WAMR developer tooling and links to detailed child pages.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CallStack[""WasmCallStackDump""]
        SourceMap[""SourceMappingAndDWARF""]
    end

    subgraph "CodeEntitySpace"
        AddrScript[""test-tools/addr2line/addr2line.py""]
        ObjDump[""wasm-objdump""]
        Symbolizer[""llvm-symbolizer""]
    end

    CallStack --> AddrScript
    SourceMap --> AddrScript
    AddrScript --> ObjDump
    AddrScript --> Symbolizer

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `test-tools/addr2line/addr2line.py:14-65`, `test-tools/addr2line/README.md:1-35`

---

## 10.1. WAMR IDE and VSCode Extension

The WAMR ecosystem provides integration with Visual Studio Code (VSCode) to streamline application development, compilation, and debugging. This includes extensions that manage toolchain containers (such as `wasi-sdk`), configure debugging servers, and hook into `lldb` utilities for step-through source debugging of WebAssembly modules [samples/debug-tools/CMakeLists.txt:73-84]().

For detailed information on the VSCode extension architecture, debug server protocols, and toolchain container setups, see [WAMR IDE and VSCode Extension](#10.1).

Sources: `samples/debug-tools/CMakeLists.txt:73-96`, `samples/debug-tools/README.md:1-15`

---

## 10.2. Analysis and Debug Scripts

WAMR includes command-line analysis and debugging scripts designed to process binary files, analyze AOT compilation outputs, generate flame graphs, and symbolicate call-stack dumps [test-tools/addr2line/addr2line.py:14-65](). The primary script, `addr2line.py`, translates numeric instruction pointers captured during runtime traps into precise source file, line, and column numbers using DWARF debugging information [samples/debug-tools/README.md:42-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RawStack[""RawTrapCallStack""]
        DebugWasm[""DebugWasmBinary""]
    end

    subgraph "CodeEntitySpace"
        AddrPy[""test-tools/addr2line/addr2line.py""]
        BuildSub[""build_subprogram_intervals""]
        LocateCode[""get_code_section_start""]
    end

    RawStack --> AddrPy
    DebugWasm --> AddrPy
    AddrPy --> LocateCode
    AddrPy --> BuildSub

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: `test-tools/addr2line/addr2line.py:68-138`, `test-tools/addr2line/README.md:28-42`

For detailed documentation on `addr2line.py`, `aot-analyzer`, `flame-graph-helper`, `binarydump`, and `dynamic-aot-debug`, see [Analysis and Debug Scripts](#10.2).

Sources: `test-tools/addr2line/addr2line.py:14-65`, `test-tools/addr2line/README.md:1-125`

---

