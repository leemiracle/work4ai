# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm.pc.in](bddisasm.pc.in)
- [bddisasmConfig.cmake](bddisasmConfig.cmake)
- [docs/source/index.rst](docs/source/index.rst)
- [inc/bddisasm_types.h](inc/bddisasm_types.h)
- [inc/bdshemu_x86.h](inc/bdshemu_x86.h)

</details>



The bddisasm repository provides a lightweight, high-performance x86/x64 instruction disassembler and shellcode emulator designed for integration in security research, malware analysis, and reverse engineering applications. The system consists of core C libraries, command-line tools, language bindings, and comprehensive build infrastructure.

For information about specific API usage and function references, see [Core API Reference](#2.1.3). For build configuration and development workflows, see [Build System and Development](#5).

## System Architecture

The bddisasm ecosystem is built around two core C libraries that provide the foundation for all other components:

```mermaid
graph TB
    subgraph "Core Libraries"
        bddisasm["bddisasm<br/>NdDecode* APIs<br/>INSTRUX Structure"]
        bdshemu["bdshemu<br/>ShemuEmulate API<br/>SHEMU_CONTEXT"]
    end
    
    subgraph "Code Generation"
        isagen["isagenerator<br/>generate_tables.py<br/>*.dat files"]
        tables["Generated Headers<br/>instructions.h<br/>mnemonics.h<br/>table_*.h"]
    end
    
    subgraph "Tools & Applications"
        disasmtool["disasmtool<br/>CLI Application<br/>main.c"]
        fuzzer["bdshemu_fuzzer<br/>AFL/LibFuzzer Integration"]
    end
    
    subgraph "Language Bindings"
        pybind["pybddisasm<br/>SWIG Bindings<br/>setup.py"]
        rustbind["rsbddisasm<br/>FFI Bindings<br/>lib.rs"]
    end
    
    subgraph "Distribution"
        cmake["CMakeLists.txt<br/>Build Configuration"]
        github_ci[".github/workflows/ci.yml<br/>Multi-platform CI"]
        vcpkg_pkg["vcpkg Package<br/>bddisasm.pc.in"]
    end
    
    isagen --> tables
    tables --> bddisasm
    bddisasm --> bdshemu
    bddisasm --> disasmtool
    bdshemu --> disasmtool
    bdshemu --> fuzzer
    bddisasm --> pybind
    bddisasm --> rustbind
    cmake --> github_ci
    github_ci --> vcpkg_pkg
```

**Sources:** [README.md:1-352](), [.github/workflows/ci.yml:1-213](), [bddisasm.pc.in:1-20]()

## Core Processing Pipeline

The instruction processing flow demonstrates how raw bytes are transformed into structured data and execution results:

```mermaid
graph LR
    subgraph "Input Processing"
        raw_bytes["Raw x86/x64<br/>Instruction Bytes<br/>uint8_t*"]
        context["ND_CONTEXT<br/>DefCode/DefData<br/>VendMode/FeatMode"]
    end
    
    subgraph "bddisasm Decoding"
        decode_api["NdDecodeEx<br/>NdDecodeWithContext<br/>NdDecodeMini"]
        lookup["Table Lookup<br/>Legacy/VEX/EVEX<br/>instructions.h"]
        instrux["INSTRUX Structure<br/>~480 bytes<br/>Full Instruction Info"]
        instrux_mini["INSTRUX_MINI<br/>64 bytes<br/>Core Info Only"]
    end
    
    subgraph "Output Generation"
        formatter["NdToText API<br/>Intel Syntax<br/>Assembly String"]
        shemu_ctx["SHEMU_CONTEXT<br/>CPU State<br/>Memory Layout"]
        emulator["ShemuEmulate<br/>Instruction Execution<br/>Stack Simulation"]
    end
    
    raw_bytes --> decode_api
    context --> decode_api
    decode_api --> lookup
    lookup --> instrux
    lookup --> instrux_mini
    instrux --> formatter
    instrux --> shemu_ctx
    shemu_ctx --> emulator
```

**Sources:** [README.md:179-350](), [docs/source/index.rst:71-153](), [inc/bdshemu_x86.h:14-89]()

## Core Components

### bddisasm Library

The primary disassembly engine provides table-driven instruction decoding with comprehensive operand analysis. Key APIs include:

| Function | Purpose | Output Structure |
|----------|---------|------------------|
| `NdDecodeEx` | Standard decoding with buffer bounds | `INSTRUX` (480 bytes) |
| `NdDecodeWithContext` | Context-aware decoding | `INSTRUX` |
| `NdDecodeMini` | Performance-optimized decoding | `INSTRUX_MINI` (64 bytes) |
| `NdToText` | Assembly text generation | Intel syntax string |

**Sources:** [README.md:179-206](), [docs/source/index.rst:71-157]()

### bdshemu Library

The shellcode emulation engine executes x86 instructions in a controlled environment using the `ShemuEmulate` function. It maintains CPU state through `SHEMU_CONTEXT` and simulates memory operations including stack management and shellcode execution.

**Sources:** [README.md:8](), [inc/bdshemu_x86.h:14-89]()

### disasmtool CLI

Command-line interface that demonstrates both disassembly and emulation capabilities. The tool processes binary files and provides human-readable output for analysis workflows.

**Sources:** [README.md:10](), [.github/workflows/ci.yml:46-51]()

### isagenerator System

Python-based code generation system that processes instruction definition files (`*.dat`) to produce C header files containing lookup tables. The `generate_tables.py` script creates `instructions.h`, `mnemonics.h`, and table files that drive the core decoding engine.

**Sources:** [README.md:9](), [.github/workflows/ci.yml:71-75]()

## Key Design Principles

The system architecture adheres to strict design constraints that enable deployment across diverse environments:

- **Zero Memory Allocation**: All operations use stack-based storage or caller-provided buffers
- **Thread Safety**: No global state modifications or shared mutable data
- **Platform Agnostic**: Supports user mode, kernel mode, and hypervisor environments
- **Performance Optimized**: Sub-300 CPU clock cycles per instruction decode
- **Comprehensive Coverage**: Full x86/x64 instruction set with ISA extension support

**Sources:** [README.md:13-22](), [docs/source/index.rst:31-69](), [inc/bddisasm_types.h:1-115]()

## Build and Distribution Matrix

The system supports multiple build configurations across platforms:

```mermaid
graph TB
    subgraph "Build Configurations"
        debug["debug-sanitizers<br/>ASAN + UBSAN"]
        release["release<br/>Optimized Build"]
        nomnem["no-mnemonic<br/>Minimal Footprint"]
    end
    
    subgraph "Platform Support"
        linux["Linux<br/>GCC/Clang<br/>CMake"]
        windows["Windows<br/>MSVC/MSBuild<br/>WDK Support"]
        macos["macOS<br/>Clang<br/>CMake"]
    end
    
    subgraph "Distribution Channels"
        vcpkg_dist["vcpkg Package<br/>Static Libraries"]
        github_releases["GitHub Releases<br/>Pre-compiled Binaries"]
        cmake_targets["CMake Targets<br/>bddisasm::bddisasm<br/>bddisasm::bdshemu"]
    end
    
    debug --> linux
    debug --> windows
    debug --> macos
    release --> vcpkg_dist
    release --> github_releases
    release --> cmake_targets
```

**Sources:** [.github/workflows/ci.yml:23-213](), [README.md:23-161](), [bddisasmConfig.cmake:1-2]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [docs/source/index.rst](docs/source/index.rst)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)
- [isagenerator/disasmlib.py](isagenerator/disasmlib.py)
- [isagenerator/generate_tables.py](isagenerator/generate_tables.py)

</details>



This document provides a high-level overview of the bddisasm system architecture, covering the relationships between major components, data flow patterns, and the overall system design. For detailed information about individual libraries, see [Core Libraries](#2). For build system details, see [Build Configuration](#5.1). For language-specific integration, see [Language Bindings](#4).

## System Components and Dependencies

The bddisasm project is organized around two core C libraries with supporting tools, code generation infrastructure, and language bindings. The system is designed for modularity, with clear separation between instruction decoding, emulation, and presentation layers.

```mermaid
graph TB
    subgraph "Core Libraries"
        bddisasm["bddisasm<br/>Static Library<br/>NdDecode* APIs"]
        bdshemu["bdshemu<br/>Static Library<br/>ShemuEmulate API"]
    end
    
    subgraph "Code Generation"
        isagen["isagenerator<br/>Python Scripts<br/>generate_tables.py"]
        tables["Generated Headers<br/>bdx86_instructions.h<br/>bdx86_table_*.h"]
        datfiles["Instruction Definitions<br/>table*.dat<br/>cpuid.dat"]
    end
    
    subgraph "CLI Tools"
        disasmtool["disasmtool<br/>Command Line Interface<br/>handle_disasm.c<br/>handle_shemu.c"]
    end
    
    subgraph "Language Bindings"
        pybddisasm["pybddisasm<br/>Python Package<br/>SWIG Wrapper"]
        rsbddisasm["rsbddisasm<br/>Rust Crate<br/>FFI Bindings"]
    end
    
    subgraph "Build System"
        cmake["CMakeLists.txt<br/>Build Configuration"]
        ci["GitHub Actions<br/>CI/CD Pipeline"]
    end
    
    datfiles --> isagen
    isagen --> tables
    tables --> bddisasm
    bddisasm --> bdshemu
    bddisasm --> disasmtool
    bdshemu --> disasmtool
    bddisasm --> pybddisasm
    bddisasm --> rsbddisasm
    cmake --> bddisasm
    cmake --> bdshemu
    cmake --> disasmtool
    ci --> cmake
```

**System Architecture Overview**

Sources: [CMakeLists.txt:1-341](), [README.md:1-352](), [isagenerator/generate_tables.py:1-817]()

## Instruction Processing Pipeline

The heart of the system is a table-driven instruction decoder that transforms raw x86/x64 bytes into structured information. The processing pipeline flows from byte-level decoding through semantic analysis to human-readable output or emulation.

```mermaid
graph LR
    subgraph "Input Processing"
        bytes["Raw Instruction Bytes<br/>uint8_t* Code"]
        context["ND_CONTEXT<br/>DefCode, DefData<br/>VendMode, FeatMode"]
    end
    
    subgraph "Core Decoding Engine"
        decoder["bdx86_decoder.c<br/>NdDecodeWithContext"]
        tables_lookup["Instruction Tables<br/>gLegacyMap_opcode<br/>gVexMap_*, gEvexMap_*"]
        instrux["INSTRUX Structure<br/>~480 bytes<br/>Complete instruction info"]
        instrux_mini["INSTRUX_MINI<br/>64 bytes<br/>Core info only"]
    end
    
    subgraph "Output Generation"
        formatter["bdx86_formatter.c<br/>NdToText"]
        emulator["bdshemu_x86.c<br/>ShemuEmulate"]
        text_output["Assembly Text<br/>Intel Syntax"]
        exec_result["Execution State<br/>SHEMU_CONTEXT"]
    end
    
    bytes --> decoder
    context --> decoder
    decoder --> tables_lookup
    tables_lookup --> instrux
    tables_lookup --> instrux_mini
    instrux --> formatter
    instrux --> emulator
    instrux_mini --> formatter
    formatter --> text_output
    emulator --> exec_result
```

**Instruction Processing Data Flow**

Sources: [bddisasm/bdx86_decoder.c:1-50](), [bddisasm/bdx86_formatter.c:1-50](), [bdshemu/bdshemu_x86.c:1-50](), [inc/bddisasm.h:1-50]()

## Code Generation Architecture

The instruction decoding tables are automatically generated from human-readable specification files. This design allows easy extension with new instructions without manual code modification.

```mermaid
graph TD
    subgraph "Specification Files"
        cpuid_dat["cpuid.dat<br/>CPUID Feature Flags"]
        table_dat["table*.dat<br/>Instruction Definitions<br/>Encoding, Operands, Metadata"]
    end
    
    subgraph "Generation Process"
        generate_py["generate_tables.py<br/>Table Generator<br/>instrux_to_idbe()"]
        disasmlib["disasmlib.py<br/>Parsing Framework<br/>parse_ins_file()"]
        instrux_grouper["instrux_grouper.py<br/>Decision Tree Builder"]
    end
    
    subgraph "Generated Headers"
        instructions_h["bdx86_instructions.h<br/>ND_IDBE gInstructions[]"]
        mnemonics_h["bdx86_mnemonics.h<br/>gMnemonics[] array"]
        constants_h["bdx86_constants.h<br/>ND_INS_* enums"]
        table_root_h["bdx86_table_root.h<br/>gLegacyMap_opcode"]
        table_vex_h["bdx86_table_vex.h<br/>gVexMap_*"]
        table_evex_h["bdx86_table_evex.h<br/>gEvexMap_*"]
        cpuid_h["bdx86_cpuidflags.h<br/>ND_CFF_* defines"]
    end
    
    cpuid_dat --> generate_py
    table_dat --> disasmlib
    disasmlib --> generate_py
    generate_py --> instrux_grouper
    
    generate_py --> instructions_h
    generate_py --> mnemonics_h
    generate_py --> constants_h
    generate_py --> cpuid_h
    instrux_grouper --> table_root_h
    instrux_grouper --> table_vex_h
    instrux_grouper --> table_evex_h
```

**Code Generation and Table Building Process**

Sources: [isagenerator/generate_tables.py:750-817](), [isagenerator/disasmlib.py:1-100]()

## API Layer Organization

The system provides multiple API layers to balance performance and ease of use. The architecture allows applications to choose the appropriate level of detail and performance characteristics.

```mermaid
graph TB
    subgraph "High-Level APIs"
        nddecode["NdDecode()<br/>Simple interface"]
        nddecodeex["NdDecodeEx()<br/>Buffer length aware"]
        nddecodeex2["NdDecodeEx2()<br/>Vendor preference"]
    end
    
    subgraph "Context-Based API"
        nddecode_ctx["NdDecodeWithContext()<br/>Full control<br/>ND_CONTEXT parameter"]
        ndinicontext["NdInitContext()<br/>Context initialization"]
    end
    
    subgraph "Mini API"
        nddecode_mini["NdDecodeWithContextMini()<br/>64-byte INSTRUX_MINI"]
        ndgetop_mini["NdGetOperandMini()<br/>On-demand operand decode"]
        ndtotext_mini["NdToTextMini()<br/>Lightweight formatting"]
    end
    
    subgraph "Emulation API"
        shemuemulate["ShemuEmulate()<br/>Shellcode execution<br/>SHEMU_CONTEXT"]
    end
    
    subgraph "Core Implementation"
        decoder_core["bdx86_decoder.c<br/>Core decoding logic"]
        formatter_core["bdx86_formatter.c<br/>Text generation"]
        emulator_core["bdshemu_x86.c<br/>Instruction emulation"]
    end
    
    nddecode --> decoder_core
    nddecodeex --> decoder_core
    nddecodeex2 --> decoder_core
    nddecode_ctx --> decoder_core
    ndinicontext --> decoder_core
    
    nddecode_mini --> decoder_core
    ndgetop_mini --> decoder_core
    ndtotext_mini --> formatter_core
    
    shemuemulate --> emulator_core
    
    decoder_core --> formatter_core
    decoder_core --> emulator_core
```

**API Hierarchy and Implementation Mapping**

Sources: [inc/bddisasm.h:150-250](), [inc/bdx86_api_mini.h:1-100](), [inc/bdshemu.h:1-100]()

## Build System and Distribution

The CMake-based build system supports multiple platforms, configurations, and optional components. The modular design allows selective inclusion of features based on target requirements.

| Component | CMake Option | Description |
|-----------|--------------|-------------|
| `bddisasm` | Always built | Core disassembler library |
| `bdshemu` | Always built | Shellcode emulator library |
| `disasmtool` | `BDD_INCLUDE_TOOL` | Command-line interface |
| `isagenerator` | `BDD_INCLUDE_ISAGENERATOR_X86` | Table generation |
| Tests | `BDD_INCLUDE_TESTS` | Validation framework |
| Fuzzer | `BDD_INCLUDE_FUZZERS` | Security testing |

```mermaid
graph LR
    subgraph "Build Configuration"
        cmake_root["CMakeLists.txt<br/>Main configuration<br/>Build options"]
        cmake_disasm["disasmtool/CMakeLists.txt<br/>CLI tool build"]
        cmake_isagen["isagenerator/CMakeLists.txt<br/>Python integration"]
    end
    
    subgraph "Library Targets"
        lib_bddisasm["bddisasm target<br/>Static library<br/>C11 standard"]
        lib_bdshemu["bdshemu target<br/>Static library<br/>Links bddisasm"]
    end
    
    subgraph "Optional Targets"
        exe_disasmtool["disasmtool executable<br/>BDD_INCLUDE_TOOL"]
        target_isagen["isagenerator_x86<br/>BDD_INCLUDE_ISAGENERATOR_X86"]
        target_test["test target<br/>BDD_INCLUDE_TESTS"]
        target_fuzz["fuzzer targets<br/>BDD_INCLUDE_FUZZERS"]
    end
    
    cmake_root --> lib_bddisasm
    cmake_root --> lib_bdshemu
    cmake_disasm --> exe_disasmtool
    cmake_isagen --> target_isagen
    
    lib_bddisasm --> lib_bdshemu
    lib_bddisasm --> exe_disasmtool
    lib_bdshemu --> exe_disasmtool
    lib_bdshemu --> target_fuzz
```

**Build System Target Dependencies**

Sources: [CMakeLists.txt:124-341](), [disasmtool/CMakeLists.txt:1-111](), [isagenerator/CMakeLists.txt:1-15]()

## Integration Points and External Dependencies

The system is designed to minimize external dependencies while providing flexible integration options. Key integration points include memory management, formatting functions, and platform-specific features.

| Integration Point | Purpose | Default Implementation |
|------------------|---------|----------------------|
| `nd_vsnprintf_s` | String formatting | Platform `vsnprintf` if available |
| `nd_memset` | Memory initialization | Platform `memset` if available |
| Package Managers | Distribution | vcpkg, CMake FetchContent |
| Language Bindings | FFI Integration | SWIG (Python), Raw FFI (Rust) |

The architecture supports both standalone integration and package manager distribution, with comprehensive CI/CD ensuring compatibility across Windows, Linux, and macOS platforms.

Sources: [CMakeLists.txt:147-165](), [README.md:102-160]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [disasmtool/disasmtool.c](disasmtool/disasmtool.c)
- [inc/bdshemu.h](inc/bdshemu.h)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)

</details>



This section provides an overview of the main components that form the bddisasm ecosystem. These components work together to provide x86/x64 instruction decoding and shellcode emulation capabilities across multiple programming languages and deployment scenarios.

