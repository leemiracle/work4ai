<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · page 1 Overview · fetched 2026-11-16 -->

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

