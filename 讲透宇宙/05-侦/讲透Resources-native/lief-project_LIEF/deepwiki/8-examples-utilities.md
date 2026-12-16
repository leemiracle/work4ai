<!-- source: DeepWiki mcp.deepwiki.com · repo lief-project/LIEF · page 8 Examples & Utilities · fetched 2026-11-16 -->

# Examples & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [api/python/examples/dex_reader.py](api/python/examples/dex_reader.py)
- [api/python/examples/elf_reader.py](api/python/examples/elf_reader.py)
- [api/python/examples/macho_reader.py](api/python/examples/macho_reader.py)
- [api/python/examples/oat_reader.py](api/python/examples/oat_reader.py)
- [api/python/examples/objc_dump.py](api/python/examples/objc_dump.py)
- [api/python/examples/pe_authenticode_reader.py](api/python/examples/pe_authenticode_reader.py)
- [api/python/examples/pe_reader.py](api/python/examples/pe_reader.py)
- [api/python/examples/runtime_osx.py](api/python/examples/runtime_osx.py)
- [api/python/examples/vdex_reader.py](api/python/examples/vdex_reader.py)
- [api/python/lief/logging.pyi](api/python/lief/logging.pyi)
- [api/python/src/platforms/pyPlatform.cpp](api/python/src/platforms/pyPlatform.cpp)
- [api/python/src/pyIOStream.cpp](api/python/src/pyIOStream.cpp)
- [api/python/src/pyLIEF.cpp](api/python/src/pyLIEF.cpp)
- [api/python/src/spdlog/sinks/python_sink.h](api/python/src/spdlog/sinks/python_sink.h)
- [doc/code/python/logging.py](doc/code/python/logging.py)
- [examples/cpp/art_reader.cpp](examples/cpp/art_reader.cpp)
- [examples/cpp/dex_reader.cpp](examples/cpp/dex_reader.cpp)
- [examples/cpp/elf_add_section.cpp](examples/cpp/elf_add_section.cpp)
- [examples/cpp/elf_reader.cpp](examples/cpp/elf_reader.cpp)
- [examples/cpp/elf_strip.cpp](examples/cpp/elf_strip.cpp)
- [examples/cpp/logging.cpp](examples/cpp/logging.cpp)
- [examples/cpp/macho_builder.cpp](examples/cpp/macho_builder.cpp)
- [examples/cpp/macho_reader.cpp](examples/cpp/macho_reader.cpp)
- [examples/cpp/oat_reader.cpp](examples/cpp/oat_reader.cpp)
- [examples/cpp/pe_builder.cpp](examples/cpp/pe_builder.cpp)
- [examples/cpp/pe_reader.cpp](examples/cpp/pe_reader.cpp)
- [examples/cpp/vdex_reader.cpp](examples/cpp/vdex_reader.cpp)
- [include/LIEF/logging.hpp](include/LIEF/logging.hpp)
- [include/LIEF/platforms.hpp](include/LIEF/platforms.hpp)
- [src/MachO/Binary.tcc](src/MachO/Binary.tcc)
- [src/logging.cpp](src/logging.cpp)
- [src/logging.hpp](src/logging.hpp)
- [tests/api/test_logging.py](tests/api/test_logging.py)
- [tests/macho/test_dyld.py](tests/macho/test_dyld.py)
- [tests/pe/test_debug.py](tests/pe/test_debug.py)
- [tests/unittests/test_macho.cpp](tests/unittests/test_macho.cpp)

</details>



This section provides a high-level overview of the practical examples, command-line tools, and utility functions available in LIEF. These resources demonstrate how to parse, inspect, and modify executable formats with LIEF’s APIs, and also highlight the library's support tools for logging and debugging. The examples and utilities span multiple supported binary formats including ELF, PE, and Mach-O, and showcase usage in different programming languages such as C, C++, Python, and Rust.