For detailed architecture and system relationships, see [Architecture Overview](#1.1). For in-depth coverage of the core libraries, see [Core Libraries](#2). For command-line tools documentation, see [Tools and Applications](#3).

## Core Library Components

The foundation of bddisasm consists of two tightly integrated C libraries that provide the core functionality:

### bddisasm Library

The `bddisasm` static library serves as the primary x86/x64 instruction decoder. It transforms raw instruction bytes into structured `INSTRUX` data that contains comprehensive information about each decoded instruction.

**Key Functions:**
- `NdDecodeInstruction()` - Main decoding entry point
- `NdDecodeWithContext()` - Context-aware decoding
- `NdToText()` - Convert decoded instructions to human-readable assembly

**Core Data Structures:**
- `INSTRUX` - Complete instruction representation (~480 bytes)
- `INSTRUX_MINI` - Compact instruction format (64 bytes)

**Build Target:** `bddisasm` static library defined in [CMakeLists.txt:124-146]()

Sources: [CMakeLists.txt:96-146](), [inc/bddisasm.h]()

### bdshemu Library

The `bdshemu` static library provides controlled emulation of x86 instructions for malware analysis and shellcode detection. It builds upon the bddisasm decoder to execute instructions in a sandboxed environment.

**Key Functions:**
- `ShemuEmulate()` - Main emulation entry point
- `ShemuX86Emulate()` - x86-specific emulation implementation
- Memory management functions: `ShemuMemLoad()`, `ShemuMemStore()`, `ShemuMemFetch()`

**Core Data Structures:**
- `SHEMU_CONTEXT` - Complete emulation state and configuration
- `SHEMU_X86_CTX` - x86-specific CPU state including registers and segments

**Build Target:** `bdshemu` static library defined in [CMakeLists.txt:208-241]()

Sources: [CMakeLists.txt:208-241](), [inc/bdshemu.h:121-244](), [bdshemu/bdshemu.c:534-547]()

```mermaid
graph TD
    subgraph "Core Libraries"
        bddisasm["bddisasm Library<br/>Static Library Target"]
        bdshemu["bdshemu Library<br/>Static Library Target"]
    end
    
    subgraph "Key APIs"
        decode["NdDecodeInstruction()<br/>NdDecodeWithContext()<br/>NdToText()"]
        emulate["ShemuEmulate()<br/>ShemuX86Emulate()"]
    end
    
    subgraph "Data Structures"
        instrux["INSTRUX Structure<br/>~480 bytes"]
        context["SHEMU_CONTEXT Structure<br/>Complete emulation state"]
    end
    
    bddisasm --> decode
    bdshemu --> emulate
    bddisasm --> bdshemu
    decode --> instrux
    emulate --> context
    instrux --> context
```

Sources: [CMakeLists.txt:124-241](), [inc/bdshemu.h](), [bdshemu/bdshemu.c]()

## Command-Line Interface

### disasmtool Application

The `disasmtool` executable provides a comprehensive command-line interface for both disassembly and emulation operations. It serves as the primary user-facing tool and reference implementation for integrating the core libraries.

**Main Functions:**
- `handle_disasm()` - Processes disassembly commands
- `handle_shemu()` - Processes emulation commands  
- `parse_arguments()` - Command-line argument processing
- `parse_input()` - Input file and hex string parsing

**Supported Operations:**
- Instruction decoding with highlighting and extended information
- Shellcode emulation with configurable CPU state
- Performance benchmarking and statistics
- Multiple input formats (files, hex strings)

**Build Target:** `disasmtool` executable defined in [disasmtool/CMakeLists.txt:24-25]()

Sources: [disasmtool/disasmtool.c:29-37](), [disasmtool/disasmtool.c:675-682](), [disasmtool/CMakeLists.txt:24-25]()

## Code Generation System

### Instruction Table Generator

The `isagenerator_x86` target generates the lookup tables that power the bddisasm decoder. This Python-based system transforms instruction specification files into optimized C header files.

**Build Target:** `isagenerator_x86` defined in [isagenerator/CMakeLists.txt:9-13]()
**Generation Script:** `generate_tables.py` processes instruction definitions

**Generated Headers:**
- `instructions.h` - Instruction definitions
- `mnemonics.h` - Mnemonic mappings  
- `table_*.h` - Lookup table implementations

The generator runs automatically during build when Python is available and `BDD_INCLUDE_ISAGENERATOR_X86` option is enabled.

Sources: [isagenerator/CMakeLists.txt:9-13](), [CMakeLists.txt:257-260]()

## Language Bindings

The core C libraries are wrapped by language-specific bindings that provide idiomatic interfaces:

**Python Bindings:** `pybddisasm` package provides high-level Python API
**Rust Bindings:** `rsbddisasm` crate provides safe Rust wrapper with optional `no_std` support

For detailed documentation of language bindings, see [Language Bindings](#4).

## Component Integration

```mermaid
graph TB
    subgraph "Code Generation"
        datfiles["Instruction Definition Files<br/>.dat files"]
        generator["generate_tables.py<br/>Python Script"]
        headers["Generated Headers<br/>instructions.h<br/>mnemonics.h<br/>table_*.h"]
    end
    
    subgraph "Core Libraries" 
        bddisasm["bddisasm<br/>Static Library<br/>CMake Target"]
        bdshemu["bdshemu<br/>Static Library<br/>CMake Target"]
    end
    
    subgraph "CLI Application"
        disasmtool["disasmtool<br/>Executable<br/>CMake Target"]
        handle_disasm["handle_disasm()<br/>Function"]
        handle_shemu["handle_shemu()<br/>Function"]
    end
    
    subgraph "Language Bindings"
        python["pybddisasm<br/>Python Package"]
        rust["rsbddisasm<br/>Rust Crate"]
    end
    
    subgraph "Testing Infrastructure"
        tests["Test Framework<br/>Python Scripts"]
        fuzzer["bdshemu_fuzzer<br/>AFL/LibFuzzer"]
    end
    
    datfiles --> generator
    generator --> headers
    headers --> bddisasm
    bddisasm --> bdshemu
    bddisasm --> disasmtool
    bdshemu --> disasmtool
    disasmtool --> handle_disasm
    disasmtool --> handle_shemu
    bddisasm --> python
    bddisasm --> rust
    bdshemu --> fuzzer
    disasmtool --> tests
    
    style bddisasm fill:#f9f9f9
    style bdshemu fill:#f9f9f9
    style disasmtool fill:#f9f9f9
```

Sources: [CMakeLists.txt:3-6](), [CMakeLists.txt:253-264](), [disasmtool/disasmtool.c:675-682]()

## Build Configuration

The component build is controlled through CMake options defined in the main [CMakeLists.txt:3-12]():

| Option | Default | Purpose |
|--------|---------|---------|
| `BDD_INCLUDE_TOOL` | ON | Include `disasmtool` executable |
| `BDD_INCLUDE_ISAGENERATOR_X86` | ON | Include instruction table generator |
| `BDD_INCLUDE_TESTS` | OFF | Include test framework integration |
| `BDD_INCLUDE_FUZZERS` | OFF | Include `bdshemu_fuzzer` target |

All core library targets (`bddisasm`, `bdshemu`) are always built, while optional components can be selectively included based on project requirements.

Sources: [CMakeLists.txt:3-12](), [CMakeLists.txt:253-264]()

---

# Page: Core Libraries

# Core Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm/bddisasm.vcxproj](bddisasm/bddisasm.vcxproj)
- [bddisasm/bddisasm.vcxproj.filters](bddisasm/bddisasm.vcxproj.filters)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This document covers the two foundational C libraries that power the bddisasm system: the **bddisasm** disassembler library and the **bdshemu** shellcode emulator library. These libraries provide the core functionality for x86/x64 instruction decoding and emulation with no external dependencies.

For information about command-line tools and applications built on these libraries, see [Tools and Applications](#3). For language bindings that wrap these core libraries, see [Language Bindings](#4).

## Overview

The bddisasm system consists of two complementary core libraries:

| Library | Purpose | Output | Dependencies |
|---------|---------|--------|--------------|
| **bddisasm** | x86/x64 instruction decoder | `INSTRUX` structures with complete instruction metadata | None |
| **bdshemu** | Lightweight shellcode emulator | Execution results and CPU state changes | bddisasm |

Both libraries are designed with the following characteristics:
- **Lightweight**: Written in C with no external dependencies
- **Fast**: Less than 300 CPU clocks per decoded instruction
- **Thread-safe**: No global state, no memory allocation
- **Portable**: Works in user/kernel/hypervisor environments on Windows and Linux

## Core Library Architecture

```mermaid
graph TB
    subgraph "Raw Input"
        bytes["Raw x86/x64<br/>Instruction Bytes"]
    end
    
    subgraph "bddisasm Library"
        decoder["bdx86_decoder.c<br/>NdDecodeWithContext()"]
        tables["Generated Tables<br/>bdx86_table_*.h"]
        formatter["bdx86_formatter.c<br/>NdToText()"]
        
        subgraph "API Layer"
            legacy_api["Legacy API<br/>NdDecode()<br/>NdDecodeEx()"]
            mini_api["Mini API<br/>NdDecodeMini()<br/>INSTRUX_MINI"]
        end
        
        instrux["INSTRUX Structure<br/>~480 bytes<br/>Complete metadata"]
        instrux_mini["INSTRUX_MINI Structure<br/>64 bytes<br/>Core info only"]
    end
    
    subgraph "bdshemu Library"
        emulator["ShemuEmulate()<br/>Instruction Emulator"]
        context["SHEMU_CONTEXT<br/>CPU State"]
        memory["Memory Management<br/>Stack/Shellcode"]
    end
    
    subgraph "Output"
        text_out["Assembly Text<br/>Intel Syntax"]
        exec_out["Emulation Results<br/>CPU State Changes"]
    end
    
    bytes --> decoder
    decoder --> tables
    tables --> legacy_api
    tables --> mini_api
    legacy_api --> instrux
    mini_api --> instrux_mini
    instrux --> formatter
    formatter --> text_out
    
    instrux --> emulator
    emulator --> context
    context --> memory
    emulator --> exec_out
```

**Sources**: [README.md:6-11](), [bddisasm/bddisasm.vcxproj:649-671]()

## bddisasm Library

The bddisasm library provides comprehensive x86/x64 instruction decoding through a table-driven approach. The library processes raw instruction bytes and produces richly detailed instruction metadata.

### Core Components

```mermaid
graph LR
    subgraph "Core Files"
        decoder["bdx86_decoder.c<br/>Main decode engine"]
        formatter["bdx86_formatter.c<br/>Text generation"]
        operand["bdx86_operand.c<br/>Operand analysis"]
        helpers["bdx86_helpers.c<br/>Utility functions"]
        idbe["bdx86_idbe.c<br/>Instruction database"]
        crt["bddisasm_crt.c<br/>CRT functions"]
    end
    
    subgraph "Generated Tables"
        table_root["bdx86_table_root.h<br/>Legacy instructions"]
        table_vex["bdx86_table_vex.h<br/>VEX encoded"]
        table_evex["bdx86_table_evex.h<br/>EVEX encoded"]
        table_xop["bdx86_table_xop.h<br/>XOP encoded"]
        instructions["bdx86_instructions.h<br/>Instruction definitions"]
        mnemonics["bdx86_mnemonics.h<br/>Mnemonic strings"]
    end
    
    subgraph "Public Headers"
        main_header["bddisasm.h<br/>Main API"]
        types_header["bddisasm_types.h<br/>Data structures"]
        core_header["bdx86_core.h<br/>Core definitions"]
    end
    
    decoder --> table_root
    decoder --> table_vex
    decoder --> table_evex
    decoder --> table_xop
    formatter --> mnemonics
    operand --> instructions
```

**Sources**: [bddisasm/bddisasm.vcxproj.filters:54-68](), [bddisasm/bddisasm.vcxproj:683-695]()

### API Structure

The bddisasm library provides two API variants for different performance and memory requirements:

#### Legacy API
The legacy API provides complete instruction information in a large `INSTRUX` structure:

- `NdDecode()` - Basic decode without length checking
- `NdDecodeEx()` - Decode with buffer length validation  
- `NdDecodeEx2()` - Decode with preferred vendor selection
- `NdDecodeWithContext()` - Full-featured decode with context

#### Mini API
The mini API provides core instruction information in a compact `INSTRUX_MINI` structure:

- `NdDecodeMini()` - Compact 64-byte decode result
- `NdDecodeWithContextMini()` - Context-aware mini decode
- `NdGetOperandMini()` - On-demand operand retrieval

**Sources**: [README.md:183-205](), [inc/bdx86_api_legacy.h](), [inc/bdx86_api_mini.h]()

## bdshemu Library  

The bdshemu library builds upon bddisasm to provide lightweight shellcode emulation capabilities. It implements a subset of x86/x64 instructions sufficient for analyzing common shellcode patterns.

### Emulation Architecture

```mermaid
graph TB
    subgraph "Input"
        shellcode["Shellcode Buffer<br/>Raw bytes to emulate"]
        initial_state["Initial CPU State<br/>Registers, flags"]
    end
    
    subgraph "bdshemu Core"
        shemu_ctx["SHEMU_CONTEXT<br/>CPU state tracking"]
        emulate_func["ShemuEmulate()<br/>Main emulation loop"]
        
        subgraph "Memory Management"
            stack_mem["Emulated Stack<br/>Local memory"]
            shellcode_mem["Shellcode Memory<br/>Read/write/execute"]
            external_mem["External Memory<br/>Limited access"]
        end
        
        subgraph "Instruction Processing"
            decode_step["Decode Step<br/>Uses bddisasm"]
            execute_step["Execute Step<br/>Instruction emulation"]
            state_update["State Update<br/>Registers, memory"]
        end
    end
    
    subgraph "Output"
        final_state["Final CPU State<br/>Modified registers"]
        memory_changes["Memory Changes<br/>Stack modifications"]
        execution_trace["Execution Trace<br/>Optional logging"]
    end
    
    shellcode --> shemu_ctx
    initial_state --> shemu_ctx
    shemu_ctx --> emulate_func
    emulate_func --> decode_step
    decode_step --> execute_step
    execute_step --> state_update
    state_update --> shemu_ctx
    
    emulate_func --> stack_mem
    emulate_func --> shellcode_mem
    emulate_func --> external_mem
    
    shemu_ctx --> final_state
    stack_mem --> memory_changes
    emulate_func --> execution_trace
```

**Sources**: [README.md:8](), [bdshemu/ directory structure]()

## Integration and Dependencies

The relationship between the core libraries follows a clear dependency hierarchy:

```mermaid
graph TB
    subgraph "External Dependencies"
        nd_vsnprintf["nd_vsnprintf_s()<br/>User-provided"]
        nd_memset["nd_memset()<br/>User-provided"]
    end
    
    subgraph "Generated Code"
        isagen["isagenerator<br/>Python scripts"]
        tables_gen["Generated Tables<br/>instructions.h<br/>mnemonics.h<br/>table_*.h"]
    end
    
    subgraph "bddisasm Library"
        bdd_core["Core Decoder<br/>bdx86_decoder.c"]
        bdd_formatter["Text Formatter<br/>bdx86_formatter.c"]
        bdd_api["Public API<br/>NdDecode family"]
    end
    
    subgraph "bdshemu Library"
        shemu_core["Emulation Engine<br/>ShemuEmulate()"]
        shemu_ctx["Context Management<br/>SHEMU_CONTEXT"]
    end
    
    subgraph "Build Outputs"
        lib_bdd["libbddisasm.a/.lib<br/>Static library"]
        lib_shemu["libbdshemu.a/.lib<br/>Static library"]
    end
    
    isagen --> tables_gen
    tables_gen --> bdd_core
    nd_vsnprintf --> bdd_formatter
    nd_memset --> bdd_core
    bdd_core --> bdd_api
    bdd_formatter --> bdd_api
    bdd_api --> lib_bdd
    
    lib_bdd --> shemu_core
    shemu_core --> shemu_ctx
    shemu_ctx --> lib_shemu
```

**Sources**: [README.md:102-104](), [README.md:216-230](), [CMakeLists.txt build configuration]()

## Build Configuration

Both libraries are built as static libraries with multiple configuration options:

| Configuration | Purpose | Preprocessor Defines |
|---------------|---------|---------------------|
| Debug | Development builds | `DEBUG`, `_DEBUG` |
| Release | Optimized builds | `NDEBUG` |
| DebugKernel | Windows kernel debug | `DEBUG` + kernel flags |
| ReleaseKernel | Windows kernel release | `NDEBUG` + kernel flags |

The libraries support multiple platforms:
- **Windows**: x86, x64, ARM64 (user and kernel mode)
- **Linux**: x86, x64, ARM64 (user mode)
- **Build Systems**: CMake, MSBuild, Make

**Sources**: [bddisasm/bddisasm.vcxproj:61-647](), [CMakeLists.txt configuration]()

## Key Data Structures

The core libraries work with several key data structures:

| Structure | Size | Purpose | Library |
|-----------|------|---------|---------|
| `INSTRUX` | ~480 bytes | Complete instruction metadata | bddisasm |
| `INSTRUX_MINI` | 64 bytes | Compact instruction info | bddisasm |
| `ND_CONTEXT` | Variable | Decode context and settings | bddisasm |
| `SHEMU_CONTEXT` | Variable | CPU emulation state | bdshemu |

These structures provide the interface between raw instruction bytes and higher-level analysis tools, forming the foundation for all disassembly and emulation operations in the bddisasm ecosystem.

**Sources**: [README.md:195-201](), [inc/bddisasm_types.h](), [inc/bdx86_core.h]()

---

# Page: bddisasm Library

# bddisasm Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bindings/pybddisasm/setup.py](bindings/pybddisasm/setup.py)
- [docs/source/index.rst](docs/source/index.rst)
- [inc/bddisasm.h](inc/bddisasm.h)
- [inc/bddisasm_version.h](inc/bddisasm_version.h)
- [inc/bdx86_core.h](inc/bdx86_core.h)

</details>



This document covers the core `bddisasm` library, which is responsible for decoding x86/x64 instruction bytes into structured data. The library provides both full and minimal decoding APIs, table-driven instruction lookup, and comprehensive instruction information extraction. For information about the shellcode emulation capabilities, see [bdshemu Library](#2.2). For command-line usage, see [disasmtool CLI](#3.1).

## Library Architecture

The `bddisasm` library follows a table-driven architecture where instruction bytes are decoded through lookup tables generated from instruction specifications. The library provides two main API tiers: a full-featured API that populates a comprehensive `INSTRUX` structure, and a minimal API that uses a compact `INSTRUX_MINI` structure for performance-critical scenarios.

### Core Components Diagram

```mermaid
graph TB
    subgraph "Public API Layer"
        NdDecodeEx["NdDecodeEx()"]
        NdDecodeWithContext["NdDecodeWithContext()"]
        NdDecodeMini["NdDecodeMini()"]
        NdToText["NdToText()"]
        NdInitContext["NdInitContext()"]
    end
    
    subgraph "Core Structures"
        INSTRUX["INSTRUX<br/>~488 bytes"]
        INSTRUX_MINI["INSTRUX_MINI<br/>64 bytes"]
        ND_CONTEXT["ND_CONTEXT<br/>Decode Context"]
        ND_OPERAND["ND_OPERAND<br/>Operand Info"]
    end
    
    subgraph "Decoding Engine"
        TableLookup["Table-Driven<br/>Decoder"]
        InstructionTables["Generated Tables<br/>instructions.h<br/>table_*.h"]
        PrefixParser["Prefix Parser"]
        ModRMDecoder["ModR/M & SIB<br/>Decoder"]
    end
    
    subgraph "Output Formatters"
        TextFormatter["Intel Syntax<br/>Formatter"]
        MnemonicLookup["Mnemonic<br/>Lookup"]
    end
    
    %% API to Structures
    NdDecodeEx --> INSTRUX
    NdDecodeWithContext --> INSTRUX
    NdDecodeMini --> INSTRUX_MINI
    NdToText --> TextFormatter
    NdInitContext --> ND_CONTEXT
    
    %% Decoding flow
    INSTRUX --> TableLookup
    INSTRUX_MINI --> TableLookup
    ND_CONTEXT --> TableLookup
    TableLookup --> InstructionTables
    TableLookup --> PrefixParser
    TableLookup --> ModRMDecoder
    
    %% Output formatting
    INSTRUX --> TextFormatter
    INSTRUX_MINI --> TextFormatter
    TextFormatter --> MnemonicLookup
```

**Sources:** [inc/bddisasm.h:1-11](), [inc/bdx86_core.h:1-2000](), [README.md:179-206]()

## Decoding APIs

The library provides multiple decoding entry points optimized for different use cases:

| API Function | Input Buffer | Context | Output Size | Use Case |
|--------------|--------------|---------|-------------|----------|
| `NdDecode` | Unbounded | Implicit | ~488 bytes | Legacy compatibility |
| `NdDecodeEx` | Size-bounded | Implicit | ~488 bytes | Standard decoding |
| `NdDecodeEx2` | Size-bounded | Vendor preference | ~488 bytes | Vendor-specific decoding |
| `NdDecodeWithContext` | Size-bounded | Explicit | ~488 bytes | Full control |
| `NdDecodeMini` | Size-bounded | Implicit | 64 bytes | Performance-critical |
| `NdDecodeWithContextMini` | Size-bounded | Explicit | 64 bytes | Minimal + full control |

### Standard Decoding API

```mermaid
graph TD
    InputBytes["Raw x86/x64<br/>Instruction Bytes"]
    
    subgraph "Decode Parameters"
        DefCode["ND_CODE_16/32/64<br/>Code Mode"]
        DefData["ND_DATA_16/32/64<br/>Data Mode"] 
        DefStack["ND_STACK_16/32/64<br/>Stack Mode"]
        VendMode["ND_VEND_ANY/INTEL/AMD<br/>Vendor Preference"]
        FeatMode["ND_FEAT_ALL/NONE/MPX/CET<br/>Feature Flags"]
    end
    
    subgraph "API Entry Points"
        NdDecodeEx["NdDecodeEx(INSTRUX*, bytes, size,<br/>DefCode, DefData)"]
        NdDecodeWithContext["NdDecodeWithContext(INSTRUX*, bytes,<br/>size, ND_CONTEXT*)"]
        NdInitContext["NdInitContext(ND_CONTEXT*)"]
    end
    
    subgraph "Output"
        INSTRUX_Out["INSTRUX Structure<br/>Length, Instruction, Operands[],<br/>Attributes, Prefixes, etc."]
        NDStatus["NDSTATUS<br/>ND_STATUS_SUCCESS or error"]
    end
    
    InputBytes --> NdDecodeEx
    DefCode --> NdDecodeEx
    DefData --> NdDecodeEx
    
    InputBytes --> NdDecodeWithContext
    NdInitContext --> ND_CONTEXT
    DefCode --> ND_CONTEXT
    DefData --> ND_CONTEXT
    DefStack --> ND_CONTEXT
    VendMode --> ND_CONTEXT
    FeatMode --> ND_CONTEXT
    ND_CONTEXT --> NdDecodeWithContext
    
    NdDecodeEx --> INSTRUX_Out
    NdDecodeWithContext --> INSTRUX_Out
    NdDecodeEx --> NDStatus
    NdDecodeWithContext --> NDStatus
```

**Sources:** [README.md:180-190](), [inc/bdx86_core.h:32-53](), [inc/bdx86_core.h:56-87]()

### Minimal Decoding API

The minimal API provides a 64-byte `INSTRUX_MINI` structure for performance-critical scenarios where full instruction metadata is not required:

```mermaid
graph LR
    subgraph "Minimal Decode Flow"
        InputBytes["Instruction Bytes"]
        NdDecodeMini["NdDecodeMini()"]
        INSTRUX_MINI["INSTRUX_MINI<br/>64 bytes"]
        
        subgraph "On-Demand Access"
            NdGetOperandMini["NdGetOperandMini(INSTRUX_MINI*,<br/>index, ND_OPERAND*)"]
            NdGetStackAccessMini["NdGetStackAccessMini()"]
            NdGetValidModesMini["NdGetValidModesMini()"]
            NdToTextMini["NdToTextMini()"]
        end
        
        InputBytes --> NdDecodeMini
        NdDecodeMini --> INSTRUX_MINI
        INSTRUX_MINI --> NdGetOperandMini
        INSTRUX_MINI --> NdGetStackAccessMini  
        INSTRUX_MINI --> NdGetValidModesMini
        INSTRUX_MINI --> NdToTextMini
    end
```

**Sources:** [README.md:194-206](), [CHANGELOG.md:10-15]()

## Core Data Structures

### INSTRUX Structure

The `INSTRUX` structure is the primary output of the full decoding API, containing comprehensive instruction information:

| Field Category | Key Fields | Description |
|----------------|------------|-------------|
| Basic Info | `Length`, `Instruction`, `Mnemonic` | Core instruction identification |
| Operands | `Operands[]`, `OperandsCount`, `ExpOperandsCount` | Explicit and implicit operands |
| Encoding | `OpMode`, `AddrMode`, `VecMode`, `EncMode` | Instruction encoding details |
| Prefixes | `HasRex`, `HasVex`, `HasEvex`, `PrefixesMap` | Prefix information |
| Attributes | `Attributes`, `ValidPrefixes`, `ValidModes` | Instruction characteristics |
| Access | `MemoryAccess`, `RipAccess`, `FlagsAccess` | Memory and register access patterns |

**Sources:** [inc/bdx86_core.h:1400-1600](), [CHANGELOG.md:98-127]()

### Operand Structure

Each operand in the `Operands[]` array uses the `ND_OPERAND` structure:

```mermaid
graph TD
    ND_OPERAND["ND_OPERAND"]
    
    subgraph "Operand Type (ND_OPERAND_TYPE)"
        ND_OP_REG["ND_OP_REG<br/>Register"]
        ND_OP_MEM["ND_OP_MEM<br/>Memory"]
        ND_OP_IMM["ND_OP_IMM<br/>Immediate"]
        ND_OP_OFFS["ND_OP_OFFS<br/>Relative Offset"]
        ND_OP_ADDR["ND_OP_ADDR<br/>Absolute Address"]
    end
    
    subgraph "Type-Specific Info"
        RegInfo["Register:<br/>Type, Size, Reg, Count"]
        MemInfo["Memory:<br/>Base, Index, Scale, Disp,<br/>Seg, IsStack, HasSib"]
        ImmInfo["Immediate:<br/>Imm, RawSize"]
        OffInfo["Offset:<br/>Rel, RawSize"]
        AddrInfo["Address:<br/>BaseSeg, Offset"]
    end
    
    subgraph "Common Fields"
        Size["Size (bytes)"]
        Access["Access (Read/Write/Cond)"]
        Encoding["Encoding (R/M/V/I/etc)"]
    end
    
    ND_OPERAND --> ND_OP_REG
    ND_OPERAND --> ND_OP_MEM
    ND_OPERAND --> ND_OP_IMM
    ND_OPERAND --> ND_OP_OFFS
    ND_OPERAND --> ND_OP_ADDR
    
    ND_OP_REG --> RegInfo
    ND_OP_MEM --> MemInfo
    ND_OP_IMM --> ImmInfo
    ND_OP_OFFS --> OffInfo
    ND_OP_ADDR --> AddrInfo
    
    ND_OPERAND --> Size
    ND_OPERAND --> Access
    ND_OPERAND --> Encoding
```

**Sources:** [inc/bdx86_core.h:472-485](), [inc/bdx86_core.h:714-850]()

## Instruction Decoding Process

The decoding engine follows a multi-stage pipeline that transforms raw bytes into structured instruction data:

### Decoding Pipeline

```mermaid
graph TD
    RawBytes["Raw Instruction<br/>Bytes (1-15)"]
    
    subgraph "Stage 1: Prefix Processing"
        PrefixScan["Prefix Scanner"]
        PrefixTypes["Legacy Prefixes:<br/>F0,F2,F3,26,2E,36,3E,64,65,66,67<br/>REX: 40-4F<br/>VEX: C4,C5<br/>EVEX: 62<br/>XOP: 8F"]
    end
    
    subgraph "Stage 2: Opcode Lookup"
        OpcodeExtract["Opcode Extraction"]
        TableWalk["Instruction Table<br/>Traversal"]
        InstrTables["Primary Tables:<br/>table_*.h"]
    end
    
    subgraph "Stage 3: Operand Decoding"
        ModRMParse["ModR/M Parsing"]
        SIBParse["SIB Parsing"] 
        DispParse["Displacement<br/>Extraction"]
        ImmParse["Immediate<br/>Extraction"]
    end
    
    subgraph "Stage 4: Validation"
        ModeCheck["Mode Validation<br/>16/32/64-bit"]
        PrefixValid["Prefix Compatibility"]
        FeatureCheck["CPUID Feature<br/>Validation"]
    end
    
    subgraph "Output"
        INSTRUXFill["INSTRUX Population"]
        StatusReturn["ND_STATUS_SUCCESS<br/>or Error Code"]
    end
    
    RawBytes --> PrefixScan
    PrefixScan --> PrefixTypes
    PrefixTypes --> OpcodeExtract
    OpcodeExtract --> TableWalk
    TableWalk --> InstrTables
    InstrTables --> ModRMParse
    ModRMParse --> SIBParse
    SIBParse --> DispParse
    DispParse --> ImmParse
    ImmParse --> ModeCheck
    ModeCheck --> PrefixValid
    PrefixValid --> FeatureCheck
    FeatureCheck --> INSTRUXFill
    FeatureCheck --> StatusReturn
```

**Sources:** [inc/bdx86_core.h:148-175](), [README.md:17-21]()

### Error Handling

The library uses `NDSTATUS` return values to indicate decode results:

| Status Code | Macro | Description |
|-------------|--------|-------------|
| `ND_STATUS_SUCCESS` | `ND_SUCCESS()` | Successful decode |
| `ND_STATUS_BUFFER_TOO_SMALL` | | Input buffer insufficient |
| `ND_STATUS_INVALID_INSTRUCTION` | | Invalid instruction encoding |
| `ND_STATUS_INVALID_PREFIX` | | Invalid prefix combination |

**Sources:** [inc/bddisasm_status.h](), [README.md:240-245]()

## Text Formatting

The library provides Intel-syntax text formatting through the `NdToText` family of functions:

```mermaid
graph LR
    subgraph "Input Sources"
        INSTRUX_Input["INSTRUX Structure"]
        INSTRUX_MINI_Input["INSTRUX_MINI Structure"]
        FormatOptions["Format Options<br/>(reserved for future)"]
    end
    
    subgraph "Text Generation"
        NdToText["NdToText(INSTRUX*, options,<br/>bufsize, buffer)"]
        NdToTextMini["NdToTextMini(INSTRUX_MINI*,<br/>options, bufsize, buffer)"]
        
        subgraph "Formatting Components"
            MnemonicFormat["Mnemonic Formatting"]
            OperandFormat["Operand Formatting"]
            PrefixFormat["Prefix Annotation"]
            SyntaxRules["Intel Syntax Rules"]
        end
    end
    
    subgraph "Output"
        TextBuffer["char buffer[]<br/>ND_MIN_BUF_SIZE (128)"]
    end
    
    INSTRUX_Input --> NdToText
    INSTRUX_MINI_Input --> NdToTextMini
    FormatOptions --> NdToText
    FormatOptions --> NdToTextMini
    
    NdToText --> MnemonicFormat
    NdToTextMini --> MnemonicFormat
    MnemonicFormat --> OperandFormat
    OperandFormat --> PrefixFormat
    PrefixFormat --> SyntaxRules
    SyntaxRules --> TextBuffer
```

**Sources:** [README.md:291-296](), [inc/bdx86_core.h:334]()

## Performance Characteristics

The library is optimized for high-performance instruction decoding with specific design choices that prioritize speed:

| Metric | Value | Design Choice |
|--------|-------|---------------|
| Decode Speed | ~235 clocks/instruction | Table-driven lookup |
| Memory Allocation | 0 bytes | Stack-only operation |
| Thread Safety | Full | No global state |
| INSTRUX Size | 488 bytes | Reduced from 856 bytes |
| INSTRUX_MINI Size | 64 bytes | Minimal structure |
| Cache Efficiency | High | Compact lookup tables |

The minimal API provides additional performance benefits by deferring operand and metadata extraction until explicitly requested through dedicated accessor functions.

**Sources:** [README.md:17-21](), [CHANGELOG.md:98-101](), [inc/bdx86_core.h:332-337]()

---

# Page: Instruction Decoding Engine

# Instruction Decoding Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm/bdx86_decoder.c](bddisasm/bdx86_decoder.c)
- [bddisasm/include/bdx86_mnemonics.h](bddisasm/include/bdx86_mnemonics.h)
- [bddisasm/include/bdx86_table_evex.h](bddisasm/include/bdx86_table_evex.h)
- [bddisasm/include/bdx86_table_root.h](bddisasm/include/bdx86_table_root.h)
- [bddisasm/include/bdx86_table_vex.h](bddisasm/include/bdx86_table_vex.h)
- [bddisasm/include/bdx86_table_xop.h](bddisasm/include/bdx86_table_xop.h)
- [bddisasm/include/bdx86_tabledefs.h](bddisasm/include/bdx86_tabledefs.h)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This page covers the core table-driven instruction decoder within the bddisasm library. The instruction decoding engine is responsible for parsing raw x86/x64 instruction bytes and producing structured `INSTRUX` data containing detailed information about each decoded instruction.

For information about instruction formatting and text output, see [Instruction Formatting](#2.1.2). For the complete API reference including all decode functions, see [Core API Reference](#2.1.3).

## Overview

The bddisasm instruction decoding engine uses a table-driven approach to decode x86/x64 instructions. The decoder processes instruction bytes sequentially, using hierarchical lookup tables to identify instructions and extract operand information. The engine supports all major x86 instruction encodings including Legacy, VEX, EVEX, XOP, and REX2 prefixes.

### Decoding Pipeline

```mermaid
flowgraph TD
    input["Raw Instruction Bytes"]
    context["ND_CONTEXT"]
    fetch_prefix["NdFetchPrefixes()"]
    fetch_opcode["NdFetchOpcodes()"]
    fetch_modrm["NdFetchModrmSibDisplacement()"]
    fetch_imm["NdFetchImmediates()"]
    table_lookup["Table Lookup System"]
    instrux["INSTRUX Structure"]
    
    input --> fetch_prefix
    context --> fetch_prefix
    fetch_prefix --> fetch_opcode
    fetch_opcode --> table_lookup
    table_lookup --> fetch_modrm
    fetch_modrm --> fetch_imm
    fetch_imm --> instrux
```

Sources: [bddisasm/bdx86_decoder.c:583-752](), [bddisasm/bdx86_decoder.c:756-801](), [bddisasm/bdx86_decoder.c:934-1014]()

## Core Data Structures

### INSTRUX and INSTRUX_MINI

The decoder produces two types of output structures:

- **`INSTRUX`**: Full ~480-byte structure containing complete instruction information
- **`INSTRUX_MINI`**: Compact 64-byte structure with core instruction data only

```mermaid
classDiagram
    class INSTRUX {
        +Length: UINT8
        +OpOffset: UINT8
        +PrimaryOpCode: UINT8
        +HasModRm: BOOL
        +HasSib: BOOL
        +HasDisp: BOOL
        +ModRm: ModRm
        +Sib: Sib
        +Displacement: UINT64
        +Operands[]: ND_OPERAND
        +Instruction: UINT16
        +Category: UINT8
        +IsaSet: UINT8
    }
    
    class INSTRUX_MINI {
        +Length: UINT8
        +OpOffset: UINT8
        +PrimaryOpCode: UINT8
        +HasModRm: BOOL
        +HasSib: BOOL
        +HasDisp: BOOL
        +Instruction: UINT16
        +Category: UINT8
    }
    
    class ND_INTERNAL_CONTEXT {
        +Context: ND_CONTEXT*
        +Idbe: ND_IDBE*
        +Instrux: INSTRUX_MINI*
    }
```

Sources: [bddisasm/bdx86_decoder.c:57-63]()

### Instruction Database Entry (ND_IDBE)

The `ND_IDBE` structure contains pre-computed instruction metadata used during decoding:

```mermaid
classDiagram
    class ND_IDBE {
        +Instruction: UINT16
        +Category: UINT8
        +IsaSet: UINT8
        +Mnemonic: UINT16
        +ValidPrefixes: UINT16
        +ValidModes: UINT32
        +OpsCount: UINT8
        +TupleType: UINT8
        +ExcType: UINT8
        +TestedFlags: UINT32
        +ModifiedFlags: UINT32
        +Operands[10]: UINT64
    }
```

Sources: [bddisasm/include/bdx86_tabledefs.h:420-459]()

## Table-Driven Lookup System

The decoder uses a hierarchical table system to identify instructions. Tables are organized by encoding type and use various instruction fields as indices.

### Table Hierarchy

```mermaid
flowchart TD
    root["Root Table (gLegacyMap_opcode)"]
    vex["VEX Tables"]
    evex["EVEX Tables"] 
    xop["XOP Tables"]
    
    root --> opcode["Opcode Lookup"]
    opcode --> modrm_reg["ModR/M.reg Tables"]
    opcode --> modrm_mod["ModR/M.mod Tables"]
    opcode --> prefix["Mandatory Prefix Tables"]
    
    vex --> vex_m["VEX.mmmmm Tables"]
    vex_m --> vex_pp["VEX.pp Tables"]
    vex_pp --> vex_l["VEX.L Tables"]
    vex_l --> vex_w["VEX.W Tables"]
    
    evex --> evex_m["EVEX.mmmmm Tables"]
    evex_m --> evex_pp["EVEX.pp Tables"]
    evex_pp --> evex_l["EVEX.L'L Tables"]
    evex_l --> evex_w["EVEX.W Tables"]
    
    xop --> xop_m["XOP.mmmmm Tables"]
```

Sources: [bddisasm/bdx86_decoder.c:44-54](), [bddisasm/include/bdx86_tabledefs.h:13-180]()

### Table Types

The decoder uses different table types for various instruction encoding fields:

| Table Type | Purpose | Size | Index Field |
|------------|---------|------|-------------|
| `ND_ILUT_OPCODE` | Opcode lookup | 256 | Primary opcode byte |
| `ND_ILUT_MODRM_REG` | ModR/M.reg field | 8 | ModR/M.reg (bits 3-5) |
| `ND_ILUT_MODRM_MOD` | ModR/M.mod field | 2 | ModR/M.mod (bits 6-7) |
| `ND_ILUT_MAN_PREFIX` | Mandatory prefixes | 4 | 66h, F3h, F2h prefixes |
| `ND_ILUT_EX_M` | Extension map field | 32 | VEX/EVEX/XOP.mmmmm |
| `ND_ILUT_EX_PP` | Extension prefix | 4 | VEX/EVEX/XOP.pp |

Sources: [bddisasm/include/bdx86_tabledefs.h:233-253]()

## Decoding Process

### Prefix Processing

The decoder first processes instruction prefixes using `NdFetchPrefixes()`:

```mermaid
sequenceDiagram
    participant D as Decoder
    participant PM as gPrefixesMap
    participant F as Fetch Functions
    
    D->>PM: Check prefix byte
    alt Legacy Prefix
        D->>D: Set prefix flags
    else REX Prefix
        D->>D: Set REX fields
    else VEX/EVEX/XOP
        D->>F: NdFetchVex2/3()
        D->>F: NdFetchEvex()
        D->>F: NdFetchXop()
    else REX2 Prefix
        D->>F: NdFetchRex2()
    end
```

Sources: [bddisasm/bdx86_decoder.c:583-752]()

### Opcode and Table Lookup

After processing prefixes, the decoder extracts opcodes and performs table lookup:

1. **Primary Opcode**: First opcode byte
2. **Escape Opcodes**: 0x0F, 0x38, 0x3A sequences for extended opcodes
3. **Table Navigation**: Use instruction fields to traverse lookup tables
4. **Instruction Identification**: Reach final `ND_TABLE_INSTRUCTION` node

```mermaid
flowchart LR
    start["Start"] --> opcode1["Primary Opcode"]
    opcode1 --> escape{"Escape Opcode?"}
    escape -->|"0x0F"| opcode2["Secondary Opcode"]
    escape -->|"No"| lookup["Table Lookup"]
    opcode2 --> escape2{"0x38/0x3A?"}
    escape2 -->|"Yes"| opcode3["Tertiary Opcode"]
    escape2 -->|"No"| lookup
    opcode3 --> lookup
    lookup --> instruction["ND_TABLE_INSTRUCTION"]
```

Sources: [bddisasm/bdx86_decoder.c:756-801]()

### ModR/M, SIB, and Displacement Processing

The `NdFetchModrmSibDisplacement()` function handles addressing mode processing:

```mermaid
flowchart TD
    check_modrm["Check ModR/M Required"]
    fetch_modrm["NdFetchModrm()"]
    check_sib["ModR/M.rm == 4 && mod != 3?"]
    fetch_sib["NdFetchSib()"]
    check_disp["Displacement Required?"]
    fetch_disp["NdFetchDisplacement()"]
    complete["Complete"]
    
    check_modrm -->|"Required"| fetch_modrm
    check_modrm -->|"Not Required"| complete
    fetch_modrm --> check_sib
    check_sib -->|"Yes"| fetch_sib
    check_sib -->|"No"| check_disp
    fetch_sib --> check_disp
    check_disp -->|"Required"| fetch_disp
    check_disp -->|"Not Required"| complete
    fetch_disp --> complete
```

Sources: [bddisasm/bdx86_decoder.c:934-1014]()

## API Entry Points

The decoder provides multiple API entry points with different complexity levels:

### Main Decode Functions

| Function | Description | Use Case |
|----------|-------------|----------|
| `NdDecodeEx()` | Basic decode with buffer size | Standard decoding |
| `NdDecodeWithContext()` | Full-featured decode | Advanced configuration |
| `NdDecodeMini()` | Minimal decode output | Performance-critical code |
| `NdDecodeWithContextMini()` | Mini decode with context | Advanced + performance |

### Legacy Compatibility Functions

| Function | Description | Limitation |
|----------|-------------|------------|
| `NdDecode()` | No buffer size check | Unsafe, deprecated |
| `NdDecodeEx2()` | With preferred vendor | Limited configuration |

Sources: [README.md:183-189](), [README.md:194-205]()

### Context Initialization

The `ND_CONTEXT` structure must be initialized before use:

```c
ND_CONTEXT ctx;
NdInitContext(&ctx);
ctx.DefCode = ND_CODE_64;    // 64-bit mode
ctx.DefData = ND_DATA_64;    // 64-bit data
ctx.VendMode = ND_VEND_ANY;  // Any vendor
ctx.FeatMode = ND_FEAT_ALL;  // All features
```

Sources: [README.md:304-320]()

## Performance Characteristics

The instruction decoder is optimized for high performance:

- **Speed**: Less than 300 CPU clocks per instruction on Intel Core i7-8650U
- **Memory**: Zero dynamic memory allocation
- **Thread Safety**: Fully thread-safe by design
- **Size**: Minimal memory footprint with pre-computed tables

Sources: [README.md:16-21](), [docs/source/index.rst:54-69]()

---

# Page: Instruction Formatting

# Instruction Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [bddisasm/bdx86_formatter.c](bddisasm/bdx86_formatter.c)
- [bddisasm_test/x86/apx/apx1_64.result](bddisasm_test/x86/apx/apx1_64.result)
- [bddisasm_test/x86/apx/apx3_64.result](bddisasm_test/x86/apx/apx3_64.result)
- [bddisasm_test/x86/apx/apx3_64.test](bddisasm_test/x86/apx/apx3_64.test)
- [bdshemu/bdshemu_x86.c](bdshemu/bdshemu_x86.c)
- [docs/source/index.rst](docs/source/index.rst)
- [inc/bdx86_registers.h](inc/bdx86_registers.h)

</details>



## Purpose and Scope

The instruction formatting system converts decoded x86/x64 instructions from their structured `INSTRUX` representation into human-readable assembly text. This system provides Intel/MASM-style disassembly output and supports both the full `INSTRUX` structure and the lightweight `INSTRUX_MINI` format.

For information about the instruction decoding process that precedes formatting, see [Instruction Decoding Engine](#2.1.1). For complete API documentation of the formatting functions, see [Core API Reference](#2.1.3).

## Formatting Architecture

The formatting system is built around a central internal function that processes decoded instructions through multiple stages to produce textual output.

### Core Formatting Flow

```mermaid
graph TB
    instrux["INSTRUX/INSTRUX_MINI"] --> internal["NdToTextInternal()"]
    operands["Operand Array"] --> internal
    
    internal --> prefixes["Format Prefixes<br/>(REP, LOCK, etc.)"]
    prefixes --> mnemonic["Add Mnemonic<br/>NdGetMnemonicMini()"]
    mnemonic --> dfv["Format Default Flags<br/>({dfv=...})"]
    dfv --> ops["Format Operands<br/>(REG, MEM, IMM, etc.)"]
    ops --> decorators["Add Decorators<br/>({k1}, {z}, {sae})"]
    decorators --> buffer["Final Text Buffer"]
    
    ndtotext["NdToText()"] --> internal
    ndtotextmini["NdToTextMini()"] --> internal
```

Sources: [bddisasm/bdx86_formatter.c:179-1041]()

### Function Interface Structure  

```mermaid
graph TB
    subgraph "Public API"
        ndtotext["NdToText()<br/>Full INSTRUX"]
        ndtotextmini["NdToTextMini()<br/>INSTRUX_MINI"]
    end
    
    subgraph "Internal Implementation"
        ndtotextinternal["NdToTextInternal()<br/>Core formatting logic"]
        ndsprintf["NdSprintf()<br/>String formatting helper"]
    end
    
    subgraph "Register Name Tables"
        reg8["gReg8Bit[]<br/>gReg8Bit64[]"]
        reg16["gReg16Bit[]"]
        reg32["gReg32Bit[]"]
        reg64["gReg64Bit[]"]
        regsse["gRegXmm[]<br/>gRegYmm[]<br/>gRegZmm[]"]
        regother["gRegSeg[]<br/>gRegMmx[]<br/>etc."]
    end
    
    ndtotext --> ndtotextinternal
    ndtotextmini --> ndtotextinternal
    ndtotextinternal --> ndsprintf
    ndtotextinternal --> reg8
    ndtotextinternal --> reg16
    ndtotextinternal --> reg32
    ndtotextinternal --> reg64
    ndtotextinternal --> regsse
    ndtotextinternal --> regother
```

Sources: [bddisasm/bdx86_formatter.c:1043-1064](), [bddisasm/bdx86_formatter.c:11-123]()

## Core Formatting Functions

### Primary API Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|---------|
| `NdToText()` | Format full `INSTRUX` structure | `INSTRUX*`, RIP, buffer size, buffer | Formatted assembly text |
| `NdToTextMini()` | Format `INSTRUX_MINI` structure | `INSTRUX_MINI*`, RIP, buffer size, buffer | Formatted assembly text |
| `NdToTextInternal()` | Internal formatting implementation | `INSTRUX_MINI*`, operands, RIP, buffer | Core formatting logic |

Both public functions delegate to `NdToTextInternal()`, with `NdToText()` passing the embedded operand array and `NdToTextMini()` passing `NULL` to trigger on-demand operand retrieval via `NdGetOperandMini()`.

Sources: [bddisasm/bdx86_formatter.c:1043-1064](), [bddisasm/bdx86_formatter.c:179-186]()

### Conditional Compilation Support

The formatting system supports conditional compilation through the `BDDISASM_NO_MNEMONIC` and `BDDISASM_NO_FORMAT` macros. When these are defined, the formatting functions return empty strings but maintain API compatibility.

```c
#if !defined(BDDISASM_NO_MNEMONIC) && !defined(BDDISASM_NO_FORMAT)
// Full formatting implementation
#else
// Stub implementation returning empty strings
#endif
```

Sources: [bddisasm/bdx86_formatter.c:9-10](), [bddisasm/bdx86_formatter.c:1065-1109]()

## Operand Formatting System

### Operand Type Processing

The formatting system handles different operand types through a centralized switch statement that processes each operand based on its type field.

```mermaid
graph TB
    operand["Operand Processing"] --> switch["switch(pOp->Type)"]
    
    switch --> reg["ND_OP_REG<br/>Register Formatting"]
    switch --> mem["ND_OP_MEM<br/>Memory Formatting"]
    switch --> imm["ND_OP_IMM<br/>Immediate Formatting"]
    switch --> offs["ND_OP_OFFS<br/>Relative Offset"]
    switch --> addr_far["ND_OP_ADDR_FAR<br/>Far Address"]
    switch --> addr_near["ND_OP_ADDR_NEAR<br/>Near Address"]
    switch --> const["ND_OP_CONST<br/>Constant Value"]
    switch --> bank["ND_OP_BANK<br/>Register Bank"]
    
    reg --> regtype["Register Type Switch<br/>(GPR, SEG, FPU, etc.)"]
    mem --> memformat["Memory Address<br/>Formatting"]
    
    regtype --> gpr["ND_REG_GPR<br/>General Purpose"]
    regtype --> seg["ND_REG_SEG<br/>Segment"]
    regtype --> sse["ND_REG_SSE<br/>XMM/YMM/ZMM"]
    regtype --> other["Other Register Types"]
```

Sources: [bddisasm/bdx86_formatter.c:420-987]()

### Register Formatting Details

Register formatting uses pre-defined string tables and handles special cases like high-byte registers and extended register sets:

```mermaid
graph TB
    regformat["Register Formatting"] --> regsize["Check Register Size"]
    regsize --> size8["8-bit Registers"]
    regsize --> size16["16-bit Registers"]
    regsize --> size32["32-bit Registers"]  
    regsize --> size64["64-bit Registers"]
    
    size8 --> high8check["High 8-bit Check<br/>(AH, CH, DH, BH)"]
    high8check --> gReg8Bit["gReg8Bit[]<br/>Legacy mode"]
    high8check --> gReg8Bit64["gReg8Bit64[]<br/>64-bit mode"]
    
    size16 --> gReg16Bit["gReg16Bit[]"]
    size32 --> gReg32Bit["gReg32Bit[]"]
    size64 --> gReg64Bit["gReg64Bit[]"]
    
    subgraph "Special Registers"
        sse_regs["SSE: gRegXmm[]<br/>gRegYmm[]<br/>gRegZmm[]"]
        seg_regs["Segment: gRegSeg[]"]
        fpu_regs["FPU: gRegFpu[]"]
        mmx_regs["MMX: gRegMmx[]"]
    end
```

Sources: [bddisasm/bdx86_formatter.c:422-610](), [bddisasm/bdx86_formatter.c:11-123]()

### Memory Operand Formatting

Memory operands follow a structured format with size specifiers, segment overrides, and complex addressing modes:

| Component | Format | Example |
|-----------|--------|---------|
| Size specifier | `{size} ptr` | `dword ptr`, `qword ptr` |
| Segment override | `{seg}:` | `fs:`, `gs:` |
| Base register | `[{base}` | `[rax`, `[rbp` |
| Index + Scale | `+{index}*{scale}` | `+rsi*2`, `+r8*4` |
| Displacement | `+{disp}]` | `+0x10]`, `-0x8]` |
| Broadcast | `{1to{n}}` | `{1to4}`, `{1to8}` |

The complete memory formatting process handles RIP-relative addressing, VSIB (Vector SIB), and bitbase addressing for bit manipulation instructions.

Sources: [bddisasm/bdx86_formatter.c:722-982]()

## Prefix and Decorator Handling

### Instruction Prefixes

The formatter processes instruction prefixes in a specific order, checking enablement flags in the instruction structure:

```mermaid
graph TB
    prefixes["Prefix Processing"] --> repc["REP/REPZ/REPNZ<br/>IsRepcEnabled"]
    repc --> rep["REP<br/>IsRepEnabled"]  
    rep --> xacquire["XACQUIRE/XRELEASE<br/>IsXacquireEnabled"]
    xacquire --> lock["LOCK<br/>IsLockEnabled"]
    lock --> bnd["BND<br/>IsBndEnabled"]
    bnd --> bhint["Branch Hints<br/>IsBhintEnabled"]
    bhint --> dnt["DNT<br/>IsDntEnabled"]
    dnt --> mnemonic["Mnemonic Output"]
```

Sources: [bddisasm/bdx86_formatter.c:230-302]()

### Operand Decorators

EVEX instructions support various decorators that are applied after operand formatting:

| Decorator | Syntax | Condition |
|-----------|--------|-----------|
| Masking | `{k1}` to `{k7}` | `pOp->Decorator.HasMask` |
| Zeroing | `{z}` | `pOp->Decorator.HasZero && HasMask` |
| SAE | `{sae}` | `Instrux->HasSae && !HasEr` |
| Embedded Rounding | `{rn-sae}`, `{rd-sae}`, etc. | `Instrux->HasEr` |

Sources: [bddisasm/bdx86_formatter.c:989-1035](), [bddisasm/bdx86_formatter.c:124-127]()

### Default Flags Value (DFV) Formatting

APX instructions with conditional execution support default flags value formatting:

```mermaid
graph TB
    dfv["Default Flags Value"] --> hasdfv["HasDfv Check"]
    hasdfv --> flags["Check Flag Conditions"]
    
    flags --> of["EvexCond.OF<br/>Overflow Flag"]
    flags --> sf["EvexCond.SF<br/>Sign Flag"]
    flags --> zf["EvexCond.ZF<br/>Zero Flag"]
    flags --> cf["EvexCond.CF<br/>Carry Flag"]
    
    of --> format["{dfv=OF,SF,ZF,CF}"]
    sf --> format
    zf --> format
    cf --> format
```

Sources: [bddisasm/bdx86_formatter.c:311-341]()

---

# Page: Core API Reference

# Core API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [bindings/pybddisasm/setup.py](bindings/pybddisasm/setup.py)
- [docs/source/index.rst](docs/source/index.rst)
- [inc/bddisasm.h](inc/bddisasm.h)
- [inc/bddisasm_version.h](inc/bddisasm_version.h)
- [inc/bdx86_core.h](inc/bdx86_core.h)

</details>



This document provides comprehensive reference documentation for the core bddisasm decoding APIs and data structures. It covers the primary functions for decoding x86/x64 instructions, the main data structures used to represent decoded instructions, and essential utility functions for working with instruction data.

For information about instruction formatting and text output, see [Instruction Formatting](#2.1.2). For details about the underlying decoding engine implementation, see [Instruction Decoding Engine](#2.1.1).

## API Overview

The bddisasm core API is organized around two main paradigms: the legacy full-featured API and the new minimal API introduced in version 3.0. Both APIs decode x86/x64 instructions but with different performance and memory characteristics.

### Core Decoding Functions

```mermaid
graph TB
    subgraph "Legacy API"
        NdDecode["NdDecode<br/>(Basic)"]
        NdDecodeEx["NdDecodeEx<br/>(With Buffer Size)"]
        NdDecodeEx2["NdDecodeEx2<br/>(With Vendor Preference)"]
        NdDecodeWithContext["NdDecodeWithContext<br/>(Full Context)"]
    end
    
    subgraph "Minimal API (v3.0+)"
        NdDecodeMini["NdDecodeMini<br/>(Basic Minimal)"]
        NdDecodeWithContextMini["NdDecodeWithContextMini<br/>(Context Minimal)"]
    end
    
    subgraph "Output Structures"
        INSTRUX["INSTRUX<br/>(~480 bytes)<br/>Full instruction data"]
        INSTRUX_MINI["INSTRUX_MINI<br/>(64 bytes)<br/>Core instruction data"]
    end
    
    subgraph "Context & Configuration"
        ND_CONTEXT["ND_CONTEXT<br/>Decode parameters"]
        NdInitContext["NdInitContext<br/>Context initializer"]
    end
    
    NdDecode --> INSTRUX
    NdDecodeEx --> INSTRUX
    NdDecodeEx2 --> INSTRUX
    NdDecodeWithContext --> INSTRUX
    
    NdDecodeMini --> INSTRUX_MINI
    NdDecodeWithContextMini --> INSTRUX_MINI
    
    NdDecodeWithContext --> ND_CONTEXT
    NdDecodeWithContextMini --> ND_CONTEXT
    NdInitContext --> ND_CONTEXT
```

**Sources**: [inc/bdx86_core.h:183-205](), [README.md:183-205]()

### API Function Signatures

The core decoding functions provide different levels of control and flexibility:

| Function | Parameters | Use Case |
|----------|------------|----------|
| `NdDecode` | `INSTRUX*, uint8_t*, uint8_t, uint8_t` | Simple decoding without buffer bounds |
| `NdDecodeEx` | `INSTRUX*, uint8_t*, size_t, uint8_t, uint8_t` | Decoding with buffer size protection |
| `NdDecodeEx2` | `INSTRUX*, uint8_t*, size_t, uint8_t, uint8_t, uint8_t, uint8_t` | Decoding with vendor preference |
| `NdDecodeWithContext` | `INSTRUX*, uint8_t*, size_t, ND_CONTEXT*` | Full-featured decoding with context |
| `NdDecodeMini` | `INSTRUX_MINI*, uint8_t*, size_t, uint8_t` | Minimal decoding for performance |
| `NdDecodeWithContextMini` | `INSTRUX_MINI*, uint8_t*, size_t, ND_CONTEXT*` | Minimal decoding with context |

**Sources**: [README.md:183-205]()

## Core Data Structures

### INSTRUX Structure

The `INSTRUX` structure is the primary output of the legacy decoding API, containing comprehensive information about a decoded instruction.

```mermaid
graph TD
    subgraph "INSTRUX Structure (~480 bytes)"
        Basic["Basic Info<br/>- Length<br/>- Instruction<br/>- Category<br/>- Mnemonic"]
        
        Operands["Operands Array<br/>- OperandsCount<br/>- ExpOperandsCount<br/>- Operands[10]"]
        
        Encoding["Encoding Info<br/>- HasModrm<br/>- HasSib<br/>- HasDisp<br/>- Prefixes"]
        
        Modes["Mode Info<br/>- OpMode<br/>- AddrMode<br/>- DefCode/Data/Stack"]
        
        Flags["Flags Access<br/>- FlagsAccess<br/>- RflAccess<br/>- Tested/Modified/etc"]
        
        Meta["Metadata<br/>- ValidModes<br/>- ValidPrefixes<br/>- CpuidFlag<br/>- ExceptionType"]
    end
    
    subgraph "ND_OPERAND Structure"
        OpType["Type<br/>- ND_OP_REG<br/>- ND_OP_MEM<br/>- ND_OP_IMM<br/>- ND_OP_OFFS"]
        
        OpInfo["Info Union<br/>- Register<br/>- Memory<br/>- Immediate<br/>- RelativeOffset"]
        
        OpAccess["Access<br/>- Read/Write<br/>- Conditional<br/>- Prefetch"]
    end
    
    Operands --> OpType
    Operands --> OpInfo
    Operands --> OpAccess
```

**Sources**: [inc/bdx86_core.h:1100-1400](), [README.md:124-127]()

### INSTRUX_MINI Structure  

The `INSTRUX_MINI` structure provides essential instruction information in a compact 64-byte format for performance-critical applications.

```mermaid
graph TD
    subgraph "INSTRUX_MINI Structure (64 bytes)"
        MiniBasic["Core Fields<br/>- Length<br/>- Instruction<br/>- Category<br/>- OperandsCount"]
        
        MiniEncoding["Encoding Essentials<br/>- HasModrm<br/>- HasSib<br/>- HasDisp<br/>- OpMode/AddrMode"]
        
        MiniAccess["Access Summary<br/>- MemoryAccess<br/>- RipAccess<br/>- StackAccess"]
    end
    
    subgraph "Metadata APIs"
        GetOperandMini["NdGetOperandMini<br/>Decode specific operand"]
        GetValidModesMini["NdGetValidModesMini<br/>Get valid CPU modes"]
        GetStackAccessMini["NdGetStackAccessMini<br/>Get stack access type"]
        GetMoreMini["... other APIs<br/>in bdx86_api_mini.h"]
    end
    
    MiniBasic --> GetOperandMini
    MiniBasic --> GetValidModesMini  
    MiniBasic --> GetStackAccessMini
    MiniBasic --> GetMoreMini
```

**Sources**: [README.md:196-205](), [CHANGELOG.md:11-16]()

### ND_CONTEXT Structure

The `ND_CONTEXT` structure controls decoding behavior and must be initialized before use with context-aware APIs.

```mermaid
graph LR
    subgraph "ND_CONTEXT Configuration"
        DefCode["DefCode<br/>ND_CODE_16/32/64"]
        DefData["DefData<br/>ND_DATA_16/32/64"] 
        DefStack["DefStack<br/>ND_STACK_16/32/64"]
        VendMode["VendMode<br/>ND_VEND_ANY/INTEL/AMD"]
        FeatMode["FeatMode<br/>ND_FEAT_ALL/NONE/specific"]
    end
    
    subgraph "Initialization"
        NdInitContext["NdInitContext(&ctx)<br/>Initialize context"]
        SetParams["Set parameters<br/>DefCode, DefData, etc."]
        UseContext["Use with decode APIs<br/>NdDecodeWithContext"]
    end
    
    NdInitContext --> SetParams
    SetParams --> UseContext
    DefCode --> SetParams
    DefData --> SetParams
    DefStack --> SetParams
    VendMode --> SetParams
    FeatMode --> SetParams
```

**Sources**: [README.md:305-321](), [inc/bdx86_core.h:33-52]()

## Decoding Constants and Modes

### Code, Data, and Stack Modes

The decoding APIs require specification of the execution context through mode constants:

| Mode Type | Constants | Description |
|-----------|-----------|-------------|
| **Code Mode** | `ND_CODE_16`, `ND_CODE_32`, `ND_CODE_64` | 16-bit, 32-bit, or 64-bit code execution mode |
| **Data Mode** | `ND_DATA_16`, `ND_DATA_32`, `ND_DATA_64` | Default data operand size |
| **Stack Mode** | `ND_STACK_16`, `ND_STACK_32`, `ND_STACK_64` | Stack address size |

**Sources**: [inc/bdx86_core.h:55-73]()

### Vendor and Feature Modes

```mermaid
graph TB
    subgraph "Vendor Preferences"
        VEND_ANY["ND_VEND_ANY<br/>Generic decode"]
        VEND_INTEL["ND_VEND_INTEL<br/>Prefer Intel encodings"]
        VEND_AMD["ND_VEND_AMD<br/>Prefer AMD encodings"]
    end
    
    subgraph "Feature Modes"
        FEAT_ALL["ND_FEAT_ALL<br/>All features enabled"]
        FEAT_NONE["ND_FEAT_NONE<br/>No features enabled"]
        FEAT_SPECIFIC["Specific Features<br/>ND_FEAT_MPX<br/>ND_FEAT_CET<br/>ND_FEAT_APX<br/>etc."]
    end
    
    subgraph "Usage Impact"
        ConflictResolution["Conflict Resolution<br/>Handles ambiguous encodings"]
        WideNOPSpace["Wide NOP Space<br/>0F 1A/1B instruction handling"]
    end
    
    VEND_ANY --> ConflictResolution
    VEND_INTEL --> ConflictResolution
    VEND_AMD --> ConflictResolution
    
    FEAT_ALL --> WideNOPSpace
    FEAT_NONE --> WideNOPSpace
    FEAT_SPECIFIC --> WideNOPSpace
```

**Sources**: [inc/bdx86_core.h:28-52](), [README.md:190-191]()

## Status Codes and Error Handling

All decoding functions return an `NDSTATUS` value indicating success or failure:

```mermaid
graph TD
    subgraph "Status Checking"
        CallAPI["Call decode API<br/>status = NdDecodeEx(...)"]
        CheckStatus["ND_SUCCESS(status)"]
        HandleSuccess["Process INSTRUX<br/>Access instruction data"]
        HandleError["Handle error<br/>Invalid instruction<br/>Buffer too small<br/>etc."]
    end
    
    subgraph "Common Status Values"
        ND_STATUS_SUCCESS["ND_STATUS_SUCCESS<br/>Decode successful"]
        ND_STATUS_INVALID["ND_STATUS_INVALID_*<br/>Invalid instruction"]
        ND_STATUS_BUFFER["ND_STATUS_BUFFER_TOO_SMALL<br/>Need more bytes"]
    end
    
    CallAPI --> CheckStatus
    CheckStatus -->|True| HandleSuccess
    CheckStatus -->|False| HandleError
    
    ND_STATUS_SUCCESS --> HandleSuccess
    ND_STATUS_INVALID --> HandleError
    ND_STATUS_BUFFER --> HandleError
```

**Sources**: [README.md:240-245](), [inc/bddisasm_status.h]()

## Operand Access and Analysis

### Operand Type System

The API provides a rich type system for analyzing instruction operands:

```mermaid
graph TB
    subgraph "Operand Types (ND_OPERAND_TYPE)"
        ND_OP_REG["ND_OP_REG<br/>Register operand"]
        ND_OP_MEM["ND_OP_MEM<br/>Memory operand"]
        ND_OP_IMM["ND_OP_IMM<br/>Immediate operand"]
        ND_OP_OFFS["ND_OP_OFFS<br/>Relative offset"]
        ND_OP_ADDR["ND_OP_ADDR<br/>Absolute address"]
        ND_OP_CONST["ND_OP_CONST<br/>Implicit constant"]
    end
    
    subgraph "Register Analysis"
        ND_IS_OP_REG["ND_IS_OP_REG(op,type,size,reg)<br/>Check specific register"]
        RegTypes["Register Types<br/>ND_REG_GPR<br/>ND_REG_SSE<br/>ND_REG_CR<br/>etc."]
    end
    
    subgraph "Memory Analysis"
        MemoryInfo["Memory Info<br/>HasBase/Index/Disp<br/>Segment<br/>Scale"]
        IsStack["IsStack<br/>Stack access indicator"]
        VSIB["VSIB Info<br/>Vector addressing"]
    end
    
    ND_OP_REG --> ND_IS_OP_REG
    ND_OP_REG --> RegTypes
    ND_OP_MEM --> MemoryInfo
    ND_OP_MEM --> IsStack
    ND_OP_MEM --> VSIB
```

**Sources**: [inc/bdx86_core.h:472-485](), [inc/bdx86_core.h:446-463](), [README.md:260-289]()

### Access Pattern Analysis

```mermaid
graph LR
    subgraph "Access Flags"
        ND_ACCESS_READ["ND_ACCESS_READ<br/>Operand is read"]
        ND_ACCESS_WRITE["ND_ACCESS_WRITE<br/>Operand is written"]
        ND_ACCESS_COND_READ["ND_ACCESS_COND_READ<br/>Conditional read"]
        ND_ACCESS_COND_WRITE["ND_ACCESS_COND_WRITE<br/>Conditional write"]
    end
    
    subgraph "Combined Masks"
        ND_ACCESS_ANY_READ["ND_ACCESS_ANY_READ<br/>Any read access"]
        ND_ACCESS_ANY_WRITE["ND_ACCESS_ANY_WRITE<br/>Any write access"]
    end
    
    subgraph "Usage Examples"
        CheckMemRead["if (ix.MemoryAccess & ND_ACCESS_ANY_READ)"]
        CheckRegWrite["if (operand.Access & ND_ACCESS_WRITE)"]
        CheckBranch["if (ix.RipAccess & ND_ACCESS_ANY_WRITE)"]
    end
    
    ND_ACCESS_READ --> ND_ACCESS_ANY_READ
    ND_ACCESS_COND_READ --> ND_ACCESS_ANY_READ
    ND_ACCESS_WRITE --> ND_ACCESS_ANY_WRITE
    ND_ACCESS_COND_WRITE --> ND_ACCESS_ANY_WRITE
    
    ND_ACCESS_ANY_READ --> CheckMemRead
    ND_ACCESS_WRITE --> CheckRegWrite
    ND_ACCESS_ANY_WRITE --> CheckBranch
```

**Sources**: [inc/bdx86_core.h:260-267](), [README.md:253-257]()

## Helper Macros and Utilities

### Instruction Property Macros

The API provides numerous helper macros for quick instruction analysis:

```mermaid
graph TB
    subgraph "Instruction Attributes"
        ND_HAS_MODRM["ND_HAS_MODRM(ix)<br/>Has ModR/M byte"]
        ND_HAS_VSIB["ND_HAS_VSIB(ix)<br/>Uses VSIB addressing"]  
        ND_HAS_VECTOR["ND_HAS_VECTOR(ix)<br/>Vector instruction"]
        ND_HAS_CONDITION["ND_HAS_CONDITION(ix)<br/>Conditional instruction"]
    end
    
    subgraph "Prefix Support"
        ND_LOCK_SUPPORT["ND_LOCK_SUPPORT(ix)<br/>Accepts LOCK prefix"]
        ND_REP_SUPPORT["ND_REP_SUPPORT(ix)<br/>Accepts REP prefix"]
        ND_HLE_SUPPORT["ND_HLE_SUPPORT(ix)<br/>Supports HLE"]
    end
    
    subgraph "EVEX Decorators"
        ND_MASK_SUPPORT["ND_MASK_SUPPORT(ix)<br/>Supports masking"]
        ND_ZERO_SUPPORT["ND_ZERO_SUPPORT(ix)<br/>Supports zeroing"]
        ND_BROADCAST_SUPPORT["ND_BROADCAST_SUPPORT(ix)<br/>Supports broadcast"]
    end
    
    subgraph "Implementation"
        FlagBits["Bitfield checks against<br/>ix->Attributes<br/>ix->ValidPrefixes<br/>ix->ValidDecorators"]
    end
    
    ND_HAS_MODRM --> FlagBits
    ND_HAS_VSIB --> FlagBits
    ND_LOCK_SUPPORT --> FlagBits
    ND_MASK_SUPPORT --> FlagBits
```

**Sources**: [inc/bdx86_core.h:396-429]()

### Data Manipulation Macros

```mermaid
graph LR  
    subgraph "Sign Extension"
        ND_SIGN_EX_8["ND_SIGN_EX_8(x)<br/>8-bit to 64-bit"]
        ND_SIGN_EX_16["ND_SIGN_EX_16(x)<br/>16-bit to 64-bit"] 
        ND_SIGN_EX_32["ND_SIGN_EX_32(x)<br/>32-bit to 64-bit"]
        ND_SIGN_EX["ND_SIGN_EX(sz,x)<br/>Generic extension"]
    end
    
    subgraph "Data Access"
        ND_FETCH_8["ND_FETCH_8(b)<br/>Read 8-bit value"]
        ND_FETCH_16["ND_FETCH_16(b)<br/>Read 16-bit value"]
        ND_FETCH_32["ND_FETCH_32(b)<br/>Read 32-bit value"]
        ND_FETCH_64["ND_FETCH_64(b)<br/>Read 64-bit value"]
    end
    
    subgraph "Bit Operations"
        ND_GET_BIT["ND_GET_BIT(bit,x)<br/>Extract specific bit"]
        ND_MSB["ND_MSB(sz,x)<br/>Most significant bit"]
        ND_TRIM["ND_TRIM(sz,x)<br/>Trim to size"]
    end
```

**Sources**: [inc/bdx86_core.h:360-391]()

## Practical Usage Examples

### Basic Decoding Pattern

```c
INSTRUX ix;
uint8_t code[] = { 0x48, 0x8B, 0x48, 0x28 };
NDSTATUS status = NdDecodeEx(&ix, code, sizeof(code), ND_CODE_64, ND_DATA_64);

if (!ND_SUCCESS(status)) {
    // Handle decode error
    return;
}

// Access instruction properties
if (ix.Instruction == ND_INS_MOV) {
    // This is a MOV instruction
}

if (ix.MemoryAccess & ND_ACCESS_ANY_READ) {
    // Instruction reads memory
}
```

### Context-Based Decoding

```c
ND_CONTEXT ctx;
INSTRUX ix;

// Initialize once
NdInitContext(&ctx);
ctx.DefCode = ND_CODE_64;
ctx.DefData = ND_DATA_64;
ctx.DefStack = ND_STACK_64;
ctx.VendMode = ND_VEND_ANY;
ctx.FeatMode = ND_FEAT_ALL;

// Reuse context for multiple decodes
NDSTATUS status = NdDecodeWithContext(&ix, code, sizeof(code), &ctx);
```

### Minimal API Usage

```c
INSTRUX_MINI ix;
ND_OPERAND op;

// Decode with minimal structure
NDSTATUS status = NdDecodeMini(&ix, code, sizeof(code), ND_CODE_64);

// Get specific operand when needed
status = NdGetOperandMini(&ix, 0, &op);

// Access metadata through API
uint32_t validModes = NdGetValidModesMini(&ix);
```

**Sources**: [README.md:211-350]()

---

# Page: bdshemu Library

# bdshemu Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bddisasm/bdx86_formatter.c](bddisasm/bdx86_formatter.c)
- [bddisasm_test/x86/apx/apx1_64.result](bddisasm_test/x86/apx/apx1_64.result)
- [bddisasm_test/x86/apx/apx3_64.result](bddisasm_test/x86/apx/apx3_64.result)
- [bddisasm_test/x86/apx/apx3_64.test](bddisasm_test/x86/apx/apx3_64.test)
- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/bdshemu_x86.c](bdshemu/bdshemu_x86.c)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [inc/bdshemu.h](inc/bdshemu.h)
- [inc/bdx86_registers.h](inc/bdx86_registers.h)

</details>



The bdshemu library is a shellcode emulation engine that provides controlled, safe execution of x86/x64 instructions for malware analysis and threat detection. It emulates potentially malicious code in an isolated environment, tracking behavioral patterns and shellcode indicators without executing the code on the actual system.

For information about the core disassembler that bdshemu builds upon, see [bddisasm Library](#2.1). For command-line usage of the emulation capabilities, see [disasmtool CLI](#3.1).

## Architecture Overview

The bdshemu library operates as a controlled emulation environment built on top of the bddisasm instruction decoder. It maintains separate memory spaces for shellcode, stack, and external memory access, while tracking execution patterns that indicate shellcode behavior.

### Core Emulation Architecture

```mermaid
graph TD
    input["Raw Shellcode Bytes"] --> context["SHEMU_CONTEXT"]
    context --> decoder["bddisasm Decoder"]
    decoder --> engine["ShemuX86Emulate"]
    
    engine --> mem_mgmt["Memory Management"]
    engine --> flags["Shellcode Detection"]
    engine --> loop_track["Loop Tracking"]
    
    mem_mgmt --> shellcode_mem["Shellcode Memory"]
    mem_mgmt --> stack_mem["Stack Memory"] 
    mem_mgmt --> ext_mem["External Memory"]
    
    flags --> nop_sled["NOP Sled Detection"]
    flags --> self_mod["Self-Modification"]
    flags --> rip_load["RIP Loading"]
    flags --> syscall_detect["Syscall Detection"]
    
    engine --> result["Emulation Result + Flags"]
```

Sources: [inc/bdshemu.h:121-244](), [bdshemu/bdshemu.c:534-547](), [bdshemu/bdshemu_x86.c]()

### Data Flow and Memory Management

```mermaid
graph TD
    fetch["ShemuMemFetch"] --> icache["Instruction Cache"]
    icache --> decode["Instruction Decode"]
    decode --> execute["Instruction Execute"]
    
    execute --> load["ShemuMemLoad"]
    execute --> store["ShemuMemStore"]
    
    load --> shell_check{"ShemuIsShellcodePtr"}
    load --> stack_check{"ShemuIsStackPtr"}
    load --> ext_callback["AccessMemory Callback"]
    
    store --> shell_write["Shellcode Write"]
    store --> stack_write["Stack Write"]
    store --> ext_write["External Write"]
    
    shell_write --> self_mod_flag["SHEMU_FLAG_WRITE_SELF"]
    
    execute --> track_flags["Flag Tracking"]
    track_flags --> shellcode_flags["Shellcode Indicators"]
```

Sources: [bdshemu/bdshemu.c:439-491](), [bdshemu/bdshemu.c:258-349](), [bdshemu/bdshemu.c:355-433]()

## Core Components

### SHEMU_CONTEXT Structure

The `SHEMU_CONTEXT` structure is the central data structure that maintains the complete emulation state. It contains architecture-specific contexts, memory buffers, configuration options, and detection results.

| Field | Purpose |
|-------|---------|
| `Arch.X86` | x86/x64 CPU state including registers and segments |
| `Shellcode`/`ShellcodeBase`/`ShellcodeSize` | Shellcode memory region |
| `Stack`/`StackBase`/`StackSize` | Virtual stack for emulation |
| `Intbuf`/`IntbufSize` | Internal bitmap for state tracking |
| `Flags` | Detected shellcode behavior indicators |
| `Options` | Emulation configuration flags |
| `AccessMemory` | Callback for external memory access |

Sources: [inc/bdshemu.h:121-244]()

### Emulation Engine

The core emulation is performed by `ShemuX86Emulate()`, which implements a fetch-decode-execute cycle with comprehensive instruction support and safety mechanisms.

```mermaid
graph TD
    start["ShemuX86Emulate"] --> fetch["Fetch Next Instruction"]
    fetch --> decode["NdDecodeEx"]
    decode --> validate["Validate Instruction"]
    validate --> execute["Execute Instruction"]
    
    execute --> update_regs["Update Registers"]
    execute --> update_mem["Update Memory"]
    execute --> update_flags["Update CPU Flags"]
    
    update_flags --> check_limits{"Check Limits"}
    check_limits --> check_shellcode{"Check Shellcode Flags"}
    check_shellcode --> continue{"Continue?"}
    
    continue -->|Yes| fetch
    continue -->|No| return["Return Status"]
    
    validate --> unsupported{"Unsupported?"}
    unsupported -->|Yes| abort["SHEMU_ABORT_INSTRUX_NOT_SUPPORTED"]
```

Sources: [bdshemu/bdshemu_x86.c](), [bdshemu/bdshemu.c:534-547]()

### Memory Management System

bdshemu implements a segmented memory model with distinct handling for different memory regions:

- **Shellcode Memory**: The primary execution region, tracked for self-modification
- **Stack Memory**: Virtual stack space for the emulated code  
- **External Memory**: Accessed through configurable callbacks
- **Instruction Cache**: Small cache for fetched instruction bytes

The memory management functions provide bounds checking and behavioral tracking:

| Function | Purpose |
|----------|---------|
| `ShemuMemFetch()` | Fetch instruction bytes from shellcode |
| `ShemuMemLoad()` | Load data from any memory region |
| `ShemuMemStore()` | Store data with write tracking |
| `ShemuIsShellcodePtr()` | Validate shellcode memory access |
| `ShemuIsStackPtr()` | Validate stack memory access |

Sources: [bdshemu/bdshemu.c:196-252](), [bdshemu/bdshemu.c:258-349](), [bdshemu/bdshemu.c:355-433](), [bdshemu/bdshemu.c:439-491]()

## Shellcode Detection Framework

bdshemu implements a comprehensive set of behavioral indicators designed to detect shellcode patterns:

### Detection Flags

| Flag | Description | Trigger Condition |
|------|-------------|------------------|
| `SHEMU_FLAG_NOP_SLED` | NOP instruction sequence | NOP percentage exceeds threshold |
| `SHEMU_FLAG_LOAD_RIP` | Position-independent code | RIP value loaded into register |
| `SHEMU_FLAG_WRITE_SELF` | Self-modifying code | Previously written data executed |
| `SHEMU_FLAG_TIB_ACCESS` | TEB/PEB access | Access to thread information blocks |
| `SHEMU_FLAG_SYSCALL` | Direct system calls | SYSCALL/SYSENTER with valid number |
| `SHEMU_FLAG_STACK_STR` | Stack string construction | String built and referenced on stack |

Sources: [inc/bdshemu.h:276-387]()

### Detection Implementation

The detection system operates through multiple mechanisms:

```mermaid
graph TD
    exec["Instruction Execution"] --> track_write["Track Memory Writes"]
    exec --> track_read["Track Memory Reads"] 
    exec --> track_rip["Track RIP Access"]
    
    track_write --> bitmap["Update SHELLBMP/STACKBMP"]
    bitmap --> self_mod{"Previously Written?"}
    self_mod -->|Yes| flag_write["Set WRITE_SELF"]
    
    track_read --> tib_check{"TEB/PEB Access?"}
    tib_check -->|Yes| flag_tib["Set TIB_ACCESS"]
    
    track_rip --> rip_load{"RIP to Register?"}
    rip_load -->|Yes| flag_rip["Set LOAD_RIP"]
    
    exec --> syscall_check{"Direct Syscall?"}
    syscall_check -->|Yes| flag_sys["Set SYSCALL"]
```

Sources: [bdshemu/include/bdshemu_common.h:21-69](), [bdshemu/bdshemu_x86.c]()

## Configuration Options

The emulation behavior is controlled through option flags in `SHEMU_CONTEXT.Options`:

| Option | Effect |
|--------|--------|
| `SHEMU_OPT_TRACE_EMULATION` | Log each executed instruction |
| `SHEMU_OPT_STOP_ON_EXPLOIT` | Halt when shellcode detected |
| `SHEMU_OPT_BYPASS_SELF_WRITES` | Ignore self-modification attempts |
| `SHEMU_OPT_TRACE_MEMORY` | Log memory access operations |
| `SHEMU_OPT_DIRECT_MAPPED_SHELL` | Use direct shellcode mapping |
| `SHEMU_OPT_SUPPORT_APX` | Enable APX instruction support |

Sources: [inc/bdshemu.h:409-451]()

## API Reference

### Primary Emulation Function

```c
SHEMU_STATUS ShemuEmulate(SHEMU_CONTEXT *Context);
```

The main entry point that dispatches to architecture-specific emulation based on `Context->ArchType`.

### Architecture-Specific Functions

```c
SHEMU_STATUS ShemuX86Emulate(SHEMU_CONTEXT *Context);
```

Performs x86/x64 instruction emulation with full shellcode detection capabilities.

### Memory Management Functions

The memory management API provides controlled access to emulated memory regions with behavioral tracking and safety bounds checking.

Sources: [inc/bdshemu.h:470-478](), [bdshemu/bdshemu.c:534-547]()

## Status Codes

bdshemu returns detailed status codes indicating emulation results:

| Status | Meaning |
|--------|---------|
| `SHEMU_SUCCESS` | Completed successfully |
| `SHEMU_ABORT_GLA_OUTSIDE` | Memory access outside valid regions |
| `SHEMU_ABORT_RIP_OUTSIDE` | Instruction fetch outside shellcode |
| `SHEMU_ABORT_INSTRUX_NOT_SUPPORTED` | Unsupported instruction encountered |
| `SHEMU_ABORT_SHELLCODE_DETECTED` | Shellcode behavior confirmed (with `STOP_ON_EXPLOIT`) |

Sources: [inc/bdshemu.h:254-273]()

---

# Page: Emulation Engine

# Emulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bdshemu/Makefile](bdshemu/Makefile)
- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/bdshemu.vcxproj](bdshemu/bdshemu.vcxproj)
- [bdshemu/bdshemu.vcxproj.filters](bdshemu/bdshemu.vcxproj.filters)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [inc/bdshemu.h](inc/bdshemu.h)

</details>



The emulation engine is the core component of the bdshemu library that provides controlled execution of x86/x64 shellcode for malware analysis. This page documents the `ShemuEmulate` function, the `SHEMU_CONTEXT` structure, and the fundamental emulation architecture that drives shellcode emulation.

For detailed memory handling operations, see [Memory Management](#2.2.2). For the complete bdshemu library overview, see [bdshemu Library](#2.2).

## Core Emulation Architecture

The emulation engine follows a straightforward dispatch model where the main `ShemuEmulate` function delegates to architecture-specific implementations based on the context configuration.

```mermaid
graph TD
    ShemuEmulate["ShemuEmulate()"] --> ArchCheck{"Context.ArchType"}
    ArchCheck -->|"SHEMU_ARCH_TYPE_X86"| ShemuX86["ShemuX86Emulate()"]
    ArchCheck -->|"Other"| InvalidParam["SHEMU_ABORT_INVALID_PARAMETER"]
    
    ShemuX86 --> DecodeLoop["Instruction Decode Loop"]
    DecodeLoop --> MemFetch["ShemuMemFetch()"]
    MemFetch --> BddisasmDecode["bddisasm NdDecodeEx()"]
    BddisasmDecode --> ExecuteInstr["Execute Instruction"]
    ExecuteInstr --> UpdateState["Update CPU State"]
    UpdateState --> CheckLimits{"Check Limits"}
    CheckLimits -->|"Continue"| DecodeLoop
    CheckLimits -->|"Max Instructions"| Success["SHEMU_SUCCESS"]
    CheckLimits -->|"Shellcode Detected"| ShellcodeDetected["SHEMU_ABORT_SHELLCODE_DETECTED"]
    CheckLimits -->|"Error"| ErrorStatus["SHEMU_ABORT_*"]
```

**Sources:** [bdshemu/bdshemu.c:534-547](), [inc/bdshemu.h:470-478]()

## SHEMU_CONTEXT Structure

The `SHEMU_CONTEXT` structure serves as the central state container for all emulation operations. It contains CPU state, memory regions, configuration options, and tracking information.

```mermaid
graph TB
    subgraph "SHEMU_CONTEXT Core Components"
        ArchUnion["Arch Union"]
        ArchType["ArchType"]
        Icache["Icache: SHEMU_ICACHE"]
        LoopTrack["LoopTrack: SHEMU_LOOP_TRACK"]
    end
    
    subgraph "Memory Layout"
        Shellcode["Shellcode Buffer"]
        Stack["Stack Buffer"]
        Intbuf["Internal Buffer"]
        ShellcodeBase["ShellcodeBase Address"]
        StackBase["StackBase Address"]
        TibBase["TibBase Address"]
    end
    
    subgraph "Tracking & Limits"
        InstructionsCount["InstructionsCount"]
        MaxInstructionsCount["MaxInstructionsCount"]
        UniqueCount["UniqueCount"]
        ExtMemAccess["ExtMemAccess"]
        Flags["Flags (Shellcode Indicators)"]
    end
    
    subgraph "Configuration"
        Options["Options (SHEMU_OPT_*)"]
        NopThreshold["NopThreshold"]
        StrThreshold["StrThreshold"]
        MemThreshold["MemThreshold"]
    end
    
    subgraph "Callbacks"
        Log["Log: ShemuPrint"]
        AccessMemory["AccessMemory: ShemuMemAccess"]
        AccessShellcode["AccessShellcode: ShemuMemAccess"]
    end
    
    ArchUnion --> X86Ctx["X86: SHEMU_X86_CTX"]
    X86Ctx --> Registers["Registers: GPR/SEG/MMX/SSE"]
    X86Ctx --> GprTracker["GprTracker[]"]
    X86Ctx --> CurrentInstr["Instruction: INSTRUX"]
```

**Sources:** [inc/bdshemu.h:121-244](), [inc/bdshemu.h:53-82]()

## Memory Management Integration

The emulation engine integrates with a sophisticated memory management system that handles different memory regions with specific access patterns and caching strategies.

```mermaid
graph TD
    subgraph "Memory Access Functions"
        ShemuMemFetch["ShemuMemFetch()"]
        ShemuMemLoad["ShemuMemLoad()"]
        ShemuMemStore["ShemuMemStore()"]
    end
    
    subgraph "Memory Region Checkers"
        IsShellcodePtr["ShemuIsShellcodePtr()"]
        IsStackPtr["ShemuIsStackPtr()"]
        IsIcachePtr["ShemuIsIcachePtr()"]
    end
    
    subgraph "Memory Regions"
        ShellcodeRegion["Shellcode Region<br/>Context->Shellcode<br/>Context->ShellcodeBase"]
        StackRegion["Stack Region<br/>Context->Stack<br/>Context->StackBase"]
        IcacheRegion["Instruction Cache<br/>Context->Icache.Icache<br/>SHEMU_ICACHE_SIZE (0x100)"]
        ExternalMem["External Memory<br/>via AccessMemory callback"]
    end
    
    subgraph "State Tracking Bitmaps"
        SHELLBMP["SHELLBMP(ctx)<br/>SHELL_BYTE_DIRTY<br/>SHELL_BYTE_FETCHED<br/>SHELL_BYTE_IBYTES"]
        STACKBMP["STACKBMP(ctx)<br/>STACK_BYTE_RIP"]
    end
    
    ShemuMemFetch --> IsShellcodePtr
    ShemuMemLoad --> IsShellcodePtr
    ShemuMemLoad --> IsStackPtr
    ShemuMemStore --> IsShellcodePtr
    ShemuMemStore --> IsStackPtr
    
    IsShellcodePtr --> ShellcodeRegion
    IsStackPtr --> StackRegion
    IsIcachePtr --> IcacheRegion
    
    ShemuMemLoad --> ExternalMem
    ShemuMemStore --> ExternalMem
    
    ShellcodeRegion --> SHELLBMP
    StackRegion --> STACKBMP
```

**Sources:** [bdshemu/bdshemu.c:256-433](), [bdshemu/bdshemu.c:439-491](), [bdshemu/include/bdshemu_common.h:21-68]()

## Core API Functions

| Function | Purpose | Return Type | Key Parameters |
|----------|---------|-------------|----------------|
| `ShemuEmulate` | Main emulation entry point | `SHEMU_STATUS` | `SHEMU_CONTEXT *Context` |
| `ShemuX86Emulate` | X86-specific emulation implementation | `SHEMU_STATUS` | `SHEMU_CONTEXT *Context` |
| `ShemuMemFetch` | Fetch instruction bytes from shellcode | `SHEMU_STATUS` | `Context, Gla, Size, Bytes` |
| `ShemuMemLoad` | Load data from memory (any region) | `SHEMU_STATUS` | `Context, Gla, Size, Value` |
| `ShemuMemStore` | Store data to memory (any region) | `SHEMU_STATUS` | `Context, Gla, Size, Value` |
| `ShemuFlushIcache` | Invalidate instruction cache | `void` | `SHEMU_CONTEXT *Context` |

**Sources:** [inc/bdshemu.h:470-478](), [bdshemu/bdshemu.c:534-547]()

## Status Codes and Error Handling

The emulation engine uses a comprehensive set of status codes to indicate successful completion or specific failure conditions:

| Status Code | Value | Description |
|-------------|-------|-------------|
| `SHEMU_SUCCESS` | 0 | Successfully emulated up to MaxInstructions |
| `SHEMU_ABORT_GLA_OUTSIDE` | 1 | Load/store outside shellcode or stack |
| `SHEMU_ABORT_RIP_OUTSIDE` | 2 | Instruction lies outside shellcode |
| `SHEMU_ABORT_INSTRUX_NOT_SUPPORTED` | 3 | Unsupported instruction encountered |
| `SHEMU_ABORT_OPERAND_NOT_SUPPORTED` | 4 | Unsupported operand encountered |
| `SHEMU_ABORT_ADDRESSING_NOT_SUPPORTED` | 5 | Unsupported addressing scheme (VSIB) |
| `SHEMU_ABORT_REGISTER_NOT_SUPPORTED` | 6 | Unsupported register (debug registers) |
| `SHEMU_ABORT_INVALID_PARAMETER` | 7 | Invalid parameter supplied |
| `SHEMU_ABORT_FETCH_ERROR` | 15 | Could not fetch instruction bytes |
| `SHEMU_ABORT_DECODE_ERROR` | 16 | Could not decode instruction |
| `SHEMU_ABORT_SHELLCODE_DETECTED` | 0xFFFFFFFF | Shellcode criteria met (with `SHEMU_OPT_STOP_ON_EXPLOIT`) |

The emulation engine handles errors gracefully by returning specific status codes that indicate the exact failure condition, enabling integrators to take appropriate action based on the type of error encountered.

**Sources:** [inc/bdshemu.h:254-273](), [bdshemu/bdshemu.c:534-547]()

## Architecture Support

Currently, the emulation engine supports the X86 architecture family (both IA-32 and x86-64):

```mermaid
graph LR
    ShemuEmulate --> ArchCheck{"Context->ArchType"}
    ArchCheck -->|"SHEMU_ARCH_TYPE_X86"| ShemuX86Emulate
    ArchCheck -->|"SHEMU_ARCH_TYPE_NONE"| InvalidParam["SHEMU_ABORT_INVALID_PARAMETER"]
    ArchCheck -->|"Other"| InvalidParam
    
    ShemuX86Emulate --> Mode16["16-bit Mode<br/>ND_CODE_16"]
    ShemuX86Emulate --> Mode32["32-bit Mode<br/>ND_CODE_32"]  
    ShemuX86Emulate --> Mode64["64-bit Mode<br/>ND_CODE_64"]
```

The `SHEMU_ARCH_TYPE_X86` encompasses all Intel/AMD x86 variants, with the specific operating mode (16/32/64-bit) determined by the `Mode` field in the `SHEMU_X86_CTX` structure.

**Sources:** [inc/bdshemu.h:42-50](), [inc/bdshemu.h:76-77](), [bdshemu/bdshemu.c:539-546]()

---

# Page: Memory Management

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bddisasm/bdx86_formatter.c](bddisasm/bdx86_formatter.c)
- [bddisasm_test/x86/apx/apx1_64.result](bddisasm_test/x86/apx/apx1_64.result)
- [bddisasm_test/x86/apx/apx3_64.result](bddisasm_test/x86/apx/apx3_64.result)
- [bddisasm_test/x86/apx/apx3_64.test](bddisasm_test/x86/apx/apx3_64.test)
- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/bdshemu_x86.c](bdshemu/bdshemu_x86.c)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [inc/bdshemu.h](inc/bdshemu.h)
- [inc/bdx86_registers.h](inc/bdx86_registers.h)

</details>



This document covers the memory management system within the bdshemu library, which handles memory access and validation during shellcode emulation. The system manages three distinct memory regions and provides controlled access to each through a unified interface.

For information about the core emulation engine that uses this memory system, see [2.2.1](#2.2.1). For details about the broader shellcode emulation context, see [2.2](#2.2).

## Memory Architecture Overview

The bdshemu memory management system operates on three primary memory regions, each with distinct access patterns and security considerations:

```mermaid
graph TB
    subgraph "SHEMU_CONTEXT Memory Layout"
        shellcode["Shellcode Memory<br/>Base: ShellcodeBase<br/>Size: ShellcodeSize"]
        stack["Stack Memory<br/>Base: StackBase<br/>Size: StackSize"]
        external["External Memory<br/>Accessed via callbacks"]
        
        subgraph "Internal Tracking"
            icache["Instruction Cache<br/>SHEMU_ICACHE<br/>Size: 256 bytes"]
            intbuf["Internal Buffer<br/>Bitmap tracking"]
        end
    end
    
    subgraph "Access Functions"
        memload["ShemuMemLoad"]
        memstore["ShemuMemStore"]
        memfetch["ShemuMemFetch"]
    end
    
    shellcode --> memload
    stack --> memload
    external --> memload
    
    shellcode --> memstore
    stack --> memstore
    external --> memstore
    
    shellcode --> memfetch
    icache --> memfetch
```

**Memory Region Validation Functions**

```mermaid
graph LR
    gla["Linear Address<br/>(GLA)"] --> validate{"Memory Region<br/>Validation"}
    
    validate -->|"ShemuIsShellcodePtr"| shellcode_region["Shellcode Region<br/>ShellcodeBase to<br/>ShellcodeBase + ShellcodeSize"]
    validate -->|"ShemuIsStackPtr"| stack_region["Stack Region<br/>StackBase to<br/>StackBase + StackSize"]
    validate -->|"ShemuIsIcachePtr"| icache_region["Instruction Cache<br/>Icache.Address to<br/>Icache.Address + Icache.Size"]
    
    shellcode_region --> direct_access["Direct Memory Access"]
    stack_region --> direct_access
    icache_region --> cached_access["Cached Access"]
    
    validate -->|"External"| callback["AccessMemory<br/>Callback"]
```

Sources: [bdshemu/bdshemu.c:194-240](), [inc/bdshemu.h:121-244]()

## Memory Region Types

### Shellcode Memory Region

The shellcode memory contains the code being emulated and supports both direct and mapped access modes:

| Property | Description |
|----------|-------------|
| Base Address | `Context->ShellcodeBase` |
| Buffer | `Context->Shellcode` |
| Size | `Context->ShellcodeSize` |
| Access Mode | Direct copy or mapped via `AccessShellcode` callback |

**Direct vs. Mapped Access**

```mermaid
graph TD
    access_req["Memory Access Request"] --> mode_check{"SHEMU_OPT_DIRECT_MAPPED_SHELL?"}
    
    mode_check -->|"No"| direct["Direct Buffer Access<br/>Context->Shellcode"]
    mode_check -->|"Yes"| mapped["Mapped Access<br/>AccessShellcode callback"]
    
    direct --> copy_op["ShemuCopyMem<br/>Direct memory copy"]
    mapped --> callback_op["Callback with GLA<br/>and size parameters"]
    
    copy_op --> icache_check{"Self-write detection<br/>ShemuIsIcachePtr"}
    callback_op --> icache_check
    
    icache_check -->|"Modified"| flush["ShemuFlushIcache<br/>Invalidate cache"]
    icache_check -->|"Not modified"| complete["Access complete"]
    flush --> complete
```

Sources: [bdshemu/bdshemu.c:266-396](), [inc/bdshemu.h:432-441]()

### Stack Memory Region  

The stack memory provides emulated stack functionality with automatic bounds checking:

| Property | Description |
|----------|-------------|
| Base Address | `Context->StackBase` |
| Buffer | `Context->Stack` |
| Size | `Context->StackSize` |
| Special Handling | Automatic adjustment for PUSH operations |

**Stack Access Pattern**

```mermaid
graph LR
    stack_access["Stack Memory Access"] --> push_check{"PUSH Operation?<br/>Operand->Info.Memory.IsStack"}
    
    push_check -->|"Yes, Write"| adjust_addr["Adjust GLA<br/>gla -= Operand->Size"]
    push_check -->|"No"| direct_addr["Use GLA directly"]
    
    adjust_addr --> bounds_check["Stack bounds validation<br/>ShemuIsStackPtr"]
    direct_addr --> bounds_check
    
    bounds_check -->|"Valid"| stack_copy["ShemuCopyMem<br/>Stack buffer access"]
    bounds_check -->|"Invalid"| abort["SHEMU_ABORT_GLA_OUTSIDE"]
```

Sources: [bdshemu/bdshemu.c:284-287,397-400](), [bdshemu/bdshemu_x86.c:916-924]()

### External Memory Access

External memory requests are handled through callback mechanisms with configurable access limits:

**External Access Flow**

```mermaid
graph TD
    ext_req["External Memory Request"] --> threshold_check{"ExtMemAccess ><br/>MemThreshold?"}
    
    threshold_check -->|"Exceeded"| special_check["Check Special Cases<br/>TEB.Self access"]
    threshold_check -->|"Within limit"| callback_check{"AccessMemory<br/>callback available?"}
    
    special_check -->|"TEB.Self"| teb_handle["Return TibBase<br/>to register"]
    special_check -->|"Other"| abort_gla["SHEMU_ABORT_GLA_OUTSIDE"]
    
    callback_check -->|"Yes"| invoke_callback["Context->AccessMemory<br/>(Context, Gla, Size, Value, Store)"]
    callback_check -->|"No"| abort_gla
    
    invoke_callback -->|"Success"| increment["Increment ExtMemAccess<br/>Return SHEMU_SUCCESS"]
    invoke_callback -->|"Failure"| abort_gla
    
    teb_handle --> success_ret["Return SHEMU_SUCCESS"]
    increment --> success_ret
```

Sources: [bdshemu/bdshemu.c:288-345,401-429](), [inc/bdshemu.h:32-39]()

## Instruction Cache System

The instruction cache (`SHEMU_ICACHE`) optimizes instruction fetching for direct-mapped shellcode:

### Cache Structure

| Field | Type | Description |
|-------|------|-------------|
| `Icache` | `ND_UINT8[256]` | Cached instruction bytes |
| `Address` | `ND_UINT64` | First cached address |
| `Size` | `ND_UINT64` | Valid bytes in cache |

**Instruction Fetch Process**

```mermaid
graph TD
    fetch_req["ShemuMemFetch Request"] --> shellcode_check{"Address in<br/>shellcode region?"}
    
    shellcode_check -->|"No"| abort_rip["SHEMU_ABORT_RIP_OUTSIDE"]
    shellcode_check -->|"Yes"| direct_mode{"Direct mapped<br/>shellcode?"}
    
    direct_mode -->|"No"| direct_copy["Direct buffer copy<br/>from Context->Shellcode"]
    direct_mode -->|"Yes"| cache_check{"Address range<br/>in Icache?"}
    
    cache_check -->|"Yes"| cache_hit["Copy from Icache<br/>at offset"]
    cache_check -->|"No"| cache_miss["Refill cache line<br/>from AccessShellcode"]
    
    cache_miss --> fill_cache["Context->Icache.Address = Gla<br/>Context->Icache.Size = MIN(256, remaining)"]
    fill_cache --> callback_fetch["AccessShellcode callback<br/>to fill cache"]
    callback_fetch --> cache_hit
    
    direct_copy --> fetch_complete["Return SHEMU_SUCCESS"]
    cache_hit --> fetch_complete
```

**Cache Invalidation**

The instruction cache must be invalidated when shellcode is modified:

```mermaid
graph LR
    store_op["Store Operation"] --> target_check{"Store to<br/>shellcode region?"}
    target_check -->|"Yes"| overlap_check{"ShemuIsIcachePtr<br/>for store range?"}
    target_check -->|"No"| store_complete["Store complete"]
    
    overlap_check -->|"Yes"| flush_cache["ShemuFlushIcache<br/>Clear Address and Size"]
    overlap_check -->|"No"| store_complete
    
    flush_cache --> store_complete
```

Sources: [bdshemu/bdshemu.c:439-501](), [inc/bdshemu.h:85-98]()

## Memory State Tracking

The system maintains bitmaps to track memory state for security analysis:

### Bitmap Macros

| Macro | Purpose | Flags |
|-------|---------|-------|
| `SHELLBMP` | Shellcode state tracking | `SHELL_BYTE_DIRTY`, `SHELL_BYTE_FETCHED`, `SHELL_BYTE_IBYTES` |
| `STACKBMP` | Stack state tracking | `STACK_BYTE_RIP` |

**State Update Operations**

```mermaid
graph LR
    state_change["Memory State Change"] --> bitmap_type{"Shellcode or<br/>Stack memory?"}
    
    bitmap_type -->|"Shellcode"| shell_update["ShemuShellBmpStateSet<br/>ShemuShellBmpStateClear"]
    bitmap_type -->|"Stack"| stack_update["ShemuStackBmpStateSet<br/>ShemuStackBmpStateClear"]
    
    shell_update --> shell_flags["Set flags:<br/>DIRTY, FETCHED, IBYTES"]
    stack_update --> stack_flags["Set flags:<br/>RIP portions"]
    
    shell_flags --> analysis["Security analysis<br/>Self-modification detection"]
    stack_flags --> analysis
```

Sources: [bdshemu/include/bdshemu_common.h:21-69](), [bdshemu/bdshemu.c:121-190]()

## Linear Address Computation

The emulator computes effective addresses for memory operands through the `ShemuX86ComputeLinearAddress` function:

**Address Calculation Components**

```mermaid
graph TD
    operand["Memory Operand"] --> components{"Address Components"}
    
    components --> base_check{"HasBase?"}
    components --> index_check{"HasIndex?"}
    components --> disp_check{"HasDisp?"}
    components --> rip_check{"IsRipRel?"}
    components --> special_check{"Special addressing?"}
    
    base_check -->|"Yes"| base_val["Base register value"]
    index_check -->|"Yes"| index_calc["Index * Scale"]
    disp_check -->|"Yes"| disp_val["Displacement value"]
    rip_check -->|"Yes"| rip_val["Current RIP"]
    special_check -->|"Bitbase"| bitbase_calc["Bitbase adjustment"]
    special_check -->|"Stack"| stack_calc["Stack pointer adjustment"]
    
    base_val --> addr_sum["Linear Address Sum"]
    index_calc --> addr_sum
    disp_val --> addr_sum
    rip_val --> addr_sum
    bitbase_calc --> addr_sum
    stack_calc --> addr_sum
    
    addr_sum --> segment_add["Add segment base<br/>if HasSeg"]
    segment_add --> final_addr["Final Linear Address"]
```

Sources: [bdshemu/bdshemu_x86.c:860-952]()

## Memory Access Control Options

The memory system supports various control options through the `SHEMU_CONTEXT` options field:

| Option | Description | Impact |
|--------|-------------|---------|
| `SHEMU_OPT_DIRECT_MAPPED_SHELL` | Shellcode directly mapped | Uses callbacks, disables self-write tracking |
| `SHEMU_OPT_BYPASS_SELF_WRITES` | Ignore self-modifications | Prevents shellcode buffer updates |
| `SHEMU_OPT_TRACE_MEMORY` | Enable memory tracing | Calls `ShemuDisplayMemValue` for debugging |

Sources: [inc/bdshemu.h:410-451]()

---

# Page: Tools and Applications

# Tools and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [disasmtool/disasmtool.c](disasmtool/disasmtool.c)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)

</details>



This section covers the command-line tools and utilities built on top of the core bddisasm libraries. These applications provide practical interfaces for instruction disassembly, shellcode emulation, and instruction table generation.

For information about the underlying libraries that power these tools, see [Core Libraries](#2). For language-specific bindings and programmatic interfaces, see [Language Bindings](#4).

## disasmtool CLI

The `disasmtool` is the primary command-line interface for the bddisasm system, providing both instruction decoding and shellcode emulation capabilities in a single executable.

### Application Architecture

```mermaid
graph TB
    subgraph "disasmtool Application"
        main["main()"]
        parser["parse_arguments()"]
        input_parser["parse_input()"]
        options["DISASM_OPTIONS"]
        
        subgraph "Command Handlers"
            handle_disasm["handle_disasm()"]
            handle_shemu["handle_shemu()"]
        end
        
        subgraph "Input Processing"
            file_reader["read_file()"]
            hex_parser["hex parsing logic"]
        end
        
        subgraph "Utility Functions"
            help["print_help()"]
            cleanup["cleanup_context()"]
            color["color output functions"]
        end
    end
    
    subgraph "Core Libraries"
        bddisasm_lib["bddisasm library"]
        bdshemu_lib["bdshemu library"]
    end
    
    subgraph "Input Sources"
        files["Binary Files"]
        hex_strings["Hex Strings"]
    end
    
    subgraph "Output"
        assembly["Disassembly Text"]
        trace["Emulation Trace"]
        stats["Performance Statistics"]
    end
    
    main --> parser
    parser --> input_parser
    parser --> options
    options --> handle_disasm
    options --> handle_shemu
    
    input_parser --> file_reader
    input_parser --> hex_parser
    
    files --> file_reader
    hex_strings --> hex_parser
    
    handle_disasm --> bddisasm_lib
    handle_shemu --> bdshemu_lib
    handle_shemu --> bddisasm_lib
    
    handle_disasm --> assembly
    handle_disasm --> stats
    handle_shemu --> trace
    
    main --> help
    main --> cleanup
    handle_disasm --> color
```

Sources: [disasmtool/disasmtool.c:1-689](), [disasmtool/CMakeLists.txt:24-25]()

### Command Modes

The `disasmtool` operates in two primary modes, controlled by the command argument:

| Command | Purpose | Handler Function | Output |
|---------|---------|------------------|---------|
| `decode` | Instruction disassembly (default) | `handle_disasm()` | Human-readable assembly text |
| `shemu` | Shellcode emulation | `handle_shemu()` | Emulation trace and results |

The command mode is determined during argument parsing and stored in the `DISASM_OPTIONS.Command` field, which can be either `commandDecode` or `commandShemu`.

Sources: [disasmtool/disasmtool.c:445-454](), [disasmtool/disasmtool.c:675-682]()

### Input Processing Pipeline

```mermaid
graph LR
    subgraph "Input Sources"
        file_input["-f filename"]
        hex_input["-h hexstring"]
    end
    
    subgraph "Input Processing"
        parse_input["parse_input()"]
        read_file["read_file()"]
        hex_parser["hex string parser"]
        
        subgraph "Hex Format Support"
            plain_hex["Plain: 33C090CCC3"]
            escaped_hex["Escaped: \\x33\\xC0\\x90\\xCC\\xC3"]
            prefixed_hex["0x prefixed formats"]
        end
    end
    
    subgraph "Buffer Management"
        file_buffer["malloc() buffer"]
        static_buffer["static hexbuf[4096]"]
        options_buffer["Options->Buffer"]
    end
    
    subgraph "Validation"
        size_check["size validation"]
        offset_check["offset bounds checking"]
    end
    
    file_input --> parse_input
    hex_input --> parse_input
    parse_input --> read_file
    parse_input --> hex_parser
    
    plain_hex --> hex_parser
    escaped_hex --> hex_parser
    prefixed_hex --> hex_parser
    
    read_file --> file_buffer
    hex_parser --> static_buffer
    
    file_buffer --> options_buffer
    static_buffer --> options_buffer
    
    options_buffer --> size_check
    options_buffer --> offset_check
```

Sources: [disasmtool/disasmtool.c:296-396](), [disasmtool/disasmtool.c:264-291](), [disasmtool/disasmtool.c:327-385]()

### Configuration Options

The `disasmtool` supports extensive configuration through command-line arguments:

#### Architecture and Mode Options
- `-b16`, `-b32`, `-b64`: Set decoding mode (16-bit, 32-bit, 64-bit)
- `-vintel`, `-vamd`, `-vany`: Set preferred vendor
- Feature flags: `-tall`, `-tmpx`, `-tcet`, `-tcldm`, `-tpiti`, `-tmovrs`, `-tbhi`, `-tnone`

#### Decode-Specific Options
- `-hl`: Enable syntax highlighting with colored output
- `-nv`: Suppress output (for performance testing)
- `-iv`: Display performance statistics
- `-exi`: Show extended instruction information
- `-bits`: Display instruction bit fields
- `-skip16`, `-skip1`: Skip bytes after each instruction

#### Emulation-Specific Options
- `-rax val`, `-rcx val`, etc.: Set register values for emulation
- `-k`: Enable kernel mode emulation (default is user mode)
- `-bw`: Bypass self-modifications during emulation
- `-skipdecoded`: Skip writing decoded output to disk

Sources: [disasmtool/disasmtool.c:503-641](), [disasmtool/disasmtool.c:418-425]()

### Build Configuration

The `disasmtool` is conditionally built based on the `BDD_INCLUDE_TOOL` CMake option and links against both core libraries:

```cmake
add_executable(disasmtool disasmtool.c handle_disasm.c handle_shemu.c)
target_link_libraries(disasmtool PRIVATE bddisasm::bddisasm bddisasm::bdshemu)
```

Sources: [disasmtool/CMakeLists.txt:24-25](), [CMakeLists.txt:253-255]()

## Instruction Table Generator

The `isagenerator` is a Python-based code generation system that creates the instruction lookup tables used by the bddisasm decoder.

### Generation Process

```mermaid
graph TD
    subgraph "Input Data"
        dat_files["*.dat instruction definitions"]
        spec_files["ISA specification files"]
    end
    
    subgraph "Generator Components"
        python_interp["Python3::Interpreter"]
        generate_script["generate_tables.py"]
        isagen_target["isagenerator_x86 target"]
    end
    
    subgraph "Generated Headers"
        instructions_h["instructions.h"]
        mnemonics_h["mnemonics.h"] 
        table_headers["table_*.h files"]
    end
    
    subgraph "Integration"
        bddisasm_build["bddisasm library build"]
        cmake_deps["CMake dependencies"]
    end
    
    dat_files --> generate_script
    spec_files --> generate_script
    python_interp --> generate_script
    generate_script --> isagen_target
    
    isagen_target --> instructions_h
    isagen_target --> mnemonics_h
    isagen_target --> table_headers
    
    instructions_h --> bddisasm_build
    mnemonics_h --> bddisasm_build
    table_headers --> bddisasm_build
    
    cmake_deps --> isagen_target
```

Sources: [isagenerator/CMakeLists.txt:8-14](), [CMakeLists.txt:257-260]()

### Build Integration

The instruction table generation is controlled by the `BDD_INCLUDE_ISAGENERATOR_X86` CMake option and requires Python 3:

```cmake
find_package(Python3 COMPONENTS Interpreter)
add_custom_target(
    isagenerator_x86
    COMMAND Python3::Interpreter generate_tables.py instructions
    WORKING_DIRECTORY "${CMAKE_CURRENT_LIST_DIR}"
    COMMENT "Generating instruction tables")
```

The generated headers are referenced in the main bddisasm build and include critical lookup tables for instruction decoding.

Sources: [isagenerator/CMakeLists.txt:5-14](), [CMakeLists.txt:134-144]()

## Testing Integration

Both tools integrate with the project's testing infrastructure:

### Test Execution
The `disasmtool` serves as the test driver for both decoder and emulator validation:

```cmake
add_custom_target(test ALL
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/main.py 
            --conf ${CMAKE_SOURCE_DIR}/bddisasm_test/conf-x86.json 
            --disasm $<TARGET_FILE:disasmtool>
    COMMAND ${Python3_EXECUTABLE} ${CMAKE_SOURCE_DIR}/tests/main.py 
            --conf ${CMAKE_SOURCE_DIR}/bdshemu_test/conf-x86.json 
            --disasm $<TARGET_FILE:disasmtool>
    DEPENDS disasmtool
)
```

This configuration runs comprehensive test suites using the `disasmtool` executable as the validation engine.

Sources: [disasmtool/CMakeLists.txt:28-35]()

---

# Page: disasmtool CLI

# disasmtool CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disasmtool/disasmtool.c](disasmtool/disasmtool.c)
- [disasmtool/disasmtool.h](disasmtool/disasmtool.h)

</details>



This document covers the `disasmtool` command-line interface, which provides a practical demonstration of the bddisasm library capabilities. The CLI tool serves as both a standalone disassembler and shellcode emulator, as well as an example of how to integrate the core libraries into applications.

For information about the underlying disassembler library, see [bddisasm Library](#2.1). For details about the shellcode emulation engine, see [bdshemu Library](#2.2).

## Architecture and Integration

The `disasmtool` CLI acts as a wrapper around the core bddisasm and bdshemu libraries, providing a command-line interface for instruction disassembly and shellcode emulation tasks.

### System Integration Overview

```mermaid
graph TB
    subgraph "Command Line Interface"
        main["main()"]
        parse_arguments["parse_arguments()"]
        parse_input["parse_input()"]
        handle_disasm["handle_disasm()"]
        handle_shemu["handle_shemu()"]
    end
    
    subgraph "Core Libraries"
        bddisasm_lib["bddisasm library<br/>NdDecodeEx"]
        bdshemu_lib["bdshemu library<br/>ShemuEmulate"]
    end
    
    subgraph "Input Sources"
        file_input["File Input<br/>read_file()"]
        hex_input["Hex String Input<br/>hex parsing"]
    end
    
    subgraph "Output Formatters"
        text_output["Assembly Text<br/>NdToText"]
        stats_output["Performance Stats"]
        highlight_output["Syntax Highlighting"]
        bitfield_output["Instruction Bitfields"]
    end
    
    main --> parse_arguments
    parse_arguments --> parse_input
    parse_input --> file_input
    parse_input --> hex_input
    
    main --> handle_disasm
    main --> handle_shemu
    
    handle_disasm --> bddisasm_lib
    handle_shemu --> bdshemu_lib
    
    handle_disasm --> text_output
    handle_disasm --> stats_output
    handle_disasm --> highlight_output
    handle_disasm --> bitfield_output
```

Sources: [disasmtool/disasmtool.c:661-688](), [disasmtool/disasmtool.c:29-37]()

## Command Structure and Options

The `disasmtool` CLI follows a structured command format with two main operational modes controlled by the `DISASM_COMMAND` enumeration.

### Command Flow Architecture

```mermaid
graph TD
    subgraph "Argument Parsing"
        argc_argv["argc, argv"]
        parse_arguments_func["parse_arguments()"]
        DISASM_OPTIONS["DISASM_OPTIONS struct"]
    end
    
    subgraph "Input Processing"
        InputMode["INPUT_MODE enum"]
        inputFile["inputFile"]
        inputHex["inputHex"]
        read_file_func["read_file()"]
        hex_parsing["hex_to_bin()"]
    end
    
    subgraph "Command Execution"
        commandDecode["commandDecode"]
        commandShemu["commandShemu"]
        handle_disasm_func["handle_disasm()"]
        handle_shemu_func["handle_shemu()"]
    end
    
    argc_argv --> parse_arguments_func
    parse_arguments_func --> DISASM_OPTIONS
    DISASM_OPTIONS --> InputMode
    InputMode --> inputFile
    InputMode --> inputHex
    inputFile --> read_file_func
    inputHex --> hex_parsing
    
    DISASM_OPTIONS --> commandDecode
    DISASM_OPTIONS --> commandShemu
    commandDecode --> handle_disasm_func
    commandShemu --> handle_shemu_func
```

Sources: [disasmtool/disasmtool.c:399-658](), [disasmtool/disasmtool.h:27-41]()

### Core Data Structure

The `DISASM_OPTIONS` structure centralizes all configuration and state for the CLI tool:

| Field | Type | Purpose |
|-------|------|---------|
| `Command` | `DISASM_COMMAND` | Selects decode or shemu operation |
| `Buffer` | `uint8_t*` | Instruction bytes to process |
| `Size` | `size_t` | Buffer size in bytes |
| `Offset` | `size_t` | Starting offset within buffer |
| `Rip` | `size_t` | Virtual instruction pointer |
| `Mode` | `uint8_t` | Architecture mode (16/32/64-bit) |
| `Ring` | `uint8_t` | Privilege level (0-3) |
| `Vendor` | `uint8_t` | Preferred instruction vendor |
| `Feature` | `uint32_t` | Enabled feature flags |

Sources: [disasmtool/disasmtool.h:43-69]()

## Input Handling System

The tool supports two distinct input modes through the `INPUT_MODE` enumeration, each with specific parsing logic.

### Input Processing Flow

```mermaid
graph TB
    subgraph "Input Mode Detection"
        dash_f["-f filename"]
        dash_h["-h hexstring"]
        inputFile_mode["inputFile"]
        inputHex_mode["inputHex"]
    end
    
    subgraph "File Input Processing"
        read_file_func["read_file()"]
        fopen_call["fopen()"]
        malloc_buffer["malloc()"]
        fread_data["fread()"]
    end
    
    subgraph "Hex String Processing"
        hex_validation["is_hex_digit()"]
        escape_handling["\\x parsing"]
        hex_to_bin_func["hex_to_bin()"]
        hexbuf["static hexbuf[4096]"]
    end
    
    dash_f --> inputFile_mode
    dash_h --> inputHex_mode
    
    inputFile_mode --> read_file_func
    read_file_func --> fopen_call
    fopen_call --> malloc_buffer
    malloc_buffer --> fread_data
    
    inputHex_mode --> hex_validation
    hex_validation --> escape_handling
    escape_handling --> hex_to_bin_func
    hex_to_bin_func --> hexbuf
```

Sources: [disasmtool/disasmtool.c:264-396](), [disasmtool/disasmtool.c:78-109]()

### Hex String Format Support

The hex input parser supports multiple formats:
- Plain hex: `33C090CCC3`
- Escaped format: `\x33\xC0\x90\xCC\xC3`
- Prefixed format: `0x33 0xC0 0x90`
- Mixed whitespace and separators

Sources: [disasmtool/disasmtool.c:337-380]()

## Configuration Options

The CLI provides extensive configuration through command-line flags organized into functional categories.

### Architecture and Mode Options

| Flag | Effect | Code Reference |
|------|--------|----------------|
| `-b16` | Sets `ND_CODE_16` mode | [disasmtool/disasmtool.c:503-507]() |
| `-b32` | Sets `ND_CODE_32` mode | [disasmtool/disasmtool.c:508-512]() |
| `-b64` | Sets `ND_CODE_64` mode | [disasmtool/disasmtool.c:513-517]() |
| `-k` | Sets kernel mode (`Ring = 0`) | [disasmtool/disasmtool.c:493-497]() |

### Vendor and Feature Control

| Flag | Purpose | Default |
|------|---------|---------|
| `-vintel` | Prefer Intel instructions (`ND_VEND_INTEL`) | `ND_VEND_ANY` |
| `-vamd` | Prefer AMD instructions (`ND_VEND_AMD`) | `ND_VEND_ANY` |
| `-tall` | Enable all features (`ND_FEAT_ALL`) | `ND_FEAT_ALL` |
| `-tmpx` | Enable MPX support (`ND_FEAT_MPX`) | Combined with others |
| `-tcet` | Enable CET support (`ND_FEAT_CET`) | Combined with others |

Sources: [disasmtool/disasmtool.c:518-602](), [disasmtool/disasmtool.c:417-424]()

### Output Formatting Options

```mermaid
graph LR
    subgraph "Output Control Flags"
        nv["-nv<br/>No Verbose"]
        hl["-hl<br/>Highlight"]
        exi["-exi<br/>Extended Info"]
        bits["-bits<br/>Bit Fields"]
        iv["-iv<br/>Statistics"]
    end
    
    subgraph "Corresponding Flags"
        Print["Options->Print = false"]
        Highlight["Options->Highlight = true"]
        ExtendedInfo["Options->ExtendedInfo = true"]
        BitFields["Options->BitFields = true"]
        Stats["Options->Stats = true"]
    end
    
    nv --> Print
    hl --> Highlight
    exi --> ExtendedInfo
    bits --> BitFields
    iv --> Stats
```

Sources: [disasmtool/disasmtool.c:603-627]()

### Color Highlighting System

The tool implements ANSI color codes for syntax highlighting when the `-hl` flag is used:

| Component | Color Constant | Usage |
|-----------|----------------|-------|
| Prefixes | `FG_White` | Instruction prefixes |
| Opcodes | `FG_Green` | Main opcodes |
| ModRM/SIB | `FG_Yellow` | Addressing modes |
| Displacement | `FG_Blue` | Memory offsets |
| Immediates | `FG_Red` | Immediate values |

Sources: [disasmtool/disasmtool.h:75-82](), [disasmtool/disasmtool.c:66-75]()

## Register Configuration for Emulation

The shemu command supports register initialization through a dynamic parsing system.

### Register Parsing Architecture

```mermaid
graph TB
    subgraph "Register Name Parsing"
        regstr_to_idx["regstr_to_idx()"]
        reg64_array["reg64[] array<br/>rax,rcx,rdx...r15"]
        match_gpr["match_gpr()"]
    end
    
    subgraph "Register Storage"
        ShemuRegs["Options->ShemuRegs[]"]
        UseShemuRegs["Options->UseShemuRegs"]
        strtoull_func["strtoull()"]
    end
    
    dash_reg["-rax 0x1000"]
    dash_reg --> match_gpr
    match_gpr --> regstr_to_idx
    regstr_to_idx --> reg64_array
    reg64_array --> ShemuRegs
    ShemuRegs --> UseShemuRegs
    dash_reg --> strtoull_func
    strtoull_func --> ShemuRegs
```

Sources: [disasmtool/disasmtool.c:112-154](), [disasmtool/disasmtool.c:431-443]()

## Integration Points with Core Libraries

The CLI serves as a demonstration of proper bddisasm and bdshemu integration patterns.

### Library Integration Architecture

```mermaid
graph TB
    subgraph "CLI Layer"
        main_func["main()"]
        options_struct["DISASM_OPTIONS"]
        handle_disasm_call["handle_disasm()"]
        handle_shemu_call["handle_shemu()"]
    end
    
    subgraph "bddisasm Integration"
        NdDecodeEx["NdDecodeEx()"]
        INSTRUX["INSTRUX structure"]
        NdToText["NdToText()"]
        NdGetVersion["NdGetVersion()"]
    end
    
    subgraph "bdshemu Integration"
        ShemuEmulate["ShemuEmulate()"]
        SHEMU_CONTEXT["SHEMU_CONTEXT"]
        shemu_callbacks["Memory callbacks"]
    end
    
    main_func --> options_struct
    options_struct --> handle_disasm_call
    options_struct --> handle_shemu_call
    
    handle_disasm_call --> NdDecodeEx
    NdDecodeEx --> INSTRUX
    INSTRUX --> NdToText
    
    handle_shemu_call --> ShemuEmulate
    ShemuEmulate --> SHEMU_CONTEXT
    SHEMU_CONTEXT --> shemu_callbacks
    
    main_func --> NdGetVersion
```

Sources: [disasmtool/disasmtool.c:18-21](), [disasmtool/disasmtool.c:159-165](), [disasmtool/disasmtool.c:675-681]()

The CLI demonstrates best practices for:
- Proper error handling and resource cleanup via `cleanup_context()`
- Version information display through `NdGetVersion()`
- Performance measurement capabilities with timing statistics
- Cross-platform compatibility through conditional compilation

Sources: [disasmtool/disasmtool.c:249-261](), [disasmtool/disasmtool.c:5-26]()

---

# Page: Instruction Table Generator

# Instruction Table Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [isagenerator/disasmlib.py](isagenerator/disasmlib.py)
- [isagenerator/generate_tables.py](isagenerator/generate_tables.py)
- [isagenerator/instructions/cpuid.dat](isagenerator/instructions/cpuid.dat)
- [isagenerator/instructions/table_3dnow.dat](isagenerator/instructions/table_3dnow.dat)

</details>



The Instruction Table Generator is a Python-based code generation system that creates optimized lookup tables for x86/x64 instruction decoding. It processes human-readable instruction specification files and generates C header files containing structured data that powers the bddisasm disassembler's table-driven decoding engine.

This system is responsible for transforming textual instruction definitions into the binary lookup trees and data structures that enable fast instruction decoding. For information about how these generated tables are used during actual instruction decoding, see [Instruction Decoding Engine](#2.1.1).

## System Architecture

The Instruction Table Generator follows a multi-stage pipeline that transforms specification files into optimized C data structures.

**System Data Flow Overview**

```mermaid
flowchart TD
    subgraph "Input Files"
        cpuid["cpuid.dat<br/>CPUID Feature Flags"]
        tables["table_*.dat<br/>Instruction Specifications"]
    end
    
    subgraph "Python Processing Engine"
        parser["disasmlib.py<br/>Specification Parser"]
        generator["generate_tables.py<br/>Code Generator"]
        grouper["instrux_grouper.py<br/>Table Optimizer"]
    end
    
    subgraph "Generated C Headers"
        instructions["bdx86_instructions.h<br/>Instruction Database"]
        mnemonics["bdx86_mnemonics.h<br/>Mnemonic Strings"]
        tables_h["bdx86_table_*.h<br/>Lookup Trees"]
        constants["bdx86_constants.h<br/>Enumerations"]
    end
    
    cpuid --> parser
    tables --> parser
    parser --> generator
    generator --> grouper
    grouper --> instructions
    generator --> mnemonics
    generator --> tables_h
    generator --> constants
```

Sources: [isagenerator/generate_tables.py:752-817](), [isagenerator/disasmlib.py:1281-1306]()

## Input Specification Format

The system processes two primary types of input files that define the complete x86/x64 instruction set architecture.

**Input File Structure**

```mermaid
graph TD
    subgraph "Instruction Specifications"
        tablefiles["table_*.dat Files"]
        entry1["Instruction Entry:<br/>MNEMONIC;OPERANDS;IMPLICIT;ENCODING;METADATA"]
        fields["Field Components:<br/>• Mnemonic + Decorators<br/>• Explicit Operands<br/>• Implicit Operands<br/>• Binary Encoding<br/>• Attributes & Flags"]
    end
    
    subgraph "CPUID Specifications"
        cpuidfile["cpuid.dat File"]
        cpuidentry["Feature Entry:<br/>NAME : leaf, subleaf, register, bit"]
        cpuidfields["CPUID Components:<br/>• Feature Name<br/>• CPUID Leaf (EAX)<br/>• SubLeaf (ECX)<br/>• Output Register<br/>• Bit Position"]
    end
    
    tablefiles --> entry1
    entry1 --> fields
    cpuidfile --> cpuidentry
    cpuidentry --> cpuidfields
```

### Instruction Specification Format

Each instruction is defined using a semicolon-separated format processed by the `parse_entry()` function:

| Component | Description | Example |
|-----------|-------------|---------|
| Mnemonic | Instruction name with decorators | `MOV{ND}`, `VADD{K}{z}` |
| Explicit Operands | Visible operands in assembly | `Gv,Ev`, `Vps,Hps,Wps` |
| Implicit Operands | Hidden register/memory accesses | `rAX,MXCSR`, `SHS1` |
| Encoding | Binary encoding specification | `0x89 /r`, `evex m:1 p:1 l:x w:0` |
| Metadata | Attributes and constraints | `s:GPR,a:MODRM,w:W\|R` |

Sources: [isagenerator/disasmlib.py:1201-1278](), [isagenerator/instructions/table_3dnow.dat:6-31]()

### CPUID Feature Definitions

The `cpuid.dat` file defines processor feature flags that control instruction availability:

```
# Format: NAME : leaf, subleaf, register, bit  
AVX512F    : 0x00000007, 0x00000000, EBX, 16
RDRAND     : 0x00000001, 0xFFFFFFFF, ECX, 30
```

Sources: [isagenerator/instructions/cpuid.dat:14-39](), [isagenerator/disasmlib.py:1309-1341]()

## Code Generation Engine

The generation process transforms parsed specifications into optimized C data structures through several specialized subsystems.

**Code Generation Components**

```mermaid
graph TB
    subgraph "Parsing Layer"
        parse_ins_file["parse_ins_file()"]
        parse_cff_file["parse_cff_file()"] 
        Instruction["Instruction Class"]
        CpuidFeatureFlag["CpuidFeatureFlag Class"]
    end
    
    subgraph "Generation Functions"
        instrux_to_idbe["instrux_to_idbe()<br/>Convert to C Structure"]
        cdef_instruction["cdef_instruction()<br/>Generate C Definition"]
        generate_mnemonics["generate_mnemonics()<br/>Extract Mnemonic List"]
        generate_modrm["generate_modrm()<br/>Build ModR/M Tables"]
    end
    
    subgraph "Output Functions"
        dump_master_table["dump_master_table()<br/>Main Instruction DB"]
        dump_mnemonics["dump_mnemonics()<br/>Mnemonic Strings"]
        dump_translation_tables["dump_translation_tables()<br/>Lookup Trees"]
        dump_constants["dump_constants()<br/>Enumerations"]
    end
    
    parse_ins_file --> Instruction
    parse_cff_file --> CpuidFeatureFlag
    Instruction --> instrux_to_idbe
    instrux_to_idbe --> cdef_instruction
    Instruction --> generate_mnemonics
    Instruction --> generate_modrm
    
    cdef_instruction --> dump_master_table
    generate_mnemonics --> dump_mnemonics
    Instruction --> dump_translation_tables
    Instruction --> dump_constants
```

### Instruction Processing Pipeline

The `instrux_to_idbe()` function converts each `Instruction` object into a dictionary representing the `ND_IDBE` C structure:

```python
# Key transformation: Python object → C structure fields
d['Instruction'] = f'ND_INS_{ins.Class}'
d['Category'] = f'ND_CAT_{ins.Category}' 
d['Mnemonic'] = f'{mnemonics.index(ins.Mnemonic)}'
d['Operands'] = [cdef_operand(op) for op in ins.ExpOps + ins.ImpOps]
```

Sources: [isagenerator/generate_tables.py:44-171](), [isagenerator/generate_tables.py:200-310]()

## Generated Output Files

The system produces multiple specialized C header files that collectively implement the instruction decoding infrastructure.

**Generated File Architecture**

```mermaid
graph TD
    subgraph "Core Data Files"
        instructions_h["bdx86_instructions.h<br/>ND_IDBE gInstructions[]<br/>Main instruction database"]
        mnemonics_h["bdx86_mnemonics.h<br/>gMnemonics[]<br/>Mnemonic string table"]
        constants_h["bdx86_constants.h<br/>ND_INS_CLASS enums<br/>Instruction classifications"]
    end
    
    subgraph "Lookup Tree Files" 
        table_root["bdx86_table_root.h<br/>gLegacyMap_*<br/>Legacy instruction trees"]
        table_vex["bdx86_table_vex.h<br/>gVexMap_*<br/>VEX instruction trees"] 
        table_evex["bdx86_table_evex.h<br/>gEvexMap_*<br/>EVEX instruction trees"]
        table_xop["bdx86_table_xop.h<br/>gXopMap_*<br/>XOP instruction trees"]
    end
    
    subgraph "Auxiliary Tables"
        modrm_h["bdx86_modrm.h<br/>gModrmTable<br/>ModR/M presence flags"]
        rex2_h["bdx86_rex2.h<br/>gRex2Table<br/>REX2 support flags"]
        cpuidflags_h["bdx86_cpuidflags.h<br/>ND_CFF_* macros<br/>CPUID feature flags"]
    end
    
    instructions_h -.->|"indexed by"| table_root
    instructions_h -.->|"indexed by"| table_vex
    instructions_h -.->|"indexed by"| table_evex
    mnemonics_h -.->|"referenced from"| instructions_h
```

### Instruction Database Structure

The main instruction database in `bdx86_instructions.h` contains an array of `ND_IDBE` structures:

| Field | Description | Example Value |
|-------|-------------|---------------|
| `Instruction` | Instruction class enum | `ND_INS_MOV` |
| `Category` | Functional category | `ND_CAT_DATAXFER` |
| `Mnemonic` | Index into mnemonic table | `342` |
| `ValidPrefixes` | Accepted prefixes mask | `ND_PREF_LOCK\|ND_PREF_REP` |
| `Operands` | Array of operand descriptors | `{OP(ND_OPT_G, ND_OPS_v, 0, ND_OPA_W, 0, 0), ...}` |

Sources: [isagenerator/generate_tables.py:634-648](), [isagenerator/generate_tables.py:809-817]()

### Lookup Tree Generation

The `dump_translation_tables()` function creates hierarchical lookup trees for different instruction encoding types:

```python
# Tree generation process
group_legacy = instrux_grouper.group_instructions(table_legacy, instrux_grouper.components_legacy)
group_cdef = group_generate_c_table(group_legacy, 'gLegacyMap_%s' % group_legacy.Component.Type)
```

Each tree node represents a decoding decision point (opcode, ModR/M field, VEX prefix, etc.) that guides the decoder to the correct instruction entry.

Sources: [isagenerator/generate_tables.py:313-394](), [isagenerator/generate_tables.py:424-466]()

## Build Integration

The Instruction Table Generator integrates with the build system through the main generation script that coordinates all output file creation.

**Build Integration Flow**

```mermaid
sequenceDiagram
    participant Build as "Build System"
    participant Main as "generate_tables.py"
    participant Parser as "disasmlib.py"
    participant Files as "Input Files"
    participant Headers as "C Headers"
    
    Build->>Main: Execute with input directory
    Main->>Files: Load cpuid.dat
    Main->>Parser: parse_cff_file()
    Parser-->>Main: CpuidFeatureFlag objects
    
    Main->>Files: Load table_*.dat files
    Main->>Parser: parse_ins_file() for each
    Parser-->>Main: Instruction objects
    
    Main->>Main: Sort & index instructions
    Main->>Main: Generate lookup structures
    Main->>Headers: Write bdx86_*.h files
    Headers-->>Build: Generated headers ready
```

The main script processes all input files and generates the complete set of header files needed by the bddisasm library. The generated files are written to the appropriate include directories where they can be consumed by the C compilation process.

Sources: [isagenerator/generate_tables.py:752-817](), [isagenerator/generate_tables.py:20-29]()

---

# Page: Language Bindings

# Language Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bindings/pybddisasm/setup.py](bindings/pybddisasm/setup.py)
- [bindings/rsbddisasm/bddisasm/Cargo.toml](bindings/rsbddisasm/bddisasm/Cargo.toml)
- [bindings/rsbddisasm/bddisasm/src/isa_set.rs](bindings/rsbddisasm/bddisasm/src/isa_set.rs)
- [bindings/rsbddisasm/bddisasm/src/mnemonic.rs](bindings/rsbddisasm/bddisasm/src/mnemonic.rs)
- [inc/bddisasm_version.h](inc/bddisasm_version.h)
- [inc/bdx86_core.h](inc/bdx86_core.h)

</details>



This page covers the high-level programming language interfaces for the bddisasm disassembly library. The language bindings provide idiomatic access to the core C libraries from Python and Rust environments, enabling developers to integrate x86/x64 instruction decoding and shellcode emulation capabilities into their applications.

For information about the underlying C libraries that these bindings wrap, see [Core Libraries](#2). For build configuration and compilation details, see [Build System and Development](#5).

## Overview

The bddisasm project provides officially maintained language bindings for two programming languages:

- **Python Bindings (`pybddisasm`)** - SWIG-based bindings providing direct access to the C API
- **Rust Bindings (`rsbddisasm`)** - Safe Rust wrappers with both low-level FFI and high-level interfaces

Both binding implementations provide access to the complete instruction decoding capabilities of the `bddisasm` library and the shellcode emulation features of `bdshemu`.

## Language Binding Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        PyApp["Python Applications<br/>analysis tools, scripts"]
        RustApp["Rust Applications<br/>no_std compatible"]
    end
    
    subgraph "High-Level Bindings"
        PyBddisasm["pybddisasm<br/>Python Package"]
        RsBddisasm["bddisasm<br/>Rust Crate"]
    end
    
    subgraph "FFI Layer"
        SwigFFI["_pybddisasm<br/>SWIG Extension"]
        RsSys["bddisasm-sys<br/>Raw FFI Bindings"]
    end
    
    subgraph "Core C Libraries"
        BdDisasm["libbddisasm<br/>Instruction Decoder"]
        BdShemu["libbdshemu<br/>Shellcode Emulator"]
    end
    
    PyApp --> PyBddisasm
    RustApp --> RsBddisasm
    
    PyBddisasm --> SwigFFI
    RsBddisasm --> RsSys
    
    SwigFFI --> BdDisasm
    SwigFFI --> BdShemu
    RsSys --> BdDisasm
    RsSys --> BdShemu
```

**Language Binding Layers**: This diagram shows how applications access the core C libraries through language-specific binding layers, with FFI interfaces providing the bridge between high-level languages and the native C implementation.

Sources: [bindings/pybddisasm/setup.py:1-110](), [bindings/rsbddisasm/bddisasm/Cargo.toml:1-29]()

## Python Bindings (pybddisasm)

The Python bindings use SWIG (Simplified Wrapper and Interface Generator) to create a native extension module that directly exposes the C API. The bindings maintain version compatibility with the underlying C library and provide platform support for Windows and Linux.

### Package Structure

```mermaid
graph LR
    subgraph "pybddisasm Package"
        SetupPy["setup.py<br/>Build Configuration"]
        SwigInterface["pybddisasm.i<br/>SWIG Interface"]
        CExtension["pybddisasm.c<br/>Generated C Code"]
        PyModule["_pybddisasm<br/>Extension Module"]
    end
    
    subgraph "Dependencies"
        BdDisasmLib["libbddisasm<br/>Static Library"]
        BdDisasmHeaders["bddisasm headers<br/>../../inc/"]
    end
    
    SetupPy --> SwigInterface
    SetupPy --> CExtension
    SwigInterface --> PyModule
    CExtension --> PyModule
    PyModule --> BdDisasmLib
    SetupPy --> BdDisasmHeaders
```

**Python Package Build Flow**: Shows how the Python package is constructed using SWIG to generate C extension code that links against the static bddisasm library.

Sources: [bindings/pybddisasm/setup.py:14-24]()

### Version Compatibility System

The Python bindings implement a strict version compatibility check to ensure the binding version matches the underlying C library version:

| Component | Version Check Location |
|-----------|----------------------|
| Python Package Version | [setup.py:14]() - `VERSION = (0, 3, 0)` |
| Expected Library Version | [setup.py:15]() - `LIBRARY_VERSION = (3, 0, 1)` |
| Runtime Validation | [setup.py:35-64]() - `__fn_validate_compatibility()` |
| Version Header Source | [inc/bddisasm_version.h:8-10]() |

The compatibility validation function parses the C header file at build time to extract `DISASM_VERSION_MAJOR`, `DISASM_VERSION_MINOR`, and `DISASM_VERSION_REVISION` macros, ensuring version alignment between the bindings and core library.

Sources: [bindings/pybddisasm/setup.py:35-64](), [inc/bddisasm_version.h:8-10]()

### Build Configuration

The Python bindings configure the following build parameters:

- **SWIG Options**: Include path to core headers via `'-I%s' % (DIR_INCLUDE)`
- **Compilation Flags**: Architecture optimization with `'-march=westmere'`
- **Linking**: Static linking against `libbddisasm` library
- **Platform Support**: Windows (`.lib`) and Linux (`.a`) library formats

Sources: [bindings/pybddisasm/setup.py:20-24](), [bindings/pybddisasm/setup.py:100-108]()

## Rust Bindings (rsbddisasm)

The Rust bindings provide a two-layer approach with both raw FFI access and safe Rust abstractions. The implementation supports `no_std` environments and includes comprehensive type safety through Rust's enum system.

### Crate Architecture

```mermaid
graph TB
    subgraph "Rust Binding Layers"
        HighLevel["bddisasm<br/>Safe Rust API"]
        LowLevel["bddisasm-sys<br/>Raw FFI Bindings"]
    end
    
    subgraph "Type System"
        Mnemonic["Mnemonic enum<br/>1762 instruction variants"]
        IsaSet["IsaSet enum<br/>151 ISA sets"]
        DecodeError["DecodeError<br/>Error handling"]
    end
    
    subgraph "Features"
        StdFeature["std feature<br/>Standard library support"]
        NoStdCompat["no_std compatibility<br/>Embedded systems"]
    end
    
    HighLevel --> LowLevel
    HighLevel --> Mnemonic
    HighLevel --> IsaSet
    HighLevel --> DecodeError
    
    StdFeature --> HighLevel
    NoStdCompat --> HighLevel
```

**Rust Binding Architecture**: Illustrates the layered approach with safe high-level types built on raw FFI, supporting both standard and embedded environments.

Sources: [bindings/rsbddisasm/bddisasm/Cargo.toml:16-22](), [bindings/rsbddisasm/bddisasm/src/mnemonic.rs:10-1762]()

### Type-Safe Instruction Representation

The Rust bindings provide comprehensive type safety through extensive enum definitions that map C constants to Rust types:

#### Mnemonic Enumeration

The `Mnemonic` enum defines 1,762 instruction variants, providing compile-time guarantees about instruction validity:

```rust
#[derive(Copy, Clone, Eq, PartialEq, Hash, Debug)]
#[allow(non_camel_case_types)]
pub enum Mnemonic {
    AAA, AAD, AADD, AAM, AAND, AAS, ADC, ADCX, ADD,
    // ... 1762 total variants
}
```

The enum implements conversion from the raw C `ND_INS_CLASS` type with error handling for invalid instruction classes:

```rust
impl TryFrom<ffi::ND_INS_CLASS> for Mnemonic {
    type Error = DecodeError;
    fn try_from(value: ffi::ND_INS_CLASS) -> Result<Self, Self::Error>
}
```

Sources: [bindings/rsbddisasm/bddisasm/src/mnemonic.rs:13-1762](), [bindings/rsbddisasm/bddisasm/src/mnemonic.rs:1765-1766]()

#### ISA Set Classification

The `IsaSet` enum provides 151 instruction set classifications, enabling applications to filter or categorize instructions by their architectural requirements:

```rust
#[derive(Copy, Clone, Eq, PartialEq, Hash, Debug)]
#[allow(non_camel_case_types)]
pub enum IsaSet {
    I3DNOW, ADX, AES, AMD, AMXAVX512, AMXBF16,
    // ... 151 total ISA sets
}
```

Sources: [bindings/rsbddisasm/bddisasm/src/isa_set.rs:10-151]()

### Dependency Management

The Rust bindings use a workspace-based version management system:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `bddisasm-sys` | 0.8.0 | Raw FFI bindings to C library |
| `bitflags` | 2.6.0 | Bit flag manipulation utilities |

The crate supports optional `std` feature for standard library functionality while maintaining `no_std` compatibility for embedded environments.

Sources: [bindings/rsbddisasm/bddisasm/Cargo.toml:16-22]()

## FFI Integration Patterns

Both language bindings follow established patterns for interfacing with C libraries while providing idiomatic APIs for their respective languages:

```mermaid
graph TD
    subgraph "C Library Interface"
        NdDecode["NdDecodeInstruction()<br/>Core decode function"]
        InstruxStruct["INSTRUX structure<br/>~480 bytes"]
        NdToText["NdToText()<br/>Formatting function"]
    end
    
    subgraph "Python Integration"
        SwigWrapper["SWIG auto-generated<br/>wrapper functions"]
        PyObjects["Python objects<br/>direct C structure access"]
    end
    
    subgraph "Rust Integration"
        UnsafeFFI["unsafe FFI calls<br/>bddisasm-sys"]
        SafeWrappers["Safe Rust wrappers<br/>Result<T, DecodeError>"]
        TypeConversion["TryFrom implementations<br/>C enum → Rust enum"]
    end
    
    NdDecode --> SwigWrapper
    NdDecode --> UnsafeFFI
    
    InstruxStruct --> PyObjects
    InstruxStruct --> SafeWrappers
    
    SwigWrapper --> PyObjects
    UnsafeFFI --> SafeWrappers
    SafeWrappers --> TypeConversion
```

**FFI Integration Patterns**: Demonstrates how Python and Rust bindings implement different strategies for safely interfacing with the C library while maintaining performance and type safety.

Sources: [inc/bdx86_core.h:332-486](), [bindings/rsbddisasm/bddisasm/src/mnemonic.rs:1765-1766]()

The language bindings provide essential bridges between the high-performance C implementation and modern development environments, enabling broad adoption of the bddisasm disassembly capabilities across different programming ecosystems.

---

# Page: Python Bindings (pybddisasm)

# Python Bindings (pybddisasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bindings/pybddisasm/pybddisasm/pybddisasm.c](bindings/pybddisasm/pybddisasm/pybddisasm.c)
- [bindings/pybddisasm/pybddisasm/pybddisasm.h](bindings/pybddisasm/pybddisasm/pybddisasm.h)
- [bindings/pybddisasm/pybddisasm/pybddisasm.i](bindings/pybddisasm/pybddisasm/pybddisasm.i)
- [bindings/pybddisasm/setup.py](bindings/pybddisasm/setup.py)
- [inc/bddisasm_version.h](inc/bddisasm_version.h)
- [inc/bdx86_core.h](inc/bdx86_core.h)

</details>



The pybddisasm package provides Python language bindings for the bddisasm x86/x64 instruction disassembler library. This interface enables Python applications to decode x86 instructions, access detailed instruction metadata, and convert decoded instructions to human-readable assembly text.

This document covers the Python-specific API, installation procedures, and binding architecture. For information about the underlying core disassembly functionality, see [Core Libraries](#2). For information about Rust language bindings, see [Rust Bindings (rsbddisasm)](#4.2).

## Installation and Setup

The pybddisasm package is distributed as a Python wheel that includes the compiled bddisasm library. The package supports Python 3.5+ and is available for Windows and Linux platforms.

### Version Management

The Python bindings maintain compatibility with specific versions of the core bddisasm library through version validation during setup:

| Component | Version |
|-----------|---------|
| pybddisasm | 0.3.0 |
| bddisasm library | 3.0.1 |
| Python requirement | >=3.5 |

Version compatibility is enforced at build time through the `__fn_validate_compatibility()` function, which validates that the library version matches the expected binding version.

### Platform Support

The bindings support the following platforms:
- **Windows**: x64 architecture with MSVC compilation
- **Linux**: x64 architecture with GCC compilation
- **Architecture**: AMD64 compilation target with westmere instruction set optimization

Sources: [bindings/pybddisasm/setup.py:14-26](), [bindings/pybddisasm/setup.py:35-65](), [bindings/pybddisasm/setup.py:89-109]()

## Architecture Overview

### SWIG Interface Layer

The Python bindings use SWIG (Simplified Wrapper and Interface Generator) to automatically generate Python wrappers for the C library functions. This provides a seamless interface between Python and the native bddisasm code.

```mermaid
graph TD
    subgraph "Python Application Layer"
        PyApp["Python Application"]
        PyAPI["Python API Functions<br/>nd_decode(), nd_to_text()"]
    end
    
    subgraph "SWIG Generated Layer"
        SwigMod["_pybddisasm SWIG Module"]
        TypeMaps["SWIG Type Mappings<br/>C types ↔ Python types"]
    end
    
    subgraph "C Wrapper Layer"
        CWrap["pybddisasm.c<br/>nd_decode()<br/>nd_to_text()<br/>nd_get_version()"]
        Headers["pybddisasm.h<br/>Function Declarations"]
    end
    
    subgraph "Core bddisasm Library"
        CoreLib["libbddisasm<br/>NdDecode()<br/>NdToText()<br/>NdGetVersion()"]
    end
    
    PyApp --> PyAPI
    PyAPI --> SwigMod
    SwigMod --> TypeMaps
    TypeMaps --> CWrap
    CWrap --> Headers
    Headers --> CoreLib
```

**Python to C Function Call Flow**

The bindings provide a direct mapping from Python function calls to core bddisasm functions, with automatic type conversion handled by SWIG.

Sources: [bindings/pybddisasm/pybddisasm/pybddisasm.i:5-18](), [bindings/pybddisasm/pybddisasm/pybddisasm.c:18-87]()

### Data Structure Conversion

The bindings handle conversion between C structures and Python objects, enabling Python code to work with complex instruction metadata.

```mermaid
graph LR
    subgraph "Python Objects"
        PyBytes["bytes/bytearray<br/>Instruction Bytes"]
        PyInstrux["INSTRUX Object<br/>Decoded Instruction"]
        PyOps["List[ND_OPERAND]<br/>Operand Objects"]
        PyStr["str<br/>Assembly Text"]
    end
    
    subgraph "SWIG Type Conversion"
        TypeConv["SWIG Typemaps<br/>__uint8_to_pylist()<br/>__nd_operand_to_pylist()"]
    end
    
    subgraph "C Structures"
        CBytes["ND_UINT8*<br/>Raw bytes"]
        CInstrux["INSTRUX<br/>Instruction structure"]
        COps["ND_OPERAND[10]<br/>Operand array"]
        CStr["char*<br/>Text buffer"]
    end
    
    PyBytes <--> TypeConv
    PyInstrux <--> TypeConv  
    PyOps <--> TypeConv
    PyStr <--> TypeConv
    
    TypeConv <--> CBytes
    TypeConv <--> CInstrux
    TypeConv <--> COps
    TypeConv <--> CStr
```

**Automatic Type Conversion Mechanisms**

SWIG handles automatic conversion of complex types including byte arrays, instruction structures, and operand lists between Python and C representations.

Sources: [bindings/pybddisasm/pybddisasm/pybddisasm.i:25-47](), [bindings/pybddisasm/pybddisasm/pybddisasm.i:123-131]()

## Core API Functions

### Instruction Decoding Functions

The primary decoding functions accept instruction bytes and return decoded `INSTRUX` objects containing comprehensive instruction metadata.

| Python Function | C Function | Purpose |
|----------------|------------|---------|
| `nd_decode()` | `NdDecode()` | Basic instruction decoding with default parameters |
| `nd_decode_ex()` | `NdDecodeEx()` | Extended decoding with buffer size specification |
| `nd_decode_ex2()` | `NdDecodeEx2()` | Full-featured decoding with vendor preferences |
| `nd_decode_with_context()` | `NdDecodeWithContext()` | Context-aware decoding with `ND_CONTEXT` |

### Text Formatting Functions

| Python Function | C Function | Purpose |
|----------------|------------|---------|
| `nd_to_text()` | `NdToText()` | Convert `INSTRUX` to human-readable assembly |
| `nd_is_instrux_rip_relative()` | `NdIsInstruxRipRelative()` | Check if instruction uses RIP-relative addressing |

### Metadata Access Functions

| Python Function | C Function | Purpose |
|----------------|------------|---------|
| `nd_get_full_access_map()` | `NdGetFullAccessMap()` | Get complete register/memory access information |
| `nd_get_operand_rlut()` | `NdGetOperandRlut()` | Get operand register lookup table |
| `nd_get_version()` | `NdGetVersion()` | Get library version information |

Sources: [bindings/pybddisasm/pybddisasm/pybddisasm.h:10-25](), [bindings/pybddisasm/pybddisasm/pybddisasm.c:18-87]()

## Data Structure Access

### INSTRUX Object Access

The bindings provide helper functions to access complex fields within the `INSTRUX` structure as Python-native types:

| Helper Function | Returns | Purpose |
|-----------------|---------|---------|
| `nd_get_instrux_bytes()` | `List[int]` | Raw instruction bytes as Python list |
| `nd_get_intrux_op_code_bytes()` | `List[int]` | Opcode bytes as Python list |
| `nd_get_intrux_operands()` | `List[ND_OPERAND]` | Operand objects as Python list |

### Type Mapping Configuration

SWIG typemaps handle automatic conversion of complex C types to Python equivalents:

```mermaid
graph TB
    subgraph "Input Type Mapping"
        PyBuf["Python bytes/bytearray<br/>PyObject_CheckBuffer()"]
        SWIGBuf["SWIG Buffer Protocol<br/>PyObject_GetBuffer()"]
        CPtr["const ND_UINT8*<br/>C pointer"]
    end
    
    subgraph "Output Type Mapping"
        CArray["ND_UINT8[]/ND_OPERAND[]<br/>C arrays"]
        SWIGConv["SWIG Conversion<br/>__uint8_to_pylist()"]
        PyList["Python List<br/>List[int]/List[ND_OPERAND]"]
    end
    
    subgraph "String Type Mapping"
        CStr["char*<br/>C string buffer"]
        SWIGStr["SWIG String Handling<br/>PyUnicode_FromString()"]
        PyStr["Python str<br/>Unicode string"]
    end
    
    PyBuf --> SWIGBuf
    SWIGBuf --> CPtr
    
    CArray --> SWIGConv
    SWIGConv --> PyList
    
    CStr --> SWIGStr
    SWIGStr --> PyStr
```

**SWIG Type Conversion Architecture**

The type conversion system handles bidirectional conversion between Python objects and C structures, with automatic memory management for temporary buffers.

Sources: [bindings/pybddisasm/pybddisasm/pybddisasm.i:49-162](), [bindings/pybddisasm/pybddisasm/pybddisasm.c:69-86]()

## Build Configuration

### SWIG Build Process

The Python extension module is built using SWIG with specific configuration for the bddisasm interface:

| Build Parameter | Value | Purpose |
|-----------------|-------|---------|
| SWIG Options | `-I../../inc` | Include core bddisasm headers |
| Compile Args | `-march=westmere` | Target westmere instruction set |
| Define Macros | `AMD64` | Enable 64-bit architecture support |
| Libraries | `bddisasm` | Link against core bddisasm library |

### Extension Module Configuration

The setup.py configures the Python extension module with the following key components:

```mermaid
graph TB
    subgraph "Source Files"
        PySrc["pybddisasm.c<br/>C wrapper functions"]
        SwigInt["pybddisasm.i<br/>SWIG interface"]
        Headers["../../inc/*.h<br/>Core headers"]
    end
    
    subgraph "Build Configuration"
        SetupPy["setup.py<br/>Extension()<br/>BinaryDistribution"]
        SwigOpts["SWIG Options<br/>-I../../inc"]
        CompileArgs["-march=westmere<br/>AMD64 macro"]
    end
    
    subgraph "Build Outputs"
        SwigGen["Generated SWIG Code<br/>_pybddisasm.so/.pyd"]
        Wheel["Python Wheel<br/>pybddisasm-0.3.0"]
    end
    
    PySrc --> SetupPy
    SwigInt --> SetupPy
    Headers --> SetupPy
    SetupPy --> SwigOpts
    SetupPy --> CompileArgs
    SwigOpts --> SwigGen
    CompileArgs --> SwigGen
    SwigGen --> Wheel
```

**Python Extension Build Pipeline**

The build process compiles C wrapper code, generates SWIG bindings, and packages everything into a distributable Python wheel.

Sources: [bindings/pybddisasm/setup.py:20-27](), [bindings/pybddisasm/setup.py:100-109]()

## Memory Management

The bindings implement careful memory management for temporary objects created during type conversion:

- **Input buffers**: Automatically allocated and freed for byte array conversions
- **Output buffers**: Managed by SWIG with automatic cleanup for temporary strings
- **Structure ownership**: SWIG manages object lifetime for returned `INSTRUX` and `ND_OPERAND` objects

The `BinaryDistribution` class ensures the package is correctly marked as containing compiled extensions, enabling proper wheel distribution across platforms.

Sources: [bindings/pybddisasm/setup.py:28-34](), [bindings/pybddisasm/pybddisasm/pybddisasm.i:76-116]()

---

# Page: Rust Bindings (rsbddisasm)

# Rust Bindings (rsbddisasm)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/rsbddisasm/Cargo.toml](bindings/rsbddisasm/Cargo.toml)
- [bindings/rsbddisasm/bddisasm-sys/CHANGELOG.md](bindings/rsbddisasm/bddisasm-sys/CHANGELOG.md)
- [bindings/rsbddisasm/bddisasm-sys/Cargo.toml](bindings/rsbddisasm/bddisasm-sys/Cargo.toml)
- [bindings/rsbddisasm/bddisasm/CHANGELOG.md](bindings/rsbddisasm/bddisasm/CHANGELOG.md)
- [bindings/rsbddisasm/bddisasm/Cargo.toml](bindings/rsbddisasm/bddisasm/Cargo.toml)
- [bindings/rsbddisasm/bddisasm/README.md](bindings/rsbddisasm/bddisasm/README.md)
- [bindings/rsbddisasm/bddisasm/examples/emulator.rs](bindings/rsbddisasm/bddisasm/examples/emulator.rs)
- [bindings/rsbddisasm/bddisasm/src/decode_error.rs](bindings/rsbddisasm/bddisasm/src/decode_error.rs)
- [bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs](bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs)
- [bindings/rsbddisasm/bddisasm/src/decoder.rs](bindings/rsbddisasm/bddisasm/src/decoder.rs)
- [bindings/rsbddisasm/bddisasm/src/fpu_flags.rs](bindings/rsbddisasm/bddisasm/src/fpu_flags.rs)
- [bindings/rsbddisasm/bddisasm/src/instruction_category.rs](bindings/rsbddisasm/bddisasm/src/instruction_category.rs)
- [bindings/rsbddisasm/bddisasm/src/isa_set.rs](bindings/rsbddisasm/bddisasm/src/isa_set.rs)
- [bindings/rsbddisasm/bddisasm/src/lib.rs](bindings/rsbddisasm/bddisasm/src/lib.rs)
- [bindings/rsbddisasm/bddisasm/src/mnemonic.rs](bindings/rsbddisasm/bddisasm/src/mnemonic.rs)
- [bindings/rsbddisasm/bddisasm/src/operand.rs](bindings/rsbddisasm/bddisasm/src/operand.rs)

</details>



The Rust bindings provide safe, idiomatic Rust interfaces to the bddisasm x86/x64 instruction decoder library. This system consists of two complementary crates: `bddisasm-sys` for raw FFI bindings and `bddisasm` for a high-level safe wrapper. The bindings support `no_std` environments and offer comprehensive instruction analysis capabilities including operand details, CPUID requirements, and architectural information.

For information about the core C libraries that these bindings wrap, see [Core Libraries](#2). For Python language bindings, see [Python Bindings (pybddisasm)](#4.1).

## Architecture Overview

The Rust bindings follow a two-layer architecture pattern common in Rust FFI projects, separating unsafe low-level bindings from safe high-level APIs.

```mermaid
graph TB
    subgraph "High-Level Safe API (bddisasm crate)"
        DecodedInstruction["DecodedInstruction<br/>Main instruction struct"]
        Decoder["Decoder<br/>Iterator for multiple instructions"]
        Operand["Operand<br/>Instruction operand details"]
        OpInfo["OpInfo enum<br/>Reg/Mem/Imm/Addr variants"]
        Mnemonic["Mnemonic enum<br/>1700+ instruction types"]
        DecodeError["DecodeError<br/>Comprehensive error handling"]
    end
    
    subgraph "Low-Level FFI Layer (bddisasm-sys crate)"
        NdDecodeMini["NdDecodeMini()<br/>Core decode function"]
        NdGetOperandMini["NdGetOperandMini()<br/>Operand extraction"]
        INSTRUX_MINI["INSTRUX_MINI<br/>C instruction struct"]
        ND_OPERAND["ND_OPERAND<br/>C operand struct"]
        ffi_types["FFI type definitions<br/>enums, constants, structs"]
    end
    
    subgraph "Core C Library"
        bddisasm_c["libbddisasm<br/>x86/x64 decoder"]
    end
    
    DecodedInstruction --> NdDecodeMini
    DecodedInstruction --> INSTRUX_MINI
    Operand --> NdGetOperandMini
    Operand --> ND_OPERAND
    Decoder --> DecodedInstruction
    OpInfo --> ND_OPERAND
    DecodeError --> ffi_types
    
    NdDecodeMini --> bddisasm_c
    NdGetOperandMini --> bddisasm_c
    INSTRUX_MINI --> bddisasm_c
    ND_OPERAND --> bddisasm_c
    
    style DecodedInstruction fill:#e1f5fe
    style Decoder fill:#e1f5fe
    style NdDecodeMini fill:#fff3e0
    style bddisasm_c fill:#f3e5f5
```

**Sources:** [bindings/rsbddisasm/bddisasm/Cargo.toml:1-29](), [bindings/rsbddisasm/bddisasm-sys/Cargo.toml:1-28](), [bindings/rsbddisasm/bddisasm/src/lib.rs:191-217]()

## Core Components

### High-Level API Components (bddisasm crate)

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DecodedInstruction` | Represents a single decoded x86/x64 instruction | `decode()`, `decode_with_ip()`, `operand()`, `mnemonic()` |
| `Decoder` | Iterator for decoding instruction streams | `decode_next()`, `decode_next_with_info()` |
| `Operand` | Detailed operand information and access patterns | N/A (data structure) |
| `OpInfo` | Operand type discrimination (Reg/Mem/Imm/etc.) | `as_reg()`, `as_mem()`, `as_imm()` |
| `Mnemonic` | Instruction mnemonic enumeration | N/A (enum variants) |
| `DecodeError` | Comprehensive error reporting | N/A (error enum) |

The primary entry points are `DecodedInstruction::decode()` for single instruction decoding and `Decoder::new()` for instruction stream processing.

**Sources:** [bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs:302-425](), [bindings/rsbddisasm/bddisasm/src/decoder.rs:9-36](), [bindings/rsbddisasm/bddisasm/src/operand.rs:427-452]()

### Low-Level FFI Layer (bddisasm-sys crate)

The FFI layer exposes raw C bindings through automatically generated interfaces using `bindgen`. Key FFI functions include:

- `NdDecodeMini()` - Core instruction decoding with `INSTRUX_MINI` output
- `NdGetOperandMini()` - Operand extraction from decoded instructions  
- `NdGetCpuidFlagMini()` - CPUID feature flag information
- `NdToText()` - Instruction formatting to assembly text

**Sources:** [bindings/rsbddisasm/bddisasm-sys/Cargo.toml:25-27](), [bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs:7-8]()

## API Structure and Data Flow

The API follows a layered approach where high-level types wrap and validate low-level FFI structures.

```mermaid
graph TD
    input["Raw bytes: &[u8]"]
    decode_mode["DecodeMode<br/>(Bits16/32/64)"]
    
    decode_call["DecodedInstruction::decode()"]
    nd_decode["NdDecodeMini()"]
    instrux_mini["INSTRUX_MINI struct"]
    
    decoded_ins["DecodedInstruction<br/>{inner: INSTRUX_MINI, ip, instruction, length}"]
    
    operand_call["instruction.operand(index)"]
    nd_get_op["NdGetOperandMini()"]
    nd_operand["ND_OPERAND struct"]
    
    operand_rust["Operand<br/>{info: OpInfo, size, access}"]
    
    opinfo_match["match operand.info"]
    op_reg["OpInfo::Reg(OpReg)"]
    op_mem["OpInfo::Mem(OpMem)"]  
    op_imm["OpInfo::Imm(u64)"]
    op_addr["OpInfo::Addr(OpAddr)"]
    
    input --> decode_call
    decode_mode --> decode_call
    decode_call --> nd_decode
    nd_decode --> instrux_mini
    instrux_mini --> decoded_ins
    
    decoded_ins --> operand_call
    operand_call --> nd_get_op
    nd_get_op --> nd_operand
    nd_operand --> operand_rust
    
    operand_rust --> opinfo_match
    opinfo_match --> op_reg
    opinfo_match --> op_mem
    opinfo_match --> op_imm  
    opinfo_match --> op_addr
    
    style decode_call fill:#e1f5fe
    style nd_decode fill:#fff3e0
    style operand_call fill:#e1f5fe
    style nd_get_op fill:#fff3e0
```

**Sources:** [bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs:344-360](), [bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs:415-424](), [bindings/rsbddisasm/bddisasm/src/operand.rs:428-451]()

## Usage Patterns

### Single Instruction Decoding

The most basic usage involves decoding individual instructions using `DecodedInstruction::decode()`:

```rust
let code = vec![0x31, 0xc0];  // XOR eax, eax
let instruction = DecodedInstruction::decode(&code, DecodeMode::Bits32)?;
assert_eq!(instruction.mnemonic(), Mnemonic::XOR);
```

**Sources:** [bindings/rsbddisasm/bddisasm/README.md:31-42](), [bindings/rsbddisasm/bddisasm/src/decoded_instruction.rs:362-372]()

### Multi-Instruction Stream Processing

For processing instruction streams, `Decoder` provides an iterator interface:

```rust
let code = [0x0f, 0x01, 0xcf, 0x48, 0x8b, 0x84, 0x8b, 0x34, 0x12, 0x00, 0x00];
let decoder = Decoder::new(&code, DecodeMode::Bits64, 0x1234);

for instruction_result in decoder {
    match instruction_result {
        Ok(ins) => println!("{}", ins),
        Err(e) => println!("Decode error: {}", e),
    }
}
```

**Sources:** [bindings/rsbddisasm/bddisasm/README.md:49-70](), [bindings/rsbddisasm/bddisasm/src/decoder.rs:18-35]()

### Operand Analysis

Detailed operand analysis uses the `OpInfo` enum and associated structures:

```rust
let src_operand = instruction.operand(1)?;
match src_operand.info {
    OpInfo::Mem(mem_info) => {
        if let Some(base) = mem_info.base {
            println!("Base register: {}", base);
        }
        if let Some(scale) = mem_info.scale {
            println!("Scale: {}", scale);
        }
    },
    OpInfo::Reg(reg_info) => {
        println!("Register type: {:?}", reg_info.kind);
    },
    _ => {}
}
```

**Sources:** [bindings/rsbddisasm/bddisasm/README.md:123-162](), [bindings/rsbddisasm/bddisasm/src/operand.rs:275-345]()

## Installation and Dependencies

### Cargo.toml Configuration

Add the high-level wrapper as a dependency:

```toml
[dependencies]
bddisasm = "0.8.0"
```

The crate automatically includes `bddisasm-sys` as a transitive dependency.

**Sources:** [bindings/rsbddisasm/bddisasm/Cargo.toml:16-17](), [bindings/rsbddisasm/Cargo.toml:8-9]()

### Build System Integration

The `bddisasm-sys` crate uses a `build.rs` script that:
- Generates FFI bindings using `bindgen`
- Compiles the C library using `cc`
- Links against the resulting static library

**Sources:** [bindings/rsbddisasm/bddisasm-sys/Cargo.toml:7-7](), [bindings/rsbddisasm/bddisasm-sys/Cargo.toml:25-27]()

## Feature Flags and Configuration

### Feature Flags

| Feature | Purpose | Default |
|---------|---------|---------|
| `std` | Enables `std` dependency for `Error` trait implementation | Disabled |

The crate is `no_std` by default, making it suitable for embedded and kernel development.

**Sources:** [bindings/rsbddisasm/bddisasm/Cargo.toml:20-21](), [bindings/rsbddisasm/bddisasm/src/lib.rs:191-191]()

### Raw FFI Access

Direct access to the underlying C bindings is available through the `ffi` re-export:

```rust
use bddisasm::ffi;  // Exposes bddisasm_sys types and functions
```

This allows advanced users to call C functions directly when the high-level API is insufficient.

**Sources:** [bindings/rsbddisasm/bddisasm/README.md:174-176](), [bindings/rsbddisasm/bddisasm/src/lib.rs:194-194]()

## Type System and Enumerations

The bindings provide comprehensive type-safe enumerations for x86/x64 architectural concepts:

| Enumeration | Variants | Purpose |
|-------------|----------|---------|
| `Mnemonic` | 1700+ variants | Instruction mnemonics (ADD, MOV, etc.) |
| `Category` | 130+ variants | Instruction categories (ARITH, SSE, etc.) |
| `IsaSet` | 150+ variants | ISA extensions (AVX, SSE4, etc.) |
| `OpRegType` | 17 variants | Register types (GPR, SSE, etc.) |
| `DecodeMode` | 3 variants | Architecture modes (16/32/64-bit) |

**Sources:** [bindings/rsbddisasm/bddisasm/src/mnemonic.rs:10-1762](), [bindings/rsbddisasm/bddisasm/src/instruction_category.rs:10-131](), [bindings/rsbddisasm/bddisasm/src/isa_set.rs:10-151]()

---

# Page: Build System and Development

# Build System and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [bddisasm.pc.in](bddisasm.pc.in)
- [bddisasmConfig.cmake](bddisasmConfig.cmake)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [inc/bddisasm_types.h](inc/bddisasm_types.h)
- [inc/bdshemu_x86.h](inc/bdshemu_x86.h)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)

</details>



This section covers the build configuration, CI/CD pipeline, and development workflows for the bddisasm project. It provides comprehensive information for developers working on the codebase, including compilation options, automated testing, and release processes.

For information about using the build outputs and tools, see [Tools and Applications](#3). For details about testing frameworks and fuzzing infrastructure, see [Testing and Quality Assurance](#5.3).

## Build System Architecture

The bddisasm project uses CMake as its primary build system, supporting multiple platforms and configurations through a modular design.

### CMake Build Target Hierarchy

```mermaid
graph TB
    subgraph "Root CMakeLists.txt"
        project[bddisasm_project]
        main_cmake[CMakeLists.txt]
    end
    
    subgraph "Core Library Targets"
        bddisasm_lib[bddisasm]
        bdshemu_lib[bdshemu]
        bddisasm_alias["bddisasm::bddisasm"]
        bdshemu_alias["bddisasm::bdshemu"]
    end
    
    subgraph "Tool Targets"
        disasmtool_exe[disasmtool]
        disasm_cmake[disasmtool/CMakeLists.txt]
    end
    
    subgraph "Code Generation Targets"
        isagen_target[isagenerator_x86]
        isagen_cmake[isagenerator/CMakeLists.txt]
        generate_py[generate_tables.py]
    end
    
    subgraph "Test Targets"
        test_target[test]
        python_tests[tests/main.py]
    end
    
    subgraph "Installation Targets"
        install_libs[install_libraries]
        install_headers[install_headers]
        install_cmake[install_cmake_config]
        pkg_config[bddisasm.pc]
        cpack[CPack_packaging]
    end
    
    main_cmake --> bddisasm_lib
    main_cmake --> bdshemu_lib
    bddisasm_lib --> bddisasm_alias
    bdshemu_lib --> bdshemu_alias
    
    main_cmake --> disasm_cmake
    disasm_cmake --> disasmtool_exe
    bddisasm_lib --> disasmtool_exe
    bdshemu_lib --> disasmtool_exe
    
    main_cmake --> isagen_cmake
    isagen_cmake --> isagen_target
    isagen_target --> generate_py
    
    disasm_cmake --> test_target
    test_target --> python_tests
    test_target --> disasmtool_exe
    
    main_cmake --> install_libs
    main_cmake --> install_headers
    main_cmake --> install_cmake
    main_cmake --> pkg_config
    main_cmake --> cpack
    
    style bddisasm_lib fill:#e1f5fe
    style bdshemu_lib fill:#f3e5f5
    style disasmtool_exe fill:#e8f5e8
```

**CMake Target Dependencies and Build Flow**

Sources: [CMakeLists.txt:124-145](), [CMakeLists.txt:208-214](), [disasmtool/CMakeLists.txt:24-25]()

### Build Configuration Options

The build system provides extensive configuration through CMake options:

| Option | Default | Purpose | Code Reference |
|--------|---------|---------|----------------|
| `BDD_INCLUDE_TOOL` | ON | Build `disasmtool` executable | [CMakeLists.txt:3]() |
| `BDD_INCLUDE_ISAGENERATOR_X86` | ON | Build instruction table generator | [CMakeLists.txt:4]() |
| `BDD_INCLUDE_TESTS` | OFF | Enable test targets | [CMakeLists.txt:5]() |
| `BDD_INCLUDE_FUZZERS` | OFF | Build `bdshemu_fuzz` target | [CMakeLists.txt:6]() |
| `BDD_USE_EXTERNAL_VSNPRINTF` | OFF | Expect external `nd_vsnprintf_s` | [CMakeLists.txt:7]() |
| `BDD_USE_EXTERNAL_MEMSET` | OFF | Expect external `nd_memset` | [CMakeLists.txt:8]() |
| `BDD_NO_MNEMONIC` | OFF | Exclude mnemonics, sets `BDDISASM_NO_FORMAT` | [CMakeLists.txt:9]() |
| `BDD_ASAN` | OFF | Build with AddressSanitizer | [CMakeLists.txt:10]() |
| `BDD_UBSAN` | OFF | Build with UndefinedBehaviorSanitizer | [CMakeLists.txt:11]() |
| `BDD_LTO` | OFF | Enable Link Time Optimization | [CMakeLists.txt:12]() |

Sources: [CMakeLists.txt:3-12](), [CMakeLists.txt:147-170](), [CMakeLists.txt:190-202]()

## CI/CD Pipeline Architecture

The project uses GitHub Actions for continuous integration across multiple platforms and configurations.

### CI/CD Workflow Matrix

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        ci_yml[".github/workflows/ci.yml"]
        triggers[Push_to_master_or_PR]
    end
    
    subgraph "Linux Build Matrix"
        linux_job[Linux-build]
        debug_sanitizers[preset_debug-sanitizers]
        no_mnemonic[preset_no-mnemonic]
        release[preset_release]
        cmake_preset[cmake_--preset]
        make_build[make_-j_nproc]
        python_test[tests/main.py]
    end
    
    subgraph "Windows Build Jobs"
        windows_msb[Windows-msbuild]
        windows_cmake[Windows-cmake-build]
        windows_clang[Windows-clang-build]
        msbuild_cmd[MSBuild_bddisasm.sln]
        ninja_build[ninja_bddisasm_bdshemu]
    end
    
    subgraph "macOS Build"
        macos_job[Macos-build]
        macos_cmake[cmake_ASAN_UBSAN]
        macos_test[python3_tests/main.py]
    end
    
    subgraph "Quality Assurance"
        code_checks[Code-checks]
        cppcheck[cppcheck_--error-exitcode=1]
        static_analysis[--enable=all_--suppress=*]
    end
    
    subgraph "Release Automation"
        package_creation[make_package]
        deb_packages[*.deb_artifacts]
        zip_binaries[tar.exe_-acf_*-windows-release.zip]
        attestation[actions/attest-build-provenance]
        upload_release[AButler/upload-release-assets]
    end
    
    triggers --> linux_job
    triggers --> windows_msb
    triggers --> windows_cmake
    triggers --> windows_clang
    triggers --> macos_job
    triggers --> code_checks
    
    linux_job --> debug_sanitizers
    linux_job --> no_mnemonic
    linux_job --> release
    cmake_preset --> make_build
    make_build --> python_test
    
    windows_msb --> msbuild_cmd
    windows_cmake --> ninja_build
    windows_clang --> ninja_build
    
    macos_job --> macos_cmake
    macos_cmake --> macos_test
    
    code_checks --> cppcheck
    cppcheck --> static_analysis
    
    release --> package_creation
    package_creation --> deb_packages
    msbuild_cmd --> zip_binaries
    package_creation --> attestation
    deb_packages --> upload_release
    zip_binaries --> upload_release
    
    style linux_job fill:#e1f5fe
    style windows_msb fill:#f3e5f5
    style code_checks fill:#fff3e0
    style package_creation fill:#e8f5e8
```

**CI/CD Pipeline Execution Flow and Job Dependencies**

Sources: [.github/workflows/ci.yml:22-86](), [.github/workflows/ci.yml:87-141](), [.github/workflows/ci.yml:180-197](), [.github/workflows/ci.yml:199-213]()

### Platform Support Matrix

The CI system validates builds across multiple platforms and toolchains:

| Platform | Toolchain | Architectures | Test Execution |
|----------|-----------|---------------|----------------|
| Ubuntu Latest | GCC/Clang | x64 | `python3 tests/main.py` |
| Windows Latest | MSVC 2022 | Win32, x64 | `python3 tests\main.py` |
| Windows Latest | CMake + Ninja | x64 | Build only |
| Windows Latest | Clang | x64 | Build libraries only |
| macOS Latest | Clang | x64 | `python3 tests/main.py` |

Sources: [.github/workflows/ci.yml:25](), [.github/workflows/ci.yml:89](), [.github/workflows/ci.yml:142](), [.github/workflows/ci.yml:161](), [.github/workflows/ci.yml:182]()

## Build Process and Code Generation

The build system incorporates a code generation phase that produces instruction lookup tables from specification files.

### Code Generation Integration

```mermaid
graph LR
    subgraph "Code Generation Phase"
        dat_files[isagenerator/*.dat]
        generate_script[generate_tables.py]
        generated_headers[bddisasm/include/bdx86_*.h]
    end
    
    subgraph "Library Compilation"
        bdd_sources[bddisasm/*.c]
        bdd_headers[bddisasm/include/*.h]
        bdd_target[libbddisasm.a]
    end
    
    subgraph "Tool Compilation"
        tool_sources[disasmtool/*.c]
        tool_target[disasmtool]
    end
    
    subgraph "Python Integration"
        python_interp[Python3::Interpreter]
        custom_target[isagenerator_x86]
    end
    
    dat_files --> generate_script
    python_interp --> generate_script
    generate_script --> custom_target
    custom_target --> generated_headers
    
    generated_headers --> bdd_headers
    bdd_sources --> bdd_target
    bdd_headers --> bdd_target
    
    bdd_target --> tool_sources
    tool_sources --> tool_target
    
    style generate_script fill:#fff3e0
    style bdd_target fill:#e1f5fe
    style tool_target fill:#e8f5e8
```

**Code Generation and Compilation Dependencies**

Sources: [isagenerator/CMakeLists.txt:9-14](), [CMakeLists.txt:258-260](), [CMakeLists.txt:124-145]()

## Development Workflow

### Local Development Setup

Developers can use several build configurations depending on their needs:

1. **Debug Build with Sanitizers**
   ```bash
   cmake --preset debug-sanitizers -DCMAKE_INSTALL_PREFIX=/usr
   cd build/debug-sanitizers && make -j$(nproc)
   ```

2. **Release Build**
   ```bash
   cmake --preset release -DCMAKE_INSTALL_PREFIX=/usr
   cd build/release && make -j$(nproc)
   ```

3. **Minimal Build (No Mnemonics)**
   ```bash
   cmake --preset no-mnemonic -DCMAKE_INSTALL_PREFIX=/usr
   cd build/no-mnemonic && make -j$(nproc)
   ```

Sources: [.github/workflows/ci.yml:39-45]()

### Testing Integration

The build system integrates with the Python test framework:

- **bddisasm tests**: `python3 tests/main.py --disasm ./build/release/disasmtool/disasmtool --conf bddisasm_test/conf-x86.json`
- **bdshemu tests**: `python3 tests/main.py --disasm ./build/release/disasmtool/disasmtool --conf bdshemu_test/conf-x86.json`

Sources: [.github/workflows/ci.yml:46-51](), [disasmtool/CMakeLists.txt:28-35]()

## Package Distribution

### Installation and Packaging

The build system supports multiple distribution formats:

1. **System Installation**
   - Libraries: `${CMAKE_INSTALL_LIBDIR}` 
   - Headers: `${BDDISASM_INSTALL_INCLUDE_DIR}`
   - CMake config: `${CMAKE_INSTALL_LIBDIR}/cmake/bddisasm`
   - pkg-config: `${CMAKE_INSTALL_LIBDIR}/pkgconfig`

2. **Package Generation**
   - Linux: Debian packages (`.deb`)
   - Windows: ZIP archives with binaries
   - Cross-platform: CMake export targets

Sources: [CMakeLists.txt:281-324](), [CMakeLists.txt:325-341](), [.github/workflows/ci.yml:66-85](), [.github/workflows/ci.yml:117-140]()

The `bddisasm.pc.in` template provides pkg-config integration for downstream projects, while `bddisasmConfig.cmake` enables CMake `find_package()` support.

Sources: [bddisasm.pc.in:1-20](), [bddisasmConfig.cmake:1-2]()

---

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bddisasm/bddisasm.vcxproj](bddisasm/bddisasm.vcxproj)
- [bddisasm/bddisasm.vcxproj.filters](bddisasm/bddisasm.vcxproj.filters)
- [bdshemu/Makefile](bdshemu/Makefile)
- [bdshemu/bdshemu.vcxproj](bdshemu/bdshemu.vcxproj)
- [bdshemu/bdshemu.vcxproj.filters](bdshemu/bdshemu.vcxproj.filters)
- [disasmtool/CMakeLists.txt](disasmtool/CMakeLists.txt)
- [isagenerator/CMakeLists.txt](isagenerator/CMakeLists.txt)

</details>



This document covers the build configuration system for bddisasm, including CMake options, platform support, compiler configurations, and build variants. For information about the CI/CD pipeline that orchestrates these builds, see [CI/CD Pipeline](#5.2).

## Build System Architecture

The bddisasm project supports multiple build systems to accommodate different development environments and integration scenarios. The primary build system is CMake, with additional support for Visual Studio projects and traditional Makefiles.

```mermaid
graph TB
    subgraph "Primary Build System"
        cmake_root["CMakeLists.txt<br/>Root Configuration"]
        cmake_disasm["disasmtool/CMakeLists.txt<br/>CLI Tool"]
        cmake_isagen["isagenerator/CMakeLists.txt<br/>Table Generator"]
    end
    
    subgraph "Windows Build System"
        vcxproj_bddisasm["bddisasm/bddisasm.vcxproj<br/>Core Library"]
        vcxproj_bdshemu["bdshemu/bdshemu.vcxproj<br/>Emulator Library"]
    end
    
    subgraph "Legacy Build System"
        makefile_bdshemu["bdshemu/Makefile<br/>Traditional Make"]
    end
    
    subgraph "Build Targets"
        lib_bddisasm["libbddisasm.a/.lib<br/>Static Library"]
        lib_bdshemu["libbdshemu.a/.lib<br/>Static Library"]
        exe_disasmtool["disasmtool<br/>Executable"]
        generated_tables["Generated Tables<br/>Header Files"]
    end
    
    cmake_root --> lib_bddisasm
    cmake_root --> lib_bdshemu
    cmake_disasm --> exe_disasmtool
    cmake_isagen --> generated_tables
    
    vcxproj_bddisasm --> lib_bddisasm
    vcxproj_bdshemu --> lib_bdshemu
    makefile_bdshemu --> lib_bdshemu
    
    lib_bddisasm --> lib_bdshemu
    lib_bddisasm --> exe_disasmtool
    lib_bdshemu --> exe_disasmtool
```

Sources: [CMakeLists.txt:1-341](), [disasmtool/CMakeLists.txt:1-111](), [isagenerator/CMakeLists.txt:1-15](), [bddisasm/bddisasm.vcxproj:1-699](), [bdshemu/bdshemu.vcxproj:1-657](), [bdshemu/Makefile:1-124]()

## CMake Configuration Options

The build behavior is controlled through CMake options defined in the root configuration. These options determine which components are built and how they are configured.

| Option | Default | Description |
|--------|---------|-------------|
| `BDD_INCLUDE_TOOL` | ON | Include the `disasmtool` executable |
| `BDD_INCLUDE_ISAGENERATOR_X86` | ON | Include x86 instruction table generator |
| `BDD_INCLUDE_TESTS` | OFF | Include decoder and emulator tests |
| `BDD_INCLUDE_FUZZERS` | OFF | Include the `bdshemu_fuzzer` |
| `BDD_USE_EXTERNAL_VSNPRINTF` | OFF | Expect external `nd_vsnprintf_s` implementation |
| `BDD_USE_EXTERNAL_MEMSET` | OFF | Expect external `nd_memset` implementation |
| `BDD_NO_MNEMONIC` | OFF | Exclude mnemonics (sets `BDDISASM_NO_FORMAT`) |
| `BDD_ASAN` | OFF | Build with AddressSanitizer |
| `BDD_UBSAN` | OFF | Build with UndefinedBehaviorSanitizer |
| `BDD_LTO` | OFF | Enable Link-Time Optimization |

```mermaid
graph TD
    subgraph "Configuration Options"
        opt_tool["BDD_INCLUDE_TOOL"]
        opt_isagen["BDD_INCLUDE_ISAGENERATOR_X86"]
        opt_tests["BDD_INCLUDE_TESTS"]
        opt_fuzzers["BDD_INCLUDE_FUZZERS"]
        opt_mnemonic["BDD_NO_MNEMONIC"]
        opt_asan["BDD_ASAN"]
        opt_ubsan["BDD_UBSAN"]
        opt_lto["BDD_LTO"]
    end
    
    subgraph "Build Targets"
        target_disasmtool["add_subdirectory(disasmtool)"]
        target_isagen["add_subdirectory(isagenerator)"]
        target_fuzzers["add_subdirectory(bdshemu_fuzz)"]
        target_tests["test target"]
    end
    
    subgraph "Compiler Definitions"
        def_no_mnemonic["BDDISASM_NO_MNEMONIC<br/>BDDISASM_NO_FORMAT"]
        def_vsnprintf["BDDISASM_HAS_VSNPRINTF"]
        def_memset["BDDISASM_HAS_MEMSET"]
    end
    
    subgraph "Compiler Flags"
        flags_asan["-fsanitize=address"]
        flags_ubsan["-fsanitize=undefined"]
        flags_lto["INTERPROCEDURAL_OPTIMIZATION"]
    end
    
    opt_tool --> target_disasmtool
    opt_isagen --> target_isagen
    opt_fuzzers --> target_fuzzers
    opt_tests --> target_tests
    
    opt_mnemonic --> def_no_mnemonic
    opt_asan --> flags_asan
    opt_ubsan --> flags_ubsan
    opt_lto --> flags_lto
```

Sources: [CMakeLists.txt:3-12](), [CMakeLists.txt:147-170](), [CMakeLists.txt:190-202](), [CMakeLists.txt:243-250](), [CMakeLists.txt:252-264]()

## Platform and Architecture Support

The build system supports multiple platforms and architectures through both CMake and Visual Studio project configurations.

### CMake Platform Support

The CMake configuration detects the platform and applies appropriate compiler settings:

```mermaid
graph LR
    subgraph "Compiler Detection"
        msvc["MSVC or MSVC Frontend"]
        gcc_clang["GCC/Clang"]
    end
    
    subgraph "MSVC Configuration"
        msvc_flags["/W4 /WX<br/>Warning Level 4<br/>Treat Warnings as Errors"]
    end
    
    subgraph "GCC/Clang Configuration"
        common_flags["-Wall -Wextra -Wshadow<br/>-fstack-protector-strong<br/>-fno-strict-aliasing"]
        fortify_flags["-D_FORTIFY_SOURCE=2<br/>Release builds only"]
        debug_flags["-fno-omit-frame-pointer<br/>-g3 -gdwarf-4<br/>-march=native"]
    end
    
    msvc --> msvc_flags
    gcc_clang --> common_flags
    gcc_clang --> fortify_flags
    gcc_clang --> debug_flags
```

### Visual Studio Platform Matrix

The Visual Studio projects support an extensive platform and configuration matrix:

| Platform | Architectures | Build Types |
|----------|---------------|-------------|
| Windows Desktop | Win32, x64, ARM64 | Debug, Release |
| Windows Kernel | Win32, x64, ARM64 | DebugKernel, ReleaseKernel |

Sources: [CMakeLists.txt:44-94](), [bddisasm/bddisasm.vcxproj:3-51](), [bdshemu/bdshemu.vcxproj:3-51]()

## Build Configuration Types

### Debug Configuration

Debug builds prioritize debugging information and runtime checks:

- Optimization disabled (`-O0` or `/Od`)
- Debug symbols enabled (`-g3 -gdwarf-4` or `/Zi`)
- Runtime checks enabled
- `_DEBUG` and `DEBUG` preprocessor definitions

### Release Configuration

Release builds prioritize performance and size:

- Optimization enabled (`-Ofast` or `/O2`)
- Runtime checks disabled
- `NDEBUG` preprocessor definition
- Function-level linking enabled
- Default build type when none specified

### Kernel Mode Configuration (Windows)

Special configurations for Windows kernel mode drivers:

- Kernel mode compiler flags (`/kernel`)
- Restricted runtime library usage
- Special preprocessor definitions
- Native subsystem targeting

```mermaid
graph TB
    subgraph "Build Type Selection"
        cmake_build_type["CMAKE_BUILD_TYPE"]
        vs_configuration["Visual Studio Configuration"]
    end
    
    subgraph "Debug Builds"
        debug_flags["Optimization: Disabled<br/>Debug Info: Full<br/>Checks: Enabled"]
        debug_defs["_DEBUG<br/>DEBUG"]
    end
    
    subgraph "Release Builds"
        release_flags["Optimization: MaxSpeed<br/>Debug Info: PDB<br/>Checks: Disabled"]
        release_defs["NDEBUG<br/>_FORTIFY_SOURCE=2"]
    end
    
    subgraph "Kernel Builds"
        kernel_flags["/kernel<br/>Native Subsystem<br/>Restricted Runtime"]
        kernel_toolset["WindowsKernelModeDriver10.0"]
    end
    
    cmake_build_type --> debug_flags
    cmake_build_type --> release_flags
    vs_configuration --> debug_flags
    vs_configuration --> release_flags
    vs_configuration --> kernel_flags
    vs_configuration --> kernel_toolset
```

Sources: [CMakeLists.txt:34-41](), [bddisasm/bddisasm.vcxproj:60-152](), [bdshemu/Makefile:74-78]()

## Specialized Build Features

### Sanitizer Support

The build system supports multiple sanitizers for runtime error detection:

#### AddressSanitizer (ASan)
- Enabled via `BDD_ASAN=ON`
- Adds `-fsanitize=address` to compile and link flags
- Applied to all targets: `bddisasm`, `bdshemu`, `disasmtool`

#### UndefinedBehaviorSanitizer (UBSan)
- Enabled via `BDD_UBSAN=ON` 
- Adds `-fsanitize=undefined -fno-sanitize=alignment`
- Excludes alignment checks to avoid false positives

### Link-Time Optimization

LTO support provides whole-program optimization:

- Enabled via `BDD_LTO=ON`
- Uses `check_ipo_supported()` to verify compiler support
- Sets `INTERPROCEDURAL_OPTIMIZATION` property on targets

### External Integration Options

Options for integrating with external systems:

- `BDD_USE_EXTERNAL_VSNPRINTF`: Expects integrator to provide `nd_vsnprintf_s`
- `BDD_USE_EXTERNAL_MEMSET`: Expects integrator to provide `nd_memset`
- `BDD_NO_MNEMONIC`: Removes mnemonic formatting to reduce size

```mermaid
graph TB
    subgraph "Sanitizer Configuration"
        asan_option["BDD_ASAN=ON"]
        ubsan_option["BDD_UBSAN=ON"]
    end
    
    subgraph "Compiler Flags"
        asan_flags["-fsanitize=address<br/>Applied to compile and link"]
        ubsan_flags["-fsanitize=undefined<br/>-fno-sanitize=alignment"]
    end
    
    subgraph "LTO Configuration"
        lto_option["BDD_LTO=ON"]
        lto_check["check_ipo_supported()"]
        lto_property["INTERPROCEDURAL_OPTIMIZATION"]
    end
    
    subgraph "Size Optimization"
        no_mnemonic["BDD_NO_MNEMONIC=ON"]
        format_disabled["BDDISASM_NO_FORMAT<br/>BDDISASM_NO_MNEMONIC"]
    end
    
    asan_option --> asan_flags
    ubsan_option --> ubsan_flags
    lto_option --> lto_check --> lto_property
    no_mnemonic --> format_disabled
```

Sources: [CMakeLists.txt:190-202](), [CMakeLists.txt:243-250](), [CMakeLists.txt:167-170](), [disasmtool/CMakeLists.txt:90-110]()

## Version Management and Installation

### Version Extraction

The build system automatically extracts version information from the source:

- Reads version from [inc/bddisasm_version.h:1]()
- Parses `DISASM_VERSION_MAJOR`, `DISASM_VERSION_MINOR`, `DISASM_VERSION_REVISION`
- Uses extracted version for project configuration and packaging

### Installation Configuration

CMake provides comprehensive installation support:

- Libraries installed to `${CMAKE_INSTALL_LIBDIR}`
- Headers installed to `${CMAKE_INSTALL_INCLUDEDIR}/bddisasm`
- CMake config files installed to `${CMAKE_INSTALL_LIBDIR}/cmake/bddisasm`
- pkg-config files generated and installed
- Components: `bddisasm_Runtime`, `bddisasm_Development`

### Package Generation

CPack integration provides cross-platform packaging:

- **Linux**: DEB packages by default
- **Windows**: ZIP packages by default  
- Configurable via `CPACK_GENERATOR`
- Debian-specific metadata for DEB packages

Sources: [CMakeLists.txt:14-31](), [CMakeLists.txt:266-341]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/rust.yml](.github/workflows/rust.yml)
- [.gitignore](.gitignore)
- [bddisasm.pc.in](bddisasm.pc.in)
- [bddisasmConfig.cmake](bddisasmConfig.cmake)
- [bindings/rsbddisasm/README.md](bindings/rsbddisasm/README.md)
- [bindings/rsbddisasm/bddisasm-sys/LICENSE](bindings/rsbddisasm/bddisasm-sys/LICENSE)
- [bindings/rsbddisasm/bddisasm-sys/csrc/bddisasm_wrapper.h](bindings/rsbddisasm/bddisasm-sys/csrc/bddisasm_wrapper.h)
- [inc/bddisasm_types.h](inc/bddisasm_types.h)
- [inc/bdshemu_x86.h](inc/bdshemu_x86.h)

</details>



This document covers the automated Continuous Integration and Continuous Deployment (CI/CD) infrastructure for the bddisasm repository. The CI/CD system ensures code quality across multiple platforms and configurations, runs comprehensive test suites, and automates the release process for binaries and packages.

For information about build configuration and compilation options, see [Build Configuration](#5.1). For details about testing frameworks and quality assurance processes, see [Testing and Quality Assurance](#5.3).

## Overview

The bddisasm project uses GitHub Actions to provide comprehensive CI/CD coverage across multiple platforms, compilers, and build configurations. The pipeline validates code changes through automated builds, runs extensive test suites, performs static analysis, and generates release artifacts for distribution.

## Main CI/CD Pipeline

The primary CI/CD pipeline is defined in [.github/workflows/ci.yml:1-213]() and orchestrates builds across Windows, Linux, and macOS platforms with multiple build configurations and compiler toolchains.

### CI/CD Workflow Structure

```mermaid
graph TD
    subgraph "Trigger Events"
        push_master["Push to master"]
        pull_request["Pull Request"]
        release_event["Release Published"]
    end
    
    subgraph "Main CI Jobs"
        linux_job["Linux-build"]
        windows_msb["Windows-msbuild"]
        windows_cmake["Windows-cmake-build"]
        windows_clang["Windows-clang-build"]
        macos_job["Macos-build"]
        code_checks["Code-checks"]
    end
    
    subgraph "Build Matrix"
        debug_san["debug-sanitizers"]
        no_mnemonic["no-mnemonic"]
        release_config["release"]
    end
    
    subgraph "Platform Outputs"
        linux_deb["*.deb packages"]
        windows_zip["*-windows-release.zip"]
        test_results["Test Results"]
        static_libs["Static Libraries"]
    end
    
    push_master --> linux_job
    pull_request --> linux_job
    release_event --> linux_job
    
    push_master --> windows_msb
    pull_request --> windows_msb
    release_event --> windows_msb
    
    push_master --> code_checks
    pull_request --> code_checks
    
    linux_job --> debug_san
    linux_job --> no_mnemonic
    linux_job --> release_config
    
    release_config --> linux_deb
    windows_msb --> windows_zip
    linux_job --> test_results
    windows_msb --> test_results
```

**Sources:** [.github/workflows/ci.yml:1-86]()

### Platform Support Matrix

The CI/CD pipeline supports multiple platforms and build configurations:

| Platform | Job Name | Compiler | Build System | Architectures |
|----------|----------|----------|--------------|---------------|
| Ubuntu | `Linux-build` | GCC | CMake | x64 |
| Windows | `Windows-msbuild` | MSVC | MSBuild | Win32, x64 |
| Windows | `Windows-cmake-build` | MSVC | CMake | x64 |
| Windows | `Windows-clang-build` | Clang | CMake | x64 |
| macOS | `Macos-build` | Clang | CMake | x64 |

**Sources:** [.github/workflows/ci.yml:23-198]()

## Build Configurations and Testing

### Linux Build Matrix

The Linux build job uses a matrix strategy with three preset configurations:

```mermaid
graph LR
    subgraph "Linux Build Presets"
        debug["debug-sanitizers<br/>ASAN + UBSAN"]
        no_mnem["no-mnemonic<br/>Reduced Size"]
        release["release<br/>Optimized"]
    end
    
    subgraph "Build Steps"
        cmake_config["cmake --preset"]
        make_build["make -j$(nproc)"]
        test_bdd["Test bddisasm"]
        test_shemu["Test bdshemu"]
        install_step["sudo make install"]
        package_step["make package"]
    end
    
    debug --> cmake_config
    no_mnem --> cmake_config
    release --> cmake_config
    
    cmake_config --> make_build
    make_build --> test_bdd
    make_build --> test_shemu
    release --> install_step
    release --> package_step
```

**Sources:** [.github/workflows/ci.yml:27-85]()

The build presets are defined as:
- `debug-sanitizers`: Enables AddressSanitizer and UndefinedBehaviorSanitizer
- `no-mnemonic`: Builds without mnemonic strings to reduce binary size
- `release`: Production-optimized build configuration

### Test Execution

Testing is performed using the Python test framework that validates both disassembler and emulator functionality:

```yaml
# bddisasm testing
python3 ./tests/main.py --disasm ./build/${{ matrix.preset }}/disasmtool/disasmtool --conf ./bddisasm_test/conf-x86.json

# bdshemu testing  
python3 ./tests/main.py --disasm ./build/${{ matrix.preset }}/disasmtool/disasmtool --conf ./bdshemu_test/conf-x86.json
```

**Sources:** [.github/workflows/ci.yml:46-51]()

## Windows Build Workflows

### MSBuild Pipeline

The Windows MSBuild job builds both Win32 and x64 configurations:

```mermaid
graph TD
    subgraph "Windows MSBuild Flow"
        setup["Setup Environment<br/>Python + MSBuild + WinSDK"]
        build_x64["MSBuild x64 Release<br/>bddisasm.sln"]
        build_win32["MSBuild Win32 Release<br/>bddisasm.sln"]
        test_steps["Run Test Suite<br/>Win32 + x64"]
        package_zip["Create ZIP Archives<br/>*-windows-release.zip"]
    end
    
    setup --> build_x64
    setup --> build_win32
    build_x64 --> test_steps
    build_win32 --> test_steps
    test_steps --> package_zip
```

**Sources:** [.github/workflows/ci.yml:87-140]()

### Alternative Build Systems

Additional Windows jobs validate compatibility with different build systems:

- **Windows-cmake-build**: Uses CMake with Ninja generator and MSVC compiler [.github/workflows/ci.yml:142-159]()
- **Windows-clang-build**: Uses CMake with Ninja generator and Clang compiler [.github/workflows/ci.yml:161-178]()

## Static Analysis and Code Quality

### Code Quality Checks

The `Code-checks` job runs static analysis using `cppcheck`:

```bash
cppcheck --error-exitcode=1 --language=c \
  --enable=all --suppress=missingIncludeSystem --suppress=unusedStructMember \
  --suppress=unusedFunction --suppress=objectIndex \
  -I inc/ -I bddisasm/include bddisasm/ bdshemu/
```

**Sources:** [.github/workflows/ci.yml:199-213]()

## Release Process and Artifact Distribution

### Release Automation

When a GitHub release is published, the CI/CD pipeline automatically generates and uploads distribution artifacts:

```mermaid
graph TD
    subgraph "Release Trigger"
        release_pub["GitHub Release Published"]
    end
    
    subgraph "Linux Release Artifacts"
        deb_package["Debian Packages<br/>*.deb"]
        attestation_linux["Build Provenance<br/>Attestation"]
    end
    
    subgraph "Windows Release Artifacts"  
        win_zip["Windows Binaries<br/>x64-windows-release.zip<br/>x86-windows-release.zip"]
        attestation_win["Build Provenance<br/>Attestation"]
    end
    
    subgraph "Upload Process"
        github_upload["GitHub Release<br/>Asset Upload"]
    end
    
    release_pub --> deb_package
    release_pub --> win_zip
    deb_package --> attestation_linux
    win_zip --> attestation_win
    attestation_linux --> github_upload
    attestation_win --> github_upload
```

**Sources:** [.github/workflows/ci.yml:66-85](), [.github/workflows/ci.yml:117-140]()

### Build Provenance

The pipeline uses GitHub's attestation system to provide cryptographic proof of artifact authenticity:

- **Linux**: Attests `disasmtool`, static libraries (`.a`), and Debian packages (`.deb`)
- **Windows**: Attests all release binaries and ZIP archives

**Sources:** [.github/workflows/ci.yml:72-79](), [.github/workflows/ci.yml:128-134]()

## Rust CI Pipeline

### Rust-Specific Workflow

The Rust bindings have a dedicated CI pipeline defined in [.github/workflows/rust.yml:1-41]():

```mermaid
graph LR
    subgraph "Rust CI Matrix"
        ubuntu_rust["ubuntu-latest"]
        windows_rust["windows-latest"] 
        macos_rust["macos-latest"]
    end
    
    subgraph "Rust Build Steps"
        debug_build["cargo build --verbose"]
        release_build["cargo build --release"]
        test_run["cargo test --verbose"]
        clippy_check["cargo clippy"]
        format_check["cargo fmt --check"]
    end
    
    ubuntu_rust --> debug_build
    windows_rust --> debug_build
    macos_rust --> debug_build
    
    debug_build --> release_build
    release_build --> test_run
    test_run --> clippy_check
    clippy_check --> format_check
```

**Sources:** [.github/workflows/rust.yml:12-40]()

### Windows-Specific Rust Setup

The Windows Rust build requires special handling for LLVM/Clang dependencies:

```yaml
- name: Set LIBCLANG_PATH
  run: echo "LIBCLANG_PATH=$((gcm clang).source -replace "clang.exe")" >> $env:GITHUB_ENV
  if: matrix.os == 'windows-latest'
```

**Sources:** [.github/workflows/rust.yml:24-26]()

## Path Filtering and Efficiency

### Selective Triggering

Both CI workflows use path filtering to avoid unnecessary builds:

```yaml
paths-ignore:
  - '*.md'
  - 'docs/**'
  - 'isagenerator/**'
  - 'LICENSE'
```

This ensures that documentation changes and instruction generator modifications don't trigger full CI runs for the C/C++ codebase.

**Sources:** [.github/workflows/ci.yml:6-17]()

**Sources:** [.github/workflows/ci.yml:1-213](), [.github/workflows/rust.yml:1-41]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bdshemu_fuzz/CMakeLists.txt](bdshemu_fuzz/CMakeLists.txt)
- [bdshemu_fuzz/bdshemu_fuzzer.c](bdshemu_fuzz/bdshemu_fuzzer.c)
- [tests/core/core.py](tests/core/core.py)
- [tests/core/diff.py](tests/core/diff.py)
- [tests/core/objects.py](tests/core/objects.py)
- [tests/core/output.py](tests/core/output.py)

</details>



This document covers the testing infrastructure and quality assurance processes for the bddisasm repository. The system includes a comprehensive Python-based test framework for validating disassembly and emulation outputs, as well as dedicated fuzzing infrastructure for security testing of the shellcode emulator.

For information about the CI/CD pipeline and automated build processes, see [CI/CD Pipeline](#5.2). For details about the build system configuration, see [Build Configuration](#5.1).

## Test Framework Architecture

The bddisasm testing system consists of two primary components: a Python-based regression test suite and a dedicated fuzzer for the bdshemu emulation engine. The test framework validates both disassembly accuracy and emulation correctness through automated comparison of expected versus actual outputs.

```mermaid
graph TB
    subgraph "Test Framework Components"
        core_py["core.Core"]
        test_config["JSON Test<br/>Configuration"]
        disasmtool["disasmtool<br/>CLI Process"]
    end
    
    subgraph "Test Data Processing"
        objects_py["objects.DecodeShemuParser<br/>objects.DecodeInstrux<br/>objects.ShemuResult"]
        output_py["output.OutputDecode<br/>output.OutputShemu"]
        diff_py["diff.Diff.diffobj"]
    end
    
    subgraph "Fuzzing Infrastructure" 
        bdshemu_fuzzer["bdshemu_fuzzer.c<br/>run_shemu"]
        afl_mode["AFL Persistent Mode<br/>__AFL_FUZZ_TESTCASE_BUF"]
        libfuzzer_mode["LibFuzzer Mode<br/>LLVMFuzzerTestOneInput"]
    end
    
    subgraph "Target Libraries"
        bddisasm_lib["bddisasm<br/>NdDecodeInstruction"]
        bdshemu_lib["bdshemu<br/>ShemuEmulate"]
    end
    
    test_config --> core_py
    core_py --> disasmtool
    disasmtool --> objects_py
    objects_py --> output_py
    output_py --> diff_py
    
    bdshemu_fuzzer --> afl_mode
    bdshemu_fuzzer --> libfuzzer_mode
    
    disasmtool --> bddisasm_lib
    disasmtool --> bdshemu_lib
    bdshemu_fuzzer --> bdshemu_lib
```

**Test Framework Data Flow**

The testing system processes test configurations through a structured pipeline that validates both disassembly and emulation functionality against known-good reference outputs.

Sources: [tests/core/core.py:21-191](), [bdshemu_fuzz/bdshemu_fuzzer.c:67-129]()

## Python Test Suite Components

The Python test framework provides comprehensive validation of disassembly and emulation outputs through structured parsing and comparison of results.

```mermaid
graph TB
    subgraph "Core.process Pipeline"
        json_config["JSON Configuration<br/>f_conf"]
        core_run["Core.run<br/>elem, d_path"]
        generate_run["Generate.run<br/>disasmtool execution"]
        subprocess_call["util.rsubprocess<br/>command execution"]
    end
    
    subgraph "Output Processing Chain"
        raw_output["Raw stdout<br/>from disasmtool"]
        output_decode["OutputDecode<br/>rd method"]
        output_shemu["OutputShemu<br/>rd + rdem methods"]
        decode_instrux["DecodeInstrux<br/>process method"]
        shemu_instrux["ShemuInstrux<br/>process method"]
        shemu_result["ShemuResult<br/>process method"]
    end
    
    subgraph "Validation Components"
        diff_obj["Diff.diffobj<br/>comparison engine"]
        uniq_dict["UniqDict<br/>key uniqueness"]
        summary_obj["Summary<br/>passed/failed tracking"]
        report_obj["Report<br/>failure documentation"]
    end
    
    json_config --> core_run
    core_run --> generate_run
    generate_run --> subprocess_call
    subprocess_call --> raw_output
    
    raw_output --> output_decode
    raw_output --> output_shemu
    output_decode --> decode_instrux
    output_shemu --> shemu_instrux
    output_shemu --> shemu_result
    
    decode_instrux --> diff_obj
    shemu_instrux --> diff_obj
    shemu_result --> diff_obj
    diff_obj --> summary_obj
    diff_obj --> report_obj
    
    decode_instrux --> uniq_dict
    shemu_instrux --> uniq_dict
    shemu_result --> uniq_dict
```

**Python Test Suite Architecture**

Sources: [tests/core/core.py:82-174](), [tests/core/output.py:22-139](), [tests/core/objects.py:19-247]()

### Test Data Structures

The test framework uses specialized parser classes to convert raw disassembler and emulator output into structured dictionaries for comparison:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `DecodeShemuParser` | Base parser with line reading capabilities | `rdline()`, `rdnline()` |
| `DecodeInstrux` | Parses disassembly output into instruction data | `process()` |
| `ShemuInstrux` | Parses emulation register and instruction data | `process()` |
| `ShemuResult` | Parses emulation termination status and flags | `process()` |
| `UniqDict` | Dictionary ensuring key uniqueness | `__setitem__()` |

Sources: [tests/core/objects.py:11-247]()

### Output Format Processing

The framework handles two distinct output formats from the `disasmtool` command:

**Decode Output Processing** - `OutputDecode.rd()` parses instruction disassembly results:
- Identifies instruction lines via regex pattern `^[0-9A-F]{16}`
- Extracts RIP, instruction bytes, and assembly text
- Processes operand information and instruction attributes

**Shemu Output Processing** - `OutputShemu.rd()` and `OutputShemu.rdem()` parse emulation results:
- Separates instruction traces from final emulation status
- Extracts register states and flag information
- Processes emulation termination conditions and detected patterns

Sources: [tests/core/output.py:28-139]()

## Fuzzing Infrastructure

The bdshemu fuzzer provides security testing through both AFL and LibFuzzer integration, targeting the shellcode emulation engine with randomized input.

```mermaid
graph TB
    subgraph "Fuzzer Entry Points"
        afl_main["main()<br/>AFL Mode"]
        libfuzzer_entry["LLVMFuzzerTestOneInput<br/>LibFuzzer Mode"]
        file_main["main(argc, argv)<br/>File Mode"]
    end
    
    subgraph "Core Fuzzing Logic"
        run_shemu["run_shemu<br/>(Data, Size)"]
        ctx_setup["SHEMU_CONTEXT<br/>initialization"]
        memory_alloc["Stack/Intbuf<br/>allocation"]
        register_init["X86 Register<br/>initialization"]
    end
    
    subgraph "Emulation Target"
        shemu_emulate["ShemuEmulate<br/>(&ctx)"]
        access_shellcode["access_shellcode<br/>callback"]
        shemu_log["ShemuLog<br/>callback"]
    end
    
    subgraph "Build Configuration"
        cmake_flags["BDD_FUZZ_WITH_LOGS<br/>BDD_FUZZ_DIRECT_MAP"]
        compiler_detection["CMAKE_C_COMPILER_ID<br/>AFL vs LibFuzzer"]
        sanitizer_flags["-fsanitize=fuzzer<br/>compilation"]
    end
    
    afl_main --> run_shemu
    libfuzzer_entry --> run_shemu
    file_main --> run_shemu
    
    run_shemu --> ctx_setup
    ctx_setup --> memory_alloc
    ctx_setup --> register_init
    
    run_shemu --> shemu_emulate
    shemu_emulate --> access_shellcode
    shemu_emulate --> shemu_log
    
    cmake_flags --> compiler_detection
    compiler_detection --> sanitizer_flags
```

**Fuzzing Infrastructure Components**

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:134-215](), [bdshemu_fuzz/CMakeLists.txt:1-41]()

### Fuzzer Configuration Options

The fuzzer supports multiple operational modes and configuration options:

| Option | Purpose | Implementation |
|--------|---------|----------------|
| `FUZZ_X86` / `FUZZ_X64` | Target architecture selection | Sets `DEF_CODE` to `ND_CODE_32` or `ND_CODE_64` |
| `ENABLE_LOGGING` | Debug output control | Enables `LOG()` macro output |
| `DIRECT_MAP` | Memory mapping mode | Sets `SHEMU_OPT_DIRECT_MAPPED_SHELL` |
| `DEFAULT_OPTIONS` | Emulation features | `SHEMU_OPT_TRACE_EMULATION \| SHEMU_OPT_SUPPORT_AES \| SHEMU_OPT_SUPPORT_APX` |

The fuzzer initializes a complete x86/x64 execution context with:
- Stack at `0x100000` (8KB allocation)
- Shellcode at `0x200000` 
- Internal buffer for instruction processing
- Full register state initialization including segment registers

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:28-123]()

### Fuzzing Integration Modes

The fuzzer supports three operational modes determined at compile time:

**AFL Persistent Mode** - Uses `__AFL_FUZZ_TESTCASE_BUF` for high-performance fuzzing:
```c
while (__AFL_LOOP(UINT_MAX)) {
    size_t size = __AFL_FUZZ_TESTCASE_LEN;
    run_shemu(buffer, size);
}
```

**LibFuzzer Mode** - Integrates with LLVM's libFuzzer through `LLVMFuzzerTestOneInput()`:
- Creates isolated buffer copy for each test case
- Handles memory management per iteration
- Integrates with sanitizer infrastructure

**File Mode** - Standalone execution for debugging and manual testing

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:134-215]()

## Quality Assurance Workflow

The testing infrastructure integrates with the broader development workflow to ensure code quality through automated validation and comprehensive coverage.

```mermaid
graph TB
    subgraph "Test Execution Flow"
        test_discovery["JSON Configuration<br/>Loading"]
        test_execution["Core.process<br/>Iteration"]
        result_generation["Generate.run<br/>disasmtool execution"]
        output_comparison["Diff.diffobj<br/>Validation"]
    end
    
    subgraph "Result Processing"
        summary_tracking["Summary.total<br/>Summary.run<br/>Summary.passed<br/>Summary.failed"]
        report_generation["Report.rwrite<br/>Failure documentation"]
        return_code["util.RETCODE_SUCCESS<br/>util.RETCODE_FAILURE"]
    end
    
    subgraph "Test Regeneration"
        regenerate_mode["Core.regenerate<br/>Reference update"]
        overwrite_flag["Generate.run<br/>overwrite=True"]
    end
    
    test_discovery --> test_execution
    test_execution --> result_generation
    result_generation --> output_comparison
    output_comparison --> summary_tracking
    output_comparison --> report_generation
    summary_tracking --> return_code
    
    test_discovery --> regenerate_mode
    regenerate_mode --> overwrite_flag
```

**Quality Assurance Process Flow**

The QA workflow provides both validation and maintenance capabilities through automated comparison and reference generation modes.

Sources: [tests/core/core.py:35-191](), [tests/core/summary.py](), [tests/core/report.py]()

### Test Result Validation

The validation process compares actual outputs against expected results using structured dictionary comparison:

1. **Raw Text Comparison** - Direct string comparison of unprocessed output
2. **Structured Object Comparison** - Dictionary-based validation through `Diff.diffobj()`
3. **Bidirectional Verification** - Tests both `actual vs expected` and `expected vs actual`
4. **Failure Documentation** - Detailed reporting through `Report.rwrite()` for failed cases

The system tracks test statistics through `Summary` object methods and returns appropriate exit codes for integration with CI/CD systems.

Sources: [tests/core/core.py:148-174](), [tests/core/diff.py:31-47]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bdshemu_fuzz/CMakeLists.txt](bdshemu_fuzz/CMakeLists.txt)
- [bdshemu_fuzz/bdshemu_fuzzer.c](bdshemu_fuzz/bdshemu_fuzzer.c)
- [isagenerator/instructions/cpuid.dat](isagenerator/instructions/cpuid.dat)

</details>



This section covers advanced features and specialized components designed for power users, security researchers, and developers working on malware analysis or low-level system programming. These topics include the fuzzing infrastructure for security testing, deep instruction set architecture (ISA) definitions, and advanced configuration options.

For basic usage of the core libraries, see [Core Libraries](#2). For development and build information, see [Build System and Development](#5).

## Fuzzing Infrastructure

The bddisasm project includes a comprehensive fuzzing infrastructure built around the `bdshemu_fuzzer` tool, designed to discover potential vulnerabilities and edge cases in the shellcode emulation engine through automated testing with both AFL and libFuzzer frameworks.

### Fuzzer Architecture

The fuzzing system operates by feeding randomized or mutated shellcode to the `bdshemu` emulator and monitoring for crashes, hangs, or unexpected behavior:

```mermaid
graph TB
    subgraph "Fuzzing Frameworks"
        afl["AFL/AFL++<br/>American Fuzzy Lop"]
        libfuzzer["libFuzzer<br/>LLVM Framework"]
    end
    
    subgraph "bdshemu_fuzzer"
        main_afl["__AFL_LOOP()<br/>AFL Integration"]
        main_libfuzz["LLVMFuzzerTestOneInput()<br/>libFuzzer Integration"]
        run_shemu["run_shemu()<br/>Core Fuzzing Logic"]
    end
    
    subgraph "Emulation Environment"
        shemu_context["SHEMU_CONTEXT<br/>Execution State"]
        stack_mem["Stack Memory<br/>0x2000 bytes"]
        intbuf["Internal Buffer<br/>Size + 0x2000"]
        shellcode["Shellcode Buffer<br/>Test Input"]
    end
    
    subgraph "bdshemu Core"
        shemu_emulate["ShemuEmulate()<br/>Emulation Engine"]
        access_shellcode["access_shellcode()<br/>Memory Handler"]
    end
    
    afl --> main_afl
    libfuzzer --> main_libfuzz
    main_afl --> run_shemu
    main_libfuzz --> run_shemu
    
    run_shemu --> shemu_context
    run_shemu --> stack_mem
    run_shemu --> intbuf
    run_shemu --> shellcode
    
    shemu_context --> shemu_emulate
    shemu_emulate --> access_shellcode
    access_shellcode --> shellcode
```

The fuzzer supports both x86 and x64 architectures through compile-time configuration, creating separate executables `shfuzzx86` and `shfuzzx64`.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:1-216](), [bdshemu_fuzz/CMakeLists.txt:1-41]()

### Emulation Context Setup

The fuzzer creates a complete x86 execution environment for shellcode testing:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `ShellcodeBase` | `0x200000` | Base address for injected code |
| `StackBase` | `0x100000` | Stack segment base |
| `StackSize` | `0x2000` | 8KB stack allocation |
| `RegRsp` | `0x101000` | Initial stack pointer |
| `RegFlags` | `NDR_RFLAG_IF \| 2` | Interrupt flag enabled |
| `MaxInstructionsCount` | `4096` | Execution limit |

The emulation environment includes realistic segment setup with selectors and bases, particularly for `FS` and `GS` segments pointing to `0x7FFF0000` to simulate typical Windows Thread Information Block (TIB) structures.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:97-122]()

### Fuzzer Configuration Options

The build system provides several configuration options for fuzzing:

```mermaid
graph LR
    subgraph "Build Options"
        logs["BDD_FUZZ_WITH_LOGS<br/>Enable fuzzer logging"]
        direct["BDD_FUZZ_DIRECT_MAP<br/>Direct shellcode mapping"]
    end
    
    subgraph "Compiler Detection"
        clang["Clang Compiler<br/>libFuzzer support"]
        afl_gcc["AFL-wrapped GCC<br/>AFL support"]
    end
    
    subgraph "Fuzzing Modes"
        libfuzz_mode["libFuzzer Mode<br/>-fsanitize=fuzzer"]
        afl_mode["AFL Mode<br/>__AFL_LOOP()"]
        standalone["Standalone Mode<br/>File input"]
    end
    
    logs --> libfuzz_mode
    logs --> afl_mode
    direct --> libfuzz_mode
    direct --> afl_mode
    
    clang --> libfuzz_mode
    afl_gcc --> afl_mode
```

The `ENABLE_LOGGING` macro controls verbose output during fuzzing, while `DIRECT_MAP` enables the `SHEMU_OPT_DIRECT_MAPPED_SHELL` option for alternative memory access patterns.

Sources: [bdshemu_fuzz/CMakeLists.txt:3-4](), [bdshemu_fuzz/CMakeLists.txt:16-24]()

### Default Emulation Options

The fuzzer operates with the following default `SHEMU_OPTIONS`:

```
SHEMU_OPT_TRACE_EMULATION  |
SHEMU_OPT_SUPPORT_AES      |
SHEMU_OPT_SUPPORT_APX
```

These options enable instruction tracing, AES instruction support, and Intel APX (Advanced Performance Extensions) support for comprehensive testing coverage.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:28-30]()

## Instruction Set Architecture

The bddisasm project includes a sophisticated ISA definition system that maps processor features to specific CPUID bits and generates instruction lookup tables. This system enables precise feature detection and instruction availability checking.

### CPUID Feature Detection System

The ISA system uses a comprehensive mapping of processor features to CPUID leaf/subleaf/register/bit combinations:

```mermaid
graph TB
    subgraph "CPUID Structure"
        leaf["CPUID Leaf<br/>EAX Input"]
        subleaf["CPUID Subleaf<br/>ECX Input"]
        register["Output Register<br/>EAX/EBX/ECX/EDX"]
        bit["Feature Bit<br/>0-31"]
    end
    
    subgraph "Feature Categories"
        basic["Basic Features<br/>Leaf 0x00000001"]
        extended["Extended Features<br/>Leaf 0x00000007"]
        xsave["XSAVE Features<br/>Leaf 0x0000000D"]
        amd["AMD Features<br/>Leaf 0x80000001"]
    end
    
    subgraph "ISA Extensions"
        sse["SSE/SSE2/SSE3/SSE4<br/>SIMD Instructions"]
        avx["AVX/AVX2/AVX512<br/>Vector Extensions"]
        security["Security Features<br/>CET/SGX/MPX"]
        crypto["Cryptographic<br/>AES/SHA/GFNI"]
    end
    
    leaf --> basic
    leaf --> extended
    leaf --> xsave
    leaf --> amd
    
    basic --> sse
    extended --> avx
    extended --> security
    extended --> crypto
    
    subleaf --> extended
    register --> bit
```

The system defines over 150 processor features, each mapped to specific CPUID locations for runtime detection.

Sources: [isagenerator/instructions/cpuid.dat:1-160]()

### Core ISA Feature Mappings

Key processor feature categories and their CPUID mappings:

| Feature Category | Example Features | CPUID Leaf | Register |
|------------------|------------------|------------|----------|
| Basic x86 | `FPU`, `MSR`, `CX8`, `CMOV` | `0x00000001` | `EDX` |
| SIMD Extensions | `SSE`, `SSE2`, `SSE3`, `SSE4` | `0x00000001` | `ECX/EDX` |
| Advanced Vector | `AVX`, `AVX2`, `AVX512F` | `0x00000007` | `EBX` |
| Security Features | `CET_SS`, `CET_IBT`, `SGX` | `0x00000007` | `ECX/EDX` |
| AMD Extensions | `XOP`, `FMA4`, `TBM`, `3DNOW` | `0x80000001` | `ECX/EDX` |

### Modern Processor Extensions

Recent processor extensions supported by the ISA system:

```mermaid
graph LR
    subgraph "Intel Extensions"
        apx["APX_F<br/>Advanced Performance"]
        amx["AMX Family<br/>Advanced Matrix"]
        avx512fp16["AVX512FP16<br/>Half Precision"]
        fred["FRED<br/>Flexible Return"]
    end
    
    subgraph "Security Extensions"
        cet["CET<br/>Control Flow"]
        uintr["UINTR<br/>User Interrupts"]
        user_msr["USER_MSR<br/>User MSR Access"]
        kl["KL<br/>Key Locker"]
    end
    
    subgraph "Cryptographic"
        sha512["SHA512<br/>Hash Extensions"]
        sm3["SM3<br/>Chinese Standard"]
        sm4["SM4<br/>Chinese Cipher"]
        vaes["VAES<br/>Vector AES"]
    end
    
    subgraph "CPUID Leaf 0x07"
        subleaf0["Subleaf 0<br/>Primary Features"]
        subleaf1["Subleaf 1<br/>Extended Features"]
    end
    
    subleaf0 --> cet
    subleaf0 --> uintr
    subleaf0 --> amx
    subleaf1 --> apx
    subleaf1 --> fred
    subleaf1 --> sha512
    subleaf1 --> sm3
```

The feature detection system supports cutting-edge processor extensions including Intel's APX (Advanced Performance Extensions), AMX (Advanced Matrix Extensions), and Chinese cryptographic standards SM3/SM4.

Sources: [isagenerator/instructions/cpuid.dat:97-121](), [isagenerator/instructions/cpuid.dat:120-135]()

### ISA Extension Syntax

The CPUID feature definition format follows a structured syntax:

```
NAME : leaf, subleaf, register, bit
```

Where:
- `NAME`: ISA extension identifier matching instruction definitions
- `leaf`: CPUID EAX input value (hexadecimal)
- `subleaf`: CPUID ECX input value (`0xFFFFFFFF` if unused)
- `register`: Output register containing the feature bit (`EAX`/`EBX`/`ECX`/`EDX`)
- `bit`: Bit position (0-31) indicating feature presence

Example entries:
```
AVX512F     : 0x00000007, 0x00000000, EBX, 16
APX_F       : 0x00000007, 0x00000001, EDX, 21
RDRAND      : 0x00000001, 0xFFFFFFFF, ECX, 30
```

Sources: [isagenerator/instructions/cpuid.dat:7-12]()

## Advanced Emulation Configuration

The bdshemu emulator supports sophisticated configuration options for specialized use cases, particularly in malware analysis and security research contexts.

### Memory Access Modes

The emulator provides two primary memory access modes:

| Mode | Option Flag | Description |
|------|-------------|-------------|
| Callback Mode | Default | Uses `AccessShellcode` callback for memory operations |
| Direct Mapping | `SHEMU_OPT_DIRECT_MAPPED_SHELL` | Direct memory access to shellcode buffer |

The direct mapping mode bypasses callback overhead for performance-critical applications, while callback mode provides fine-grained control over memory access patterns.

### Emulation Limits and Safety

The fuzzer implements several safety mechanisms to prevent runaway emulation:

- **Instruction Limit**: Maximum 4096 instructions per emulation session
- **Memory Bounds**: Shellcode confined to allocated buffer with bounds checking
- **Stack Protection**: Dedicated stack space with overflow detection
- **Timeout Protection**: Implicit through instruction counting

These limits ensure that fuzzing operations complete within reasonable time bounds while providing comprehensive coverage of realistic shellcode execution patterns.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:119](), [bdshemu_fuzz/bdshemu_fuzzer.c:74-77]()

---

# Page: Fuzzing Infrastructure

# Fuzzing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bdshemu/bdshemu.c](bdshemu/bdshemu.c)
- [bdshemu/include/bdshemu_common.h](bdshemu/include/bdshemu_common.h)
- [bdshemu_fuzz/CMakeLists.txt](bdshemu_fuzz/CMakeLists.txt)
- [bdshemu_fuzz/bdshemu_fuzzer.c](bdshemu_fuzz/bdshemu_fuzzer.c)
- [inc/bdshemu.h](inc/bdshemu.h)

</details>



The fuzzing infrastructure provides comprehensive security testing capabilities for the bdshemu shellcode emulation library. This system enables automated discovery of potential vulnerabilities, crashes, and edge cases through systematic testing with malformed and unexpected inputs.

The fuzzing infrastructure specifically targets the bdshemu emulation engine and does not cover the bddisasm disassembler directly. For information about general testing frameworks, see [Testing and Quality Assurance](#5.3).

## Overview and Architecture

The fuzzing system is built around testing the `ShemuEmulate` function with randomly generated shellcode inputs. It supports multiple fuzzing engines and provides configurable testing environments for both x86 and x64 architectures.

```mermaid
graph TD
    subgraph "Fuzzing Engines"
        afl[AFL/AFL++<br/>Persistent Mode]
        libfuzzer[LibFuzzer<br/>LLVM Integration]
        standalone[Standalone<br/>File-based Testing]
    end
    
    subgraph "Fuzzer Targets"
        shfuzzx86["shfuzzx86<br/>32-bit Target"]
        shfuzzx64["shfuzzx64<br/>64-bit Target"]
    end
    
    subgraph "Test Execution"
        run_shemu["run_shemu()<br/>Test Harness"]
        context_setup["SHEMU_CONTEXT<br/>Setup & Configuration"]
        memory_alloc["Memory Allocation<br/>Stack, Intbuf, Shellcode"]
    end
    
    subgraph "Target Library"
        bdshemu_lib["bdshemu Library<br/>ShemuEmulate()"]
        emulation["Shellcode Emulation<br/>Engine"]
    end
    
    afl --> shfuzzx86
    libfuzzer --> shfuzzx86
    standalone --> shfuzzx86
    
    afl --> shfuzzx64
    libfuzzer --> shfuzzx64
    standalone --> shfuzzx64
    
    shfuzzx86 --> run_shemu
    shfuzzx64 --> run_shemu
    
    run_shemu --> context_setup
    context_setup --> memory_alloc
    memory_alloc --> bdshemu_lib
    
    bdshemu_lib --> emulation
```

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:1-216](), [bdshemu_fuzz/CMakeLists.txt:1-41]()

## Fuzzer Implementation

The core fuzzing logic is implemented in `bdshemu_fuzzer.c`, which provides a unified interface supporting multiple fuzzing engines through conditional compilation.

### Test Harness Architecture

```mermaid
graph TD
    subgraph "Input Processing"
        fuzzer_input["Fuzzer Input<br/>uint8_t *Data, size_t Size"]
        buffer_copy["Buffer Copy<br/>malloc() + memcpy()"]
    end
    
    subgraph "Context Initialization"
        shemu_ctx["SHEMU_CONTEXT ctx = {0}"]
        arch_setup["ctx.ArchType = SHEMU_ARCH_TYPE_X86<br/>ctx.Arch.X86.Mode = DEF_CODE"]
        memory_setup["Stack: 0x2000 bytes<br/>Intbuf: Size + 0x2000 bytes"]
        address_setup["ShellcodeBase: 0x200000<br/>StackBase: 0x100000<br/>RSP: 0x101000"]
    end
    
    subgraph "Configuration"
        options["ctx.Options = DEFAULT_OPTIONS<br/>TRACE_EMULATION | SUPPORT_AES | SUPPORT_APX"]
        limits["MaxInstructionsCount: 4096<br/>TibBase: Segment.Base"]
        logging["ctx.Log = ShemuLog<br/>Optional Debug Output"]
    end
    
    subgraph "Execution"
        emulate_call["ShemuEmulate(&ctx)"]
        cleanup["free(ctx.Intbuf)<br/>free(ctx.Stack)"]
    end
    
    fuzzer_input --> buffer_copy
    buffer_copy --> shemu_ctx
    shemu_ctx --> arch_setup
    arch_setup --> memory_setup
    memory_setup --> address_setup
    address_setup --> options
    options --> limits
    limits --> logging
    logging --> emulate_call
    emulate_call --> cleanup
```

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:67-129]()

### Fuzzing Engine Integration

The fuzzer supports three different execution modes through preprocessor directives:

| Engine | Macro | Entry Point | Description |
|--------|-------|-------------|-------------|
| AFL/AFL++ | `__AFL_FUZZ_TESTCASE_LEN` | `main()` with `__AFL_LOOP()` | Persistent mode for AFL fuzzing |
| LibFuzzer | `__clang__` | `LLVMFuzzerTestOneInput()` | LLVM LibFuzzer integration |
| Standalone | Default | `main(argc, argv)` | File-based testing |

The AFL integration uses persistent mode for performance:

```c
// AFL persistent mode implementation
__AFL_FUZZ_INIT();
int main() {
    __AFL_INIT();
    uint8_t *buffer = __AFL_FUZZ_TESTCASE_BUF;
    while (__AFL_LOOP(UINT_MAX)) {
        size_t size = __AFL_FUZZ_TESTCASE_LEN;
        run_shemu(buffer, size);
    }
    return 0;
}
```

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:134-150](), [bdshemu_fuzz/bdshemu_fuzzer.c:151-164](), [bdshemu_fuzz/bdshemu_fuzzer.c:194-215]()

## Build System Integration

The fuzzing infrastructure integrates with the CMake build system to provide configurable build targets and automatic compiler detection.

### Build Configuration

```mermaid
graph TD
    subgraph "CMake Options"
        logs["BDD_FUZZ_WITH_LOGS<br/>Enable ENABLE_LOGGING"]
        direct_map["BDD_FUZZ_DIRECT_MAP<br/>Enable DIRECT_MAP"]
    end
    
    subgraph "Target Generation"
        shfuzzx86_target["shfuzzx86<br/>FUZZ_X86<br/>DEF_CODE = ND_CODE_32"]
        shfuzzx64_target["shfuzzx64<br/>FUZZ_X64<br/>DEF_CODE = ND_CODE_64"]
    end
    
    subgraph "Compiler Detection"
        compiler_check["CMAKE_C_COMPILER_ID == Clang<br/>!= afl-.*"]
        libfuzzer_flags["-fsanitize=fuzzer<br/>Link Options"]
    end
    
    subgraph "Dependencies"
        bdshemu_lib["bddisasm::bdshemu<br/>Target Library"]
        aggregate["shfuzz Target<br/>DEPENDS shfuzzx86 shfuzzx64"]
    end
    
    logs --> shfuzzx86_target
    logs --> shfuzzx64_target
    direct_map --> shfuzzx86_target  
    direct_map --> shfuzzx64_target
    
    shfuzzx86_target --> compiler_check
    shfuzzx64_target --> compiler_check
    compiler_check --> libfuzzer_flags
    
    bdshemu_lib --> shfuzzx86_target
    bdshemu_lib --> shfuzzx64_target
    
    shfuzzx86_target --> aggregate
    shfuzzx64_target --> aggregate
```

Sources: [bdshemu_fuzz/CMakeLists.txt:1-41]()

### Compilation Flags and Features

The build system provides several configuration options:

- **`BDD_FUZZ_WITH_LOGS`**: Enables detailed logging through the `ENABLE_LOGGING` macro
- **`BDD_FUZZ_DIRECT_MAP`**: Enables `SHEMU_OPT_DIRECT_MAPPED_SHELL` option for testing direct memory mapping
- **Automatic LibFuzzer detection**: When using Clang (non-AFL), automatically adds `-fsanitize=fuzzer` flags

Sources: [bdshemu_fuzz/CMakeLists.txt:3-4](), [bdshemu_fuzz/CMakeLists.txt:16-24](), [bdshemu_fuzz/CMakeLists.txt:30-38]()

## Memory Management and Safety

The fuzzer implements careful memory management to prevent false positives and ensure reliable crash detection.

### Memory Layout

```mermaid
graph TD
    subgraph "Allocated Buffers"
        shellcode_buf["Shellcode Buffer<br/>malloc(Size)<br/>Copy of fuzzer input"]
        stack_buf["Stack Buffer<br/>calloc(1, 0x2000)<br/>0x100000-0x102000"]
        intbuf["Internal Buffer<br/>calloc(1, Size + 0x2000)<br/>Tracking bitmap"]
    end
    
    subgraph "Virtual Memory Layout"
        shellcode_vma["Shellcode VMA<br/>0x200000<br/>Size bytes"]
        stack_vma["Stack VMA<br/>0x100000<br/>0x2000 bytes"] 
        rsp_init["Initial RSP<br/>0x101000<br/>Middle of stack"]
    end
    
    subgraph "Memory Safety"
        bounds_check["ShemuIsShellcodePtr()<br/>ShemuIsStackPtr()"]
        external_limit["ExtMemAccess Counter<br/>MemThreshold = 0"]
        cleanup["free() on exit<br/>No memory leaks"]
    end
    
    shellcode_buf --> shellcode_vma
    stack_buf --> stack_vma
    stack_vma --> rsp_init
    intbuf --> bounds_check
    
    bounds_check --> external_limit
    external_limit --> cleanup
```

The fuzzer ensures memory safety through several mechanisms:

- **Buffer copying**: Input data is copied to prevent direct modification of fuzzer-provided memory
- **Bounds checking**: All memory accesses are validated through `ShemuIsShellcodePtr` and `ShemuIsStackPtr`
- **External access limiting**: `MemThreshold` is set to 0 to prevent external memory access during fuzzing

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:83-102](), [bdshemu_fuzz/bdshemu_fuzzer.c:154-162](), [bdshemu/bdshemu.c:196-206](), [bdshemu/bdshemu.c:212-222]()

## Configuration and Options

The fuzzer uses a comprehensive configuration setup to create realistic emulation environments while maintaining safety for automated testing.

### Default Configuration Matrix

| Configuration | x86 (32-bit) | x64 (64-bit) |
|---------------|--------------|--------------|
| **Code Mode** | `ND_CODE_32` | `ND_CODE_64` |
| **Segment Setup** | CS=0x10, DS/ES/SS=0x28, FS/GS=0x30 | CS=0x10, DS/ES/SS=0x28, FS/GS=0x30 |
| **FS/GS Base** | 0x7FFF0000 | 0x7FFF0000 |
| **TIB Base** | FS Base (0x7FFF0000) | GS Base (0x7FFF0000) |
| **Ring Level** | 3 (User mode) | 3 (User mode) |

### Emulation Options

The default options enable comprehensive shellcode detection capabilities:

```c
#define DEFAULT_OPTIONS (SHEMU_OPT_TRACE_EMULATION  |\
                        SHEMU_OPT_SUPPORT_AES       |\
                        SHEMU_OPT_SUPPORT_APX)
```

- **`SHEMU_OPT_TRACE_EMULATION`**: Enables instruction-level tracing for debugging
- **`SHEMU_OPT_SUPPORT_AES`**: Allows AES instruction emulation
- **`SHEMU_OPT_SUPPORT_APX`**: Enables APX (Advanced Performance Extensions) support

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:28-30](), [bdshemu_fuzz/bdshemu_fuzzer.c:116-122](), [bdshemu_fuzz/bdshemu_fuzzer.c:58-65]()

## Logging and Debugging

The fuzzing infrastructure provides optional logging capabilities for debugging and analysis purposes.

### Logging Implementation

```mermaid
graph TD
    subgraph "Logging Control"
        enable_macro["ENABLE_LOGGING<br/>Preprocessor Flag"]
        log_function["ShemuLog(char *data, void *ctx)<br/>Callback Function"]
    end
    
    subgraph "Log Sources"
        trace_emulation["SHEMU_OPT_TRACE_EMULATION<br/>Instruction Traces"]
        memory_access["Memory Load/Store<br/>Operations"]
        emulation_result["Emulation Status<br/>Return Codes"]
    end
    
    subgraph "Output Destination"
        printf_output["printf() to stdout<br/>LOG() macro wrapper"]
        disabled_output["Disabled in release<br/>Performance optimization"]
    end
    
    enable_macro --> log_function
    log_function --> trace_emulation
    log_function --> memory_access
    log_function --> emulation_result
    
    trace_emulation --> printf_output
    memory_access --> printf_output
    emulation_result --> printf_output
    
    enable_macro --> disabled_output
```

The logging system uses conditional compilation to minimize performance impact:

```c
#ifdef ENABLE_LOGGING
#define LOG(fmt, ...)   printf(fmt, ##__VA_ARGS__)
#else
#define LOG(fmt, ...)
#endif
```

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:22-26](), [bdshemu_fuzz/bdshemu_fuzzer.c:32-36](), [bdshemu_fuzz/bdshemu_fuzzer.c:124-125]()

## Direct Memory Mapping Support

The fuzzer optionally supports direct memory mapping mode through the `SHEMU_OPT_DIRECT_MAPPED_SHELL` option, which enables testing of the shellcode access callback mechanism.

### Direct Mapping Architecture

When enabled via the `DIRECT_MAP` compile-time flag, the fuzzer configures an `access_shellcode` callback that proxies all shellcode memory operations:

```c
ND_BOOL access_shellcode(void *Ctx, ND_UINT64 Gla, ND_SIZET Size, 
                        ND_UINT8 *Buffer, ND_BOOL Store) {
    SHEMU_CONTEXT *ctx = Ctx;
    ND_UINT32 offset = (ND_UINT32)(Gla - ctx->ShellcodeBase);
    
    if (Store) {
        memcpy(ctx->Shellcode + offset, Buffer, Size);
    } else {
        memcpy(Buffer, ctx->Shellcode + offset, Size);
    }
    return true;
}
```

This mode tests the bdshemu library's ability to handle shellcode that is not directly accessible through simple pointer arithmetic, simulating real-world scenarios where shellcode might be memory-mapped or require special access patterns.

Sources: [bdshemu_fuzz/bdshemu_fuzzer.c:38-56](), [bdshemu_fuzz/bdshemu_fuzzer.c:74-77]()

---

# Page: Instruction Set Architecture

# Instruction Set Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [bindings/pybddisasm/setup.py](bindings/pybddisasm/setup.py)
- [inc/bddisasm_version.h](inc/bddisasm_version.h)
- [inc/bdx86_core.h](inc/bdx86_core.h)
- [isagenerator/instructions/cpuid.dat](isagenerator/instructions/cpuid.dat)
- [isagenerator/instructions/table_3dnow.dat](isagenerator/instructions/table_3dnow.dat)

</details>



This document provides a deep dive into how instruction set architectures (ISAs) are defined, represented, and managed within the bddisasm system. It covers CPUID feature flags, instruction attributes, encoding modes, and the specification format used to define x86/x64 instructions. 

For information about the actual instruction decoding process, see [Instruction Decoding Engine](#2.1.1). For details about how instruction tables are generated from these definitions, see [Instruction Table Generator](#3.2).

## ISA Feature Management

The bddisasm system provides comprehensive support for managing different x86/x64 instruction set extensions through a sophisticated feature flag system. This allows for precise control over which instructions are recognized and decoded based on CPU capabilities.

### CPUID Feature Detection System

The CPUID feature detection system maps individual instruction set extensions to specific CPUID leaf/subleaf combinations, enabling runtime detection of CPU capabilities.

**CPUID Feature Flag Mapping Architecture**

```mermaid
graph TB
    subgraph "CPUID Query System"
        leaf1["CPUID Leaf 0x00000001<br/>Basic Features"]
        leaf7_0["CPUID Leaf 0x00000007:0<br/>Extended Features"]
        leaf7_1["CPUID Leaf 0x00000007:1<br/>Extended Features 2"]
        leafD["CPUID Leaf 0x0000000D<br/>XSAVE Features"]
        leaf80000001["CPUID Leaf 0x80000001<br/>AMD Extended"]
    end
    
    subgraph "Feature Categories"
        basic_sse["Basic SSE/SSE2<br/>FPU, MMX, SSE"]
        vector_ext["Vector Extensions<br/>AVX, AVX2, AVX512*"]
        security["Security Features<br/>CET, MPX, SGX"]
        amd_ext["AMD Extensions<br/>3DNOW, XOP, FMA4"]
        modern["Modern Extensions<br/>APX, AMX, SHA"]
    end
    
    subgraph "Runtime Detection"
        cpuid_check["NdGetCpuidFlags()<br/>Runtime Query"]
        feature_mask["Feature Mask<br/>ND_FEAT_* Flags"]
        decode_ctx["Decode Context<br/>Feature Filtering"]
    end
    
    leaf1 --> basic_sse
    leaf7_0 --> vector_ext
    leaf7_0 --> security
    leaf7_1 --> modern
    leaf80000001 --> amd_ext
    leafD --> vector_ext
    
    basic_sse --> cpuid_check
    vector_ext --> cpuid_check
    security --> cpuid_check
    amd_ext --> cpuid_check
    modern --> cpuid_check
    
    cpuid_check --> feature_mask
    feature_mask --> decode_ctx
```

The CPUID feature system uses a structured approach where each instruction set extension is mapped to specific CPUID leaf/subleaf/register/bit combinations. The format follows the pattern: `FEATURE_NAME : leaf, subleaf, register, bit`.

**Sources:** [isagenerator/instructions/cpuid.dat:1-160](), [inc/bdx86_core.h:44-52]()

### Feature Flag Categories

The system organizes features into logical categories based on their functionality and vendor support:

| Category | Example Features | CPUID Leaf | Purpose |
|----------|------------------|------------|---------|
| **Basic Processing** | `FPU`, `MMX`, `SSE`, `SSE2` | 0x00000001 | Fundamental x86 extensions |
| **Vector Processing** | `AVX`, `AVX2`, `AVX512F`, `AVX512BW` | 0x00000007 | SIMD and vector instructions |
| **Security** | `CET_SS`, `CET_IBT`, `MPX`, `SGX` | 0x00000007 | Security and protection features |
| **Performance** | `BMI1`, `BMI2`, `ADX`, `POPCNT` | 0x00000007 | Performance-oriented instructions |
| **AMD Specific** | `3DNOW`, `XOP`, `FMA4`, `TBM` | 0x80000001 | AMD-specific extensions |
| **Modern Extensions** | `APX_F`, `AMXBF16`, `SHA512`, `MOVRS` | 0x00000007:1 | Latest architectural features |

**Sources:** [isagenerator/instructions/cpuid.dat:14-160](), [inc/bdx86_core.h:44-52]()

### Runtime Feature Control

The decode process supports dynamic feature control through the `ND_FEAT_*` flags, allowing instructions to be conditionally decoded based on enabled features.

```mermaid
graph LR
    subgraph "Feature Control Flags"
        feat_none["ND_FEAT_NONE<br/>0x00000000"]
        feat_mpx["ND_FEAT_MPX<br/>0x00000001"]
        feat_cet["ND_FEAT_CET<br/>0x00000002"]
        feat_apx["ND_FEAT_APX<br/>0x80000000"]
        feat_all["ND_FEAT_ALL<br/>0xFFFFFFFF"]
    end
    
    subgraph "Instruction Filtering"
        nop_space["Wide NOP Space<br/>0F 1A, 0F 1B"]
        mpx_instr["MPX Instructions<br/>BNDMOV, BNDCL"]
        cet_instr["CET Instructions<br/>ENDBR32, ENDBR64"]
        apx_instr["APX Instructions<br/>Extended GPRs"]
    end
    
    feat_mpx --> nop_space
    nop_space --> mpx_instr
    feat_cet --> nop_space
    nop_space --> cet_instr
    feat_apx --> apx_instr
    feat_all --> mpx_instr
    feat_all --> cet_instr
    feat_all --> apx_instr
```

**Sources:** [inc/bdx86_core.h:44-52]()

## Instruction Attributes and Encoding Modes

The bddisasm system uses an extensive attribute system to classify instructions based on their encoding, behavior, and restrictions. These attributes drive both the decoding logic and the validation process.

### Core Instruction Attributes

The instruction attribute system uses 64-bit flags to encode various properties and restrictions:

**Instruction Attribute Flag System**

```mermaid
graph TB
    subgraph "Encoding Attributes"
        modrm["ND_FLAG_MODRM<br/>Has ModR/M byte"]
        f64["ND_FLAG_F64<br/>Forced 64-bit"]
        d64["ND_FLAG_D64<br/>Default 64-bit"]
        o64["ND_FLAG_O64<br/>64-bit only"]
        i64["ND_FLAG_I64<br/>Invalid in 64-bit"]
    end
    
    subgraph "Addressing Modes"
        vsib["ND_FLAG_VSIB<br/>Vector SIB"]
        mib["ND_FLAG_MIB<br/>MIB addressing"]
        sibmem["ND_FLAG_SIBMEM<br/>SIB memory"]
        bitbase["ND_FLAG_BITBASE<br/>Bit base addressing"]
    end
    
    subgraph "Instruction Behavior"
        vector["ND_FLAG_VECTOR<br/>SIMD instruction"]
        serial["ND_FLAG_SERIAL<br/>Serializing"]
        ag["ND_FLAG_AG<br/>Address generator"]
        shs["ND_FLAG_SHS<br/>Shadow stack access"]
        cett["ND_FLAG_CETT<br/>CET tracked"]
    end
    
    subgraph "Validation Flags"
        norex2["ND_FLAG_NOREX2<br/>REX2 invalid"]
        no66["ND_FLAG_NO66<br/>66h invalid"]
        norep["ND_FLAG_NOREP<br/>REP invalid"]
        noriprel["ND_FLAG_NORIPREL<br/>RIP-rel invalid"]
    end
```

These attributes enable precise instruction classification and validation during the decode process. For example, `ND_FLAG_O64` ensures certain instructions are only decoded in 64-bit mode, while `ND_FLAG_VSIB` indicates the use of vector scatter-gather addressing.

**Sources:** [inc/bdx86_core.h:181-223]()

### Encoding Mode Classification

Instructions are classified by their encoding scheme, which determines the prefix structure and operand encoding:

| Encoding Mode | Constant | Description | Example Instructions |
|---------------|----------|-------------|---------------------|
| **Legacy** | `ND_ENCM_LEGACY` | Traditional x86 encoding | `MOV`, `ADD`, `JMP` |
| **VEX** | `ND_ENCM_VEX` | VEX-encoded SIMD | `VMOVAPS`, `VADDPS` |
| **EVEX** | `ND_ENCM_EVEX` | Enhanced VEX encoding | `VMOVAPS` (512-bit), APX instructions |
| **XOP** | `ND_ENCM_XOP` | AMD XOP encoding | `VFRCZPS`, `VPCOMB` |

**Sources:** [inc/bdx86_core.h:98-103]()

### Operand Type System

The operand type system provides comprehensive classification of all possible operand forms:

```mermaid
graph TB
    subgraph "Operand Type Hierarchy"
        not_present["ND_OP_NOT_PRESENT<br/>No operand"]
        reg["ND_OP_REG<br/>Register operand"]
        mem["ND_OP_MEM<br/>Memory operand"]
        imm["ND_OP_IMM<br/>Immediate value"]
        offs["ND_OP_OFFS<br/>Relative offset"]
        addr_far["ND_OP_ADDR_FAR<br/>Segment:offset"]
        addr_near["ND_OP_ADDR_NEAR<br/>64-bit target"]
        const["ND_OP_CONST<br/>Implicit constant"]
        bank["ND_OP_BANK<br/>Register bank"]
        dfv["ND_OP_DFV<br/>Default flags value"]
    end
    
    subgraph "Register Classification"
        gpr["ND_REG_GPR<br/>General purpose"]
        seg["ND_REG_SEG<br/>Segment register"]
        sse["ND_REG_SSE<br/>Vector register"]
        cr["ND_REG_CR<br/>Control register"]
        msk["ND_REG_MSK<br/>Mask register"]
        tile["ND_REG_TILE<br/>Tile register"]
    end
    
    reg --> gpr
    reg --> seg
    reg --> sse
    reg --> cr
    reg --> msk
    reg --> tile
```

This type system enables precise operand handling and validation throughout the decode process.

**Sources:** [inc/bdx86_core.h:472-485](), [inc/bdx86_core.h:491-515]()

## ISA Definition Format

The instruction set architecture definitions use a structured format that enables automated generation of lookup tables and decode logic.

### Instruction Specification Syntax

Instructions are defined using a standardized format that captures all necessary information for decoding and validation:

**Instruction Definition Structure**

```mermaid
graph LR
    subgraph "Instruction Definition Components"
        mnemonic["Mnemonic<br/>'MOVAPS'"]
        operands["Operand List<br/>'Vps,Wps'"]
        attributes["Attributes<br/>'s:SSE, t:SIMD'"]
        encoding["Encoding<br/>'0x0F 0x28 /r'"]
        constraints["Constraints<br/>'w:W|R, a:VECTOR'"]
    end
    
    subgraph "Generated Code Elements"
        instrux["INSTRUX Structure<br/>Runtime representation"]
        decode_table["Instruction Tables<br/>Lookup structures"]
        validation["Validation Logic<br/>Attribute checking"]
    end
    
    mnemonic --> instrux
    operands --> instrux
    attributes --> decode_table
    encoding --> decode_table
    constraints --> validation
```

The specification format follows the pattern:
```
MNEMONIC ; operand_list ; encoding ; constraints
```

For example, a 3DNow! instruction definition:
```
PFADD ; Pq,Qq ; ; 0x0F 0x0F /r 0x9E ; s:3DNOW, t:3DNOW, w:RW|R, a:3DNOW|NOREX2
```

**Sources:** [isagenerator/instructions/table_3dnow.dat:19]()

### Attribute Encoding in Definitions

The definition format uses compact notation to specify instruction properties:

| Attribute Category | Notation | Example | Meaning |
|-------------------|----------|---------|---------|
| **ISA Set** | `s:` | `s:AVX512F` | Instruction set extension |
| **Type** | `t:` | `t:SIMD` | Instruction category |
| **Access** | `w:` | `w:RW\|R` | Operand access patterns |
| **Attributes** | `a:` | `a:VECTOR\|LIG` | Behavioral flags |
| **Mode** | `m:` | `m:NO64` | Valid execution modes |

**Sources:** [isagenerator/instructions/table_3dnow.dat:6-31]()

## Code Integration Points

The ISA definitions integrate with the runtime system through several key interfaces that bridge the specification format to executable code.

### ISA to Runtime Structure Mapping

```mermaid
graph TB
    subgraph "Definition Files"
        cpuid_dat["cpuid.dat<br/>Feature definitions"]
        table_dat["table_*.dat<br/>Instruction definitions"]
        constants_def["Constants<br/>Attribute definitions"]
    end
    
    subgraph "Generated Code"
        cpuid_h["bdx86_cpuidflags.h<br/>Feature flag constants"]
        tables_h["table_*.h<br/>Decode lookup tables"]
        instrux_def["INSTRUX structure<br/>Runtime representation"]
    end
    
    subgraph "Runtime Integration"
        decode_ctx["Decode Context<br/>Feature filtering"]
        validation["Instruction Validation<br/>Attribute checking"]
        operand_proc["Operand Processing<br/>Type-specific handling"]
    end
    
    cpuid_dat --> cpuid_h
    table_dat --> tables_h
    constants_def --> instrux_def
    
    cpuid_h --> decode_ctx
    tables_h --> decode_ctx
    instrux_def --> validation
    validation --> operand_proc
```

The integration process transforms static ISA definitions into runtime-accessible structures that enable efficient instruction decoding and validation.

**Sources:** [inc/bdx86_core.h:14](), [isagenerator/instructions/cpuid.dat:1-8]()

### Feature-Based Instruction Filtering

The runtime system uses the CPUID and feature flag information to dynamically control instruction recognition:

```mermaid
graph TB
    subgraph "Runtime Decision Flow"
        input_bytes["Input Bytes<br/>Raw instruction"]
        prefix_decode["Prefix Analysis<br/>VEX/EVEX/Legacy"]
        table_lookup["Table Lookup<br/>Primary opcode match"]
        feature_check["Feature Check<br/>CPUID validation"]
        attr_validate["Attribute Validation<br/>Mode/context check"]
        final_instrux["Final INSTRUX<br/>Decoded instruction"]
    end
    
    subgraph "Feature Control"
        feat_mask["Feature Mask<br/>ND_FEAT_* flags"]
        cpuid_flags["CPUID Flags<br/>Hardware capabilities"]
        context_mode["Context Mode<br/>16/32/64-bit"]
    end
    
    input_bytes --> prefix_decode
    prefix_decode --> table_lookup
    table_lookup --> feature_check
    feature_check --> attr_validate
    attr_validate --> final_instrux
    
    feat_mask --> feature_check
    cpuid_flags --> feature_check
    context_mode --> attr_validate
```

This architecture ensures that only valid instructions for the current CPU and feature set are successfully decoded, providing accurate emulation of different processor capabilities.

**Sources:** [inc/bdx86_core.h:44-52](), [inc/bdx86_core.h:289-327]()