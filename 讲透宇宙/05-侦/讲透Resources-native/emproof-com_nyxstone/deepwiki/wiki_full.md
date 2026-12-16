# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [SECURITY.md](SECURITY.md)
- [images/demo.svg](images/demo.svg)

</details>



## Purpose and Scope

Nyxstone is a fast assembly and disassembly library built on top of LLVM's Machine Code (MC) layer [README.md:8](). It provides a C++ core engine alongside safe Rust crates and Python bindings [README.md:8](), supporting any architecture shipped with the linked LLVM version without requiring external patches to the LLVM source tree [README.md:8](). 

This page serves as the high-level parent overview of the Nyxstone project, outlining its core architecture, supported environments, and navigation to detailed child pages.

Sources: [README.md:8-8]()

---

## Core Architecture Map

The Nyxstone library bridges high-level language interfaces down to LLVM's MC layer through a dedicated C++ engine and an FFI boundary. 

```mermaid
graph TD
    subgraph "Language Bindings"
        Py[Pybind11Module]
        Rs[RustCrate]
    end
    subgraph "FFI Shim"
        FFI[NyxstoneFFI]
    end
    subgraph "C++ Core Engine"
        Builder[NyxstoneBuilder]
        Engine[Nyxstone]
        Streamer[ELFStreamerWrapper]
    end
    subgraph "LLVM Backend"
        LLVM[LLVMMCLayer]
    end
    
    Py --> FFI
    Rs --> FFI
    FFI --> Builder
    Builder --> Engine
    Engine --> Streamer
    Streamer --> LLVM
```
*Figure 1: High-level architectural mapping of Nyxstone components from language bindings to LLVM MC.*

Sources: [README.md:8-8]()

---

## Supported LLVM Versions and Targets

Nyxstone supports **LLVM major versions 15 through 20** [README.md:61](). The build system resolves LLVM installations using the following order of precedence [README.md:63-68]():

1. The `$NYXSTONE_LLVM_PREFIX` environment variable (if specified) [README.md:65]().
2. Standard per-major install paths (`/usr/lib/llvm-<N>`, Homebrew prefixes on macOS/Linux) [README.md:66]().
3. CMake's default `find_package(LLVM)` mechanism [README.md:67]().

Nyxstone supports every architecture target provided by the linked LLVM build (including x86, ARM, AArch64, MIPS, and RISC-V) [README.md:30](), with primary development and testing focused on `x86_64`, `AArch64`, and `ARM32` [README.md:53]().

Sources: [README.md:30-53](), [README.md:60-69]()

---

## Child Pages

For comprehensive technical details, implementation specifics, and usage instructions, refer to the following child pages:

- **[Getting Started and Building](#1.1)** — Detailed prerequisites, installing LLVM across different operating systems, utilizing `NYXSTONE_LLVM_PREFIX`, configuring the CMake build, and compiling components [README.md:59-104]().
- **[CLI Tool and Examples](#1.2)** — Using the `nyxstone` command-line interface for instruction assembly/disassembly, handling labels, parsing hex inputs, and integrating C++/Rust example code [README.md:105-150]().

Sources: [README.md:55-150]()

---

# Page: Getting Started and Building

# Getting Started and Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [bindings/rust/examples/benchmark.rs](bindings/rust/examples/benchmark.rs)
- [cmake/FindLLVM-Wrapper.cmake](cmake/FindLLVM-Wrapper.cmake)
- [examples/benchmark.cpp](examples/benchmark.cpp)
- [tool/install-llvm.sh](tool/install-llvm.sh)

</details>



## Purpose and Scope
This document details the build infrastructure, dependency resolution mechanisms, and compilation workflow for the Nyxstone library and its associated command-line interface (CLI) and examples. It covers LLVM version compatibility (major versions 15 through 20), environment variable configuration via `NYXSTONE_LLVM_PREFIX`, the custom `FindLLVM-Wrapper.cmake` CMake module, and target definitions in `CMakeLists.txt`.

Sources: [README.md:59-69](), [CMakeLists.txt:1-97](), [cmake/FindLLVM-Wrapper.cmake:1-42]()

---

## LLVM Prerequisites and Version Resolution
Nyxstone relies directly upon standard LLVM libraries without patching the LLVM source tree. It supports LLVM major versions 15 through 20 [README.md:8,61]. 

The build system resolves LLVM via a strict fallback order implemented in `cmake/FindLLVM-Wrapper.cmake`:
1. If the environment variable `NYXSTONE_LLVM_PREFIX` is defined, CMake disables default package root paths, system paths, and environment path lookups (`CMAKE_FIND_USE_PACKAGE_ROOT_PATH`, `CMAKE_FIND_USE_CMAKE_SYSTEM_PATH`, `CMAKE_FIND_USE_SYSTEM_ENVIRONMENT_PATH` set to `OFF`), forcing `find_package(LLVM)` to scan only the provided prefix [CMakeLists.txt:22-32, cmake/FindLLVM-Wrapper.cmake:37-43].
2. If `NYXSTONE_LLVM_PREFIX` is unset, the wrapper probes known per-major installation layouts in newest-first order (`/usr/lib/llvm-<MAJOR>`, `/opt/homebrew/opt/llvm@<MAJOR>`, `/usr/local/opt/llvm@<MAJOR>`, `/opt/brew/opt/llvm@<MAJOR>`) [cmake/FindLLVM-Wrapper.cmake:43-59].
3. Standard CMake `find_package(LLVM)` default search paths [README.md:63-68].

If the resolved LLVM version does not fall within the permitted whitelist (`ALLOWED_LLVM_MAJORS` containing `20`, `19`, `18`, `17`, `16`, `15`), the configuration step terminates with a fatal error [cmake/FindLLVM-Wrapper.cmake:35-72].

```mermaid
graph TD
    EnvCheck["Check ENV{NYXSTONE_LLVM_PREFIX}"] -->|"Defined"| PinPrefix["Disable system paths & set CMAKE_PREFIX_PATH"]
    EnvCheck -->|"Unset"| ProbeLayouts["Probe /usr/lib/llvm-N and Homebrew paths newest-first"]
    PinPrefix --> FindLLVM["find_package(LLVM CONFIG)"]
    ProbeLayouts --> FindLLVM
    FindLLVM --> CheckVersion{"LLVM_VERSION_MAJOR in ALLOWED_LLVM_MAJORS?"}
    CheckVersion -->|"Yes (15-20)"| Success["Configure LLVM-Wrapper interface target"]
    CheckVersion -->|"No"| FatalError["message(FATAL_ERROR Unsupported LLVM version)"]

    sub5["Sources: [CMakeLists.txt:22-32](), [cmake/FindLLVM-Wrapper.cmake:35-72]()"]
    style sub5 fill:none,stroke:none
```
Sources: [README.md:59-69](), [CMakeLists.txt:22-32](), [cmake/FindLLVM-Wrapper.cmake:35-72]()

---

## CMake Build System and `FindLLVM-Wrapper`
The root `CMakeLists.txt` initializes the project, enforces out-of-tree builds, and configures compiler flags, include directories, and link targets [CMakeLists.txt:1-74].

### `FindLLVM-Wrapper` Mechanics
The custom CMake module `cmake/FindLLVM-Wrapper.cmake` generates an `INTERFACE IMPORTED` target named `LLVM-Wrapper` [cmake/FindLLVM-Wrapper.cmake:102-105]. This target encapsulates:
* System include directories pointing to LLVM headers (`LLVM_INCLUDE_DIRS`) [cmake/FindLLVM-Wrapper.cmake:103].
* Mapped LLVM component libraries (`llvm_map_components_to_libnames`) or dynamic libraries (`LLVM_LINK_LLVM_DYLIB`) [cmake/FindLLVM-Wrapper.cmake:83-92].
* Compile definitions propagated from LLVM (`LLVM_DEFINITIONS`) [cmake/FindLLVM-Wrapper.cmake:105].
* Platform-specific workarounds, such as stripping `diaguids.lib` under Windows MSVC builds and applying C++ standard compile features (`cxx_std_17`) [cmake/FindLLVM-Wrapper.cmake:108-136].

### Core Library Target (`nyxstone`)
The core C++ library target `nyxstone` is defined by globbing source and header files under `src/` and `include/` [CMakeLists.txt:46-58]. It links against `LLVM-Wrapper` and exposes build interfaces for include directories (`include/` and `vendor/`) [CMakeLists.txt:64-70]. Optional address and undefined sanitizers can be enabled via the `NYXSTONE_SANITIZERS` CMake option [CMakeLists.txt:18,53-56].

```mermaid
graph TD
    RootCMake["CMakeLists.txt"] --> CheckOutOfTree["Verify CMAKE_SOURCE_DIR != CMAKE_BINARY_DIR"]
    RootCMake --> FindWrapper["find_package(LLVM-Wrapper)"]
    FindWrapper --> FindLLVMConfig["FindLLVM.cmake (via NYXSTONE_LLVM_PREFIX or probed layouts)"]
    FindLLVMConfig --> CreateWrapper["Add INTERFACE library target LLVM-Wrapper"]
    RootCMake --> LibTarget["add_library(nyxstone src/*.cpp include/*.h)"]
    LibTarget --> LinkWrapper["target_link_libraries(nyxstone PUBLIC LLVM-Wrapper)"]
    RootCMake --> BinTargets["If NYXSTONE_BUILD_EXAMPLES: add nyxstone-bin, example, benchmark"]

    sub6["Sources: [CMakeLists.txt:1-97](), [cmake/FindLLVM-Wrapper.cmake:1-141]()"]
    style sub6 fill:none,stroke:none
```
Sources: [CMakeLists.txt:1-97](), [cmake/FindLLVM-Wrapper.cmake:1-141]()

---

## Building the CLI and Examples
When `NYXSTONE_BUILD_EXAMPLES` is enabled (default when top-level), CMake compiles three binary targets [CMakeLists.txt:17,75-97]:
* `nyxstone-bin`: Built from `examples/nyxstone-cli.cpp` and output as the `nyxstone` executable [CMakeLists.txt:76-82]. Provides command-line assembly and disassembly [README.md:116-150].
* `example`: Built from `examples/example.cpp` to demonstrate programmatic usage of the C++ API [CMakeLists.txt:84-87].
* `benchmark`: Built from `examples/benchmark.cpp` to measure operations-per-second performance across architectures (`x86_64`, `x86_32`, `aarch64`, `armv8m`) [CMakeLists.txt:89-92, examples/benchmark.cpp:25-38].

### Compilation Instructions
To configure and build the project and its CLI tool:

```bash
git clone https://github.com/emproof-com/nyxstone
cd nyxstone
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

To pin a specific LLVM installation directory (e.g., LLVM 20 installed via Homebrew or compiled from source):
```bash
export NYXSTONE_LLVM_PREFIX="$(brew --prefix llvm@20)"
cmake -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

Testing integration is wired through CTest:
```bash
cd build
ctest --output-on-failure
```
This executes `TestExample` and the CLI test script `tool/test-cli.sh` [CMakeLists.txt:94-97].

Sources: [README.md:105-114](), [CMakeLists.txt:75-97](), [examples/benchmark.cpp:1-156]()

---

# Page: CLI Tool and Examples

# CLI Tool and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/rust/examples/cli.rs](bindings/rust/examples/cli.rs)
- [bindings/rust/examples/usage.rs](bindings/rust/examples/usage.rs)
- [bindings/rust/src/nyxstone_ffi.hpp](bindings/rust/src/nyxstone_ffi.hpp)
- [examples/example.cpp](examples/example.cpp)
- [examples/nyxstone-cli.cpp](examples/nyxstone-cli.cpp)
- [tool/test-cli.sh](tool/test-cli.sh)

</details>



## Purpose and Scope
This section details the command-line interface (CLI) applications provided with Nyxstone, along with comprehensive programming examples demonstrating how to embed and use Nyxstone in both C++ and Rust codebases. It covers command-line option parsing, architecture aliases, hex-encoded byte decoding, label syntax mapping, and core engine invocation patterns.

Sources: `examples/nyxstone-cli.cpp:1-50`, `bindings/rust/examples/cli.rs:1-65`, `examples/example.cpp:1-137`

---

## C++ CLI Tool (`nyxstone-cli`)
The primary C++ CLI tool, implemented in `examples/nyxstone-cli.cpp`, leverages the `argh` argument parsing library and `tl::expected` for error handling. It allows users to assemble assembly text into machine code bytes or instructions, or disassemble raw hex-encoded byte streams back into assembly.

### Command-Line Options and Usage
The tool supports target specification, CPU variants, feature flags, starting memory addresses, label definitions, and mode switches:
- `-t`, `--triple`: Specifies the LLVM target triple or shorthand alias (e.g., `x86_64`, `aarch64`) [examples/nyxstone-cli.cpp:28-45].
- `-c`, `--cpu`: Specifies the LLVM CPU specifier [examples/nyxstone-cli.cpp:29].
- `-f`, `--features`: Provides architectural feature strings (e.g., `+mte,-neon`) [examples/nyxstone-cli.cpp:30].
- `-p`, `--address`: Sets the base virtual memory address for the PC [examples/nyxstone-cli.cpp:31].
- `-l`, `--labels`: Defines custom label-to-address mappings for assembly [examples/nyxstone-cli.cpp:32].
- `-d`, `--disassemble`: Switches pipeline from assembly mode to disassembly mode [examples/nyxstone-cli.cpp:33].
- `-b`, `--bytes-only`: Outputs only raw hexadecimal bytes rather than formatted instruction disassembly blocks [examples/nyxstone-cli.cpp:34].

### Argument Parsing and Hex Decoding
Options are processed by `Options::parse`, which validates the input parameters and initializes a `NyxstoneBuilder` instance [examples/nyxstone-cli.cpp:67-126]. When running in disassembly mode (`-d`), input byte strings pass through `decode_instruction_bytes()`. This function strips whitespace to support round-tripping of Nyxstone's own string output back into the disassembler:

```cpp
std::vector<uint8_t> decode_instruction_bytes(std::string hex_string)
{
    hex_string.erase(std::remove_if(hex_string.begin(), hex_string.end(), isspace), hex_string.end());
    // ...
}
```[examples/nyxstone-cli.cpp:188-193]

### Diagram: CLI Execution Flow (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    UserCommand["User CLI Invocation"] --> ParseOpts["Options::parse()"]
    ParseOpts --> CheckMode{{"options.disassemble"}}
    CheckMode -- True --> DecodeBytes["decode_instruction_bytes()"]
    DecodeBytes --> DisasmCall["nyxstone->disassemble_to_instructions()"]
    CheckMode -- False --> CheckBytesOnly{{"options.bytes_only"}}
    CheckBytesOnly -- True --> AssembleBytes["nyxstone->assemble()"]
    CheckBytesOnly -- False --> AssembleInstr["nyxstone->assemble_to_instructions()"]
    
    AssembleBytes --> PrintBytes["print_bytes()"]
    AssembleInstr --> PrintInstr["print_instructions()"]
    DisasmCall --> PrintInstr
    
    sub5["Code Entities"]
    ParseOpts -.-> OptionsStruct["struct Options"]
    AssembleBytes -.-> NyxBuilder["class NyxstoneBuilder"]
    DisasmCall -.-> NyxCore["class Nyxstone"]
```
Sources: `examples/nyxstone-cli.cpp:52-185`, `examples/nyxstone-cli.cpp:188-193`

---

## Rust CLI Alternative (`nyxstone-cli-rs`)
A secondary CLI utility written in Rust (`bindings/rust/examples/cli.rs`) provides equivalent command-line capabilities using the `clap` crate. It implements command-line subcommands for `Assemble` and `Disassemble` [bindings/rust/examples/cli.rs:12-26].

### Key Rust CLI Components
- **`Args` Structure**: Manages top-level flags like `--architecture`, `--address`, `--cpu`, and `--features` [bindings/rust/examples/cli.rs:29-64].
- **`Disassembly` Parser**: Implements `std::str::FromStr` to parse bracketed or spaced hexadecimal byte representations (e.g., `[48, 31, c0]`) into a `Vec<u8>` vector [bindings/rust/examples/cli.rs:110-137].
- **`parse_label` Utility**: Parses `key=value` string pairs, converting addresses using base-aware integer parsers (`parse_maybe_hex`) [bindings/rust/examples/cli.rs:148-166].

Sources: `bindings/rust/examples/cli.rs:1-167`

---

## C++ Core Programming Examples (`example.cpp`)
The integration test and demonstration suite in `examples/example.cpp` illustrates programmatic usage patterns of the C++ `Nyxstone` API.

### Core Usage Patterns
1. **Basic Assembly**: Assembling instructions to raw byte vectors using `NyxstoneBuilder("x86_64")` and `nyxstone->assemble()` [examples/example.cpp:11-16].
2. **Instruction Inspection**: Extracting structured instruction metadata via `assemble_to_instructions()`, which returns tuples containing addresses, assembly strings, and machine byte vectors [examples/example.cpp:23-34].
3. **Inline and External Labels**: Assembling control-flow instructions with local label declarations (`je .label; nop; .label:`) or external map definitions (`{ Nyxstone::LabelDefinition { ".label", 0x100 } }`) [examples/example.cpp:36-51].
4. **Relocation Extraction**: Handling unresolved symbols via `assemble_to_instructions_with_relocations()`, which returns both instructions and ELF relocation descriptors (`Nyxstone::Relocation`) with computed addends [examples/example.cpp:53-67].
5. **Disassembly Control**: Translating binary buffers back into assembly strings using `disassemble()` with strict instruction count limits [examples/example.cpp:69-92].
6. **Architecture Configuration**: Reconfiguring engines for specific targets like `thumbv8` with customized immediate printing styles (`IntegerBase::HexPrefix`) and extension flags (`+mve.fp,+fp16`) [examples/example.cpp:111-133].

### Diagram: API Pipeline Mapping (Natural Language Space to Code Entity Space)
```mermaid
graph TD
    ClientCode["Client Application Code"] --> Builder["NyxstoneBuilder"]
    Builder --> EngineInstance["Nyxstone Engine"]
    
    EngineInstance --> CallAssemble["assemble() / assemble_to_instructions()"]
    EngineInstance --> CallReloc["assemble_to_instructions_with_relocations()"]
    EngineInstance --> CallDisasm["disassemble()"]
    
    subgraph CoreEngine ["include/nyxstone.h Entities"]
        CallAssemble --> ImplAssembler["assemble_impl()"]
        CallReloc --> ImplReloc["assemble_with_relocations_impl()"]
        CallDisasm --> ImplDisasm["disassemble_impl()"]
    end
```
Sources: `examples/example.cpp:1-137`

---

## Rust API Usage Examples (`usage.rs`)
The Rust integration example (`bindings/rust/examples/usage.rs`) showcases safe idiomatic wrappers around the CXX-bridged FFI layer.

### Example Operations
- Instantiating the engine with `Nyxstone::new("x86_64", NyxstoneConfig::default())` [bindings/rust/examples/usage.rs:11].
- Assembling multi-instruction strings with hash-map label mappings (`HashMap::from([(".label", 0x1200)])`) [bindings/rust/examples/usage.rs:13-17].
- Disassembling raw byte slices and asserting output equality [bindings/rust/examples/usage.rs:24-30].
- Configuring integer representation styles (`IntegerBase::HexPrefix`) within `NyxstoneConfig` [bindings/rust/examples/usage.rs:32-41].

Sources: `bindings/rust/examples/usage.rs:1-45`

---

## CLI Smoke Testing Script (`test-cli.sh`)
Automated verification of the CLI is handled by `tool/test-cli.sh`. The script performs round-trip sanity checks by assembling instruction blocks (`cmp rax, rbx; inc rax; ...`) into machine bytes, extracting raw bytes via `--bytes-only`, disassembling those bytes back into text, and comparing semantic equivalence against the original assembly string [tool/test-cli.sh:5-25].

Sources: `tool/test-cli.sh:1-26`

---

# Page: C++ Core Engine

# C++ Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/nyxstone.h](include/nyxstone.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



The C++ Core Engine provides the foundational LLVM MC-based assembler and disassembler library for Nyxstone. Located in `include/` and `src/`, this core component abstracts away the complexities and stateful behaviors of LLVM's Machine Code (MC) layer, providing clean, thread-safe APIs for assembling assembly strings into raw bytes or rich instruction metadata, and disassembling raw binary buffers back into readable assembly.

This page serves as a high-level architectural overview of the C++ core library. For in-depth technical details, consult the child pages:
- [Public API: Nyxstone and NyxstoneBuilder](#2.1)
- [Assembly Pipeline](#2.2)
- [Disassembly Pipeline](#2.3)

---

## Core Components and Architecture

The core C++ library bridges high-level architecture specifications with LLVM's internal target registry and MC parser/assembler infrastructure. The engine initialization is managed by `NyxstoneBuilder`, which configures target features, CPU parameters, and instruction formatting styles before producing a thread-safe `Nyxstone` engine instance [src/nyxstone.cpp:51-171]().

```mermaid
graph TD
    UserConfig["User Configuration"] -->|configure| Builder["NyxstoneBuilder\n(src/nyxstone.cpp)"]
    Builder -->|initializes| TargetReg["llvm::TargetRegistry"]
    TargetReg -->|creates| Engine["Nyxstone Engine\n(include/nyxstone.h)"]
    Engine -->|uses| Streamer["ELFStreamerWrapper\n(src/ELFStreamerWrapper.h)"]
    Engine -->|uses| TextObj["TextOnlyObjectFileInfo\n(include/nyxstone.h)"]

    style Builder fill:none,stroke:#000,stroke-width:1px
    style Engine fill:none,stroke:#000,stroke-width:1px
    style Streamer fill:none,stroke:#000,stroke-width:1px
    style TextObj fill:none,stroke:#000,stroke-width:1px
```
*Sources: [include/nyxstone.h:23-37](), [src/nyxstone.cpp:51-171]()*

---

## Sub-Topics and Child Pages

### 1. Public API and Configuration
The public interface centers around `NyxstoneBuilder`, which uses a fluent builder pattern to set target triples, CPU variants, feature flags, and integer/immediate bases (`NyxstoneBuilder::IntegerBase`). Upon calling `build()`, it constructs the necessary LLVM register, assembler, and subtarget information, returning a `tl::expected<std::unique_ptr<Nyxstone>, std::string>` container to manage errors safely without exceptions [include/nyxstone.h:43-150](), [src/nyxstone.cpp:51-171]().

For details, see [Public API: Nyxstone and NyxstoneBuilder](#2.1).

*Sources: [include/nyxstone.h:43-150](), [src/nyxstone.cpp:51-171]()*

### 2. Assembly Pipeline
The assembly pipeline (`assemble_impl`) coordinates parsing, layout calculation, and byte emission. To optimize overhead, Nyxstone bypasses standard LLVM object file initializations via `TextOnlyObjectFileInfo`, registering only the `.text` section [include/nyxstone.h:23-37](). It captures output through a specialized MCELFStreamer subclass (`ELFStreamerWrapper`) which isolates instruction text and handles architecture-specific quirks [src/nyxstone.cpp:1-42]().

```mermaid
graph TD
    Input["Assembly String"] --> Parser["llvm::MCAsmParser"]
    Parser --> Streamer["ELFStreamerWrapper\n(src/ELFStreamerWrapper.h)"]
    Streamer --> Assembler["llvm::MCAssembler"]
    Assembler --> Backend["llvm::MCAsmBackend"]
    Backend --> Output["Assembled Bytes / Relocations"]

    style Parser fill:none,stroke:#000,stroke-width:1px
    style Streamer fill:none,stroke:#000,stroke-width:1px
    style Assembler fill:none,stroke:#000,stroke-width:1px
    style Backend fill:none,stroke:#000,stroke-width:1px
```
*Sources: [include/nyxstone.h:23-37](), [src/nyxstone.cpp:1-42]*

For details, see [Assembly Pipeline](#2.2), which includes:
- [ELFStreamerWrapper](#2.2.1) — Custom streamer capturing instruction text and restricting section switches.
- [Fixups, Relocations and Target Quirks](#2.2.2) — Handling AArch64 `adrp` page fixups, ARM Thumb `bkpt` prepending, and vendored LLVM target headers under `src/Target`.

*Sources: [src/nyxstone.cpp:1-42]()*, [src/ELFStreamerWrapper.h]()

### 3. Disassembly Pipeline
The disassembly pipeline utilizes `llvm::MCDisassembler` to translate raw byte vectors back into detailed instruction structures and assembly strings [include/nyxstone.h:122-150](). To prevent mutable state leakage (such as ARM Thumb `ITSTATE` flags persisting across distinct instruction boundaries), the disassembler is instantiated per-call rather than cached globally [src/nyxstone.cpp:152-161]().

For details, see [Disassembly Pipeline](#2.3).

*Sources: [include/nyxstone.h:122-150](), [src/nyxstone.cpp:152-161]()*

---

# Page: Public API: Nyxstone and NyxstoneBuilder

# Public API: Nyxstone and NyxstoneBuilder

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/nyxstone.h](include/nyxstone.h)
- [vendor/expected.hpp](vendor/expected.hpp)

</details>



This page documents the public header API of Nyxstone as exposed in `include/nyxstone.h`. It covers the builder configuration pattern, core data structures (`LabelDefinition`, `Instruction`, `Relocation`, and `AssemblyResult`), numeric representations (`IntegerBase`), error handling mechanisms utilizing `tl::expected`, and the rationale for LLVM component caching.

---

## 1. Builder Configuration and Initialization (`NyxstoneBuilder`)

Nyxstone uses a builder pattern via `NyxstoneBuilder` to configure and instantiate the core `Nyxstone` execution engine. Because initializing LLVM target registry components (`llvm::Target`, `llvm::MCRegisterInfo`, `llvm::MCAsmInfo`, `llvm::MCInstrInfo`, `llvm::MCSubtargetInfo`, `llvm::MCInstPrinter`, and `llvm::MCAsmBackend`) is computationally expensive and state-dependent, `NyxstoneBuilder` encapsulates this initialization process.

The builder accepts parameters such as the target triple, CPU string, and feature flags, queries the LLVM `TargetRegistry`, and constructs the required instruction printers and subtarget information before handing ownership over to the `Nyxstone` constructor [include/nyxstone.h:104-120]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Configuration & Target Selection"] --> BuilderPhase["Builder Initialization & Validation"]
        BuilderPhase --> EngineReady["Compiled Engine Ready"]
    end

    subgraph "Code Entity Space"
        NB["NyxstoneBuilder::build()"] --> TR["llvm::TargetRegistry::lookupTarget()"]
        TR --> RI["llvm::Target::createMCRegisterInfo()"]
        TR --> AI["llvm::Target::createMCAsmInfo()"]
        TR --> II["llvm::Target::createMCInstrInfo()"]
        TR --> SI["llvm::Target::createMCSubtargetInfo()"]
        TR --> IP["llvm::Target::createMCInstPrinter()"]
        TR --> AB["llvm::Target::createMCAsmBackend()"]
        RI & AI & II & SI & IP & AB --> NS["nyxstone::Nyxstone"]
    end

    UserConfig -.-> NB
    BuilderPhase -.-> RI
    EngineReady -.-> NS
```
*(Sources: `include/nyxstone.h`)*

---

## 2. Core Data Structures

Nyxstone defines several public data structures inside the `nyxstone::Nyxstone` class namespace to represent inputs, instructions, relocations, and assembly results [include/nyxstone.h:43-88]().

### `LabelDefinition`
Represents the absolute address mapping for a named label encountered during assembly [include/nyxstone.h:45-51]().
- `std::string name`: The identifier of the label.
- `uint64_t address`: The absolute memory address assigned to the label.

### `Instruction`
Holds disassembled or assembled instruction metadata [include/nyxstone.h:53-63]().
- `uint64_t address`: The absolute memory address of the instruction.
- `std::string assembly`: The textual representation of the assembly instruction.
- `std::vector<uint8_t> bytes`: The raw machine code bytes corresponding to the instruction.
- Implements equality comparison operator `operator==` [include/nyxstone.h:62]().

### `Relocation`
Describes a linker-resolved relocation for references to external symbols [include/nyxstone.h:65-80]().
- `uint64_t address`: The absolute address of the relocated field.
- `uint32_t type`: The object file format relocation type number (e.g., ELF `r_type`) [include/nyxstone.h:70]().
- `std::string symbol`: The name of the referenced external symbol [include/nyxstone.h:72]().
- `bool has_addend`: Indicates whether the object format stores the addend explicitly within the relocation (ELF RELA) or within the relocated instruction field [include/nyxstone.h:73-75]().
- `int64_t addend`: The explicit addend value (0 if `has_addend` is false) [include/nyxstone.h:76-77]().
- Implements equality comparison operator `operator==` [include/nyxstone.h:79]().

### `AssemblyResult`
Aggregates the complete output of an assembly pass containing external references [include/nyxstone.h:82-88]().
- `std::vector<Instruction> instructions`: List of generated instructions with byte payloads [include/nyxstone.h:85]().
- `std::vector<Relocation> relocations`: Ordered list of required external relocations [include/nyxstone.h:87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        AsmInput["Assembly Input & Labels"] --> AssemblyProcess["Nyxstone Assembly Engine"]
        AssemblyProcess --> StructuredOutput["Structured Assembly Output"]
    end

    subgraph "Code Entity Space"
        LD["nyxstone::Nyxstone::LabelDefinition"] --> API["nyxstone::Nyxstone::assemble()"]
        API --> AR["nyxstone::Nyxstone::AssemblyResult"]
        AR --> INST["std::vector<Instruction>"]
        AR --> REL["std::vector<Relocation>"]
        INST --> ISTRUCT["nyxstone::Nyxstone::Instruction"]
        REL --> RSTRUCT["nyxstone::Nyxstone::Relocation"]
    end

    AsmInput -.-> LD
    StructuredOutput -.-> AR
```
*(Sources: `include/nyxstone.h`)*

---

## 3. Numeric Representation (`IntegerBase`)

Integer formatting and base interpretations (such as hexadecimal, decimal, or binary rendering styles during disassembly and immediate printing) are managed via `IntegerBase`. This ensures consistent immediate formatting across disassembler outputs and instruction printers.

Sources: `include/nyxstone.h`

---

## 4. Error Handling with `tl::expected`

To avoid throwing C++ exceptions across FFI boundaries (such as Rust and Python bindings) while maintaining clean error propagation, Nyxstone utilizes `tl::expected` (vendored via `vendor/expected.hpp`) [include/nyxstone.h:3]().

Methods like `assemble`, `assemble_to_instructions`, and relocation-aware assembly return `tl::expected<T, std::string>` [include/nyxstone.h:132-146](). 
- On success, the expected object holds the requested type `T` (e.g., `std::vector<u8>` or `std::vector<Instruction>`).
- On failure (such as syntax errors, unknown registers, or invalid layout directives), it encapsulates a `std::string` containing the diagnostic error message.

Sources: `include/nyxstone.h`, `vendor/expected.hpp`

---

## 5. Caching Rationale and LLVM State Management

Initializing LLVM targets, register contexts, and subtarget structures involves parsing heavy configuration tables compiled into LLVM. Re-creating these structures per assembly invocation introduces severe performance degradation. 

Nyxstone solves this by caching initialized LLVM structures (`llvm::MCRegisterInfo`, `llvm::MCAsmInfo`, `llvm::MCInstrInfo`, `llvm::MCSubtargetInfo`, and `llvm::MCInstPrinter`) inside the instantiated `Nyxstone` instance. Furthermore, lightweight replacements such as `TextOnlyObjectFileInfo` are utilized instead of standard `MCObjectFileInfo` initializers to bypass unnecessary section creation overhead [include/nyxstone.h:23-37]().

Sources: `include/nyxstone.h`

---

# Page: Assembly Pipeline

# Assembly Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ELFStreamerWrapper.cpp](src/ELFStreamerWrapper.cpp)
- [src/ELFStreamerWrapper.h](src/ELFStreamerWrapper.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



## Purpose and Scope

This page describes the end-to-end assembly pipeline of Nyxstone, which transforms raw assembly strings into machine code bytes, instruction metadata, and relocation records using LLVM's Machine Code (MC) layer. 

As a parent page, this section provides a high-level architectural overview of `assemble_impl` and its associated components. For granular technical details on specialized sub-components, refer to the child pages:
- [ELFStreamerWrapper](#2.2.1) — For details on the custom `MCELFStreamer` subclass capturing instruction text and restricting section switches.
- [Fixups, Relocations and Target Quirks](#2.2.2) — For details on target-specific requirements like AArch64 `adrp` page fixups, ARM Thumb `bkpt` validation, and external symbol relocations.

Sources: `[src/nyxstone.cpp:1-175]()`, `[src/ELFStreamerWrapper.h:1-75]()`

---

## High-Level Assembly Flow (`assemble_impl`)

The assembly process is orchestrated primarily within `Nyxstone::assemble_impl` (alongside helper initialization routines in `NyxstoneBuilder::build`). When an assembly request is executed, the engine initializes an `llvm::MCContext`, sets up a target-specific object file information mapping, instantiates an assembler backend, and runs the LLVM MC parser over the input buffer.

```mermaid
graph TD
    subgraph "Natural Language Space: Assembly Pipeline"
        A["InputAssemblyString"] --> B["MCParserRun"]
        B --> C["StreamerEmission"]
        C --> D["AssemblyLayout"]
        D --> E["FixupReApplication"]
        E --> F["ByteExtraction"]
    end

    subgraph "Code Entity Space: C++ Core"
        B -->|Invokes| G["llvm::MCAsmParser"]
        C -->|Custom Streamer| H["nyxstone::ELFStreamerWrapper"]
        D -->|Computes Layout| I["llvm::MCAssembler"]
        E -->|Applies Fixups| J["llvm::MCAsmBackend"]
        F -->|Extracts Bytes| K["nyxstone::assemble_impl"]
    end
```
*Title: Assembly Pipeline Flow*

The execution sequence proceeds through the following logical phases:
1. **Context and Streamer Initialization**: An `llvm::MCContext` is established along with a custom `ELFStreamerWrapper` configured to reject non- `.text` section directives (`[src/ELFStreamerWrapper.h:63-69]()`).
2. **Parsing**: The assembly text is processed by `llvm::MCAsmParser` and target-specific asm parsers, which generate intermediate representation `llvm::MCInst` structures (`[src/nyxstone.cpp:27-28]()`).
3. **Emission**: Instructions are emitted via `ELFStreamerWrapper::emitInstruction`, capturing raw assembly syntax and tentative fragment locations (`[src/ELFStreamerWrapper.cpp:18-85]()`).
4. **Layout and Fixup Resolution**: The assembler computes fragment layouts, resolves relative branches, and applies target-specific fixups (`[src/nyxstone.cpp:12-18]()`).
5. **Byte Extraction**: Final machine code bytes are extracted, validated against expected lengths, and packaged into `Instruction` structures along with any generated `Relocation` entries (`[src/nyxstone.cpp:173-175]()`).

Sources: `[src/nyxstone.cpp:1-175]`, `[src/ELFStreamerWrapper.cpp:1-87]`, `[src/ELFStreamerWrapper.h:1-75]`

---

## Streamer and Diagnostics Integration

To intercept the emission phase and correlate emitted machine instructions with their textual representations, Nyxstone avoids standard streaming mechanisms in favor of `ELFStreamerWrapper`. This wrapper inherits from `llvm::MCELFStreamer` and enforces flat `.text`-only section constraints.

```mermaid
graph TD
    subgraph "Natural Language Space: Streamer Architecture"
        L1["InstructionEmission"] --> L2["SectionSwitchCheck"]
        L2 --> L3["TextCapture"]
    end

    subgraph "Code Entity Space: Streamer Classes"
        L1 -->|Overrides| M1["nyxstone::ELFStreamerWrapper::emitInstruction"]
        L2 -->|Overrides| M2["nyxstone::ELFStreamerWrapper::changeSection"]
        M2 -->|Validates| M3["llvm::MCContext::getObjectFileInfo"]
    end
```
*Title: Streamer and Section Restriction Architecture*

For comprehensive details on how instructions are matched to fragment byte ranges, how `.text`-only restrictions are enforced, and how diagnostics are reported, see [ELFStreamerWrapper](#2.2.1).

Sources: `[src/ELFStreamerWrapper.h:32-74]`, `[src/ELFStreamerWrapper.cpp:18-85]`

---

## Target Fixups, Relocations and Quirks

Different architectures demand specific post-processing or fixup adjustments during the assembly pipeline. Nyxstone handles these edge cases by inspecting and modifying fixup kinds or prepending necessary instructions before passing control to the standard LLVM assembler backend.

Target-specific handling includes:
- **AArch64**: Managing `adrp` page fixups and high/low PC-relative symbol calculations (`[src/nyxstone.cpp:4-5]()`).
- **ARM Thumb**: Prepending `bkpt` instructions or performing range and alignment validation (`[src/nyxstone.cpp:6]()`).
- **External Symbols**: Resolving external relocations and addends against target symbol tables.

For full implementation details on target-specific fixups, relocation mapping, and vendored headers, see [Fixups, Relocations and Target Quirks](#2.2.2).

Sources: `[src/nyxstone.cpp:1-41]()`

---

# Page: ELFStreamerWrapper

# ELFStreamerWrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ELFStreamerWrapper.cpp](src/ELFStreamerWrapper.cpp)
- [src/ELFStreamerWrapper.h](src/ELFStreamerWrapper.h)

</details>



## Purpose and Scope

The `ELFStreamerWrapper` class is a specialized subclass of LLVM's `llvm::MCELFStreamer` [src/ELFStreamerWrapper.h:32](). It acts as a bridge in Nyxstone's assembly pipeline, ensuring that all assembly passes through LLVM's full object-emission infrastructure. This grants correct relocation and fixup handling across all supported targets (such as RISC-V `%pcrel_hi`/`%pcrel_lo` or standard pseudo-instructions) [src/ELFStreamerWrapper.h:23-25](). 

On top of standard LLVM streamer behavior, `ELFStreamerWrapper` provides two primary responsibilities:
1. **Instruction and Text Capture:** Records the raw bytes and formatted assembly text for each emitted instruction sequentially, allowing final per-instruction bytes to be correctly resolved [src/ELFStreamerWrapper.h:26-28]().
2. **Section Switch Restriction:** Intercepts section changes to reject any target other than `.text`, producing an explicit diagnostic error rather than dropping bytes silently [src/ELFStreamerWrapper.h:29-31]().

Sources: `src/ELFStreamerWrapper.h:23-32`

---

## Class Design and API

`ELFStreamerWrapper` inherits from `llvm::MCELFStreamer` and overrides key virtual methods to enforce constraints and capture intermediate assembly data during emission [src/ELFStreamerWrapper.h:32]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Streamer["Assembler Streamer"] --> NL_Restrict["Section Restriction"]
        NL_Streamer --> NL_Capture["Instruction & Text Extraction"]
    end

    subgraph "CodeEntitySpace"
        CE_Base["llvm::MCELFStreamer"] --> CE_Wrapper["nyxstone::ELFStreamerWrapper"]
        CE_Wrapper --> CE_Change["nyxstone::ELFStreamerWrapper::changeSection"]
        CE_Wrapper --> CE_Emit["nyxstone::ELFStreamerWrapper::emitInstruction"]
        CE_Change --> CE_Reject["nyxstone::ELFStreamerWrapper::reject_non_text_section"]
        CE_Emit --> CE_Printer["llvm::MCInstPrinter::printInst"]
    end

    NL_Streamer -.-> CE_Wrapper
    NL_Restrict -.-> CE_Change
    NL_Capture -.-> CE_Emit
```
*Figure 1: Mapping natural language assembler streamer concepts to `ELFStreamerWrapper` code entities.*

Sources: `src/ELFStreamerWrapper.h:32-74`

---

## Section Restriction and Compatibility

Nyxstone targets flat `.text` emission. Directives like `.data` or explicit `.section` declarations are invalid in this context. `ELFStreamerWrapper` intercepts all section switches via `changeSection()` and delegates to `reject_non_text_section()` [src/ELFStreamerWrapper.h:47-69]().

```cpp
// Example of how section changes are intercepted
void changeSection(llvm::MCSection* section, const llvm::MCExpr* subsection) override {
    reject_non_text_section(section);
    llvm::MCELFStreamer::changeSection(section, subsection);
}
```

Because LLVM 19 changed the signature of `changeSection()` (modifying the subsection parameter from `const llvm::MCExpr*` to `uint32_t`), conditional compilation guards are utilized to maintain compatibility across LLVM versions [src/ELFStreamerWrapper.h:47-60]().

Sources: `src/ELFStreamerWrapper.h:47-70`

---

## Instruction Emission and Data Flow (`emitInstruction`)

When `emitInstruction()` is invoked by the parser, the wrapper performs a series of steps to extract the emitted instruction's binary representation and formatted text [src/ELFStreamerWrapper.cpp:18-85]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Emit MCInst"] --> B["Locate .text Section"]
        B --> C["Inspect Fragments"]
        C --> D["Extract Bytes & Print Text"]
    end

    subgraph "CodeEntitySpace"
        E["llvm::MCInst"] --> F["nyxstone::ELFStreamerWrapper::emitInstruction"]
        F --> G["getAssembler()"]
        G --> H["llvm::MCFragment"]
        H --> I["llvm::MCDataFragment / llvm::MCRelaxableFragment"]
        I --> J["llvm::MCInstPrinter::printInst"]
        J --> K["m_instructions->push_back"]
    end

    A -.-> E
    B -.-> G
    C -.-> H
    D -.-> J
```
*Figure 2: Data flow during `emitInstruction` execution.*

### Detailed Execution Steps:
1. **Delegation:** Calls the base `llvm::MCELFStreamer::emitInstruction(inst, sti)` method [src/ELFStreamerWrapper.cpp:18-20]().
2. **Section Resolution:** Scans the assembler instance to locate the active `.text` section. If missing, logs an error to `m_extended_error` [src/ELFStreamerWrapper.cpp:26-37]().
3. **Fragment Analysis:** Iterates through the fragments of the `.text` section, specifically checking for `llvm::MCFragment::FT_Data` and `llvm::MCFragment::FT_Relaxable` fragment kinds [src/ELFStreamerWrapper.cpp:45-57]().
4. **Byte Slicing:** Computes the length of the newly added instruction by tracking accumulated sizes, slicing the raw bytes from the fragment contents [src/ELFStreamerWrapper.cpp:58-75]().
5. **Assembly Formatting:** Uses the provided `llvm::MCInstPrinter` to format the instruction back into human-readable assembly text, normalizes whitespace, and records the resulting `Nyxstone::Instruction` object into `m_instructions` [src/ELFStreamerWrapper.cpp:77-84]().

Sources: `src/ELFStreamerWrapper.cpp:18-85`, `src/ELFStreamerWrapper.h:32-74`

---

# Page: Fixups, Relocations and Target Quirks

# Fixups, Relocations and Target Quirks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h](src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h)
- [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h](src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h)
- [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h](src/Target/ARM/MCTargetDesc/ARMFixupKinds.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



## Purpose and Scope
This leaf page documents the mechanics of fixups, relocations, and architecture-specific target quirks within the Nyxstone core engine. Specifically, it details how AArch64 page-based addressing (`adrp`) and modifier expressions are modeled, how ARM/Thumb fixup kinds and alignments are managed, how external symbol relocations are resolved or deferred, and the architectural role of the vendored LLVM target descriptor headers located under `src/Target`.

---

## 1. Vendored LLVM Target Descriptor Headers under `src/Target`
Nyxstone vendors select LLVM target descriptor headers locally within `src/Target` to enable direct interaction with target-specific fixup kinds, expression modifiers, and encoding constraints without depending on internal LLVM build-tree paths. 

The core assembler implementation in `src/nyxstone.cpp` directly consumes these vendored headers to resolve architecture-specific expression types [src/nyxstone.cpp:4-6](). For instance, `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h` defines the modifier variant kinds (such as `:lo12:` and page selectors) required for AArch64 symbol evaluations [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:9-11](). Similarly, target fixup enumeration headers define the exact integer offsets for target fixup kinds like `fixup_aarch64_pcrel_adrp_imm21` [src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:17-22]() and ARM branch/load-store fixups [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:16-121]().

Sources:
- `src/nyxstone.cpp:4-6`
- `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:1-178`
- `src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:1-66`
- `src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:1-125`

---

## 2. AArch64 `adrp` Page Fixups and Target Expressions
On AArch64 architectures, calculating 64-bit absolute or relative addresses for symbols typically requires a pair of instructions: `adrp` to load the high 21 bits of the 4K page address, followed by an immediate add or load/store instruction with a `:lo12:` modifier to supply the page offset.

Nyxstone implements this via the `llvm::AArch64MCExpr` class [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:23](). The expression variants distinguish between symbol location bases (`VK_ABS`, `VK_PREL`, `VK_GOT`) and address fragments (`VK_PAGE`, `VK_PAGEOFF`, `VK_HI12`) [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:25-51]().

```mermaid
graph TD
    NyxstoneCore[("nyxstone.cpp")] --> TargetExpr["AArch64MCExpr"]
    subgraph AArch64TargetSpace ["AArch64 Target Space"]
        TargetExpr --> VariantKind["VariantKind Enum"]
        VariantKind --> VK_PAGE["VK_PAGE (0x010)"]
        VariantKind --> VK_PAGEOFF["VK_PAGEOFF (0x020)"]
        VariantKind --> VK_NC["VK_NC (0x100 Unchecked)"]
        TargetExpr --> EvalImpl["evaluateAsRelocatableImpl"]
    end
    TargetExpr --> FixupKind["AArch64::Fixups"]
    FixupKind --> AdrpFixup["fixup_aarch64_pcrel_adrp_imm21"]
    FixupKind --> AddFixup["fixup_aarch64_add_imm12"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for AArch64 fixups and expression evaluation.*

The `AArch64MCExpr` class provides methods to verify whether an expression is checked or unchecked (`isNotChecked`), extract symbol locations (`getSymbolLoc`), and evaluate expressions against layout offsets via `evaluateAsRelocatableImpl` [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:143-168](). Fixups generated during assembly—such as `fixup_aarch64_pcrel_adrp_imm21` and `fixup_aarch64_add_imm12`—map directly to the instruction bitfields defined in `src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h` [src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:17-26]().

Sources:
- `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:23-175`
- `src/Target/AArch64/MCTargetDesc/AArch64FixupKinds.h:17-62`

---

## 3. ARM & Thumb Target Quirks: Fixups, Range, and Alignment
ARM and Thumb instruction encoding presents several target-specific quirks that the assembler pipeline must accommodate:

1. **Fixup Variations**: ARM fixups differentiate between unscaled and scaled offsets, conditional branches, and instruction-set switches (e.g., `fixup_arm_ldst_pcrel_12` vs `fixup_t2_ldst_pcrel_12` for Thumb-2) [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:16-38]().
2. **ITSTATE Leakage Prevention**: During disassembly on ARM/Thumb targets, the disassembler maintains mutable IT-block state (`ITSTATE`). Nyxstone avoids caching the `MCDisassembler` instance globally, instantiating it per call to prevent state corruption across distinct `disassemble()` executions [src/nyxstone.cpp:152-161]().
3. **Range and Alignment Validation**: Target instruction encoders and backend assemblers (`MCAsmBackend`) validate that PC-relative targets (such as `fixup_arm_thumb_bcc` or `fixup_t2_condbranch`) respect alignment rules (such as 2-byte or 4-byte boundaries) and do not exceed signed immediate bitfield bounds [src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:48-60]().

Sources:
- `src/nyxstone.cpp:152-161`
- `src/Target/ARM/MCTargetDesc/ARMFixupKinds.h:16-121`

---

## 4. External Symbol Relocations and Evaluation Flow
When assembling code containing references to external symbols (labels not defined within the immediate assembly input buffer), the expression evaluator cannot immediately resolve the target address to a concrete byte offset.

```mermaid
graph TD
    InputAssembly["Assembly String Input"] --> MCParser["MCAsmParser"]
    MCParser --> Streamer["ELFStreamerWrapper"]
    Streamer --> Assembler["MCAssembler / MCAsmBackend"]
    
    subgraph RelocationResolution ["Relocation Resolution Flow"]
        Assembler --> EvalReloc["evaluateAsRelocatableImpl"]
        EvalReloc --> IsExternal{"Symbol External?"}
        IsExternal -- Yes --> EmitReloc["Emit ELF Relocation Record"]
        IsExternal -- No --> ApplyFixup["Apply MCFixup to Fragment Bytes"]
    end

    EmitReloc --> OutputBytes["AssemblyResult Bytes & Relocations"]
    ApplyFixup --> OutputBytes

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: Assembly pipeline flow demonstrating external symbol relocation handling.*

During the layout and object emission stages, target expression evaluators like `AArch64MCExpr::evaluateAsRelocatableImpl` check whether the target symbol is bound or external [src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:165-168](). If the symbol is external, evaluation yields an unresolved relocation entry rather than a hard failure. The `ELFStreamerWrapper` captures these fixups and translates them into explicit `Relocation` structures returned to the caller in the `AssemblyResult` structure.

Sources:
- `src/nyxstone.cpp:1-175`
- `src/Target/AArch64/MCTargetDesc/AArch64MCExpr.h:165-168`

---

# Page: Disassembly Pipeline

# Disassembly Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/nyxstone.h](include/nyxstone.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



## Purpose and Scope

The disassembly pipeline in Nyxstone translates raw binary machine code bytes back into structured instruction representations consisting of human-readable assembly strings and absolute addresses. This section details how Nyxstone leverages LLVM's `MCDisassembler` and `MCInstPrinter` components, explains the critical architectural decision to avoid state leakage in stateful architectures (such as ARM Thumb `ITSTATE`), and outlines how immediate values and assembler dialects are configured during initialization.

Sources: [src/nyxstone.cpp:121-162](), [include/nyxstone.h:10-12]()

---

## Architectural Rationale: Avoiding ITSTATE Leaks

LLVM's `llvm::MCDisassembler` instances can maintain internal execution state. A prominent example is the ARM and Thumb target disassembler, which tracks the IT-block execution state (`ITSTATE`). If a single `MCDisassembler` instance is cached and reused across multiple independent disassembly calls, leftover `ITSTATE` from a previous buffer can corrupt the decoding of subsequent, unrelated instruction streams.

To prevent this state leak, Nyxstone validates that a disassembler can be successfully created during engine construction (`NyxstoneBuilder::build`), but intentionally **does not cache** the `llvm::MCDisassembler` instance within the engine state. Instead, a fresh `llvm::MCDisassembler` is instantiated on demand using the shared `llvm::MCContext` (`disasm_context`) and `llvm::MCSubtargetInfo` (`subtarget_info`).

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A["Engine Builder Initialization"] --> B["Validate Disassembler Support"]
        B --> C["Runtime Disassembly Call"]
        C --> D["Per-Call Disassembler Instantiation"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["nyxstone::NyxstoneBuilder::build"] --> F["llvm::Target::createMCDisassembler"]
        F --> G["nyxstone::Nyxstone::disassemble"]
        G --> H["llvm::Target::createMCDisassembler"]
    end

    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Diagram 1: Bridging architectural concepts of disassembler instantiation to underlying LLVM code entities.*

Sources: [src/nyxstone.cpp:79-162]()

---

## Instruction Printing and Dialect Configuration

Once raw bytes are decoded into an intermediate representation (`llvm::MCInst`), they must be rendered into textual assembly strings using `llvm::MCInstPrinter`. The configuration of the printer happens entirely during the builder phase (`NyxstoneBuilder::build`) to ensure thread-safe, immutable reuse across calls.

### Dialect Selection
For x86 and x86_64 architectures, Nyxstone automatically forces the Intel assembly syntax variant (`syntax_variant = 1`) rather than AT&T syntax, aligning with standard reverse engineering expectations. For other architectures, the default assembler dialect defined by `llvm::MCAsmInfo` is retained.

### Immediate Styles
Users can configure how immediate values are formatted via `NyxstoneBuilder::with_immediate_style(IntegerBase style)` [src/nyxstone.cpp:63-67](). The engine supports three primary immediate styles mapped from `NyxstoneBuilder::IntegerBase`:
1. **Dec**: Standard decimal formatting.
2. **HexPrefix**: Hexadecimal formatting with a prefix (e.g., `0x`).
3. **HexSuffix**: Hexadecimal formatting with an assembly-style suffix (`Asm`).

```cpp
// Example configuration logic from src/nyxstone.cpp
switch (m_imm_style) {
case IntegerBase::HexSuffix:
    instruction_printer->setPrintHexStyle(llvm::HexStyle::Style::Asm);
    [[fallthrough]];
case IntegerBase::HexPrefix:
    instruction_printer->setPrintImmHex(true);
    break;
case IntegerBase::Dec:
default:
    break;
}
```

Sources: [src/nyxstone.cpp:63-67](), [src/nyxstone.cpp:121-144]()

---

## Disassembly Data Flow

The runtime execution flow for decoding byte streams involves coordinating the memory stream, the architecture-specific `llvm::MCDisassembler`, and the `llvm::MCInstPrinter`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Start["Input Byte Vector"] --> InitStream["Initialize Memory Object"]
        InitStream --> GetInst["Decode Instruction via MCDisassembler"]
        GetInst --> CheckStatus["Check Decode Status (Success/Fail/SoftFail)"]
        CheckStatus -->|Success| PrintInst["Print MCInst via MCInstPrinter"]
        CheckStatus -->|Fail/EOF| Finish["Return Instruction Vector"]
        PrintInst --> Store["Append to Result Collection"]
        Store --> GetInst
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        StartNode["Nyxstone::disassemble"] --> ArrayRef["llvm::ArrayRef<uint8_t>"]
        ArrayRef --> CreateDisasm["target->createMCDisassembler"]
        CreateDisasm --> DisasmCall["llvm::MCDisassembler::getInstruction"]
        DisasmCall --> PrinterCall["llvm::MCInstPrinter::printInst"]
        PrinterCall --> ResultVec["std::vector<Instruction>"]
    end

    Start -.-> StartNode
    InitStream -.-> ArrayRef
    GetInst -.-> CreateDisasm
    GetInst -.-> DisasmCall
    PrintInst -.-> PrinterCall
    Finish -.-> ResultVec

    style NaturalLanguageSpace fill:none,stroke:none
    style CodeEntitySpace fill:none,stroke:none
```
*Diagram 2: Data flow mapping from high-level disassembly steps to LLVM MC layer methods.*

Sources: [src/nyxstone.cpp:154-171](), [include/nyxstone.h:10-12]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/rust/src/lib.rs](bindings/rust/src/lib.rs)

</details>



The purpose of this page is to provide a high-level overview of how the `nyxstone` language bindings (Rust and Python) wrap the C++ core engine. Nyxstone vendors copies of its core C++ sources inside each binding directory to facilitate self-contained packaging, compilation, and integration with LLVM. 

For deep technical details on implementation, see the child pages:
- [Rust Bindings](#3.1)
- [Python Bindings](#3.2)

```
Title: Nyxstone Language Binding Architecture

graph TD
    subgraph "Natural Language Space"
        A["Rust Application"] -->|"calls safe API"| B["Nyxstone Struct"]
        C["Python Script"] -->|"imports module"| D["nyxstone Python Package"]
    end

    subgraph "Code Entity Space"
        B -->|"uses cxx bridge"| E["bindings/rust/src/lib.rs"]
        E -->|"calls FFI shim"| F["nyxstone_ffi.hpp"]
        D -->|"uses pybind11"| G["bindings/python/nyxstone-cpp/pynyxstone.cpp"]
        F -->|"wraps core"| H["NyxstoneBuilder"]
        G -->|"wraps core"| H
    end
```
Sources: [bindings/rust/src/lib.rs:31-34](), [bindings/python/setup.py:105-122]()

---

## 3.1 Rust Bindings

The Rust bindings provide a safe, idiomatic Rust API around the C++ core engine using the `cxx` bridge library. The crate defines core types such as `Nyxstone`, `NyxstoneConfig`, `Instruction`, and `Relocation`, translating Rust data structures and error types into safe C++ interoperability calls.

The build process is managed by `build.rs`, which queries `llvm-config`, handles static or dynamic feature flags, respects the `NYXSTONE_LINK_FFI` environment variable, and compiles the vendored core sources located under `bindings/rust/nyxstone`. 

For full details regarding crate layout, safe API methods, FFI shim types (`NyxstoneFFI`), and link scripts, see [Rust Bindings](#3.1).

Sources: [bindings/rust/src/lib.rs:1-46](), [bindings/rust/src/lib.rs:95-108]()

---

## 3.2 Python Bindings

The Python bindings expose the C++ core engine as a Python extension module named `nyxstone_cpp` using `pybind11`. The package wraps assembly and disassembly pipelines into a user-friendly Python API under the `nyxstone` package namespace.

Packaging and compilation are handled via `setup.py`, which includes a `ValidLLVMConfig` helper class to discover LLVM via `NYXSTONE_LLVM_PREFIX` or system `llvm-config`, validate that the detected LLVM major version falls within the supported range (15–20), and dynamically configure static or shared library linking.

For full details regarding the `pybind11` module definition, package structure, and LLVM discovery logic, see [Python Bindings](#3.2).

```
Title: Python Packaging and LLVM Discovery Pipeline

graph TD
    subgraph "Natural Language Space"
        A["Package Installation"] -->|"invokes setup.py"| B["ValidLLVMConfig Class"]
    end

    subgraph "Code Entity Space"
        B -->|"queries binary"| C["llvm-config"]
        C -->|"returns version/libs"| D["Pybind11Extension"]
        D -->|"compiles sources"| E["nyxstone_cpp module"]
        E -->|"bundles core"| F["bindings/python/nyxstone-cpp/src/*.cpp"]
    end
```
Sources: [bindings/python/setup.py:14-37](), [bindings/python/setup.py:105-122]()

---

# Page: Rust Bindings

# Rust Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/rust/Cargo.toml](bindings/rust/Cargo.toml)
- [bindings/rust/LICENSE](bindings/rust/LICENSE)
- [bindings/rust/README.md](bindings/rust/README.md)
- [bindings/rust/src/lib.rs](bindings/rust/src/lib.rs)

</details>



## Purpose and Scope

The `nyxstone` Rust crate provides an idiomatic and safe Rust interface to the C++ core engine. It utilizes the `cxx` framework to bridge safe Rust types with the C++ implementation, allowing developers to perform assembly, disassembly, and relocation analysis without dealing with raw pointers or memory management hazards. 

This page provides a high-level architectural overview of the crate structure, safe data structures, and integration patterns. For low-level details regarding the C++ boundary conversions, see [Rust FFI Layer (NyxstoneFFI)](#3.1.1). For details on LLVM discovery and static/dynamic linking configurations, see [Rust Build Script and LLVM Linking](#3.1.2).

Sources: [bindings/rust/README.md:1-6](), [bindings/rust/src/lib.rs:1-35]()

---

## Crate Layout and Architecture

The Rust bindings package is structured as a standard Cargo library crate containing safe wrappers, build integration scripts, and dependency declarations for the `cxx` bridge.

```mermaid
graph TD
    "SafeUserAPI"["Nyxstone Struct (bindings/rust/src/lib.rs)"] --> "ConfigTypes"["NyxstoneConfig & IntegerBase"]
    "SafeUserAPI" --> "DataStructs"["Instruction & Relocation Re-exports"]
    "SafeUserAPI" --> "CxxBridge"["cxx Bridge Module (bindings/rust/src/lib.rs)"]
    "CxxBridge" --> "FfiShim"["NyxstoneFFI C++ Shim"]
```

Sources: [bindings/rust/Cargo.toml:1-42](), [bindings/rust/src/lib.rs:1-46]()

---

## Safe API Components

The public API centers around the `Nyxstone` struct, which encapsulates a managed `cxx::UniquePtr` to the underlying C++ `NyxstoneFFI` instance [bindings/rust/src/lib.rs:31-34]. 

### Core Structs and Enums

- **`Nyxstone`**: The primary handle used to execute assembly and disassembly operations [bindings/rust/src/lib.rs:31-34]. Instantiated via `Nyxstone::new(target_triple, config)` [bindings/rust/src/lib.rs:95-108].
- **`IntegerBase`**: An enumeration controlling whether immediates in disassembly are rendered in decimal (`Dec`), hexadecimal with prefix (`HexPrefix`), or hexadecimal with suffix (`HexSuffix`) [bindings/rust/src/lib.rs:37-46].
- **`Instruction` & `Relocation`**: Re-exported directly from the FFI boundary layer to represent decoded instructions and relocation entries [bindings/rust/src/lib.rs:5-7].

```mermaid
graph TD
    "NyxstoneInstance"["Nyxstone::new()"] --> "Config"["NyxstoneConfig"]
    "Config" --> "IntegerStyle"["IntegerBase (Dec/HexPrefix/HexSuffix)"]
    "NyxstoneInstance" --> "Operations"["assemble / disassemble / assemble_to_instructions"]
    "Operations" --> "ResultTypes"["Instruction & Relocation Structs"]
```

Sources: [bindings/rust/src/lib.rs:31-108]()

---

## The `cxx` Bridge Integration

Communication between Rust and the C++ core engine is handled through the `cxx` crate. The bridge ensures safety by verifying type layouts and string conversions across the language boundary. 

For comprehensive details on how shim types (`nyxstone_ffi.hpp`/`.cpp`), result structs, and `Send` safety are implemented across the boundary, see [Rust FFI Layer (NyxstoneFFI)](#3.1.1).

Sources: [bindings/rust/Cargo.toml:17-20](), [bindings/rust/README.md:106-109]()

---

## Packaging and Build Configuration

The crate relies on a custom `build.rs` script configured via `Cargo.toml` to locate LLVM installations, manage static versus dynamic linking features, and compile vendored sources [bindings/rust/Cargo.toml:24-40].

For details on `llvm-config` discovery logic, environment variables like `NYXSTONE_LLVM_PREFIX` and `NYXSTONE_LINK_FFI`, and linking feature flags (`prefer-static`, `force-dynamic`), see [Rust Build Script and LLVM Linking](#3.1.2).

Sources: [bindings/rust/Cargo.toml:24-40](), [bindings/rust/README.md:8-34]()

---

# Page: Rust FFI Layer (NyxstoneFFI)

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

# Page: Rust Build Script and LLVM Linking

# Rust Build Script and LLVM Linking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [bindings/rust/.gitignore](bindings/rust/.gitignore)
- [bindings/rust/build.rs](bindings/rust/build.rs)
- [bindings/rust/rustfmt.toml](bindings/rust/rustfmt.toml)

</details>



## Purpose and Scope

This section details the operation of the Rust package build script located at `bindings/rust/build.rs`. The build script is responsible for discovering LLVM installations on the host system, managing static and dynamic linking flags for LLVM libraries, handling environment variables like `NYXSTONE_LLVM_PREFIX` [bindings/rust/build.rs:7]() and `NYXSTONE_LINK_FFI` [bindings/rust/build.rs:8](), and compiling the vendored C++ core sources (`nyxstone/src/`) alongside the FFI shim (`src/nyxstone_ffi.cpp`) using `cxx_build` [bindings/rust/build.rs:19-23,96-108]().

Sources: [bindings/rust/build.rs:1-114]()

---

## LLVM Discovery and Version Validation

The build script initiates by declaring tracked environment variables using `cargo:rerun-if-env-changed` and checking whether it is executing inside a `DOCS.rs` documentation builder context [bindings/rust/build.rs:25-34](). If `DOCS_RS` is present, the script returns early without linking LLVM or compiling C++ components [bindings/rust/build.rs:32-34]().

LLVM discovery is handled by `search_llvm_config()` [bindings/rust/build.rs:119-156](). This function inspects the `NYXSTONE_LLVM_PREFIX` environment variable to locate a custom LLVM installation directory, falling back to scanning the system `$PATH` [bindings/rust/build.rs:120-130](). It searches for valid binary names, queries their major version via `get_major_version()` [bindings/rust/build.rs:158-165](), and enforces that the detected LLVM major version falls inclusively between `15` and `20` [bindings/rust/build.rs:130-145]().

```mermaid
graph TD
    A["main"] --> B["search_llvm_config"]
    B --> C["env::var(ENV_LLVM_PREFIX)"]
    C -->|Prefix Set| D["PathBuf::join(bin)"]
    C -->|Not Set| E["Scan PATH"]
    D --> F["get_major_version"]
    E --> F
    F --> G["Check Version range 15..=20"]
    G -->|Valid| H["Return llvm_config Path"]
    G -->|Invalid/Missing| I["Panic with Error Message"]

    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Figure 1: LLVM discovery flow mapping environment variables to `search_llvm_config` and version verification.*

Sources: [bindings/rust/build.rs:25-34,119-156]()

---

## Linking Configuration and System Dependencies

Once `llvm-config` is located, the build script queries LLVM's library directory and export parameters [bindings/rust/build.rs:50-56](). It configures Cargo search paths and link libraries using utility functions derived from the `llvm-sys` crate [bindings/rust/build.rs:60-69]().

```mermaid
graph TD
    A["search_llvm_config"] --> B["llvm_config(--libdir)"]
    B --> C["cargo:rustc-link-search=native"]
    A --> D["get_link_libraries"]
    D --> E["cargo:rustc-link-lib"]
    A --> F["get_system_libraries"]
    F --> G["cargo:rustc-link-lib=dylib"]
    H["env::var(ENV_FORCE_FFI_LINKING)"] -->|Present| I["cargo:rustc-link-lib=dylib=ffi"]

    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Figure 2: Linking configuration data flow within `main` utilizing `llvm-config` outputs.*

The script determines whether the target is using MSVC and if an LLVM debug configuration is active, appending `msvcrtd` when necessary [bindings/rust/build.rs:79-81](). Additionally, if `NYXSTONE_LINK_FFI` is specified in the environment, it explicitly instructs Cargo to link against the foreign function interface library (`ffi`) [bindings/rust/build.rs:86-88]().

Sources: [bindings/rust/build.rs:50-89]()

---

## C++ Source Compilation and `cxx_build` Integration

The final stage of the build script compiles the core C++ engine, FFI bridge, and vendored wrapper files using the `cxx` build infrastructure [bindings/rust/build.rs:96-108](). 

The build script compiles the following source files (`sources`):
* `nyxstone/src/nyxstone.cpp` [bindings/rust/build.rs:20]()
* `nyxstone/src/ELFStreamerWrapper.cpp` [bindings/rust/build.rs:21]()
* `src/nyxstone_ffi.cpp` [bindings/rust/build.rs:22]()

It configures include directories pointing to `nyxstone/include`, `nyxstone/vendor`, and LLVM's include path retrieved via `llvm-config` [bindings/rust/build.rs:97-100](). GCC-specific warning suppressions (`-Wno-maybe-uninitialized`) are applied to filter out false positives inside LLVM headers and generated bridge code [bindings/rust/build.rs:102-106](). Finally, all components are compiled into a single static library named `nyxstone_wrap` [bindings/rust/build.rs:108](), and rerun triggers are registered for all listed header and source dependencies [bindings/rust/build.rs:110-113]().

Sources: [bindings/rust/build.rs:11-23,92-114]()

---

# Page: Python Bindings

# Python Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/python/.gitignore](bindings/python/.gitignore)
- [bindings/python/LICENSE](bindings/python/LICENSE)
- [bindings/python/MANIFEST.in](bindings/python/MANIFEST.in)
- [bindings/python/README.md](bindings/python/README.md)
- [bindings/python/nyxstone-cpp/pynyxstone.cpp](bindings/python/nyxstone-cpp/pynyxstone.cpp)
- [bindings/python/nyxstone/__init__.py](bindings/python/nyxstone/__init__.py)
- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)
- [bindings/python/setup.py](bindings/python/setup.py)
- [bindings/python/tests/test.py](bindings/python/tests/test.py)
- [bindings/rust/tests/relocations.rs](bindings/rust/tests/relocations.rs)

</details>



The Python bindings layer provides a complete Python API for the Nyxstone assembler and disassembler core. It is built using `pybind11` to bridge Python calls into the C++ core engine (`nyxstone-cpp`), packaged via `setuptools`, and configured with automated LLVM version discovery and linking.

---

### 3.2.1 pybind11 C++ Extension (`nyxstone_cpp`)

The low-level extension module `nyxstone_cpp` is implemented in `bindings/python/nyxstone-cpp/pynyxstone.cpp` [bindings/python/nyxstone-cpp/pynyxstone.cpp:1-145](). It exposes C++ core classes and functions directly to Python as a compiled extension module using `pybind11` macros [bindings/python/nyxstone-cpp/pynyxstone.cpp:101-145]().

#### Key Components and Functions
* **`NyxstoneError`**: A helper class wrapping error messages as `std::string` [bindings/python/nyxstone-cpp/pynyxstone.cpp:15-18](), translated into Python exceptions by the high-level wrapper.
* **`convert_labels`**: Converts Python dictionary mappings (`std::unordered_map<std::string, uint64_t>`) into vectors of `Nyxstone::LabelDefinition` structs [bindings/python/nyxstone-cpp/pynyxstone.cpp:20-30]().
* **`create_nyxstone`**: Instantiates a `Nyxstone` engine instance via `NyxstoneBuilder` [bindings/python/nyxstone-cpp/pynyxstone.cpp:84-99](), configuring target triples, CPU specifiers, feature strings, and immediate styles.
* **`Instruction` Binding**: Exposes `Nyxstone::Instruction` with read-write properties (`address`, `bytes`, `assembly`), custom equality operators, and a formatted string representation (`__repr__`) [bindings/python/nyxstone-cpp/pynyxstone.cpp:105-122]().
* **`IntegerBase` Enum**: Binds `NyxstoneBuilder::IntegerBase` values (`Dec`, `HexPrefix`, `HexSuffix`) [bindings/python/nyxstone-cpp/pynyxstone.cpp:124-127]().

```mermaid
graph TD
    subgraph "Python Namespace Space"
        PyNyxstone["nyxstone.Nyxstone"]
        PyInstr["nyxstone.Instruction"]
        PyIntBase["nyxstone.IntegerBase"]
    end

    subgraph "pybind11 Extension Space (nyxstone_cpp)"
        CppModule["pynyxstone.cpp / PYBIND11_MODULE"]
        CppWrapper["NyxstoneFFI"]
        CppCreate["create_nyxstone()"]
        CppError["NyxstoneError"]
    end

    subgraph "C++ Core Space"
        CoreNyxstone["nyxstone::Nyxstone"]
        CoreBuilder["nyxstone::NyxstoneBuilder"]
    end

    PyNyxstone -->|"calls"| CppWrapper
    PyInstr -->|"wraps"| CppModule
    PyIntBase -->|"maps to"| CppModule
    CppWrapper -->|"delegates to"| CoreNyxstone
    CppCreate -->|"invokes"| CoreBuilder
    CoreBuilder -->|"returns"| CoreNyxstone

    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```
*Title: Bridging Python Classes to C++ Core Entities*
> Sources: `bindings/python/nyxstone-cpp/pynyxstone.cpp`, `bindings/python/nyxstone/__init__.py`

---

### 3.2.2 Python Package API (`nyxstone`)

The high-level Python package `nyxstone` (located in `bindings/python/nyxstone/__init__.py` [bindings/python/nyxstone/__init__.py:1-195]()) wraps `nyxstone_cpp` to provide idiomatic Python error handling, type definitions, and optional parameter defaults.

#### Core Python Classes
* **`IntegerBase`**: Inherits from `IntEnum` to map directly to `nyxstone_cpp.IntegerBase` variants [bindings/python/nyxstone/__init__.py:5-21]().
* **`Instruction`**: Extends `nyxstone_cpp.Instruction` with a class method `_from_cpp_instruction` for deserialization [bindings/python/nyxstone/__init__.py:23-31]().
* **`Nyxstone`**: The primary user-facing class handling initialization, assembly, and disassembly [bindings/python/nyxstone/__init__.py:33-195](). It catches `nyxstone_cpp.NyxstoneError` variants and raises standard Python `ValueError` exceptions [bindings/python/nyxstone/__init__.py:67-68, 100-101]().

| Method | Parameters | Return Type | Description |
| :--- | :--- | :--- | :--- |
| `Nyxstone.__init__` | `target_triple: str`, `cpu: str = ""`, `features: str = ""`, `immediate_style: IntegerBase = Dec` | `None` | Initializes the underlying C++ engine. |
| `Nyxstone.assemble` | `assembly: str`, `address: int = 0x0`, `labels: dict[str, int] = {}` | `list[int]` | Assembles instruction string into raw bytes. |
| `Nyxstone.assemble_to_instructions` | `assembly: str`, `address: int = 0x0`, `labels: dict[str, int] = {}` | `list[Instruction]` | Assembles instruction string into detailed `Instruction` objects. |
| `Nyxstone.disassemble` | `bytecode: list[int]`, `address: int = 0x0`, `count: int = 0` | `str` | Disassembles byte list into assembly text. |
| `Nyxstone.disassemble_to_instructions` | `bytecode: list[int]`, `address: int = 0x0`, `count: int = 0` | `list[Instruction]` | Disassembles byte list into structured `Instruction` objects. |

```mermaid
sequenceDiagram
    participant User as "User Script"
    participant PyAPI as "nyxstone.Nyxstone"
    participant CppMod as "nyxstone_cpp"
    participant Core as "nyxstone::Nyxstone"

    User->>PyAPI: assemble("mov rax, rax", address=0x1000)
    PyAPI->>CppMod: assemble(assembly, address, labels)
    CppMod->>CppMod: convert_labels(labels)
    CppMod->>Core: nyxstone.assemble(assembly, address, vlabels)
    alt Success
        Core-->>CppMod: tl::expected<vector<uint8_t>, string> (bytes)
        CppMod-->>PyAPI: std::variant<vector<uint8_t>, NyxstoneError>
        PyAPI-->>User: list[int] ([0x48, 0x89, 0xC0])
    else Failure
        Core-->>CppMod: error string
        CppMod-->>PyAPI: NyxstoneError
        PyAPI-->>User: raise ValueError(err)
    end
```
*Title: Python Assembly Request Data Flow*
> Sources: `bindings/python/nyxstone/__init__.py`, `bindings/python/nyxstone-cpp/pynyxstone.cpp`

---

### 3.2.3 Build Configuration and LLVM Discovery (`setup.py`)

Packaging and building the Python extension are managed by `bindings/python/setup.py` [bindings/python/setup.py:1-132]() and `bindings/python/pyproject.toml` [bindings/python/pyproject.toml:1-6]().

#### `ValidLLVMConfig` Discovery Logic
The `ValidLLVMConfig` class locates and validates the system LLVM installation prior to compilation:
1. **Environment Prefix**: Checks the environment variable `NYXSTONE_LLVM_PREFIX`. If defined, it probes `$NYXSTONE_LLVM_PREFIX/bin/llvm-config`; otherwise, it falls back to `llvm-config` on the system `$PATH` [bindings/python/setup.py:14-20]().
2. **Version Verification**: Executes `llvm-config --version` and verifies that the major version falls within the supported range of **15 to 20** [bindings/python/setup.py:22-36]().
3. **Linking Mode Detection**: Tests static library availability via `llvm-config --link-static --libs`. If static libraries are unavailable, it switches to dynamic linking (`--link-shared`) [bindings/python/setup.py:38-55]().
4. **Library & Include Extraction**: Queries `llvm-config` for required core, MC, and target libraries (`--libs core mc all-targets`), system libraries (`--system-libs`), library directories (`--ldflags`), and include directories (`--includedir`) [bindings/python/setup.py:57-98]().

The extension is compiled using `setuptools` and `pybind11`'s `Pybind11Extension`:

```python
ext_modules = [
    Pybind11Extension(
        name="nyxstone_cpp",
        sources=srcs,
        include_dirs=["nyxstone-cpp/include/", "nyxstone-cpp/vendor", "nyxstone-cpp/src/", llvm_inc_dir],
        libraries=llvm_libs,
        library_dirs=[llvm_lib_dir],
        extra_link_args=[],
    )
]
```
*(Reference: `bindings/python/setup.py` [bindings/python/setup.py:113-122]())*

> Sources: `bindings/python/setup.py`, `bindings/python/pyproject.toml`, `bindings/python/MANIFEST.in`

---

# Page: Quality, Testing and CI

# Quality, Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp.yml](.github/workflows/cpp.yml)
- [bindings/rust/tests/validation.rs](bindings/rust/tests/validation.rs)
- [tool/format.sh](tool/format.sh)
- [tool/static-analysis-cppcheck.sh](tool/static-analysis-cppcheck.sh)
- [tool/static-analysis-tidy.sh](tool/static-analysis-tidy.sh)

</details>



This section provides an overview of developer tooling, automated test suites, and continuous integration (CI) workflows implemented in Nyxstone to maintain code quality, verify cross-platform correctness, and prevent regressions across C++, Rust, and Python interfaces.

For deeper technical details, consult the child pages:
- Test Suites: [Test Suites](#4.1)
- CI Workflows: [CI Workflows](#4.2)
- Developer Tooling and Vendored Dependencies: [Developer Tooling and Vendored Dependencies](#4.3)

---

## Overview of Quality and CI Architecture

Nyxstone employs a multi-layered quality assurance setup. Developer tooling (`tool/`) standardizes source formatting via `clang-format` [tool/format.sh:1-26]() and performs static analysis using `cppcheck` [tool/static-analysis-cppcheck.sh:1-30]() and `clang-tidy` [tool/static-analysis-tidy.sh:1-47](). These checks are enforced automatically within GitHub Actions pipelines defined in `.github/workflows/` (such as `cpp.yml` [.github/workflows/cpp.yml:1-126]()) across a matrix of operating systems and LLVM versions.

```mermaid
graph TD
    sub5["Developer & CI Ecosystem"]
        sub5_fmt["format.sh"] --> |"Checks formatting"| sub5_tidy["static-analysis-tidy.sh"]
        sub5_cppcheck["static-analysis-cppcheck.sh"] --> |"Static checks"| sub5_yml["cpp.yml"]
        sub5_yml --> |"Runs build & test"| sub5_val["validation.rs"]

    style sub5 fill:none,stroke:#000000,stroke-width:1px
```
*Figure 4.1: High-level overview of static analysis scripts and CI pipeline integration.*

Sources: [.github/workflows/cpp.yml:1-126](), [tool/format.sh:1-26](), [tool/static-analysis-cppcheck.sh:1-30](), [tool/static-analysis-tidy.sh:1-47]()

---

## Test Suites

Nyxstone validates assembler and disassembler behavior using comprehensive test suites spanning multiple programming languages and environments. These include C++ unit tests integrated via CMake, Rust integration tests under `bindings/rust/tests/` (covering instruction validation, relocations, threading, and `ITSTATE` leakage guards) [bindings/rust/tests/validation.rs:1-193](), Python tests, and command-line interface smoke tests.

For detailed breakdown of individual test categories and regression tests (such as ARM LDR alignments and AArch64 page fixups), see [Test Suites](#4.1).

Sources: [bindings/rust/tests/validation.rs:1-193](), [.github/workflows/cpp.yml:35-43]()

---

## CI Workflows

Continuous integration is managed through GitHub Actions workflows (`cpp.yml` [.github/workflows/cpp.yml:1-126](), `rust.yml`, `python.yml`, and `doxygen.yml`). The `cpp.yml` workflow tests building and executing tests on `ubuntu-latest` (using LLVM 15) and `macos-latest` across multiple LLVM versions (LLVM 15 through 18) [.github/workflows/cpp.yml:13-126](). Code quality gates (formatting and static analysis) must pass before building and running target tests and CLI smoke checks [.github/workflows/cpp.yml:23-43]().

For platform matrices, job specifications, and documentation publishing pipelines, see [CI Workflows](#4.2).

Sources: [.github/workflows/cpp.yml:1-126]()

---

## Developer Tooling and Vendored Dependencies

Local developer tooling resides in the `tool/` directory, containing scripts for code formatting [tool/format.sh:1-26](), static analysis with `cppcheck` [tool/static-analysis-cppcheck.sh:1-30]() and `clang-tidy` [tool/static-analysis-tidy.sh:1-47](), and LLVM installation helpers. Additionally, external lightweight header-only dependencies are vendored under `vendor/` (such as command-line parsing via `argh.h` and expected monads via `expected.hpp`).

For script usage instructions, configuration details for `clang-format`/`clang-tidy`, and vendored dependency management, see [Developer Tooling and Vendored Dependencies](#4.3).

Sources: [tool/format.sh:1-26](), [tool/static-analysis-cppcheck.sh:1-30](), [tool/static-analysis-tidy.sh:1-47]()

---

# Page: Test Suites

# Test Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.gitignore](.gitignore)
- [bindings/python/pyproject.toml](bindings/python/pyproject.toml)
- [bindings/rust/tests/it_state_leak.rs](bindings/rust/tests/it_state_leak.rs)
- [bindings/rust/tests/relocations.rs](bindings/rust/tests/relocations.rs)
- [bindings/rust/tests/threading.rs](bindings/rust/tests/threading.rs)
- [bindings/rust/tests/validation.rs](bindings/rust/tests/validation.rs)
- [tool/format.sh](tool/format.sh)
- [tool/static-analysis-cppcheck.sh](tool/static-analysis-cppcheck.sh)
- [tool/static-analysis-tidy.sh](tool/static-analysis-tidy.sh)
- [tool/test-cli.sh](tool/test-cli.sh)

</details>



## Purpose and Scope

The Nyxstone testing infrastructure ensures correctness across its C++, Rust, and Python bindings, validating the underlying LLVM MC assembly and disassembly pipelines, target-specific fixups, relocation generation, thread safety, and state isolation. The test suite comprises Rust integration test files covering validation, relocations, multi-threaded stress testing, and specific architectural regression bugs, along with shell-based CLI smoke tests.

Sources: `[bindings/rust/tests/validation.rs:1-40]`, `[bindings/rust/tests/threading.rs:1-30]`, `[tool/test-cli.sh:1-25]()`

---

## Rust Validation and Architecture Tests

The validation integration test suite (`[bindings/rust/tests/validation.rs:1-193]()`) tests the primary methods exposed by the Rust wrapper (`Nyxstone::new`, `Nyxstone::assemble`, `Nyxstone::disassemble`, `Nyxstone::assemble_with`). It covers multiple target architectures including `x86_64-linux-gnu`, `armv6m-none-eabi`, `armv8m.main-none-eabi`, and `aarch64-linux-gnueabihf`.

Key test cases in validation include:
- **Empty Inputs**: Verifies that passing empty buffers or empty assembly strings returns empty results safely without triggering LLVM assertions (`[bindings/rust/tests/validation.rs:30-40]()`).
- **LDR Alignment Rules**: Validates that target-specific alignment rules for literal loads (e.g., `ldr r0, .label` on `armv6m-none-eabi`) properly validate label target addresses and handle halfword or word alignments, inserting target fixups or rejecting misaligned ranges (`[bindings/rust/tests/validation.rs:43-78]()`).
- **Regressions**: Ensures that edge cases like `ldr r3, .lbl_0x00c0f4` do not cause segmentation faults or incorrect code generation across various instruction encodings (`[bindings/rust/tests/validation.rs:81-98]`, `[bindings/rust/tests/validation.rs:160-183]()`).

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["Nyxstone::new"] --> B["Nyxstone::assemble"]
    B --> C["Nyxstone::assemble_with"]
    C --> D["Nyxstone::disassemble"]
    D --> E["Nyxstone::assemble_to_instructions"]
    
    subgraph Test_Scenarios ["Validation Scenarios"]
        F["assembler_test"] --> A
        G["empty_input"] --> B
        H["ldr_aligned_misaligned_armv6m_test"] --> C
        I["nyxstone_armv8a_ldr_regression_test"] --> E
    end
```
*Figure 1: Rust Validation Test Architecture Flow*

Sources: `[bindings/rust/tests/validation.rs:1-193]()`

---

## Relocation and External Symbol Tests

The relocation test suite (`[bindings/rust/tests/relocations.rs:1-181]()`) validates how external symbols and relocations are generated and reported alongside instructions for architectures such as x86_32, x86_64, ARM Thumb, AArch64, and RISC-V.

Key test behaviors verified:
- **REL vs RELA Formats**: Checks that ELF i386 targets use `REL` (where the addend is embedded in the instruction field, such as `-4` for `call ext`) whereas x86_64 uses explicit addends (`[bindings/rust/tests/relocations.rs:31-42]`, `[bindings/rust/tests/relocations.rs:104-112]()`).
- **Relocation Sorting**: Asserts that returned `Relocation` structs are sorted by their memory address (`[bindings/rust/tests/relocations.rs:59-73]()`).
- **Target-Specific Relocations**: Verifies target fixups like `R_AARCH64_ADR_PREL_PG_HI21` and `R_AARCH64_ADD_ABS_LO12_NC` on AArch64, and combined `R_RISCV_CALL` / `R_RISCV_CALL_PLT` entries on RISC-V (`[bindings/rust/tests/relocations.rs:130-172]()`).

Sources: `[bindings/rust/tests/relocations.rs:1-181]()`

---

## Multi-Threaded Stress Tests

The multi-threaded stress test (`[bindings/rust/tests/threading.rs:1-172]()`) subjects the Nyxstone library to concurrent execution across multiple OS threads to expose shared LLVM-MC state races, target registry contention, or initialization race conditions.

### Concurrency Strategy
1. **Golden Reference Collection**: A single-threaded workload running representative assembly jobs across x86_64, i686, AArch64, and ARMv7m is executed to capture a byte-for-byte golden output reference (`[bindings/rust/tests/threading.rs:56-105]()`).
2. **Barrier Synchronization**: Multiple threads are spawned using an `Arc<Barrier>` to synchronize the start of the workload so that contention on construction (`Nyxstone::new`) and assembly (`Nyxstone::assemble`) is maximized (`[bindings/rust/tests/threading.rs:136-156]()`).
3. **Instance Isolation**: Each thread creates its own `Nyxstone` instances per iteration, asserting that outputs match the golden reference identically (`[bindings/rust/tests/threading.rs:157-172]()`).

Sources: `[bindings/rust/tests/threading.rs:1-172]()`

---

## ARM Thumb IT-State Leak Regression Tests

The IT-state leak test suite (`[bindings/rust/tests/it_state_leak.rs:1-160]()`) targets a critical bug in the LLVM ARM/Thumb disassembler where mutable predication state (`ITSTATE`) leaks across `getInstruction()` calls when a buffer ends with an unfinished IT block or when disassembly is truncated by a count limit (`[bindings/rust/tests/it_state_leak.rs:1-12]()`).

### Regression Mechanics
When an instance disassembles a buffer ending with an open `IT` instruction (e.g., `itt eq`), the internal disassembler retains the open block context. If the same `Nyxstone` instance is reused for a subsequent disassembly of `mov r0, r1`, the stale predication leaks, mis-decoding the instruction as `moveq r0, r1`. Nyxstone resolves this by instantiating a fresh `MCDisassembler` per call [2.3].

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["it_state_leaks_across_disassemble_calls"] --> B["Nyxstone::disassemble"]
    B --> C["disassemble_impl"]
    C --> D["MCDisassembler"]
    
    subgraph Test_Flow ["IT-State Verification"]
        E["assemble_itt_eq"] --> F["disassemble_open_block"]
        F --> G["disassemble_plain_mov"]
        G --> H["assert_clean_state"]
    end
```
*Figure 2: IT-State Leak Regression Flow*

Sources: `[bindings/rust/tests/it_state_leak.rs:1-160]()`

---

## CLI Smoke Tests

The CLI smoke test script (`[tool/test-cli.sh:1-25]()`) acts as a high-level integration test for the compiled `nyxstone` executable binary.

### Verification Flow
1. Assembles a multi-instruction string (`cmp rax, rbx; inc rax; add rsp, 8; ret`) at address `0xdeadbeef` using `./nyxstone` (`[tool/test-cli.sh:7-10]()`).
2. Extracts raw bytes using `--bytes-only` (`[tool/test-cli.sh:11]()`).
3. Disassembles the raw bytes back into assembly text (`[tool/test-cli.sh:13]()`).
4. Asserts string equality between the initial assembly output and the round-tripped disassembly output (`[tool/test-cli.sh:15-25]()`).

Sources: `[tool/test-cli.sh:1-25]()`

---

# Page: CI Workflows

# CI Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpp.yml](.github/workflows/cpp.yml)
- [.github/workflows/doxygen.yml](.github/workflows/doxygen.yml)
- [.github/workflows/python.yml](.github/workflows/python.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [Doxyfile](Doxyfile)
- [bindings/rust/tests/it_state_leak.rs](bindings/rust/tests/it_state_leak.rs)
- [bindings/rust/tests/threading.rs](bindings/rust/tests/threading.rs)

</details>



## Purpose and Scope
This section details the Continuous Integration (CI) and automation pipelines implemented via GitHub Actions under the `.github/workflows/` directory. Nyxstone maintains separate workflows for C++ (`cpp.yml`), Rust (`rust.yml`), Python (`python.yml`), and documentation generation (`doxygen.yml`). These pipelines enforce platform and LLVM version compatibility matrices, formatting and static analysis gates, unit/integration testing, and automated documentation publishing.

---

## 1. CI Architecture and Workflow Mapping

The CI infrastructure is segregated by language binding and documentation targets. Each workflow triggers on pushes and pull requests targeting the `main` branch, ensuring that regressions in core C++ parsing logic, language bindings, or static checks are caught pre-merge.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["CI Workflows & Domains"]
        CPP["C++ Core & CLI CI"]
        Rust["Rust Bindings CI"]
        Python["Python Bindings CI"]
        Docs["Doxygen Docs Generation"]
    end

    subgraph CodeEntitySpace["GitHub Action Files & Jobs"]
        CPP_YML[".github/workflows/cpp.yml"] -->|runs| CPP_Jobs["linux-llvm-15 & mac-llvm-15..18"]
        Rust_YML[".github/workflows/rust.yml"] -->|runs| Rust_Jobs["linux-llvm-15 & mac-llvm-15..18"]
        Python_YML[".github/workflows/python.yml"] -->|runs| Python_Jobs["linux-llvm-15 build job"]
        Docs_YML[".github/workflows/doxygen.yml"] -->|runs| Docs_Jobs["ubuntu-latest doxygen job"]
    end

    CPP ==> CPP_YML
    Rust ==> Rust_YML
    Python ==> Python_YML
    Docs ==> Docs_YML

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: [.github/workflows/cpp.yml:1-126](), [.github/workflows/rust.yml:1-96](), [.github/workflows/python.yml:1-27](), [.github/workflows/doxygen.yml:1-43]()*

---

## 2. C++ Workflow (`cpp.yml`)

The C++ workflow compiles and tests the core engine across an extensive platform and LLVM version matrix. It also runs static analysis and code formatting verification gates [.github/workflows/cpp.yml:1-126]().

### Platform and LLVM Matrix
The C++ CI executes on two runner environments:
1. **Linux (`ubuntu-latest`)**: Configured with LLVM 15 (`/usr/lib/llvm-15/`) [.github/workflows/cpp.yml:13-16]().
2. **macOS (`macos-latest`)**: Configured via Homebrew across LLVM versions 15 through 18 (`llvm@15`, `llvm@16`, `llvm@17`, `llvm@18`) [.github/workflows/cpp.yml:44-126]().

### Quality Gates and Build Steps
For the Linux job (`linux-llvm-15`), the pipeline sequentially executes code quality scripts prior to compilation [.github/workflows/cpp.yml:23-28]():
- **Format Check**: `./tool/format.sh check` [.github/workflows/cpp.yml:24]()
- **Cppcheck**: `./tool/static-analysis-cppcheck.sh` [.github/workflows/cpp.yml:26]()
- **Clang-Tidy**: `./tool/static-analysis-tidy.sh` [.github/workflows/cpp.yml:28]()

Following quality gates, the C++ library and CLI tool are built using CMake, executed against CTest (`make test`), and verified via CLI smoke tests [.github/workflows/cpp.yml:29-43]():
```bash
mkdir build
cd build
cmake ..
make
make test
./nyxstone "mov rax, rbx"
./nyxstone "jmp label" --labels "label=0x1000"
```

| Job Name | OS | LLVM Version Prefix | Quality Gates | CLI Smoke Tests |
| :--- | :--- | :--- | :--- | :--- |
| `linux-llvm-15` | `ubuntu-latest` | `/usr/lib/llvm-15/` | `format.sh`, `cppcheck`, `clang-tidy` | Yes (`mov`, `jmp` with label) |
| `mac-llvm-15` | `macos-latest` | `brew --prefix llvm@15` | None (Build/Test only) | Yes |
| `mac-llvm-16` | `macos-latest` | `brew --prefix llvm@16` | None (Build/Test only) | Yes |
| `mac-llvm-17` | `macos-latest` | `brew --prefix llvm@17` | None (Build/Test only) | Yes |
| `mac-llvm-18` | `macos-latest` | `brew --prefix llvm@18` | None (Build/Test only) | Yes |

*Sources: [.github/workflows/cpp.yml:1-127]*

---

## 3. Rust Workflow (`rust.yml`)

The Rust workflow builds and tests the Rust bindings under `./bindings/rust` [.github/workflows/rust.yml:16](). It validates FFI compilation and safety across Linux and macOS [.github/workflows/rust.yml:1-96]().

### Jobs and Environment Variables
- **`linux-llvm-15`**: Uses `ubuntu-latest`, installs `llvm-15`, `llvm-15-dev`, `zlib1g-dev`, and `libzstd-dev` via `apt-get` [.github/workflows/rust.yml:13-24](). Sets `NYXSTONE_LLVM_PREFIX: "/usr/lib/llvm-15/"` and `NYXSTONE_LINK_FFI: "1"` [.github/workflows/rust.yml:17-18]().
- **`mac-llvm-15` through `mac-llvm-18`**: Uses `macos-latest`, installs Homebrew `llvm@15` through `llvm@18`, and configures `NYXSTONE_LLVM_PREFIX` dynamically via `$(brew --prefix llvm@XX)` alongside `NYXSTONE_LINK_FFI=1` [.github/workflows/rust.yml:37-96]().

### Steps and Quality Checks
The Linux job enforces strict code formatting and linting gates prior to building [.github/workflows/rust.yml:25-29]():
- `cargo fmt --all -- --check` [.github/workflows/rust.yml:27]()
- `cargo clippy -- -D warnings` [.github/workflows/rust.yml:28]()

All jobs execute compilation and integration tests [.github/workflows/rust.yml:30-35]():
```bash
cargo build
cargo test
```

*Sources: [.github/workflows/rust.yml:1-97]*

---

## 4. Python Workflow (`python.yml`)

The Python workflow validates the pybind11-based Python package located in `./bindings/python` [.github/workflows/python.yml:1-27]().

### Configuration
- **Runner**: `ubuntu-latest` [.github/workflows/python.yml:11]()
- **Working Directory**: `./bindings/python` [.github/workflows/python.yml:13]()
- **LLVM Prefix**: `NYXSTONE_LLVM_PREFIX: "/usr/lib/llvm-15/"` [.github/workflows/python.yml:14]()
- **Dependencies**: `zlib1g-dev`, `libzstd-dev`, `llvm-15`, `llvm-15-dev` [.github/workflows/python.yml:21]()

### Execution Pipeline
The workflow installs the package in editable or standard mode via `pip install .` and invokes the Python test suite [.github/workflows/python.yml:22-27]() `tests/test.py` [.github/workflows/python.yml:26]().

*Sources: [.github/workflows/python.yml:1-28]*

---

## 5. Documentation Publishing Workflow (`doxygen.yml`)

The documentation workflow automatically generates and publishes C++ API documentation via Doxygen [ .github/workflows/doxygen.yml:1-44]().

### Triggers and Path Filtering
The workflow runs on pushes and pull requests to `main` **only** when changes occur within `src/**`, `include/**`, or `.github/workflows/doxygen.yml` [.github/workflows/doxygen.yml:3-15]().

### Generation and Publishing Flow
```mermaid
graph TD
    subgraph NaturalLanguageSpace["Documentation Automation Pipeline"]
        Trigger["Code Push / PR on main"]
        BuildDocs["Generate HTML via Doxygen"]
        PublishBranch["Commit & Push to cpp-docs branch"]
    end

    subgraph CodeEntitySpace["CI Execution Steps"]
        T[.github/workflows/doxygen.yml] -->|triggers on src/** include/**| P[.github/workflows/doxygen.yml:23-24]
        P -->|runs| D["doxygen ./Doxyfile"]
        D -->|reads config| DX[Doxyfile:1-7]
        D -->|outputs HTML to| DOCS_DIR["docs/"]
        DX -->|HTML_OUTPUT| DOCS_DIR
        DOCS_DIR -->|git add & commit| GitStep[.github/workflows/doxygen.yml:35-42]
        GitStep -->|git push origin cpp-docs| RemoteRepo[(GitHub Repository)]
    end

    Trigger ==> T
    BuildDocs ==> D
    PublishBranch ==> GitStep

    style NaturalLanguageSpace fill:none,stroke:#000,stroke-width:2px
    style CodeEntitySpace fill:none,stroke:#000,stroke-width:2px
```
*Sources: [.github/workflows/doxygen.yml:1-44]*, [Doxyfile:1-6](), [.gitignore:7-8]()

During `push` events on `main`, the workflow configures a git bot user (`update-docs-ci`), switches to the `cpp-docs` branch, commits the generated `./docs/` output, and pushes the changes back to the repository [.github/workflows/doxygen.yml:29-43]().

*Sources: [.github/workflows/doxygen.yml:1-43](), [Doxyfile:1-6]()*

---

# Page: Developer Tooling and Vendored Dependencies

# Developer Tooling and Vendored Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [bindings/rust/tests/validation.rs](bindings/rust/tests/validation.rs)
- [tool/format.sh](tool/format.sh)
- [tool/install-llvm.sh](tool/install-llvm.sh)
- [tool/static-analysis-cppcheck.sh](tool/static-analysis-cppcheck.sh)
- [tool/static-analysis-tidy.sh](tool/static-analysis-tidy.sh)
- [vendor/.clang-tidy](vendor/.clang-tidy)
- [vendor/argh.h](vendor/argh.h)
- [vendor/expected.hpp](vendor/expected.hpp)

</details>



## Purpose and Scope

This section details the auxiliary developer tooling scripts located in `tool/`, formatting and static analysis configurations, and self-contained external dependencies vendored under `vendor/`. These components maintain code quality, standardize formatting, automate LLVM toolchain provisioning, and provide lightweight command-line parsing and expected-value types without requiring external package managers.

Sources: `tool/format.sh:1-27`, `tool/install-llvm.sh:1-111`, `vendor/argh.h:1-30`, `vendor/expected.hpp:1-15`

---

## Tooling Scripts (`tool/`)

The repository contains several shell scripts in `tool/` designed to streamline formatting, static analysis, and LLVM installation.

### Formatting (`tool/format.sh`)
The `tool/format.sh` script utilizes `clang-format` to enforce coding style across all C and C++ source and header files (`[tool/format.sh:1-26]()`). It automatically locates the git root repository and supports a dry-run check mode (`[tool/format.sh:18-19]`). It explicitly excludes build directories, target submodules, and vendored headers like `expected.hpp` and `argh.h` (`[tool/format.sh:16-17]()`).

### Static Analysis (`tool/static-analysis-cppcheck.sh` and `tool/static-analysis-tidy.sh`)
* **Cppcheck**: `tool/static-analysis-cppcheck.sh` runs `cppcheck` with all checks enabled, strict inline suppressions, and treats warnings as errors (`[tool/static-analysis-cppcheck.sh:1-30]()`). It restricts file depth to avoid analyzing LLVM target files copied into `src/Target` (`[tool/static-analysis-cppcheck.sh:16-19]()`) and suppresses diagnostics inside `vendor/` and `src/Target/` (`[tool/static-analysis-cppcheck.sh:30]()`).
* **Clang-Tidy**: `tool/static-analysis-tidy.sh` invokes `clang-tidy` under C++17 standards using `libc++` and dynamic flags retrieved from `llvm-config` (`[tool/static-analysis-tidy.sh:1-47]()`).

### LLVM Installation (`tool/install-llvm.sh`)
`tool/install-llvm.sh` automates the complete provisioning of LLVM from source (`[tool/install-llvm.sh:1-110]()`). It fetches the LLVM source archive (defaulting to version `15.0.7`), unpacks it to `/tmp`, configures a CMake build with Ninja, and installs it to a user-specified prefix (`[tool/install-llvm.sh:30-104]()`). Key CMake optimization flags enforced by the script include `-DLLVM_ENABLE_PIC=ON`, `-DLLVM_ENABLE_RTTI=ON`, and targeted build configurations (`[tool/install-llvm.sh:78-102]()`).

```mermaid
graph TD
    A["Developer Command"] --> B["tool/format.sh"]
    A --> C["tool/static-analysis-cppcheck.sh"]
    A --> D["tool/static-analysis-tidy.sh"]
    A --> E["tool/install-llvm.sh"]

    B --> F["clang-format"]
    C --> G["cppcheck"]
    D --> H["clang-tidy"]
    E --> I["llvm-project CMake/Ninja Build"]

    subcode1["format.sh"] --> F
    subcode2["static-analysis-cppcheck.sh"] --> G
    subcode3["static-analysis-tidy.sh"] --> H
    subcode4["install-llvm.sh"] --> I
```
*Figure 1: Natural Language Space to Code Entity Space mapping for developer automation scripts.*

Sources: `tool/format.sh:1-27`, `tool/static-analysis-cppcheck.sh:1-31`, `tool/static-analysis-tidy.sh:1-47`, `tool/install-llvm.sh:1-111`

---

## Formatting and Linting Configurations

Style and analysis rules are strictly governed by configuration files at the repository root and inside `vendor/`.

* **`.clang-format`**: Inherits from the `WebKit` style, enforcing a 4-space indent, no tabs, and a column limit of 120 characters (`[.clang-format:1-4]()`).
* **`vendor/.clang-tidy`**: Disables all default `clang-tidy` checks (`Checks: '-*'`) for vendored third-party headers to prevent external warnings from breaking the build or analysis pipelines (`[vendor/.clang-tidy:1]()`).

Sources: `[.clang-format:1-4]`, `[vendor/.clang-tidy:1-2]`

---

## Vendored Dependencies (`vendor/`)

Nyxstone minimizes external build dependencies by vendoring header-only utility libraries under `vendor/`.

### Argh CLI Argument Parser (`vendor/argh.h`)
`argh.h` is a single-header command-line argument parser created by Adi Shavit (`[vendor/argh.h:1-2]()`). It categorizes command-line arguments into positional arguments, boolean flags, and named parameters (`[vendor/argh.h:43-49]()`). It includes compatibility shims such as `stringstream_proxy` for older GCC versions lacking `std::istringstream` move semantics (`[vendor/argh.h:50-99]()`), and provides container wrappers like `multimap_iteration_wrapper` (`[vendor/argh.h:101-119]()`).

### Expected Monadic Type (`vendor/expected.hpp`)
`expected.hpp` is Sy Brand's implementation of `std::expected` (`[vendor/expected.hpp:1-3]()`). It provides an expected-value abstraction (`tl::expected`) along with `tl::unexpected` error wrappers (`[vendor/expected.hpp:112-159]()`). This header bridges error-handling throughout the C++ core engine without depending on C++ exceptions, maintaining compatibility across diverse compiler versions (`[vendor/expected.hpp:28-111]`).

```mermaid
graph TD
    CoreEngine["Nyxstone C++ Core Engine"] --> Expected["vendor/expected.hpp : tl::expected"]
    CLI["Nyxstone CLI Application"] --> Argh["vendor/argh.h : argh::parser"]
    
    subsystem1["src/"] --> Expected
    subsystem2["tools/"] --> Argh

    classDef default fill:none,stroke:black,stroke-width:2px;
```
*Figure 2: Natural Language Space to Code Entity Space mapping for vendored headers.*

Sources: `[vendor/argh.h:1-119]`, `[vendor/expected.hpp:1-159]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [include/nyxstone.h](include/nyxstone.h)
- [src/nyxstone.cpp](src/nyxstone.cpp)

</details>



## Purpose and Scope
This page defines domain-specific terminology, LLVM Machine Code (MC) layer concepts, and internal architecture components utilized throughout Nyxstone. It bridges high-level assembly/disassembly terminology with concrete classes, structs, and configuration mechanisms implemented across the C++, Rust, and Python codebases.

---

## Term Definitions

### Target Triple
A target triple is a string identifier used by LLVM to specify the target architecture, vendor, and operating system (e.g., `x86_64-linux-gnu`, `aarch64-linux-gnu`, `armv7m-none-eabi`). Nyxstone normalizes user-supplied strings and aliases into standard LLVM `llvm::Triple` instances during initialization.
- **Code Pointer**: `[src/nyxstone.cpp:86-89]()`

### MC Layer
The Machine Code (MC) layer is LLVM's subsystem responsible for low-level assembler, disassembler, object file emission, and instruction representation (`MCInst`, `MCStreamer`, `MCContext`, `MCAsmBackend`). Nyxstone leverages the MC layer directly without patching the upstream LLVM source tree.
- **Code Pointer**: `[src/nyxstone.cpp:12-41]()`, `[include/nyxstone.h:8-19]()`

### MCELFStreamer and ELFStreamerWrapper
`MCELFStreamer` is the LLVM MC streamer subclass that outputs ELF object format structures. Nyxstone implements `ELFStreamerWrapper` as a subclass of `llvm::MCELFStreamer` to intercept section changes, restrict emission strictly to the `.text` section, catch diagnostics, and record instruction byte streams.
- **Code Pointer**: `[src/ELFStreamerWrapper.h:1-50]()`, `[src/nyxstone.cpp:3]()`

```mermaid
graph TD
    UserAssembly["User Assembly Input"] --> Parser["llvm::MCAsmParser"]
    Parser --> StreamerWrapper["ELFStreamerWrapper"]
    StreamerWrapper -->|"Validate .text only"| TextSection[".text Section Emission"]
    StreamerWrapper -->|"Capture Bytes"| InstructionBytes["Instruction Byte Vector"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 1: Natural Language Space to Code Entity Space mapping for the streaming and emission pipeline.*

Sources: `[src/ELFStreamerWrapper.h:1-50]()`, `[src/nyxstone.cpp:3]()`

### Fixup
A fixup (`llvm::MCFixup`) represents a placeholder for an expression value within an instruction or data directive that cannot be fully evaluated until assembly layout or relocation resolution takes place (such as PC-relative branch offsets or address calculations).
- **Code Pointer**: `[src/nyxstone.cpp:22]()`, `[src/nyxstone.cpp:450-520]()`

### Relocation
A relocation is an entry indicating how the linker must patch a specific address field when combining object files or resolving external symbols. Nyxstone reports external symbol references via `Relocation` structs containing address, ELF relocation type (`r_type`), symbol name, and addend information.
- **Code Pointer**: `[include/nyxstone.h:65-80]()`

### Addend
An explicit constant value (`addend`) stored either within the relocation record itself (ELF RELA format) or directly patched into the relocated instruction field (ELF REL format) to compute the final target address.
- **Code Pointer**: `[include/nyxstone.h:73-77]()`

### ITSTATE
ITSTATE refers to the execution state register flags associated with ARM/Thumb If-Then conditional block instructions. Because LLVM's `MCDisassembler` for ARM retains mutable state (`ITSTATE`) across instructions, Nyxstone instantiates a fresh disassembler per call to prevent state leaks between independent disassembly operations.
- **Code Pointer**: `[src/nyxstone.cpp:152-161]()`

### Literal Pool
A literal pool (commonly generated by pseudo-instructions like `ldr rX, =const` on ARM and AArch64) embeds constant values directly into the text segment near the referencing instruction, allowing wide constants to be loaded via PC-relative loads.
- **Code Pointer**: `[README.md:46]()`

### ADRP
`adrp` is an AArch64 instruction used to compute the base address of a 4KB memory page relative to the current PC, serving as the first half of a two-instruction sequence for loading global symbol addresses. Nyxstone includes dedicated fixup logic to handle target-specific page relocations for `adrp`.
- **Code Pointer**: `[src/nyxstone.cpp:4-5]()`, `[src/nyxstone.cpp:450-480]()`

### TextOnlyObjectFileInfo
`TextOnlyObjectFileInfo` is a minimal subclass replacement for LLVM's `MCObjectFileInfo`. Standard LLVM object file initializers allocate approximately 40 section descriptors; `TextOnlyObjectFileInfo` overrides this behavior to register solely the `.text` section, optimizing memory and execution time.
- **Code Pointer**: `[include/nyxstone.h:23-37]()`

### llvm-config
`llvm-config` is a command-line utility provided by LLVM installations that outputs build flags, library paths, include directories, and system dependencies necessary for compiling software against LLVM.
- **Code Pointer**: `[README.md:103]()`

### CXX Bridge
The `cxx` crate integration layer (`cxx bridge`) establishes safe, zero-overhead foreign function interfaces between Rust and C++, defining shared data structures and API boundaries across language borders.
- **Code Pointer**: `[bindings/rust/]`

### pybind11
`pybind11` is a header-only C++ library used to create Python bindings for C++ code. Nyxstone uses `pybind11` to expose the C++ core engine (`Nyxstone`, `NyxstoneBuilder`, `AssemblyResult`) directly to Python callers.
- **Code Pointer**: `[bindings/python/]`

### NYXSTONE_LLVM_PREFIX
`NYXSTONE_LLVM_PREFIX` is an environment variable or CMake configuration variable that forces the build system to search exclusively within a specified custom LLVM installation directory, bypassing default system paths.
- **Code Pointer**: `[README.md:65-87]()`

```mermaid
graph TD
    EnvVar["NYXSTONE_LLVM_PREFIX"] --> CMake["FindLLVM-Wrapper / build.rs"]
    CMake --> TargetLLVM["LLVM Installation Path"]
    TargetLLVM --> CxxBridge["cxx bridge (Rust)"]
    TargetLLVM --> Pybind11["pybind11 (Python)"]
    TargetLLVM --> CppCore["NyxstoneBuilder C++ Core"]

    classDef default stroke:#000,fill:#fff;
```
*Diagram 2: Natural Language Space to Code Entity Space mapping for configuration routing and bindings integration.*

Sources: `[README.md:65-87]()`, `[bindings/rust/]`, `[bindings/python/]`