For comprehensive technical detail on each category, refer to the dedicated child pages:
- [Command-line Tools & Examples](#8.1)
- [Logging & Debugging](#8.2)

---

## Command-Line Tools and Example Scripts

LIEF offers a suite of command-line utilities and example programs which serve both as functional tools and learning resources. These tools parse and display detailed information from various binary formats, illustrating the use of LIEF's APIs in real-world scenarios.

They are implemented in multiple languages — Python, C, and C++ — reflecting LIEF's multi-language API bindings.

### Binary Readers Architecture

The command-line readers follow a common architectural pattern centered around LIEF’s format detection and parsing systems:

```mermaid
flowchart TD
    U["User / Developer"] --> CLI["CLI Tool Entry Point"]
    CLI --> Parser["LIEF::Parser::parse()"]
    Parser --> FormatDispatch{"Format Detection"}

    FormatDispatch -->|ELF| ElfReader["ELF Reader"]
    FormatDispatch -->|PE| PeReader["PE Reader"]
    FormatDispatch -->|Mach-O| MachOReader["Mach-O Reader"]
    FormatDispatch -->|Abstract| AbstractReader["Abstract Reader"]

    ElfReader --> ELF_API["LIEF::ELF::Binary"]
    PeReader --> PE_API["LIEF::PE::Binary"]
    MachOReader --> MACHO_API["LIEF::MachO::Binary"]
    AbstractReader --> LIEF_API["LIEF::Binary"]
```

This diagram shows the flow from invocation by a user to the appropriate binary parser and how each reader leverages specific API classes of the corresponding format. The abstract reader provides a unified interface independent of format.

Sources: [examples/python/abstract_reader.py:39-80](), [examples/c/ELF/Binary.cpp:62-73](), [examples/python/elf_reader.py:51-96]()

### Abstract Reader (`abstract_reader.py`)

- Uses the generic `lief.Binary` interface for cross-format symbol and section inspection.
- Prints header info (architecture, entry point, bitness), lists sections with entropy and size, and aggregates import/export symbols across all supported formats.

This example is valuable for users needing format-agnostic binary inspection.

### Format-Specific Readers

- **ELF reader:** Explores ELF headers, segments, dynamic entries, notes, symbols, and architecture-specific flags. Supports detailed features like symbol versioning and relocation info.
- **PE reader:** Inspects DOS/PE/Optional headers, sections, imports, exports, resources, TLS, and authenticode security attributes.
- **Mach-O reader:** Handles Mach-O headers, load commands, segments, symbols, and Apple-specific dyld-related information.

Each reader renders the binary structures as formatted tables, mimicking the output of standard tools like `readelf`, `dumpbin`, or `otool`.

Sources: [examples/python/elf_reader.py:50-129](), [examples/c/elf_reader.c:15-20](), [examples/python/pe_reader.py:50-129](), [examples/c/pe_reader.c:15-23](), [examples/python/macho_reader.py:69-130]()

### Language and Integration Examples

- **C/C++**: Examples like `elf_reader.cpp` and `pe_reader.cpp` demonstrate use of the C/C++ API, including binary parsing and data access patterns.
- **Python**: Python scripts leverage the nanobind bindings to utilize the entire LIEF API in an idiomatic Python style.
- **Rust**: The `lief-patchelf` Rust tool shows integration using the Rust bindings, enabling binary patching utilities in a modern language ecosystem.
- **CMake Integration**: Examples include CMake projects illustrating how to compile and link executables against LIEF libraries.

For detailed implementations and usage guidance, refer to the child page [Command-line Tools & Examples](#8.1).

---

## Logging and Debugging Utilities

LIEF incorporates a sophisticated logging subsystem and debugging utilities that provide insight into internal operations, enable controlled verbosity, and facilitate troubleshooting.

### Logging System Highlights

- Built on the widely-used [`spdlog`](https://github.com/gabime/spdlog) library, providing performant multi-threaded logging.
- Supports hierarchical log levels: `Off`, `Trace`, `Debug`, `Info`, `Warn`, `Err`, `Critical`.
- Defaults to warning level, printing only non-critical or severe issues unless configured otherwise.
- Adaptive sinks based on platform:
  - Android: Uses Android logcat sink.
  - iOS: Basic file logger.
  - Others: Stderr colored output.
- Dynamically adjustable logging path and level at runtime.
- Scoped logger contexts allowing temporary log level changes, useful for fine-grained debugging.
- Also provides logging support integrated into Python bindings with a special Python sink printing to standard error.

| Log Level | Intended Use Case                  | Typical Usage                  |
|-----------|----------------------------------|-------------------------------|
| Trace     | Detailed parsing and tracing logs| Development, in-depth debug   |
| Debug     | General debug messages            | Enable when debugging issues  |
| Info      | Informational messages            | High-level status reporting   |
| Warn      | Non-fatal recoverable conditions | Default warning messages      |
| Err       | Errors in parsing or modification| Errors needing attention      |
| Critical  | Severe errors causing abort      | Fatal conditions              |
| Off       | Disable logging                  | No logs                       |

```mermaid
flowchart TD
    User_API["User Calls LIEF API"]
    User_API --> LoggingSys["LIEF::logging::Logger"]
    LoggingSys --> spdlog["spdlog Logger & Sinks"]

    spdlog --> AndroidSink["Android Sink (Android only)"]
    spdlog --> FileSink["File Sink (iOS, Optional)"]
    spdlog --> StderrSink["Stderr Colored Sink (Others)"]

    PythonBindings["Python API"] --> PythonSink["Python Sink (spdlog)"]
```

Sources: [src/logging.cpp:16-254](), [src/logging.hpp:31-235](), [api/python/src/pyLIEF.cpp:100-211](), [api/python/src/spdlog/sinks/python_sink.h:1-74](), [tests/api/test_logging.py:1-40]()

### Debugging Utilities

- Error handling in examples is often wrapped with decorators like `exceptions_handler` to catch and report runtime exceptions gracefully without crashing.
- Logging macros (`LIEF_DEBUG`, `LIEF_ERR`, etc.) provide concise instrumentation for code tracing.
- The logging system can be reset, reconfigured, or scoped to different verbosity.
- Runtime platform detection enables optimal logging sink configuration per environment.

These utilities collectively enhance development workflows by allowing developers to monitor LIEF’s internal behavior and surface issues effectively.

For extensive coverage, see the child page [Logging & Debugging](#8.2).

---

## Summary

LIEF’s examples and utilities offer a practical, production-ready glimpse into the capabilities of the library. The command-line readers demonstrate real-world data extraction and inspection patterns tailored for each binary format while preserving cross-format abstraction. Meanwhile, the logging and debugging infrastructure provides foundational support to ensure reliability and developer productivity.

This layered approach—combining practical tools with foundational utilities—supports both end-users analyzing files and engineers integrating or extending LIEF’s core functionality.

---

# References and Sources

- Examples of abstract and format-specific readers: 
  - [examples/python/abstract_reader.py:30-80]()
  - [examples/python/elf_reader.py:50-130]()
  - [examples/python/pe_reader.py:48-130]()
  - [examples/python/macho_reader.py:60-130]()
  - [examples/c/elf_reader.c:15-20]()
  - [examples/c/pe_reader.c:15-23]()
- Logging system implementation and interface:
  - [src/logging.cpp:16-254]()
  - [src/logging.hpp:31-235]()
  - [include/LIEF/logging.hpp:31-230]()
- Python binding logging integrations:
  - [api/python/src/pyLIEF.cpp:90-211]()
  - [api/python/src/spdlog/sinks/python_sink.h:1-74]()
- Logging tests example:
  - [tests/api/test_logging.py:10-40]()
- Platform detection for sinks:
  - [include/LIEF/platforms.hpp:30-60]()

---

# Child Pages

- [Command-line Tools & Examples](#8.1) — Details on readers, tools, example programs, and integration guidelines.  
- [Logging & Debugging](#8.2) — Internal logging system, Python sink, debug tools, platform abstractions, and profiling infrastructure.

---

