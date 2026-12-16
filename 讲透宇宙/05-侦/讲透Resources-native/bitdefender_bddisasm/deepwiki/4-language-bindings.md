<!-- source: DeepWiki mcp.deepwiki.com · repo bitdefender/bddisasm · page 4 Language Bindings · fetched 2026-11-16 -->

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

