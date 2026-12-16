<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 6 IDO Toolchain Binaries · fetched 2026-11-16 -->

# IDO Toolchain Binaries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ido/5.3/usr/lib/err.english.cc](ido/5.3/usr/lib/err.english.cc)
- [ido/5.3/usr/lib/upas](ido/5.3/usr/lib/upas)
- [ido/7.1/usr/lib/err.english.cc](ido/7.1/usr/lib/err.english.cc)
- [ido/7.1/usr/lib/upas](ido/7.1/usr/lib/upas)

</details>



This page provides a high-level overview of the original Silicon Graphics (SGI) IRIX **IDO (IRIS Development Option)** binaries that serve as the input for the static recompilation process. These binaries, originally compiled for the MIPS architecture, are located in the `ido/5.3/` and `ido/7.1/` directories of the repository.

The goal of this project is to transform these legacy MIPS ELF executables into modern, native binaries for Linux and macOS [README.md:1-3]().

## Compiler Pipeline Overview

The IDO toolchain consists of several discrete components that form a multi-stage pipeline. The process typically begins with the compiler driver (`cc`), which orchestrates the execution of the preprocessor, front-end, optimizers, code generator, and finally the assembler and linker.

### Pipeline Component Diagram
The following diagram illustrates the flow of data through the IDO toolchain components as they appear in the codebase.

**IDO Compilation Data Flow**
```mermaid
graph TD
    subgraph "Front End"
        CC["cc (Driver)"] --> ACPP["acpp (Preprocessor)"]
        ACPP --> CFE["cfe (C Front End)"]
    end

    subgraph "Optimization & U-Code"
        CFE --> COPT["copt (Optimizer)"]
        COPT --> UOPT["uopt (Global Optimizer)"]
    end

    subgraph "Back End"
        UOPT --> UGEN["ugen (Code Generator)"]
        UGEN --> AS0["as0 (Assembler Pass 0)"]
        AS0 --> AS1["as1 (Assembler Pass 1)"]
    end

    subgraph "Finalization"
        AS1 --> LD["ld / uld (Linker)"]
    end
```
Sources: [README.md:7-10]()

## Supported IDO Versions

The repository focuses on two primary versions of the IDO toolchain, each stored with its full directory structure including headers and shared libraries.

### IDO 5.3
This version is widely used in the decompilation of Nintendo 64 software. It includes a full suite of C and C++ tools. Key binaries include the compiler driver `cc`, the front-end `cfe`, and various u-code processors like `uopt` and `ugen` [README.md:7-8]().

For a complete catalog of binaries, libraries, and runtime objects, see **[IDO 5.3 Components](#6.1)**.

### IDO 7.1
IDO 7.1 represents a later iteration of the toolchain. While it shares many components with 5.3 (such as `acpp`, `as0`, and `uopt`), it introduces different front-end logic and updated shared libraries like `libC.so.1` [README.md:9-10]().

For details on the differences and specific 7.1 components, see **[IDO 7.1 Components](#6.2)**.

## Binary Structure and Metadata

The input binaries are standard MIPS ELF files. The recompiler parses these files to extract code and data sections for translation.

**Binary Entity Mapping**
```mermaid
graph LR
    subgraph "ELF Structure"
        EHDR["Elf32_Ehdr"] --- SHDR["Elf32_Shdr"]
        SHDR --- TEXT[".text section"]
        SHDR --- DATA[".data section"]
    end

    subgraph "IDO Binaries"
        UPAS["ido/5.3/usr/lib/upas"]
        ERR["ido/5.3/usr/lib/err.english.cc"]
    end

    UPAS --- EHDR
    UPAS --- TEXT
```
Sources: [ido/5.3/usr/lib/upas:1-1]()

### Diagnostic Messages
The toolchain relies on external catalogs for error reporting and diagnostic messages. These are stored in `err.english.cc` files for both versions. These catalogs define the strings associated with various compiler warnings and fatal errors [ido/5.3/usr/lib/err.english.cc:1-10]().

For a detailed breakdown of the error catalog format and message categories, see **[Diagnostic Message Catalog (err.english.cc)](#6.3)**.

## Summary Table of Core Binaries

| Component | Role | Files (MIPS ELF) |
| :--- | :--- | :--- |
| **Driver** | Orchestrates the build | `cc` |
| **Preprocessor** | Handles `#include` and macros | `acpp` |
| **Front-End** | Syntax/Semantic analysis | `cfe` |
| **Optimizer** | U-Code global optimization | `uopt`, `copt` |
| **Code Gen** | Converts U-Code to MIPS | `ugen` |
| **Assembler** | Converts MIPS assembly to object code | `as0`, `as1`, `upas` |
| **Linker** | Combines objects into executables | `ld`, `uld`, `ujoin` |

Sources: [README.md:7-10](), [ido/5.3/usr/lib/upas:1-1](), [ido/7.1/usr/lib/upas:1-1]()

---

