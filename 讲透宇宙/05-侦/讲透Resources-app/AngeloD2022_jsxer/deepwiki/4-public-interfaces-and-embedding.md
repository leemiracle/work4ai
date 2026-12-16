<!-- source: DeepWiki mcp.deepwiki.com · repo AngeloD2022/jsxer · page 4 Public Interfaces and Embedding · fetched 2026-11-16 -->

# Public Interfaces and Embedding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [bindings/python/decompiler.py](bindings/python/decompiler.py)
- [include/jsxer.h](include/jsxer.h)
- [src/dll/library.cpp](src/dll/library.cpp)
- [src/dll/library.h](src/dll/library.h)
- [tests/src/common.h](tests/src/common.h)
- [tests/src/exp.cpp](tests/src/exp.cpp)
- [tests/src/n2s-formatting.cpp](tests/src/n2s-formatting.cpp)

</details>



## Purpose and Scope

The `jsxer` project provides multiple public interfaces to expose its decompilation engine to end-users, automated workflows, and foreign function interfaces (FFIs). At the core of all consumption models is the C++ function `jsxer::decompile` defined in `include/jsxer.h:20-24`. 

This page offers a high-level overview of the available consumption vectors: the command-line utility, the shared library C API (`src/dll/library.h`), and the Python ctypes bindings (`bindings/python/decompiler.py`). For deep technical specifics, argument parsing mechanics, or buffer allocation patterns, consult the respective child pages.

```mermaid
graph TD
  UserCLI["End User / CLI"] --> CLIModule["jsxer-cli src/cli"]
  CLIModule --> CoreDecompile["jsxer::decompile() include/jsxer.h"]
  
  PythonScript["Python Script bindings/python/decompiler.py"] --> CTypes["ctypes CDLL wrapper"]
  CTypes --> DllApi["decompile() src/dll/library.cpp"]
  DllApi --> CoreDecompile
  
  subgraph CodeEntitySpace["Code Entity Space"]
    CoreDecompile
    DllApi
  end
  
  subgraph InterfaceSpace["Interface Space"]
    CLIModule
    PythonScript
    CTypes
  end
```
Sources: `include/jsxer.h:20-24`, `src/dll/library.cpp:5-34`, `bindings/python/decompiler.py:45-54`

---

## 4.1 Command Line Interface

The command-line interface (CLI) is the primary standalone target for users decompiler JSXBIN files directly from a shell. It manages argument parsing via CLI11, reads input files containing the `@JSXBIN@` signature header, resolves output paths, handles symbol unblinding flags (`--unblind`), and writes the reconstructed JavaScript source code to disk or standard output.

For full implementation details, argument flags, and file I/O utilities, see [Command Line Interface](#4.1).

Sources: `include/jsxer.h:20-24`, `tests/src/exp.cpp:1-14`

---

## 4.2 Shared Library C API and Python Bindings

To allow embedding `jsxer` into other programming languages and runtimes, the codebase compiles a shared library (`jsxer-dll`) exposing a clean C ABI via `src/dll/library.h`. Functions exported through this layer are decorated with platform-specific visibility macros (`ESD_PUBLIC_API`) to ensure correct symbol export on Windows, Linux, and macOS platforms.

```mermaid
sequenceDiagram
    participant PyScript as "bindings/python/decompiler.py"
    participant DLLAPI as "decompile() src/dll/library.cpp"
    participant CoreEngine as "jsxer::decompile() include/jsxer.h"

    PyScript->>DLLAPI: "decompile(input, in_len, NULL, &out_size, unblind)"
    Note over DLLAPI,CoreEngine: "Phase 1: Determine required output buffer size"
    DLLAPI->>CoreEngine: "jsxer::decompile(compiled, decompiled, unblind)"
    CoreEngine-->>DLLAPI: "Return status & decompiled length"
    DLLAPI-->>PyScript: "Populate out_size"
    
    PyScript->>DLLAPI: "decompile(input, in_len, output_buffer, &out_size, unblind)"
    Note over DLLAPI,CoreEngine: "Phase 2: Perform actual string copy into buffer"
    DLLAPI->>CoreEngine: "jsxer::decompile(compiled, decompiled, unblind)"
    CoreEngine-->>DLLAPI: "Return decompiled string"
    DLLAPI-->>PyScript: "Success code (0)"
```
Sources: `src/dll/library.cpp:5-34`, `src/dll/library.h:7-25`, `bindings/python/decompiler.py:57-89`

The Python bindings (`bindings/python/decompiler.py`) utilize Python's built-in `ctypes` module to load the compiled shared library dynamically based on the host operating system. It implements a two-phase buffer protocol where the caller first queries the required output length before allocating a matching string buffer for the final payload.

For complete details on the C signature, export macros, and ctypes integration routines, see [Shared Library C API and Python Bindings](#4.2).

Sources: `src/dll/library.h:7-25`, `bindings/python/decompiler.py:9-90`

---

