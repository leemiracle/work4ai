<!-- source: DeepWiki mcp.deepwiki.com · repo emproof-com/nyxstone · extra page Rust FFI Layer (NyxstoneFFI) · fetched 2026-11-16 -->

# Rust FFI Layer (NyxstoneFFI)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/rust/src/nyxstone_ffi.cpp](bindings/rust/src/nyxstone_ffi.cpp)
- [bindings/rust/src/nyxstone_ffi.hpp](bindings/rust/src/nyxstone_ffi.hpp)
- [examples/example.cpp](examples/example.cpp)

</details>



## Purpose and Scope

The Rust Foreign Function Interface (FFI) layer serves as the boundary bridge between the safe Rust API wrapper and the C++ core engine (`nyxstone`). Implemented via `bindings/rust/src/nyxstone_ffi.hpp` and `bindings/rust/src/nyxstone_ffi.cpp`, this layer leverages the `cxx` crate to provide safe data marshalling, error translation, and type conversions for assembly, disassembly, label definitions, and relocation structures across the language barrier.

Sources: `bindings/rust/src/nyxstone_ffi.hpp:1-62`, `bindings/rust/src/nyxstone_ffi.cpp:1-167`

---

## Shim Types and Data Structure Mapping

To cross the `cxx` boundary safely without exposing raw pointers or undefined layout structs, C++ shim representations of Rust-facing structures are defined. These structs mirror the data layout expected by the Rust side while encapsulating standard C++ containers (`std::string`, `std::vector`).

The mapped structures include:
*   `LabelDefinition`: Holds a `rust::str` name and `uint64_t address` [bindings/rust/src/nyxstone_ffi.cpp:7-10] (mapped to `nyxstone::LabelDefinition`).
*   `Instruction`: Encapsulates instruction address (`uint64_t`), assembly string (`rust::String`), and raw opcode bytes (`rust::Vec<uint8_t>`) [bindings/rust/src/nyxstone_ffi.cpp:12-16].
*   `Relocation`: Represents external symbol references, holding an address, kind, symbol name, addend presence flag, and signed addend [bindings/rust/src/nyxstone_ffi.cpp:38-44].
*   Result Wrappers (`ByteResult`, `InstructionResult`, `StringResult`, `AssemblyResult`, `NyxstoneResult`): Pair successful return payloads (`ok`) with error messages (`rust::String`) to safely bridge `tl::expected` error handling patterns across the FFI [bindings/rust/src/nyxstone_ffi.cpp:18-36, 46-50].

Sources: `bindings/rust/src/nyxstone_ffi.cpp:1-50`

---

## Architecture and Class Mapping

```mermaid
graph TD
    sub5["RustSafeAPI"] -->|"Invokes CXX Bridge"| sub6["NyxstoneFFI"]
    sub6 -->|"Manages"| sub7["std::unique_ptr<nyxstone::Nyxstone>"]
    sub7 -->|"Delegates to Core"| sub8["nyxstone::Nyxstone"]
    sub8 -->|"Uses"| sub9["NyxstoneBuilder"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 1: Architectural relationship between the Rust FFI shim and the C++ Core Engine.*

Sources: `bindings/rust/src/nyxstone_ffi.hpp:23-26`, `bindings/rust/src/nyxstone_ffi.cpp:52-167`

---

## The `NyxstoneFFI` Class Implementation

The `NyxstoneFFI` class acts as the opaque handle held by Rust. It owns a `std::unique_ptr<nyxstone::Nyxstone>` instance and exposes methods that map directly to the underlying C++ core engine capabilities [bindings/rust/src/nyxstone_ffi.hpp:23-53].

### Lifecycle Management
*   **Constructor**: `explicit NyxstoneFFI(std::unique_ptr<nyxstone::Nyxstone>&& nyxstone)` takes ownership of an instantiated core engine [bindings/rust/src/nyxstone_ffi.hpp:32-35].
*   **Deletion**: Copy and move constructors/assignments are explicitly deleted (`= delete`) to prevent dangling FFI pointers and thread-safety violations across the boundary [bindings/rust/src/nyxstone_ffi.hpp:38-39].
*   **Factory Function**: `create_nyxstone_ffi(rust::str triple_name, rust::str cpu, rust::str features, IntegerBase imm_style)` instantiates a new engine configuration and returns a `NyxstoneResult` containing the wrapped pointer or error string [bindings/rust/src/nyxstone_ffi.hpp:55-61].

Sources: `bindings/rust/src/nyxstone_ffi.hpp:23-61`

---

## Data Flow and Conversion Pipeline

```mermaid
graph TD
    sub10["rust::str / rust::Slice"] -->|"std::transform / std::copy"| sub11["std::string / std::vector"]
    sub11 -->|"Calls Core Method"| sub12["nyxstone::Nyxstone::assemble"]
    sub12 -->|"Returns tl::expected"| sub13["Result Mapping"]
    sub13 -->|"Extracts & Wraps"| sub14["ByteResult / InstructionResult"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Figure 2: Data conversion and execution flow across `NyxstoneFFI` methods.*

### Key Translation Methods
*   `NyxstoneFFI::assemble`: Converts input `rust::str` assembly and `rust::Slice<const LabelDefinition>` into `std::string` and `std::vector<Nyxstone::LabelDefinition>`, invokes `nyxstone->assemble`, and transforms the resulting `std::vector<uint8_t>` into a `rust::Vec<uint8_t>` encapsulated within a `ByteResult` [bindings/rust/src/nyxstone_ffi.cpp:52-68].
*   `NyxstoneFFI::assemble_to_instructions`: Maps assembly inputs and label slices to core types, calls `nyxstone->assemble_to_instructions`, and converts structured C++ `Instruction` elements into `rust::Vec<Instruction>` [bindings/rust/src/nyxstone_ffi.cpp:70-94].
*   `NyxstoneFFI::assemble_to_instructions_with_relocations`: Handles assembly, inline labels, and an extra slice of external symbol names (`rust::Slice<const rust::str> externs`), returning an `AssemblyResult` populated with both instructions and `Relocation` entries [bindings/rust/src/nyxstone_ffi.cpp:96-128].
*   `NyxstoneFFI::disassemble` and `NyxstoneFFI::disassemble_to_instructions`: Accept byte slices (`rust::Slice<const uint8_t>`), an address, and a count limit, returning formatted disassembly strings or structured instruction vectors [bindings/rust/src/nyxstone_ffi.cpp:130-165].

Sources: `bindings/rust/src/nyxstone_ffi.cpp:52-165`

---

## Thread Safety and `Send` Safety

Because `NyxstoneFFI` manages a non-thread-safe underlying LLVM MC parser and streamer state via `std::unique_ptr<nyxstone::Nyxstone>`, concurrency boundaries must be strictly enforced. The C++ `NyxstoneFFI` type is non-copyable and non-movable at the FFI boundary [bindings/rust/src/nyxstone_ffi.hpp:38-39], allowing the Rust safe wrapper layer to manage ownership semantics and enforce `Send` or `Sync` invariants correctly across thread pools.

Sources: `bindings/rust/src/nyxstone_ffi.hpp:23-40`

---

