<!-- source: DeepWiki mcp.deepwiki.com · repo linuxboot/fiano · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fiano-logo.svg](fiano-logo.svg)
- [scripts/pre-commit](scripts/pre-commit)

</details>



This page provides an introduction to the fiano repository, its purpose, architecture, and key capabilities. Fiano is a Go-based toolkit for parsing, analyzing, and modifying firmware images across multiple firmware formats including UEFI, AMD PSP, Intel FIT, and Coreboot CBFS.

For installation instructions and quick start examples, see [Getting Started](#1.1). For detailed architectural design patterns, see [Architecture Overview](#1.2).

## Purpose and Scope

Fiano provides a comprehensive suite of tools and libraries for firmware manipulation with the following core capabilities:

- **Parsing**: Convert binary firmware images into structured, traversable data representations
- **Analysis**: Inspect firmware structure, display contents in human-readable and machine-readable formats
- **Modification**: Add, remove, or replace firmware components while maintaining structural integrity
- **Validation**: Verify checksums, signatures, and structural constraints
- **Extraction and Reconstruction**: Decompose firmware images into filesystem directories and reassemble them

The project consists of command-line tools for end-users and Go packages for programmatic firmware manipulation.

Sources: [README.md:1-18]()

## Repository Organization

Fiano is organized into two primary layers: command-line tools for user interaction and core packages for firmware parsing and manipulation.

```mermaid
graph TB
    subgraph "cmds/ - Command-Line Tools"
        utk["cmds/utk/<br/>UEFI Tool Kit"]
        fmap["cmds/fmap/<br/>Flash Map Parser"]
        cbfs["cmds/cbfs/<br/>Coreboot Tool"]
        glzma["cmds/glzma/<br/>Compression Tool"]
    end
    
    subgraph "pkg/ - Core Libraries"
        uefi["pkg/uefi/<br/>UEFI Parsing"]
        visitors["pkg/visitors/<br/>Visitor Pattern"]
        amd["pkg/amd/<br/>AMD Firmware"]
        intel["pkg/intel/<br/>Intel Firmware"]
        cbfs_pkg["pkg/cbfs/<br/>Coreboot CBFS"]
        fmap_pkg["pkg/fmap/<br/>Flash Map"]
    end
    
    subgraph "Supporting Packages"
        compression["pkg/compression/<br/>LZMA, LZ4, Brotli"]
        guid["pkg/guid/<br/>GUID Management"]
        utk_lib["pkg/utk/<br/>UTK Operations"]
    end
    
    utk --> uefi
    utk --> visitors
    utk --> utk_lib
    
    fmap --> fmap_pkg
    fmap --> compression
    
    cbfs --> cbfs_pkg
    
    uefi --> compression
    uefi --> guid
    
    visitors --> uefi
    
    utk_lib --> visitors
```

**Repository Structure Overview**

Sources: [README.md:1-111](), [.gitignore:1-11]()

## Firmware Types Supported

Fiano handles multiple firmware formats, each with dedicated parsing infrastructure:

| Firmware Type | Primary Package | Description | Key Command |
|--------------|----------------|-------------|-------------|
| **UEFI** | `pkg/uefi` | Unified Extensible Firmware Interface - hierarchical volumes, files, and sections | `utk` |
| **AMD PSP** | `pkg/amd/psb` | AMD Platform Security Processor - cryptographic key management and validation | `utk` (AMD support) |
| **AMD Manifest** | `pkg/amd/manifest` | AMD firmware directory tables (PSP/BIOS) and entry structures | `utk` (AMD support) |
| **AMD APCB** | `pkg/amd/apcb` | AMD Platform Configuration Block - configuration tokens | `utk` (AMD support) |
| **Intel FIT** | `pkg/intel/fit` | Firmware Interface Table - microcode and Boot Guard components | Integrated in `utk` |
| **Coreboot CBFS** | `pkg/cbfs` | Coreboot File System - open-source firmware file system | `cbfs` |
| **Flash Map** | `pkg/fmap` | Google flash map metadata format | `fmap` |

Sources: [README.md:19-83]()

## Core Architecture: Visitor Pattern

Fiano uses the visitor pattern as its central architectural pattern for firmware traversal and manipulation. This design enables modular, composable operations on firmware structures.

```mermaid
graph TB
    subgraph "Visitor Interface"
        visitor["Visitor Interface<br/>pkg/visitors/visitor.go"]
        run["Run(Firmware) error"]
        visit["Visit(Firmware) error"]
    end
    
    subgraph "Firmware Interface"
        firmware["Firmware Interface<br/>pkg/uefi/firmware.go"]
        apply["Apply(Visitor) error"]
        applyChildren["ApplyChildren(Visitor) error"]
    end
    
    subgraph "Concrete Firmware Types"
        flash["FlashImage"]
        fv["FirmwareVolume"]
        file["File"]
        section["Section"]
    end
    
    subgraph "Concrete Visitors"
        table["Table<br/>Display structure"]
        extract["Extract<br/>Export to disk"]
        find["Find<br/>Search by GUID/name"]
        remove["Remove<br/>Delete components"]
        assemble["Assemble<br/>Reconstruct binary"]
        validate["Validate<br/>Check integrity"]
    end
    
    visitor --> run
    visitor --> visit
    
    firmware --> apply
    firmware --> applyChildren
    
    flash -.implements.-> firmware
    fv -.implements.-> firmware
    file -.implements.-> firmware
    section -.implements.-> firmware
    
    table -.implements.-> visitor
    extract -.implements.-> visitor
    find -.implements.-> visitor
    remove -.implements.-> visitor
    assemble -.implements.-> visitor
    validate -.implements.-> visitor
    
    apply --> visitor
    visitor --> visit
    visit --> firmware
```

**Visitor Pattern Architecture**

The visitor pattern separates firmware structure (data) from operations (algorithms). Each visitor implements specific functionality (display, modification, extraction) while firmware types implement traversal logic. This allows adding new operations without modifying firmware parsing code.

For detailed visitor documentation, see [Visitor Pattern Framework](#4).

Sources: [README.md:19-63]()

## Command-Line Tools

Fiano provides four primary command-line tools:

```mermaid
graph LR
    subgraph "User Commands"
        user["Firmware Analyst"]
    end
    
    subgraph "Tool Entry Points"
        utk_main["cmds/utk/main.go<br/>UTK - UEFI Tool Kit"]
        fmap_main["cmds/fmap/main.go<br/>FMAP - Flash Map Parser"]
        cbfs_main["cmds/cbfs/main.go<br/>CBFS - Coreboot Tool"]
        glzma_main["cmds/glzma/main.go<br/>GLZMA - Compression"]
    end
    
    subgraph "Core Operations"
        utk_ops["table, json, find, remove,<br/>replace_pe32, extract, save"]
        fmap_ops["checksum, extract,<br/>summary, verify"]
        cbfs_ops["Inspect CBFS images"]
        glzma_ops["Compress/decompress LZMA"]
    end
    
    user --> utk_main
    user --> fmap_main
    user --> cbfs_main
    user --> glzma_main
    
    utk_main --> utk_ops
    fmap_main --> fmap_ops
    cbfs_main --> cbfs_ops
    glzma_main --> glzma_ops
```

**Command-Line Tool Architecture**

### UTK (UEFI Tool Kit)

The primary tool for UEFI firmware manipulation, supporting chained operations:

```bash
# Display firmware structure
utk winterfell.rom table

# Search for components
utk winterfell.rom find Shell

# Modify and save
utk winterfell.rom remove Shell replace_pe32 DxeCore linux.efi save modified.rom
```

Located at [cmds/utk/](), UTK orchestrates visitor operations through a command pipeline interface. Each command (table, find, remove, etc.) instantiates a specific visitor from `pkg/visitors/`.

For complete UTK documentation, see [utk - UEFI Tool Kit](#2.1).

### FMAP (Flash Map Parser)

Analyzes Google flash map metadata:

```bash
fmap checksum sha256 firmware.bin
fmap extract 0 firmware.bin
fmap summary firmware.bin
```

Located at [cmds/fmap/](), FMAP parses flash map structures from `pkg/fmap/`.

For FMAP details, see [fmap - Flash Map Parser](#2.2).

### CBFS (Coreboot Tool)

Inspects and manipulates Coreboot File System images. Located at [cmds/cbfs/]().

For CBFS documentation, see [cbfs - Coreboot Tool](#2.3).

### GLZMA (Compression Tool)

Handles LZMA compression/decompression for firmware sections. Located at [cmds/glzma/]().

For additional tools, see [Other Tools](#2.4).

Sources: [README.md:19-95]()

## UEFI Firmware Hierarchy

UEFI firmware follows a hierarchical structure that fiano parses into a tree:

```mermaid
graph TB
    flash["FlashImage<br/>pkg/uefi/flash.go<br/>Top-level flash descriptor"]
    
    subgraph "Regions"
        bios["BIOSRegion<br/>pkg/uefi/bios.go<br/>BIOS-specific region"]
        me["ME Region"]
        pdr["PDR Region"]
    end
    
    fv["FirmwareVolume<br/>pkg/uefi/firmwarevolume.go<br/>Container with header"]
    
    file["File (FFS)<br/>pkg/uefi/file.go<br/>FFS file with GUID"]
    
    subgraph "Section Types"
        pe32["PE32 Section<br/>Executable code"]
        raw["Raw Section<br/>Binary data"]
        compressed["Compressed Section<br/>LZMA/Brotli/LZ4"]
        guid_defined["GUID-Defined Section<br/>Custom formats"]
        fv_section["Firmware Volume Section<br/>Recursive nesting"]
    end
    
    nvram["NVarStore<br/>pkg/uefi/nvar.go<br/>NVRAM variables"]
    
    flash --> bios
    flash --> me
    flash --> pdr
    
    bios --> fv
    fv --> file
    fv --> nvram
    
    file --> pe32
    file --> raw
    file --> compressed
    file --> guid_defined
    file --> fv_section
    
    fv_section -.recursive.-> fv
```

**UEFI Firmware Structure Mapping**

Key observations:
- **FlashImage**: Top-level container with flash descriptor and multiple regions
- **FirmwareVolume**: Contains files and has a volume header
- **File**: FFS (Firmware File System) file identified by GUID
- **Section**: Files contain one or more sections of different types
- **Recursive Structure**: Sections can contain firmware volumes, enabling nested hierarchies

For detailed UEFI parsing, see [UEFI Firmware System](#3) and [UEFI Parsing Architecture](#3.1).

Sources: [README.md:19-63]()

## Key Capabilities

### 1. Inspection and Analysis

```mermaid
graph LR
    rom["firmware.rom<br/>Binary image"]
    
    parse["Parse<br/>pkg/uefi/parse.go"]
    
    table["Table Visitor<br/>pkg/visitors/table.go<br/>Human-readable display"]
    
    json["JSON Visitor<br/>pkg/visitors/json.go<br/>Machine-readable export"]
    
    validate["Validate Visitor<br/>pkg/visitors/validate.go<br/>Integrity checks"]
    
    rom --> parse
    parse --> table
    parse --> json
    parse --> validate
```

**Firmware Inspection Pipeline**

### 2. Modification Operations

```mermaid
graph LR
    rom["firmware.rom"]
    
    find["Find Visitor<br/>pkg/visitors/find.go<br/>Locate by GUID/name"]
    
    remove["Remove Visitor<br/>pkg/visitors/remove.go<br/>Delete components"]
    
    replace["ReplacePE32 Visitor<br/>pkg/visitors/replacepe32.go<br/>Replace executables"]
    
    assemble["Assemble Visitor<br/>pkg/visitors/assemble.go<br/>Reconstruct binary"]
    
    output["modified.rom"]
    
    rom --> find
    find --> remove
    find --> replace
    remove --> assemble
    replace --> assemble
    assemble --> output
```

**Firmware Modification Pipeline**

### 3. Extraction and Reconstruction

The Extract visitor ([pkg/visitors/extract.go]()) exports firmware to a filesystem directory structure. The ParseDir visitor ([pkg/visitors/parsedir.go]()) reconstructs the directory back into a binary image:

```bash
# Extract to directory
utk firmware.rom extract firmware_dir/

# Modify files in firmware_dir/

# Reconstruct
utk firmware_dir/ save modified.rom
```

For details on assembly operations, see [Assembly and Extraction](#4.4).

### 4. Cryptographic Validation

Fiano validates firmware signatures and checksums:
- **AMD PSB**: RSA-PSS signature verification for AMD Platform Security Processor
- **Intel Boot Guard**: Key signature verification
- **Checksums**: Fletcher CRC32 for AMD firmware

For cryptographic details, see [Cryptographic Verification](#8.1) and [AMD Platform Security Processor (PSB)](#5.1).

Sources: [README.md:19-83]()

## Installation and Requirements

Fiano requires Go 1.13 or later:

```bash
# Install UTK
go install github.com/linuxboot/fiano/cmds/utk@latest

# Install FMAP
go install github.com/linuxboot/fiano/cmds/fmap@latest

# Install CBFS
go install github.com/linuxboot/fiano/cmds/cbfs@latest
```

Executables are installed in `$HOME/go/bin`.

For detailed installation instructions, see [Getting Started](#1.1).

Sources: [README.md:84-96]()

## Development and Testing

Fiano uses CircleCI for continuous integration with the following quality controls:

| Check | Purpose | Configuration |
|-------|---------|---------------|
| `gofmt` | Code formatting | [.circleci/config.yml:38]() |
| `ineffassign` | Unused assignments | [.circleci/config.yml:27-30]() |
| `go test` | Unit tests | [.circleci/config.yml:46]() |
| `go test -race` | Race detection | [.circleci/config.yml:59]() |
| `go test -cover` | Coverage analysis | [.circleci/config.yml:49](), [.circleci/config.yml:67-76]() |
| License checks | License compliance | [.circleci/config.yml:88]() |

Pre-commit hooks are available at [scripts/pre-commit]() to run these checks locally.

For contributing guidelines, see [Contributing and Development](#8.4).

Sources: [.circleci/config.yml:1-89](), [scripts/pre-commit:1-33](), [CONTRIBUTING.md:1-101]()

## Project Structure Summary

```
fiano/
├── cmds/              # Command-line tools
│   ├── utk/          # UEFI Tool Kit
│   ├── fmap/         # Flash map parser
│   ├── cbfs/         # Coreboot tool
│   └── glzma/        # Compression utility
├── pkg/              # Core libraries
│   ├── uefi/         # UEFI parsing (FlashImage, FirmwareVolume, File, Section)
│   ├── visitors/     # Visitor pattern implementations
│   ├── amd/          # AMD firmware (PSB, manifest, APCB)
│   ├── intel/        # Intel firmware (FIT, microcode)
│   ├── cbfs/         # Coreboot File System
│   ├── fmap/         # Flash map structures
│   ├── compression/  # LZMA, LZ4, Brotli
│   ├── guid/         # GUID management
│   └── utk/          # UTK library operations
└── scripts/          # Development scripts
```

This structure separates user-facing commands from reusable library code, enabling both command-line usage and programmatic integration.

Sources: [README.md:1-111](), [.gitignore:1-11]()

---

