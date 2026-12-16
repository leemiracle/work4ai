<!-- source: DeepWiki mcp.deepwiki.com · repo vosen/ZLUDA · page 7 Binary Format Handling · fetched 2026-11-19 -->

# Binary Format Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cuda_types/src/dark_api.rs](cuda_types/src/dark_api.rs)
- [dark_api/Cargo.toml](dark_api/Cargo.toml)
- [dark_api/src/fatbin.rs](dark_api/src/fatbin.rs)
- [zluda/src/lib.rs](zluda/src/lib.rs)
- [zluda_common/src/lib.rs](zluda_common/src/lib.rs)

</details>



## Purpose and Scope

This page explains how ZLUDA handles CUDA binary formats including fatbins, PTX text, and compiled GPU binaries. Binary format handling provides the infrastructure for parsing GPU code containers and extracting executable modules. For details on how PTX code is compiled after extraction, see [PTX Translation System](#3). For the module loading pipeline that uses these abstractions, see [Module and Library Management](#5.1).

## CUDA Binary Format Overview

CUDA applications provide GPU code in several formats that ZLUDA must parse and process:

| Format | Type | Description | Handling in ZLUDA |
|--------|------|-------------|-------------------|
| **PTX** | Text | Intermediate assembly language | Identified by `HEADER_KIND_PTX`, compiled via LLVM |
| **CUBIN** | Binary | Compiled code for specific GPU architectures | Identified by `HEADER_KIND_ELF`; not directly executable on AMD |
| **Fatbin** | Container | Bundles multiple code variants (PTX, CUBIN) | Parsed via `FatbincWrapper` and `FatbinHeader` |
| **ELF** | Binary | Standard executable format | Handled via `HEADER_KIND_ELF` logic in fatbin files |

The primary entry point for binary handling is when CUDA applications call functions like `cuModuleLoadData` or `cuLibraryLoadData` [zluda/src/lib.rs:142-181](). ZLUDA must identify the format and extract usable code.

**Sources:** [zluda/src/lib.rs:142-181](), [cuda_types/src/dark_api.rs:93-94]()

## Fatbin Container Format

### Structure and Components

Fatbin is NVIDIA's container format for bundling multiple GPU code variants. A fatbin can contain PTX source code, compiled CUBIN binaries for different SM architectures, or both. ZLUDA provides a high-level parsing interface in `dark_api::fatbin` [dark_api/src/fatbin.rs:1-10]().

```mermaid
graph TD
    Binary["Binary Data<br/>(void* in memory)"]
    
    subgraph "Fatbin Container Structure"
        Wrapper["FatbincWrapper<br/>(magic: 0x466243B1)"]
        Header["FatbinHeader<br/>(magic: 0xBA55ED50)"]
        Submodules["FatbinSubmodule Iterator"]
        
        Wrapper -->|"data"| Header
        Wrapper -->|"v2: filename_or_fatbins"| Submodules
    end
    
    subgraph "Fatbin Modules"
        File1["FatbinFile<br/>(PTX)"]
        File2["FatbinFile<br/>(ELF/CUBIN)"]
    end
    
    Binary --> Wrapper
    Submodules -->|"contains"| Header
    Header -->|"contains"| File1
    Header -->|"contains"| File2
    
    subgraph "Code Entity Space"
        Parser["Fatbin::new()"]
        Iter["FatbinIter"]
        Decompress["get_or_decompress_content()"]
    end
    
    Wrapper -.->|"parsed by"| Parser
    Submodules -.->|"traversed by"| Iter
    File1 -.->|"extracted by"| Decompress
```

**Sources:** [dark_api/src/fatbin.rs:75-143](), [cuda_types/src/dark_api.rs:32-45](), [cuda_types/src/dark_api.rs:81-90]()

### Key Data Structures

The fatbin parsing infrastructure uses several types to navigate the binary hierarchy:

- **`FatbincWrapper`**: The outermost structure containing magic bytes (`0x466243B1`) and versioning [cuda_types/src/dark_api.rs:32-37]().
- **`FatbinHeader`**: Inner header describing the size of the fatbin contents [cuda_types/src/dark_api.rs:40-45]().
- **`FatbinFileHeader`**: Metadata for individual modules, including architecture (`sm_version`), bit width, and compression flags [cuda_types/src/dark_api.rs:49-64]().
- **`Fatbin`**: A high-level wrapper used to initiate parsing [dark_api/src/fatbin.rs:75-77]().
- **`FatbinFile`**: Represents an individual file (PTX or ELF) within the fatbin, providing methods for decompression [dark_api/src/fatbin.rs:168-170]().

ZLUDA supports decompression for modules compressed with **LZ4** or **Zstd** [dark_api/src/fatbin.rs:199-214]().

```mermaid
classDiagram
    class FatbincWrapper {
        +magic: u32
        +version: u32
        +data: *const FatbinHeader
    }
    
    class FatbinHeader {
        +magic: u32
        +version: u16
        +header_size: u16
        +files_size: u64
    }
    
    class FatbinFileHeader {
        +kind: u16
        +payload_size: u32
        +compressed_size: u32
        +flags: FatbinFileHeaderFlags
    }
    
    class Fatbin {
        +new(ptr) Result
        +get_submodules() FatbinIter
    }
    
    class FatbinFile {
        +kind() str
        +get_or_decompress_content() Cow~[u8]~
    }
    
    FatbincWrapper --> FatbinHeader
    Fatbin --> FatbincWrapper
    FatbinFile --> FatbinFileHeader
```

**Sources:** [cuda_types/src/dark_api.rs:32-64](), [dark_api/src/fatbin.rs:75-107](), [dark_api/src/fatbin.rs:199-214]()

## Code Library Abstraction

For details, see [Code Library Abstraction](#7.2).

### CodeLibraryRef Type

`CodeLibraryRef` (referenced via `dark_api::fatbin`) provides a safe interface for loading and validating binary data. It is used to identify whether a binary blob is a raw PTX string, a fatbin, or an ELF file.

In the `Library` implementation, binary data handling is often deferred. ZLUDA uses a `LibraryData` enum to manage how the code is stored before compilation:

```rust
// Logic referenced from zluda/src/impl/library.rs
enum LibraryData {
    Lazy(CodeLibraryRef<'static>),  // Pointer to existing binary data
    Eager(()),                       // Not currently implemented
}
```

**Sources:** [zluda_common/src/lib.rs:10](), [dark_api/src/fatbin.rs:42-58]()

### Library Management and Lazy Compilation

The `Library` struct manages compiled modules across multiple AMD devices. Each CUDA binary may need to be compiled separately for each physical GPU in the system. ZLUDA uses `OnceLock` to ensure that compilation for a specific device happens exactly once, triggered by the first access.

```mermaid
graph TB
    subgraph "Binary Loading"
        API["cuLibraryLoadData"]
        Wrap["Fatbin::new"]
    end
    
    subgraph "Library Type"
        Lib["Library"]
        Data["LibraryData::Lazy"]
        Cache["modules: Vec~OnceLock~"]
    end
    
    subgraph "Device Execution"
        Dev0["Device 0 Compilation"]
        Dev1["Device 1 Compilation"]
    end
    
    API --> Wrap
    Wrap --> Lib
    Lib --> Data
    Lib --> Cache
    Cache -->|"index 0"| Dev0
    Cache -->|"index 1"| Dev1
```

**Sources:** [zluda/src/lib.rs:142](), [dark_api/src/fatbin.rs:80-85]()

## Library API Functions

The ZLUDA runtime implements several CUDA Driver API functions for library and module management:

| Function | Code Implementation | Purpose |
|----------|---------------------|---------|
| `cuLibraryLoadData` | `implemented!` macro | Loads binary data into a `Library` object |
| `cuModuleLoadData` | `implemented!` macro | Loads binary data into a `Module` object |
| `cuLibraryUnload` | `implemented!` macro | Frees the library and associated compiled modules |
| `cuModuleGetFunction`| `implemented!` macro | Retrieves a kernel handle from a loaded module |

For details on the module loading pipeline and how these functions interact with the device context, see [Module and Library Management](#5.1).

**Sources:** [zluda/src/lib.rs:142-183](), [zluda/src/lib.rs:33-48]()

---

