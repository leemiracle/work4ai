# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



This page provides installation instructions, basic usage examples, and quick start guidance for the fiano command-line tools. It is designed to help new users get up and running with firmware analysis and manipulation tasks. For a deeper understanding of the repository architecture, see [Architecture Overview](#1.2). For comprehensive documentation on specific tools, see [Command-Line Tools](#2).

## Purpose and Scope

This guide covers:
- **Prerequisites**: Required software and environment setup
- **Installation**: Step-by-step installation of fiano tools
- **Basic Concepts**: Essential terminology and architectural patterns
- **Quick Start**: Practical examples for each command-line tool
- **Common Workflows**: Real-world firmware manipulation scenarios

This page focuses on getting the tools installed and running basic commands. For detailed documentation on specific firmware formats (UEFI, AMD, Intel, Coreboot), see their respective sections in the wiki.

## Prerequisites

**Go Version Requirement**

Fiano requires Go version 1.13 or later. The CI/CD pipeline uses Go 1.22 as verified in [.circleci/config.yml:23]().

```bash
# Verify your Go installation
go version
```

You should see output indicating Go 1.13 or higher.

**Sources:** [README.md:86-87](), [.circleci/config.yml:23]()

## Installation

Fiano uses Go modules for dependency management. The tools are installed directly from the GitHub repository.

### Installing utk (UEFI Tool Kit)

```bash
go install github.com/linuxboot/fiano/cmds/utk@latest
```

### Installing fmap (Flash Map Parser)

```bash
go install github.com/linuxboot/fiano/cmds/fmap@latest
```

### Installing glzma (Compression Tool)

```bash
go install github.com/linuxboot/fiano/cmds/glzma@latest
```

### Verification

The executables are installed in `$HOME/go/bin`. Verify installation:

```bash
# Check utk
utk -h

# Check fmap
fmap

# Check glzma
glzma -h
```

**Sources:** [README.md:84-95]()

---

## Tool Invocation Architecture

```mermaid
graph TB
    User["User"]
    UTK_CMD["utk command<br/>(cmds/utk/utk.go:main)"]
    FMAP_CMD["fmap command<br/>(cmds/fmap/fmap.go:main)"]
    GLZMA_CMD["glzma command<br/>(cmds/glzma/glzma.go:main)"]
    
    UTK_PKG["utk.Run()<br/>(pkg/utk/utk.go)"]
    PARSE_CLI["visitors.ParseCLI()<br/>(pkg/visitors/cli.go:45)"]
    EXEC_CLI["visitors.ExecuteCLI()<br/>(pkg/visitors/cli.go:69)"]
    VISITOR_REG["visitorRegistry<br/>(pkg/visitors/cli.go:17)"]
    
    UEFI_PARSE["uefi.Parse()<br/>Parses firmware image"]
    PARSEDIR["visitors.ParseDir<br/>Parses directory structure"]
    
    VISITOR_IFACE["uefi.Visitor interface<br/>(pkg/uefi/visitor.go:27)"]
    
    User -->|"utk rom.bin table"| UTK_CMD
    User -->|"fmap summary rom.bin"| FMAP_CMD
    User -->|"glzma -d input"| GLZMA_CMD
    
    UTK_CMD -->|"calls utk.Run(args)"| UTK_PKG
    
    UTK_PKG -->|"1. Parse CLI args"| PARSE_CLI
    UTK_PKG -->|"2. Load firmware<br/>(file or directory)"| UEFI_PARSE
    UTK_PKG -->|"2. Load firmware<br/>(file or directory)"| PARSEDIR
    UTK_PKG -->|"3. Execute visitors"| EXEC_CLI
    
    PARSE_CLI -->|"looks up commands"| VISITOR_REG
    PARSE_CLI -->|"returns []Visitor"| EXEC_CLI
    
    EXEC_CLI -->|"calls Run() on each"| VISITOR_IFACE
    
    FMAP_CMD -.->|"directly processes"| UEFI_PARSE
    GLZMA_CMD -.->|"direct I/O<br/>no visitor pattern"| UEFI_PARSE
    
    style UTK_CMD fill:#fff
    style UTK_PKG fill:#fff
    style PARSE_CLI fill:#fff
    style VISITOR_REG fill:#fff
    style VISITOR_IFACE fill:#fff
```

**Tool Invocation Flow**: This diagram shows how command-line tools initialize and delegate to core packages. The `utk` command uses the visitor pattern architecture, while `fmap` and `glzma` have simpler direct processing models.

**Sources:** [cmds/utk/utk.go:99-114](), [pkg/utk/utk.go:17-59](), [pkg/visitors/cli.go:17-76]()

---

## Basic Concepts

### Firmware Interface

All firmware objects implement the `uefi.Firmware` interface, which supports applying visitors for traversal and modification. This interface is central to fiano's architecture.

### Visitor Pattern

Fiano uses the **Visitor Pattern** for all firmware inspection and modification operations. Each operation (display, extract, modify) is implemented as a visitor that traverses the firmware tree.

| Visitor Type | Purpose | Examples |
|--------------|---------|----------|
| Display | Inspect firmware structure | `table`, `json` |
| Extraction | Export components | `extract` |
| Modification | Change firmware content | `find`, `remove`, `replace_pe32` |
| Assembly | Reconstruct firmware | `save` (via `Assemble` visitor) |

### Command Pipeline

The `utk` tool supports **composable command pipelines** where operations are applied left-to-right:

```bash
utk rom.bin find Shell remove DxeCore save modified.rom
```

This pipeline: finds Shell, removes DxeCore, then saves the result.

**Sources:** [pkg/uefi/visitor.go:1-36](), [pkg/visitors/cli.go:44-66](), [README.md:19-63]()

---

## Visitor Registration and Execution

```mermaid
graph TB
    REG_ENTRY["visitorEntry struct<br/>{numArgs, help, createVisitor}"]
    REG_MAP["visitorRegistry map<br/>(pkg/visitors/cli.go:17)"]
    
    REGISTER["RegisterCLI()<br/>(pkg/visitors/cli.go:33)"]
    
    TABLE_INIT["Table visitor<br/>init() function"]
    EXTRACT_INIT["Extract visitor<br/>init() function"]
    FIND_INIT["Find visitor<br/>init() function"]
    SAVE_INIT["Save visitor<br/>init() function"]
    
    PARSE["ParseCLI(args)<br/>(pkg/visitors/cli.go:45)"]
    CREATE["createVisitor(args)<br/>function pointer"]
    
    VISITOR_LIST["[]uefi.Visitor<br/>ordered list"]
    
    EXECUTE["ExecuteCLI(firmware, visitors)<br/>(pkg/visitors/cli.go:69)"]
    
    V_RUN["visitor.Run(firmware)<br/>(uefi.Visitor interface)"]
    
    TABLE_INIT -->|"calls"| REGISTER
    EXTRACT_INIT -->|"calls"| REGISTER
    FIND_INIT -->|"calls"| REGISTER
    SAVE_INIT -->|"calls"| REGISTER
    
    REGISTER -->|"adds entry"| REG_MAP
    REG_ENTRY -->|"stored in"| REG_MAP
    
    PARSE -->|"1. Lookup command"| REG_MAP
    REG_MAP -->|"2. Get createVisitor"| CREATE
    CREATE -->|"3. Instantiate visitor"| VISITOR_LIST
    
    VISITOR_LIST -->|"input"| EXECUTE
    EXECUTE -->|"for each visitor"| V_RUN
    
    style REG_MAP fill:#fff
    style REGISTER fill:#fff
    style PARSE fill:#fff
    style EXECUTE fill:#fff
```

**Visitor Registration Flow**: Each visitor type registers itself at initialization via `init()` functions. The `ParseCLI` function looks up commands in `visitorRegistry` and instantiates visitor objects. `ExecuteCLI` then runs each visitor in sequence.

**Sources:** [pkg/visitors/cli.go:17-76]()

---

## Quick Start: utk (UEFI Tool Kit)

The `utk` command is the primary tool for UEFI firmware manipulation. For comprehensive documentation, see [utk - UEFI Tool Kit](#2.1).

### Display Firmware Structure

**Compact Table View**

```bash
utk firmware.rom table
```

Displays GUIDs, types, and sizes in a human-readable table format using the `Table` visitor.

**JSON Output**

```bash
utk firmware.rom json
```

Outputs complete firmware structure as JSON (excluding binary data) using the `JSON` visitor.

### Search for Components

**Find by Name**

```bash
utk firmware.rom find Shell
```

Searches for files matching "Shell" (regex pattern) and outputs matching components as JSON.

**Find by GUID**

```bash
utk firmware.rom find 12345678-9abc-def0-1234-567890abcdef
```

### Extract Firmware Components

**Extract Everything**

```bash
utk firmware.rom extract output_directory/
```

Extracts entire firmware structure into a directory tree using the `Extract` visitor. Each firmware component becomes a file/directory.

### Modify Firmware

**Remove Components**

```bash
# Remove and pad to maintain offsets
utk firmware.rom remove_pad Shell save modified.rom

# Remove without padding
utk firmware.rom remove Shell save modified.rom
```

**Replace PE32 Executable**

```bash
utk firmware.rom replace_pe32 Shell new_shell.efi save modified.rom
```

Replaces the PE32 section of the Shell file with `new_shell.efi`.

**Insert Components**

```bash
# Insert before another component
utk firmware.rom insert_before Shell new_driver.ffs save modified.rom

# Insert after another component
utk firmware.rom insert_after Shell new_driver.ffs save modified.rom

# Insert at front/end of firmware volume
utk firmware.rom insert_front Shell new_driver.ffs save modified.rom
utk firmware.rom insert_end Shell new_driver.ffs save modified.rom
```

### Command Chaining

Commands are executed **left-to-right**:

```bash
utk firmware.rom \
  remove 12345678-9abc-def0-1234-567890abcdef \
  remove 23830293-3029-3823-0922-328328330939 \
  replace_pe32 Shell linux.efi \
  save modified.rom
```

This pipeline removes two components by GUID, replaces Shell with a Linux EFI binary, then saves the result.

### Reassemble from Directory

After extracting and modifying firmware in a directory:

```bash
utk extracted_directory/ save reassembled.rom
```

The `ParseDir` visitor reads the directory structure, and the `Assemble` visitor reconstructs the binary image.

**Sources:** [README.md:19-63](), [cmds/utk/utk.go:5-57](), [pkg/utk/utk.go:17-59]()

---

## Quick Start: fmap (Flash Map Parser)

The `fmap` tool analyzes and manipulates flash map metadata. For detailed documentation, see [fmap - Flash Map Parser](#2.2).

### Display Flash Map Summary

```bash
fmap summary firmware.rom
```

Outputs human-readable summary of flash map structure including:
- Signature and version information
- Base address and size
- Area definitions (offset, size, name, flags)

### Verify Flash Map

```bash
fmap verify firmware.rom
```

Validates flash map structure and returns exit code 1 if invalid.

### Calculate Checksums

```bash
# MD5 checksum
fmap checksum md5 firmware.rom

# SHA256 checksum
fmap checksum sha256 firmware.rom

# SHA1 checksum
fmap checksum sha1 firmware.rom
```

### Extract Flash Areas

**Extract by Index**

```bash
fmap extract 0 firmware.rom > area0.bin
```

**Extract by Name**

```bash
fmap extract BIOS firmware.rom > bios_region.bin
```

### Export/Import as JSON

**Export to JSON**

```bash
fmap jget flash_map.json firmware.rom
```

Writes JSON representation of flash map to `flash_map.json`.

**Import from JSON**

```bash
fmap jput flash_map.json firmware.rom
```

Replaces flash map in `firmware.rom` with the structure defined in `flash_map.json`.

### Display Usage Statistics

```bash
fmap usage firmware.rom
```

Shows visual representation of flash usage with:
- `.` = full blocks (0xff)
- `0` = zero blocks (0x00)
- `#` = mixed content blocks

**Sources:** [cmds/fmap/fmap.go:1-372](), [README.md:72-82]()

---

## Quick Start: glzma (Compression Tool)

The `glzma` tool compresses and decompresses data using EDK2's LZMA format, commonly used in UEFI sections.

### Decompress Data

```bash
glzma -d -o output.bin input.bin.lzma
```

### Compress Data

```bash
glzma -e -o output.bin.lzma input.bin
```

### Using x86 Filter

The `-f86` flag enables the x86 branch/call/jump filter, which improves compression of x86 executables:

```bash
# Compress with x86 filter
glzma -e -f86 -o output.bin.lzma input.efi

# Decompress with x86 filter
glzma -d -f86 -o output.efi input.bin.lzma
```

| Flag | Purpose |
|------|---------|
| `-d` | Decode (decompress) |
| `-e` | Encode (compress) |
| `-f86` | Use x86 branch/call/jump filter |
| `-o` | Output file path |

**Sources:** [cmds/glzma/glzma.go:1-73](), [README.md:72-82]()

---

## Common Workflows

### Workflow 1: Inspect Unknown Firmware

```bash
# 1. Display high-level structure
utk unknown.rom table

# 2. Get detailed JSON for analysis
utk unknown.rom json > structure.json

# 3. Extract for detailed examination
utk unknown.rom extract firmware_contents/

# 4. Verify flash map (if present)
fmap verify unknown.rom
fmap summary unknown.rom
```

### Workflow 2: Replace a Driver

```bash
# 1. Find the target driver
utk firmware.rom find "MyDriver"

# 2. Replace the PE32 section
utk firmware.rom replace_pe32 "MyDriver" new_driver.efi save modified.rom

# 3. Verify the change
utk modified.rom find "MyDriver"
```

### Workflow 3: Extract, Modify, Reassemble

```bash
# 1. Extract firmware to directory
utk firmware.rom extract working_dir/

# 2. Manually modify files in working_dir/
# (edit JSON metadata, replace binary sections, etc.)

# 3. Reassemble from directory
utk working_dir/ save modified.rom

# 4. Verify the reassembled image
utk modified.rom table
```

**Extract-Assemble Round-Trip Test**

The integration tests verify that extract/assemble produces logically equivalent firmware:

```bash
utk firmware.rom extract dir1/
utk dir1/ save temp.rom
utk temp.rom extract dir2/
# dir1/ and dir2/ should be logically identical
```

**Sources:** [integration/utk_test.go:35-133]()

### Workflow 4: Decompress Firmware Sections

```bash
# 1. Extract compressed section
utk firmware.rom extract sections/

# 2. Find compressed data
# (look for files with .lzma extension in sections/)

# 3. Decompress
glzma -d -o decompressed.bin sections/compressed_section.lzma

# 4. Analyze decompressed content
file decompressed.bin
hexdump -C decompressed.bin | head
```

### Workflow 5: DXE Cleaner - Remove Unnecessary Drivers

The DXE Cleaner removes unnecessary DXE drivers to reduce firmware size and attack surface:

```bash
utk firmware.rom dxecleaner save cleaned.rom
```

This operation uses the `DXECleaner` visitor to identify and remove non-essential drivers.

**Sources:** [README.md:65-70]()

---

## Testing Your Installation

Verify your installation works correctly:

```bash
# Test utk
echo "Testing utk..."
utk -h

# Test fmap  
echo "Testing fmap..."
fmap

# Test glzma
echo "Testing glzma..."
glzma -h
```

If you have test firmware images available, try the basic inspection workflow:

```bash
utk test_firmware.rom table
utk test_firmware.rom json | head -n 50
```

---

## Next Steps

After completing this guide, you should be able to:
- Install and run fiano command-line tools
- Perform basic firmware inspection with `utk table` and `utk json`
- Extract and reassemble firmware images
- Use `fmap` for flash map analysis
- Compress/decompress firmware sections with `glzma`

**For More Information:**

- [Architecture Overview](#1.2) - Understanding fiano's design
- [utk - UEFI Tool Kit](#2.1) - Comprehensive utk documentation
- [Visitor Pattern Framework](#4) - Deep dive into the visitor architecture
- [UEFI Firmware System](#3) - Understanding UEFI structure
- [Testing and Validation](#8.3) - Running tests and contributing

---

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| `command not found: utk` | Ensure `$HOME/go/bin` is in your `PATH` |
| `go: missing go.sum entry` | Run `go mod download && go mod verify` in fiano directory |
| `utk: no such file or directory` | Verify ROM file path is correct |
| Reassembled firmware differs from original | This is expected; use extract/re-extract test for logical comparison |

**Sources:** [README.md:97-110](), [.circleci/config.yml:32-35]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [fiano-logo.svg](fiano-logo.svg)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



## Purpose and Scope

This document describes the high-level architecture of the fiano firmware analysis and manipulation toolkit. It explains how the major subsystems—command-line tools, parsing infrastructure, and the visitor pattern framework—interact to enable firmware inspection, modification, and reconstruction. This page focuses on architectural patterns and component relationships rather than implementation details.

For detailed information about:
- Installation and basic usage, see [Getting Started](#1.1)
- UEFI firmware parsing specifics, see [UEFI Firmware System](#3)
- Visitor pattern details, see [Visitor Pattern Framework](#4)
- AMD/Intel/Coreboot firmware, see sections [5](#5), [6](#6), and [7](#7)

Sources: [README.md:1-111]()

---

## Three-Layer Architecture

The fiano codebase is organized into three distinct architectural layers that separate user interaction, firmware traversal operations, and binary parsing concerns:

```mermaid
graph TB
    subgraph "Layer 1: Command-Line Interface"
        UTK["utk<br/>(UEFI Tool Kit)"]
        FMAP["fmap<br/>(Flash Map Parser)"]
        CBFS["cbfs<br/>(Coreboot Tool)"]
        GLZMA["glzma<br/>(Compression Utility)"]
    end
    
    subgraph "Layer 2: Visitor Framework"
        Table["Table Visitor<br/>Display firmware structure"]
        JSON["JSON Visitor<br/>Machine-readable output"]
        Extract["Extract Visitor<br/>Export to filesystem"]
        Assemble["Assemble Visitor<br/>Reconstruct binary"]
        Find["Find Visitor<br/>Search components"]
        Remove["Remove Visitor<br/>Delete components"]
        Validate["Validate Visitor<br/>Integrity checks"]
    end
    
    subgraph "Layer 3: Firmware Parsers"
        FlashImage["FlashImage<br/>Top-level container"]
        FlashDescriptor["FlashDescriptor<br/>Intel Flash Descriptor"]
        BIOSRegion["BIOSRegion<br/>BIOS region parser"]
        FirmwareVolume["FirmwareVolume<br/>UEFI volume parser"]
        File["File<br/>FFS file parser"]
        Section["Section<br/>Section parser"]
        MERegion["MERegion<br/>ME region parser"]
    end
    
    UTK --> Table
    UTK --> JSON
    UTK --> Extract
    UTK --> Assemble
    UTK --> Find
    UTK --> Remove
    UTK --> Validate
    
    Table --> FlashImage
    Extract --> FlashImage
    Assemble --> FlashImage
    Validate --> FlashImage
    
    FlashImage --> FlashDescriptor
    FlashImage --> BIOSRegion
    FlashImage --> MERegion
    BIOSRegion --> FirmwareVolume
    FirmwareVolume --> File
    File --> Section
```

**Layer 1: Command-Line Tools** provide user-facing commands that orchestrate visitor operations. The `utk` tool is the primary interface for UEFI firmware manipulation, while `fmap` handles flash map metadata, and `cbfs` manages Coreboot filesystem operations.

**Layer 2: Visitor Framework** implements the visitor pattern to perform operations on firmware trees without coupling operation logic to firmware structure. Each visitor implements a specific operation (display, extract, modify, assemble) and can traverse the entire firmware hierarchy.

**Layer 3: Firmware Parsers** parse binary firmware formats into hierarchical in-memory representations. Each parser understands a specific firmware component type and creates structured objects from raw bytes.

Sources: [README.md:19-96](), [pkg/visitors/table.go:1-203](), [pkg/uefi/uefi.go:1-253]()

---

## Core Abstraction: Firmware Interface

All firmware components—from top-level flash images down to individual sections—implement the `Firmware` interface, which defines the contract for tree traversal and manipulation:

```mermaid
graph TB
    subgraph "Firmware Interface"
        Interface["<<interface>> Firmware"]
        Methods["• Buf() []byte<br/>• SetBuf(buf []byte)<br/>• Apply(v Visitor) error<br/>• ApplyChildren(v Visitor) error"]
        Interface --- Methods
    end
    
    subgraph "Concrete Implementations"
        FlashImage["FlashImage"]
        FlashDescriptor["FlashDescriptor"]
        BIOSRegion["BIOSRegion"]
        MERegion["MERegion"]
        RawRegion["RawRegion"]
        FirmwareVolume["FirmwareVolume"]
        File["File"]
        Section["Section"]
        NVarStore["NVarStore"]
        NVar["NVar"]
    end
    
    Interface --> FlashImage
    Interface --> FlashDescriptor
    Interface --> BIOSRegion
    Interface --> MERegion
    Interface --> RawRegion
    Interface --> FirmwareVolume
    Interface --> File
    Interface --> Section
    Interface --> NVarStore
    Interface --> NVar
```

The `Firmware` interface defines four essential methods:

| Method | Purpose |
|--------|---------|
| `Buf() []byte` | Returns the raw binary buffer for this firmware component |
| `SetBuf(buf []byte)` | Updates the raw binary buffer (used during assembly) |
| `Apply(v Visitor) error` | Accepts a visitor and calls `v.Visit(this)` |
| `ApplyChildren(v Visitor) error` | Applies visitor to all direct children, enabling tree traversal |

This interface enables polymorphic operations on heterogeneous firmware trees. A visitor can traverse from a `FlashImage` through `FirmwareVolume` nodes down to `Section` leaves without knowing the specific types involved.

Sources: [pkg/uefi/uefi.go:72-87](), [pkg/uefi/uefi.go:129-139]()

---

## Hierarchical Firmware Representation

Fiano represents firmware as a tree structure where each node corresponds to a logical firmware component. The hierarchy reflects the nested structure of firmware formats:

```mermaid
graph TB
    FlashImage["FlashImage<br/>Parse(buf []byte)"]
    IFD["FlashDescriptor<br/>NewFlashDescriptor()"]
    BIOSReg["BIOSRegion<br/>NewBIOSRegion()"]
    MEReg["MERegion<br/>NewMERegion()"]
    FV1["FirmwareVolume<br/>NewFirmwareVolume()"]
    FV2["FirmwareVolume"]
    File1["File<br/>NewFile()"]
    File2["File"]
    File3["File"]
    Sec1["Section<br/>NewSection()"]
    Sec2["Section"]
    Sec3["Section"]
    SecEnc["Section<br/>(encapsulated FV)"]
    FVNested["FirmwareVolume<br/>(nested)"]
    
    FlashImage --> IFD
    FlashImage --> BIOSReg
    FlashImage --> MEReg
    BIOSReg --> FV1
    BIOSReg --> FV2
    FV1 --> File1
    FV1 --> File2
    File1 --> Sec1
    File1 --> Sec2
    File2 --> Sec3
    Sec3 --> SecEnc
    SecEnc --> FVNested
    FVNested --> File3
```

**Key Hierarchical Relationships:**

1. **FlashImage → Regions**: A flash image contains multiple regions (BIOS, ME, GbE) defined by the Intel Flash Descriptor
2. **BIOSRegion → FirmwareVolumes**: The BIOS region contains one or more UEFI Firmware Volumes
3. **FirmwareVolume → Files**: Each firmware volume contains multiple FFS (Firmware File System) files
4. **File → Sections**: Each file contains sections (PE32 executables, compressed data, UI strings, etc.)
5. **Recursive Nesting**: Sections can contain firmware volumes, enabling arbitrary nesting depth

The hierarchical model is populated during parsing and traversed during visitor operations. Each node stores metadata (headers, GUIDs, offsets) and maintains references to child nodes.

Sources: [pkg/uefi/flash.go:1-200](), [pkg/uefi/firmwarevolume.go:1-297](), [pkg/uefi/file.go:1-510](), [pkg/uefi/section.go:1-510]()

---

## Visitor Pattern Framework

The visitor pattern decouples firmware traversal from operation logic. Instead of embedding operation methods in each firmware class, operations are implemented as separate visitor objects:

```mermaid
graph LR
    subgraph "Visitor Interface"
        VisitorIface["<<interface>> Visitor<br/>Visit(f Firmware) error"]
    end
    
    subgraph "Visitor Implementations"
        Table["Table<br/>Visit(f Firmware)"]
        Assemble["Assemble<br/>Visit(f Firmware)"]
        Extract["Extract<br/>Visit(f Firmware)"]
        Find["Find<br/>Visit(f Firmware)"]
        Remove["Remove<br/>Visit(f Firmware)"]
    end
    
    subgraph "Firmware Tree"
        FirmwareNode["Firmware<br/>Apply(v Visitor)<br/>ApplyChildren(v Visitor)"]
    end
    
    VisitorIface -.implements.-> Table
    VisitorIface -.implements.-> Assemble
    VisitorIface -.implements.-> Extract
    VisitorIface -.implements.-> Find
    VisitorIface -.implements.-> Remove
    
    Table --> FirmwareNode
    Assemble --> FirmwareNode
    Extract --> FirmwareNode
```

**Visitor Traversal Flow:**

```mermaid
sequenceDiagram
    participant User
    participant FlashImage
    participant Visitor
    participant FirmwareVolume
    participant File
    
    User->>FlashImage: Apply(visitor)
    FlashImage->>Visitor: Visit(flashImage)
    Visitor->>FlashImage: ApplyChildren(visitor)
    FlashImage->>FirmwareVolume: Apply(visitor)
    FirmwareVolume->>Visitor: Visit(firmwareVolume)
    Visitor->>FirmwareVolume: ApplyChildren(visitor)
    FirmwareVolume->>File: Apply(visitor)
    File->>Visitor: Visit(file)
    Note over Visitor: Performs operation<br/>on file node
```

Each firmware node implements `Apply()` and `ApplyChildren()`:
- `Apply(v Visitor)` calls `v.Visit(this)` to process the current node
- `ApplyChildren(v Visitor)` recursively calls `Apply(v)` on each child node

This pattern enables operation composition. The `utk` command chains visitors: `utk rom.bin find Shell remove DxeCore save out.bin` creates a pipeline of Find → Remove → Assemble → Save visitors.

Sources: [pkg/uefi/uefi.go:72-87](), [pkg/visitors/table.go:30-33](), [pkg/visitors/assemble.go:31-34]()

---

## Parser Subsystems by Firmware Type

Fiano includes specialized parsers for different firmware formats, each understanding vendor-specific structures:

```mermaid
graph TB
    subgraph "UEFI Parsers"
        UEFI_Flash["FlashImage<br/>NewFlashImage()"]
        UEFI_Desc["FlashDescriptor<br/>FindSignature()"]
        UEFI_BIOS["BIOSRegion<br/>NewBIOSRegion()"]
        UEFI_FV["FirmwareVolume<br/>NewFirmwareVolume()"]
        UEFI_File["File<br/>NewFile()"]
        UEFI_Sec["Section<br/>NewSection()"]
    end
    
    subgraph "Intel-Specific Parsers"
        Intel_IFD["FlashDescriptor<br/>Region/Master tables"]
        Intel_ME["MERegion<br/>NewMERegion()"]
        Intel_FPT["MEFPT<br/>NewMEFPT()<br/>ME partition table"]
        Intel_FIT["FIT<br/>Firmware Interface Table"]
    end
    
    subgraph "AMD-Specific Parsers"
        AMD_FW["AMDFirmware<br/>ParseAMDFirmware()"]
        AMD_PSP["PSPFirmware"]
        AMD_EFS["EmbeddedFirmwareStructure"]
        AMD_Dir["PSPDirectoryTable"]
        AMD_APCB["APCB<br/>Configuration tokens"]
    end
    
    subgraph "Coreboot Parsers"
        CBFS_Img["CBFSImage"]
        CBFS_File["CBFSFile"]
    end
    
    UEFI_Flash --> UEFI_Desc
    UEFI_Flash --> UEFI_BIOS
    UEFI_BIOS --> UEFI_FV
    UEFI_FV --> UEFI_File
    UEFI_File --> UEFI_Sec
    
    Intel_IFD --> Intel_ME
    Intel_ME --> Intel_FPT
```

**UEFI Parser Chain** ([pkg/uefi/]())  
- `Parse()` entry point detects Intel flash signature or falls back to BIOS-only parsing
- `NewFlashImage()` parses Intel Flash Descriptor and creates region objects
- `NewFirmwareVolume()` parses FV headers, block maps, and file entries
- `NewFile()` parses FFS file headers and creates section objects
- `NewSection()` handles compression, encapsulation, and recursive firmware volumes

**Intel ME Parser** ([pkg/uefi/meregion.go:1-247]())  
- `FindMEDescriptor()` searches for `$FPT` signature
- `NewMEFPT()` parses ME Flash Partition Table entries
- Computes free space offset for ME region optimization

**AMD PSB Parser** (not in provided files, referenced in diagrams)  
- Parses Embedded Firmware Structure (EFS)
- Reads PSP and BIOS directory tables
- Validates cryptographic signatures

**Coreboot CBFS Parser** (not in provided files)  
- Parses CBFS master header and file records
- Handles different file types (payload, stage, raw)

Each parser validates structure invariants and populates metadata fields. Parsing failures are logged but often allow partial tree construction.

Sources: [pkg/uefi/uefi.go:167-178](), [pkg/uefi/firmwarevolume.go:194-296](), [pkg/uefi/file.go:428-509](), [pkg/uefi/section.go:356-482](), [pkg/uefi/meregion.go:136-168]()

---

## Tool Integration and Command Pipeline

Command-line tools compose visitors into operation pipelines. The `utk` tool demonstrates this integration:

```mermaid
graph LR
    User["User Command"]
    Parse["Parse ROM<br/>uefi.Parse()"]
    Visitor1["Visitor 1<br/>(e.g., Find)"]
    Visitor2["Visitor 2<br/>(e.g., Remove)"]
    Visitor3["Visitor 3<br/>(e.g., Assemble)"]
    Output["Write Output<br/>os.WriteFile()"]
    
    User --> Parse
    Parse --> Visitor1
    Visitor1 --> Visitor2
    Visitor2 --> Visitor3
    Visitor3 --> Output
```

**Example Pipeline:**  
`utk rom.bin find Shell remove DxeCore save modified.rom`

This command:
1. Parses `rom.bin` into a firmware tree
2. Applies `Find` visitor to locate "Shell" component
3. Applies `Remove` visitor to delete "DxeCore" 
4. Applies `Assemble` visitor to reconstruct binary
5. Writes output to `modified.rom`

**Visitor Registration:**  
Visitors register themselves via `RegisterCLI()` in `init()` functions. This enables dynamic command discovery:

```go
// From pkg/visitors/table.go:189-202
func init() {
    RegisterCLI("table", "print important information", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Table{}, nil
        })
}
```

The CLI framework dispatches commands to registered visitor factories, creating visitor instances with command-line arguments.

Sources: [README.md:19-63](), [pkg/visitors/table.go:189-202](), [pkg/visitors/extract.go:169-178](), [pkg/visitors/validate.go:255-259]()

---

## Data Flow: Parse → Traverse → Assemble

The complete data flow through fiano follows three phases:

```mermaid
graph TB
    subgraph "Phase 1: Parse"
        Binary["ROM Binary<br/>([]byte)"]
        ParseEntry["uefi.Parse()"]
        FlashImg["FlashImage tree"]
        Binary --> ParseEntry
        ParseEntry --> FlashImg
    end
    
    subgraph "Phase 2: Traverse & Modify"
        Visitor["Visitor.Visit()"]
        TreeWalk["Apply()<br/>ApplyChildren()"]
        Modified["Modified Tree"]
        FlashImg --> Visitor
        Visitor --> TreeWalk
        TreeWalk --> Modified
    end
    
    subgraph "Phase 3: Assemble"
        AssembleV["Assemble.Visit()"]
        GenHeader["Generate Headers"]
        Checksum["Compute Checksums"]
        Binary2["Output Binary<br/>([]byte)"]
        Modified --> AssembleV
        AssembleV --> GenHeader
        GenHeader --> Checksum
        Checksum --> Binary2
    end
```

**Phase 1: Parse** ([pkg/uefi/uefi.go:167-178]())  
Binary data flows through parser functions that create structured objects. Each parser reads headers, validates invariants, and recursively parses child components.

**Phase 2: Traverse & Modify** (various visitors)  
Visitors walk the tree via `Apply()` / `ApplyChildren()`. Operations modify tree structure (remove nodes), update metadata (change GUIDs), or extract data (write to filesystem).

**Phase 3: Assemble** ([pkg/visitors/assemble.go:1-502]())  
The `Assemble` visitor reconstructs binary representations:
- Walks tree depth-first to assemble children first
- Generates headers for each component
- Computes checksums (header, body)
- Handles size calculations and extended headers
- Manages alignment requirements

The `Assemble` visitor updates the `useFFS3` flag when encountering large files (>16MB), signaling enclosing firmware volumes to use the FFS3 GUID instead of FFS2.

Sources: [pkg/uefi/uefi.go:167-178](), [pkg/visitors/assemble.go:31-502](), [pkg/visitors/table.go:30-175]()

---

## Type System and Polymorphism

Fiano uses Go interfaces and type switches to handle heterogeneous firmware trees:

```mermaid
graph TB
    subgraph "Compile-Time Interface"
        FirmwareIface["<<interface>> Firmware<br/>Common contract"]
    end
    
    subgraph "Runtime Type Switching"
        Visit["Visitor.Visit(f Firmware)"]
        Switch["switch f := f.(type)"]
        CaseFlash["case *FlashImage:"]
        CaseFV["case *FirmwareVolume:"]
        CaseFile["case *File:"]
        CaseSection["case *Section:"]
    end
    
    FirmwareIface --> Visit
    Visit --> Switch
    Switch --> CaseFlash
    Switch --> CaseFV
    Switch --> CaseFile
    Switch --> CaseSection
```

Visitors use type switches to implement type-specific logic while maintaining interface polymorphism:

```go
// From pkg/visitors/table.go:36-80
func (v *Table) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.FlashImage:
        return v.printFirmware(f, "Image", "", "", 0, 0)
    case *uefi.FirmwareVolume:
        return v.printFirmware(f, "FV", f.String(), f.FVType, ...)
    case *uefi.File:
        return v.printFirmware(f, "File", f.Header.GUID.String(), ...)
    // ...
    }
}
```

This pattern provides:
- **Type Safety**: Compile-time interface guarantees
- **Extensibility**: New firmware types add new cases
- **Flexibility**: Each visitor customizes behavior per type

The `TypedFirmware` wrapper enables JSON marshaling/unmarshaling by storing type information alongside firmware objects.

Sources: [pkg/visitors/table.go:36-80](), [pkg/uefi/uefi.go:90-121](), [pkg/visitors/assemble.go:36-501]()

---

## Summary

The fiano architecture separates concerns across three layers:

1. **Command-Line Layer**: User-facing tools (`utk`, `fmap`, `cbfs`) that orchestrate operations
2. **Visitor Layer**: Operation implementations (`Table`, `Extract`, `Assemble`, `Find`, `Remove`) that traverse firmware trees
3. **Parser Layer**: Format-specific parsers (`FlashImage`, `FirmwareVolume`, `File`, `Section`) that construct hierarchical representations

The `Firmware` interface unifies all firmware components, enabling polymorphic traversal. The visitor pattern decouples operations from structure, allowing flexible composition of commands. Parsers create immutable tree representations that visitors modify, and the `Assemble` visitor reconstructs modified trees into valid binary firmware.

This architecture enables complex firmware manipulation workflows while maintaining clear separation of concerns and extensibility for new firmware formats and operations.

Sources: [README.md:1-111](), [pkg/uefi/uefi.go:1-253](), [pkg/visitors/table.go:1-203](), [pkg/visitors/assemble.go:1-502]()

---

# Page: Command-Line Tools

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



## Purpose and Scope

This page provides an overview of the command-line utilities provided by the fiano project. These tools form the primary user interface for firmware analysis and manipulation operations. Each tool is designed for a specific firmware format or operation: `utk` for UEFI firmware, `fmap` for flash map metadata, `cbfs` for Coreboot firmware, and `glzma` for compression operations.

For detailed documentation of individual tools:
- **utk** (UEFI Tool Kit): See [utk - UEFI Tool Kit](#2.1)
- **fmap** (Flash Map Parser): See [fmap - Flash Map Parser](#2.2)
- **cbfs** (Coreboot Tool): See [cbfs - Coreboot Tool](#2.3)
- **Other tools** (glzma, etc.): See [Other Tools](#2.4)

For information about the visitor pattern framework that powers these tools, see [Visitor Pattern Framework](#4).

## Command-Line Tool Suite

The fiano repository provides four primary command-line tools, each installed as a standalone executable:

| Tool | Primary Purpose | Input Types | Output Formats |
|------|----------------|-------------|----------------|
| `utk` | UEFI firmware manipulation | `.rom` files, directories | Modified ROM, JSON, tables, extracted files |
| `fmap` | Flash map analysis | Flash images with fmap metadata | JSON, checksums, extracted regions |
| `cbfs` | Coreboot filesystem operations | CBFS images | (Tool-specific operations) |
| `glzma` | LZMA compression/decompression | Any file | Compressed/decompressed data |

Sources: [README.md:19-96](), [cmds/utk/utk.go:1-115](), [cmds/fmap/fmap.go:1-373](), [cmds/glzma/glzma.go:1-73]()

## Tool Architecture

### Command Execution Flow

```mermaid
graph TD
    User["User invokes CLI<br/>e.g., 'utk rom.bin table'"]
    ParseArgs["Argument Parser<br/>flag.Parse()"]
    LoadImage["Image Loader<br/>os.ReadFile() or ParseDir"]
    ParseFW["Firmware Parser<br/>uefi.Parse()"]
    CLIParser["CLI Visitor Parser<br/>visitors.ParseCLI()"]
    VisitorReg["Visitor Registry<br/>visitorRegistry map"]
    CreateVis["Visitor Factory<br/>createVisitor()"]
    Execute["Visitor Executor<br/>visitors.ExecuteCLI()"]
    VisitorRun["Visitor.Run()<br/>for each visitor"]
    Result["Output<br/>stdout, modified file, or error"]
    
    User --> ParseArgs
    ParseArgs --> LoadImage
    LoadImage --> ParseFW
    ParseArgs --> CLIParser
    CLIParser --> VisitorReg
    VisitorReg --> CreateVis
    CreateVis --> Execute
    ParseFW --> Execute
    Execute --> VisitorRun
    VisitorRun --> Result
```

Sources: [pkg/utk/utk.go:16-59](), [pkg/visitors/cli.go:44-76](), [cmds/utk/utk.go:59-114]()

### Visitor Registration Mechanism

Each command-line operation is implemented as a visitor that registers itself with the CLI system at initialization time. This architecture enables modular, composable operations.

```mermaid
graph LR
    InitFunc["Visitor init() function<br/>e.g., visitors/table.go"]
    RegCall["RegisterCLI() call<br/>name, help, numArgs, factory"]
    Registry["visitorRegistry map<br/>map[string]visitorEntry"]
    Entry["visitorEntry struct<br/>{numArgs, help, createVisitor}"]
    ParseCLI["ParseCLI() function<br/>reads args, creates visitors"]
    Factory["createVisitor function<br/>returns uefi.Visitor"]
    VisitorInst["Visitor Instance<br/>e.g., &Table{W: os.Stdout}"]
    
    InitFunc --> RegCall
    RegCall --> Registry
    Registry --> Entry
    ParseCLI --> Registry
    Registry --> Factory
    Factory --> VisitorInst
```

Sources: [pkg/visitors/cli.go:29-42](), [pkg/visitors/cli.go:44-66]()

The registration system works as follows:

1. **Registration Phase** (at package initialization): Each visitor calls `RegisterCLI()` with:
   - `name`: Command name (e.g., `"table"`, `"json"`, `"find"`)
   - `help`: Synopsis text displayed in help output
   - `numArgs`: Expected number of command-line arguments
   - `createVisitor`: Factory function that constructs the visitor from arguments

2. **Parsing Phase** (at runtime): `ParseCLI()` processes the argument list:
   - Matches command names to registry entries
   - Validates argument counts
   - Invokes factory functions to create visitor instances
   - Returns a slice of visitors to execute in sequence

3. **Execution Phase**: `ExecuteCLI()` runs each visitor sequentially against the parsed firmware tree

Sources: [pkg/visitors/cli.go:29-93]()

### Backend System Integration

```mermaid
graph TB
    subgraph "Frontend: Command-Line Tools"
        UTK["utk<br/>cmds/utk/utk.go"]
        FMAP["fmap<br/>cmds/fmap/fmap.go"]
        CBFS["cbfs<br/>(tool binary)"]
        GLZMA["glzma<br/>cmds/glzma/glzma.go"]
    end
    
    subgraph "Middle Layer: Core Libraries"
        UTKPkg["utk.Run()<br/>pkg/utk/utk.go"]
        VisitorCLI["visitors.ParseCLI()<br/>visitors.ExecuteCLI()"]
        FmapPkg["fmap.Read()<br/>fmap.Write()"]
        CompressionPkg["compression.Compressor<br/>pkg/compression"]
    end
    
    subgraph "Backend: Parsing & Visitors"
        UEFIParse["uefi.Parse()<br/>pkg/uefi/flash.go"]
        ParseDir["visitors.ParseDir<br/>filesystem -> memory"]
        VisitorImpl["Visitor Implementations<br/>Table, JSON, Find, etc."]
        Assemble["visitors.Assemble<br/>memory -> binary"]
    end
    
    UTK --> UTKPkg
    UTKPkg --> UEFIParse
    UTKPkg --> ParseDir
    UTKPkg --> VisitorCLI
    VisitorCLI --> VisitorImpl
    VisitorImpl --> Assemble
    
    FMAP --> FmapPkg
    
    GLZMA --> CompressionPkg
```

Sources: [cmds/utk/utk.go:99-114](), [pkg/utk/utk.go:16-59](), [cmds/fmap/fmap.go:327-372](), [cmds/glzma/glzma.go:34-72]()

## Installation and Basic Usage

### Installation

All tools are installed using Go's standard package manager:

```bash
# Install utk
go install github.com/linuxboot/fiano/cmds/utk@latest

# Install fmap
go install github.com/linuxboot/fiano/cmds/fmap@latest

# Install other tools
go install github.com/linuxboot/fiano/cmds/glzma@latest
go install github.com/linuxboot/fiano/cmds/cbfs@latest
```

Executables are installed to `$HOME/go/bin`.

Sources: [README.md:84-96]()

### Command Composition Pattern

The `utk` tool supports composable command pipelines where operations are applied left-to-right:

```bash
# Chain multiple operations
utk firmware.rom \
  find Shell \
  remove DxeCore \
  replace_pe32 Shell linux.efi \
  save modified.rom
```

This architecture allows complex manipulations to be expressed as a sequence of simple transformations. Each visitor modifies the in-memory firmware tree before passing control to the next visitor.

Sources: [README.md:19-63](), [cmds/utk/utk.go:5-57](), [pkg/visitors/cli.go:68-76]()

## Command-Line Argument Processing

### UTK Argument Structure

```mermaid
graph LR
    Args["Command-line args<br/>[]string"]
    Input["args[0]<br/>Input file/directory"]
    StatCheck["os.Stat()<br/>IsDir()?"]
    FileLoad["os.ReadFile()<br/>Load ROM binary"]
    DirLoad["ParseDir{BasePath}<br/>Load from filesystem"]
    Parse["uefi.Parse(image)<br/>Binary -> Structure"]
    Ops["args[1:]<br/>Operation sequence"]
    ParseOps["visitors.ParseCLI(ops)<br/>Create visitor chain"]
    Exec["visitors.ExecuteCLI()<br/>Apply visitors"]
    
    Args --> Input
    Args --> Ops
    Input --> StatCheck
    StatCheck -->|"File"| FileLoad
    StatCheck -->|"Directory"| DirLoad
    FileLoad --> Parse
    DirLoad --> Parse
    Ops --> ParseOps
    Parse --> Exec
    ParseOps --> Exec
```

Sources: [pkg/utk/utk.go:16-59](), [cmds/utk/utk.go:74-97]()

### FMAP Argument Structure

The `fmap` tool uses a fixed argument structure: `fmap COMMAND [ARGS...] FILE`

| Command | Arguments | Purpose |
|---------|-----------|---------|
| `checksum` | hash algorithm (`md5`, `sha1`, `sha256`) | Calculate flash map checksum |
| `extract` | index or area name | Extract specific flash region |
| `jget` | JSON output file | Export flash map to JSON |
| `jput` | JSON input file | Import flash map from JSON |
| `summary` | (none) | Print human-readable summary |
| `usage` | (none) | Display flash usage statistics |
| `verify` | (none) | Validate flash map integrity |

Sources: [cmds/fmap/fmap.go:5-61](), [README.md:72-82]()

## Visitor Pattern Integration

### Visitor Interface Contract

All command-line operations implement the `Visitor` interface defined in [pkg/uefi/visitor.go:27-36]():

```
type Visitor interface {
    Run(Firmware) error   // Setup, execute Visit(), teardown
    Visit(Firmware) error // Core operation logic
}
```

The separation between `Run()` and `Visit()` allows visitors to perform initialization and cleanup around the core traversal logic.

Sources: [pkg/uefi/visitor.go:1-36]()

### Command Registration Example

Each visitor registers itself via an `init()` function. The registration maps command names to visitor factory functions:

```
// Pseudocode structure (not actual code)
func init() {
    RegisterCLI(
        "command_name",           // CLI command
        "help text synopsis",     // Help message
        numExpectedArgs,          // Argument count
        func(args []string) (uefi.Visitor, error) {
            // Parse args and construct visitor
            return &VisitorType{...}, nil
        },
    )
}
```

The registry data structure in [pkg/visitors/cli.go:17-23]() stores:
- `numArgs`: Expected argument count for validation
- `help`: Synopsis text for usage display
- `createVisitor`: Factory function that constructs the visitor

Sources: [pkg/visitors/cli.go:17-42]()

## Error Handling and Exit Codes

Tools follow standard Unix conventions:
- Exit code `0`: Successful operation
- Exit code `1`: Operational error (parsing failure, file not found, etc.)
- Exit code `2`: Usage error (invalid arguments, unknown command)

Error messages are printed to stderr, while normal output goes to stdout.

Sources: [cmds/utk/utk.go:99-114](), [cmds/fmap/fmap.go:318-325]()

## Testing Infrastructure

The integration test suite validates command-line tool behavior by executing full command pipelines and comparing results:

### Extract-Assemble-Extract Pattern

The primary integration test validates that firmware can be round-tripped through extract and assemble operations:

```mermaid
graph LR
    ROM1["Original ROM<br/>test.rom"]
    Extract1["utk extract dir1"]
    Dir1["Directory 1<br/>Extracted files"]
    Assemble["utk save tmp.rom"]
    TmpROM["Temporary ROM<br/>tmp.rom"]
    Extract2["utk extract dir2"]
    Dir2["Directory 2<br/>Re-extracted files"]
    Compare["Compare dir1 vs dir2<br/>Must be identical"]
    
    ROM1 --> Extract1
    Extract1 --> Dir1
    Dir1 --> Assemble
    Assemble --> TmpROM
    TmpROM --> Extract2
    Extract2 --> Dir2
    Dir1 --> Compare
    Dir2 --> Compare
```

This test validates that:
1. Extraction produces correct filesystem representation
2. Assembly reconstructs logically equivalent firmware
3. Re-extraction produces identical results (proving correctness)

Note: Bitwise equality is not guaranteed due to compression algorithm differences, so the test compares the extracted representations instead.

Sources: [integration/utk_test.go:35-133]()

### JSON Regression Testing

A second integration test validates that JSON output remains stable across code changes. Golden JSON files are checked into the repository and compared against current output:

```bash
# Regenerate golden file after intentional changes
utk integration/roms/OVMF.rom json > integration/roms/OVMF.json

# Test compares output against golden file
diff integration/roms/OVMF.json <generated_output>
```

Sources: [integration/utk_test.go:135-184]()

## Tool Summary Table

| Tool | Entry Point | Core Package | Key Functions | Visitor Integration |
|------|-------------|--------------|---------------|---------------------|
| `utk` | [cmds/utk/utk.go:99-114]() | [pkg/utk/utk.go:16-59]() | `utk.Run()`, `uefi.Parse()` | Full visitor framework |
| `fmap` | [cmds/fmap/fmap.go:327-372]() | `pkg/fmap` | `fmap.Read()`, `fmap.Write()` | No visitor pattern |
| `glzma` | [cmds/glzma/glzma.go:34-72]() | `pkg/compression` | `Compressor.Encode()`, `Compressor.Decode()` | No visitor pattern |
| `cbfs` | Tool binary | `pkg/cbfs` | CBFS-specific operations | (See [cbfs - Coreboot Tool](#2.3)) |

Sources: [cmds/utk/utk.go:1-115](), [cmds/fmap/fmap.go:1-373](), [cmds/glzma/glzma.go:1-73]()

## Continuous Integration

All command-line tools are tested in the CI pipeline defined in [.circleci/config.yml:1-89](). The pipeline includes:

- **clean-code**: Code formatting (`gofmt`), linting, dependency verification
- **test**: Unit tests for all packages (`go test ./...`)
- **race**: Race condition detection (`go test -race ./...`)
- **coverage**: Code coverage reporting (uploaded to CodeCov)
- **check_licenses**: License header validation

The pre-commit script at [scripts/pre-commit:1-33]() enforces local quality checks before pushing.

Sources: [.circleci/config.yml:1-89](), [scripts/pre-commit:1-33](), [README.md:1-111]()

---

# Page: utk - UEFI Tool Kit

# utk - UEFI Tool Kit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



## Overview

`utk` (UEFI Tool Kit) is the primary command-line tool in the fiano repository for inspecting, extracting, modifying, and reassembling UEFI firmware images. It provides a pipeline-based interface where multiple operations can be chained together to perform complex firmware manipulation tasks. The tool operates on both binary firmware images (`.rom` files) and extracted directory structures, enabling round-trip extraction and reconstruction workflows.

For information about other command-line tools in the fiano ecosystem, see [Other Tools](#2.4). For details on the underlying UEFI parsing system, see [UEFI Parsing Architecture](#3.1). For the visitor pattern framework that powers utk's operations, see [Visitor Pattern Framework](#4).

## Command-Line Syntax

The basic syntax for `utk` is:

```
utk [flags] <file|directory> [operation [args]...]
```

Where:
- `<file|directory>` is either a firmware image file (e.g., `winterfell.rom`) or an extracted directory
- `[operation [args]...]` is zero or more operations to perform in sequence

### Global Flags

| Flag | Type | Description |
|------|------|-------------|
| `--erase-polarity` | string | Set erase polarity (valid values: `''`, `'0x00'`, `'0xFF'`) |

The erase polarity flag affects how empty regions are interpreted and how padding is applied during firmware reconstruction. When not specified, the tool auto-detects the polarity from the firmware image.

Sources: [cmds/utk/utk.go:74-97](), [pkg/uefi/uefi.go:51-70]()

## Operation Pipeline Architecture

```mermaid
graph TB
    CLI["utk winterfell.rom<br/>table remove Shell save output.rom"]
    
    subgraph "Command Parsing - cmds/utk/utk.go"
        ParseArgs["parseArguments()"]
        ParseFlags["Parse --flags"]
        ExtractPath["Extract firmware path"]
        ExtractOps["Extract operations"]
    end
    
    subgraph "Execution Entry - pkg/utk/utk.go"
        UtkRun["utk.Run(args)"]
        LoadFirmware["Load Firmware"]
        CheckType{"File or<br/>Directory?"}
        ParseFile["os.ReadFile()<br/>uefi.Parse()"]
        ParseDir["visitors.ParseDir.Parse()"]
        AssembleDir["visitors.Assemble.Run()"]
    end
    
    subgraph "Visitor Pipeline - pkg/visitors/cli.go"
        ParseCLI["visitors.ParseCLI(args)"]
        CreateVisitors["Create Visitor instances"]
        ExecuteCLI["visitors.ExecuteCLI(firmware, visitors)"]
        ApplyLoop["Apply each Visitor.Run()"]
    end
    
    subgraph "Visitor Execution - pkg/uefi/uefi.go"
        VisitorRun["Visitor.Run(firmware)"]
        FirmwareApply["firmware.Apply(visitor)"]
        VisitorVisit["Visitor.Visit(firmware)"]
        ApplyChildren["firmware.ApplyChildren(visitor)"]
        Traverse["Recursively traverse<br/>firmware tree"]
    end
    
    CLI --> ParseArgs
    ParseArgs --> ParseFlags
    ParseArgs --> ExtractPath
    ParseArgs --> ExtractOps
    
    ParseArgs --> UtkRun
    UtkRun --> LoadFirmware
    LoadFirmware --> CheckType
    CheckType -->|"File"| ParseFile
    CheckType -->|"Directory"| ParseDir
    ParseDir --> AssembleDir
    
    ParseFile --> ParseCLI
    AssembleDir --> ParseCLI
    ExtractOps --> ParseCLI
    
    ParseCLI --> CreateVisitors
    CreateVisitors --> ExecuteCLI
    ExecuteCLI --> ApplyLoop
    
    ApplyLoop --> VisitorRun
    VisitorRun --> FirmwareApply
    FirmwareApply --> VisitorVisit
    VisitorVisit --> ApplyChildren
    ApplyChildren --> Traverse
    Traverse --> VisitorVisit
```

Sources: [cmds/utk/utk.go:59-114](), [pkg/utk/utk.go:16-59](), [pkg/visitors/cli.go:44-76](), [pkg/uefi/visitor.go:7-36]()

**Pipeline Processing Model:**

1. **Argument Parsing**: The main function in `cmds/utk/utk.go` parses command-line flags and arguments, separating the firmware path from operation specifications.

2. **Firmware Loading**: The `utk.Run()` function in `pkg/utk/utk.go` determines whether the input is a file or directory. Files are parsed directly using `uefi.Parse()`, while directories are reconstructed using the `ParseDir` visitor followed by the `Assemble` visitor.

3. **Visitor Creation**: The `visitors.ParseCLI()` function in `pkg/visitors/cli.go` parses operation names and arguments, creating a sequence of `Visitor` instances from the registry.

4. **Sequential Execution**: Each visitor is applied to the firmware tree in order via `visitors.ExecuteCLI()`. Visitors can read, modify, or output the firmware structure.

## Available Operations

All operations are registered via `visitors.RegisterCLI()` in their respective implementation files. The registry maps operation names to factory functions that create visitor instances.

### Display Operations

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `table` | none | Display firmware structure as human-readable table |
| `layout-table` | none | Show top-level firmware volume layout with offsets/sizes |
| `layout-table-full` | none | Show complete firmware layout with all offsets/sizes |
| `scan` | none | Scan for GUIDs in firmware and display matches |
| `json` | none | Output entire firmware structure as JSON |

Display operations produce output to stdout and do not modify the firmware structure. The `table` operation is the most commonly used for quick inspection.

Sources: [pkg/visitors/table.go:189-202](), [pkg/visitors/json.go]()

### Extraction Operations

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `extract` | `<directory>` | Extract all firmware components to directory |
| `dump` | `<guid\|name> <file>` | Dump a single file to disk by GUID or name |

The `extract` operation creates a directory structure mirroring the firmware hierarchy. Each component is written as a binary file with a `summary.json` metadata file at the root enabling reconstruction. The `--force` and `--remove` flags control behavior when the output directory exists.

Sources: [pkg/visitors/extract.go:22-178](), [README.md:58-59]()

### Search Operations

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `find` | `<guid\|name>` | Find files matching GUID or name pattern (regex) |

The `find` operation searches the firmware tree for files whose GUID or UI section name matches the provided regular expression. Matching files are output as JSON to stdout.

Sources: [README.md:34]()

### Modification Operations

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `remove` | `<guid\|name>` | Remove first file matching GUID or name |
| `remove_pad` | `<guid\|name>` | Remove file and pad to maintain offsets |
| `replace_pe32` | `<guid\|name> <file>` | Replace PE32 section contents |
| `insert_before` | `<guid\|name> <file>` | Insert file before target |
| `insert_after` | `<guid\|name> <file>` | Insert file after target |
| `insert_front` | `<guid\|name> <file>` | Insert file at firmware volume start |
| `insert_end` | `<guid\|name> <file>` | Insert file at firmware volume end |
| `dxecleaner` | `<json-config>` | Remove unnecessary DXE drivers |

Modification operations alter the firmware structure in memory. Changes are not persisted to disk unless followed by a `save` operation. The `remove_pad` operation maintains byte offsets by replacing the removed file with padding, which is important for position-dependent firmware.

Sources: [README.md:44-56](), [README.md:65-70]()

### Assembly and Persistence Operations

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `save` | `<output-file>` | Assemble and write firmware to file |

The `save` operation triggers the `Assemble` visitor to reconstruct the firmware image from the in-memory tree structure, then writes the result to the specified file. This operation can save either modified firmware or firmware reconstructed from an extracted directory.

Sources: [README.md:62](), [pkg/visitors/assemble.go]()

### Validation Operations

| Operation | Arguments | Description |
|-----------|-----------|-------------|
| `validate` | none | Perform integrity checks on firmware |

The `validate` operation checks firmware structure integrity, including checksums, size fields, GUID validity, and region boundaries. Errors are accumulated and reported at the end.

Sources: [pkg/visitors/validate.go:17-259]()

## Operation Implementation via Visitor Pattern

```mermaid
graph TB
    subgraph "Visitor Registry - pkg/visitors/cli.go"
        Registry["visitorRegistry<br/>map[string]visitorEntry"]
        RegEntry["visitorEntry:<br/>- numArgs<br/>- help<br/>- createVisitor func"]
        RegisterCLI["RegisterCLI(name, help,<br/>numArgs, createVisitor)"]
    end
    
    subgraph "Visitor Interface - pkg/uefi/visitor.go"
        VisitorIface["type Visitor interface:<br/>- Run(Firmware) error<br/>- Visit(Firmware) error"]
    end
    
    subgraph "Concrete Visitors"
        Table["Table<br/>pkg/visitors/table.go"]
        Extract["Extract<br/>pkg/visitors/extract.go"]
        Find["Find<br/>pkg/visitors/find.go"]
        Remove["Remove<br/>pkg/visitors/remove.go"]
        ReplacePE32["ReplacePE32<br/>pkg/visitors/replace.go"]
        Assemble["Assemble<br/>pkg/visitors/assemble.go"]
        Validate["Validate<br/>pkg/visitors/validate.go"]
        JSON["JSON<br/>pkg/visitors/json.go"]
    end
    
    subgraph "Visitor Lifecycle"
        Init["init() function<br/>in each visitor file"]
        Create["createVisitor(args)"]
        VRun["visitor.Run(firmware)"]
        VVisit["visitor.Visit(firmware)"]
        TypeSwitch["switch f := f.(type)<br/>case *FlashImage:<br/>case *FirmwareVolume:<br/>case *File:<br/>case *Section:"]
        Recurse["f.ApplyChildren(visitor)"]
    end
    
    Registry --> RegEntry
    RegisterCLI --> Registry
    RegEntry --> Create
    
    VisitorIface -.implements.-> Table
    VisitorIface -.implements.-> Extract
    VisitorIface -.implements.-> Find
    VisitorIface -.implements.-> Remove
    VisitorIface -.implements.-> ReplacePE32
    VisitorIface -.implements.-> Assemble
    VisitorIface -.implements.-> Validate
    VisitorIface -.implements.-> JSON
    
    Init --> RegisterCLI
    Create --> VRun
    VRun --> VVisit
    VVisit --> TypeSwitch
    TypeSwitch --> Recurse
    Recurse --> VVisit
```

Sources: [pkg/visitors/cli.go:17-93](), [pkg/uefi/visitor.go:1-36](), [pkg/visitors/table.go:189-202]()

**Visitor Registration Pattern:**

Each visitor implementation file includes an `init()` function that calls `visitors.RegisterCLI()` to register the operation. For example, the `table` operation is registered in `pkg/visitors/table.go`:

```go
func init() {
    RegisterCLI("table", "print out important information in a pretty table", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Table{}, nil
        })
}
```

The registration includes:
- **name**: Command-line operation name
- **help**: Description shown in help text
- **numArgs**: Number of required arguments
- **createVisitor**: Factory function to instantiate the visitor

## Common Workflows

### Workflow 1: Inspection and Analysis

```mermaid
graph LR
    ROM["firmware.rom"]
    Table["utk firmware.rom table"]
    Output1["Human-readable<br/>component list"]
    
    ROM --> Table
    Table --> Output1
    
    ROM2["firmware.rom"]
    JSON["utk firmware.rom json"]
    Output2["Machine-readable<br/>JSON structure"]
    
    ROM2 --> JSON
    JSON --> Output2
    
    ROM3["firmware.rom"]
    Find["utk firmware.rom<br/>find Shell"]
    Output3["Shell component<br/>details (JSON)"]
    
    ROM3 --> Find
    Find --> Output3
```

Sources: [README.md:24-38](), [integration/utk_test.go:143-184]()

**Inspection Operations** allow read-only analysis of firmware without modification:

1. **Table View**: `utk winterfell.rom table` displays a hierarchical view of firmware components with GUIDs, types, and sizes. The output uses indentation to show nesting relationships.

2. **JSON Export**: `utk winterfell.rom json` outputs the complete parsed firmware structure as JSON, suitable for programmatic analysis or integration with other tools.

3. **Component Search**: `utk winterfell.rom find Shell` searches for components matching the regex pattern "Shell" and outputs matching components as JSON.

### Workflow 2: Extract and Reassemble

```mermaid
graph TB
    ROM["firmware.rom"]
    Extract["utk firmware.rom<br/>extract output_dir/"]
    
    subgraph "output_dir/"
        Summary["summary.json<br/>(metadata)"]
        IFD["ifd/<br/>flashdescriptor.bin"]
        BIOS["bios/<br/>firmware volumes"]
        ME["me/<br/>meregion.bin"]
        FV1["0x1000/<br/>fvh.bin + files"]
        FV2["0x2000/<br/>fvh.bin + files"]
    end
    
    Modify["Manual file<br/>modification"]
    
    Assemble["utk output_dir/<br/>save modified.rom"]
    NewROM["modified.rom"]
    
    Verify["utk modified.rom<br/>extract verify_dir/"]
    Compare["Compare<br/>output_dir/ and verify_dir/"]
    
    ROM --> Extract
    Extract --> Summary
    Extract --> IFD
    Extract --> BIOS
    Extract --> ME
    BIOS --> FV1
    BIOS --> FV2
    
    FV1 --> Modify
    Modify --> Assemble
    Assemble --> NewROM
    
    NewROM --> Verify
    Verify --> Compare
```

Sources: [README.md:58-63](), [integration/utk_test.go:47-133](), [pkg/visitors/extract.go:22-178](), [pkg/visitors/parsedir.go:15-97]()

**Extract-Modify-Assemble Workflow:**

1. **Extraction**: `utk firmware.rom extract output_dir/` creates a directory structure where each firmware component is extracted to a separate file. The hierarchy mirrors the firmware structure (FlashImage → Regions → FirmwareVolumes → Files → Sections). A `summary.json` file at the root contains metadata for reconstruction.

2. **Modification**: Files in the extracted directory can be modified directly using standard tools. For example, a PE32 executable can be replaced, or configuration sections can be edited.

3. **Assembly**: `utk output_dir/ save modified.rom` reconstructs the firmware image from the directory. The `ParseDir` visitor reads `summary.json` to rebuild the firmware tree, then the `Assemble` visitor converts it back to binary format.

4. **Verification**: The integration test in `integration/utk_test.go` validates round-trip integrity by extracting twice and comparing the results. This ensures the reassembled firmware is logically equivalent to the original.

**Important Notes:**
- The reassembled firmware may not be byte-identical to the original due to different compression choices, but it is logically equivalent.
- The `summary.json` file is critical for reconstruction and must not be modified unless you understand the firmware structure.

### Workflow 3: Modification Pipeline

```mermaid
graph LR
    ROM["firmware.rom"]
    
    subgraph "Pipeline: utk firmware.rom remove A remove B replace_pe32 Shell linux.efi save out.rom"
        Find1["Find component<br/>matching 'A'"]
        Remove1["Remove<br/>component A"]
        Find2["Find component<br/>matching 'B'"]
        Remove2["Remove<br/>component B"]
        Find3["Find 'Shell'"]
        Replace["Replace PE32<br/>section with<br/>linux.efi"]
        Assemble["Assemble<br/>firmware"]
        Write["Write to<br/>out.rom"]
    end
    
    NewROM["out.rom<br/>(modified)"]
    
    ROM --> Find1
    Find1 --> Remove1
    Remove1 --> Find2
    Find2 --> Remove2
    Remove2 --> Find3
    Find3 --> Replace
    Replace --> Assemble
    Assemble --> Write
    Write --> NewROM
```

Sources: [README.md:51-56]()

**Chained Modification Operations:**

Multiple operations can be chained in a single command to perform complex modifications. Each operation receives the modified firmware tree from the previous operation. The example `utk winterfell.rom remove A remove B replace_pe32 Shell linux.efi save out.rom` demonstrates:

1. **First Remove**: Finds and removes the first file matching GUID or name "A"
2. **Second Remove**: Finds and removes the first file matching GUID or name "B"
3. **Replace PE32**: Finds the file matching "Shell", locates its PE32 section, and replaces its contents with the `linux.efi` binary
4. **Save**: Assembles the modified firmware and writes to `out.rom`

This pipeline approach enables complex transformations with a single command invocation, avoiding multiple parse/assemble cycles.

### Workflow 4: Component Insertion

```mermaid
graph TB
    ROM["firmware.rom"]
    
    subgraph "Firmware Volume (before)"
        File1["File A"]
        Shell["Shell"]
        File2["File B"]
    end
    
    subgraph "Operations"
        InsertBefore["utk rom<br/>insert_before Shell<br/>new.ffs"]
        InsertAfter["utk rom<br/>insert_after Shell<br/>new.ffs"]
        InsertFront["utk rom<br/>insert_front Shell<br/>new.ffs"]
        InsertEnd["utk rom<br/>insert_end Shell<br/>new.ffs"]
    end
    
    subgraph "Result: insert_before"
        File1b["File A"]
        NewFile1["new.ffs"]
        Shellb["Shell"]
        File2b["File B"]
    end
    
    subgraph "Result: insert_after"
        File1c["File A"]
        Shellc["Shell"]
        NewFile2["new.ffs"]
        File2c["File B"]
    end
    
    subgraph "Result: insert_front"
        NewFile3["new.ffs"]
        File1d["File A"]
        Shelld["Shell"]
        File2d["File B"]
    end
    
    subgraph "Result: insert_end"
        File1e["File A"]
        Shelle["Shell"]
        File2e["File B"]
        NewFile4["new.ffs"]
    end
    
    ROM --> InsertBefore
    ROM --> InsertAfter
    ROM --> InsertFront
    ROM --> InsertEnd
    
    InsertBefore --> NewFile1
    InsertAfter --> NewFile2
    InsertFront --> NewFile3
    InsertEnd --> NewFile4
```

Sources: [README.md:39-46]()

**File Insertion Operations:**

The insertion operations add a new FFS file (Firmware File System file) to a firmware volume. The target firmware volume is identified by finding a file within it (e.g., "Shell" identifies the volume containing the Shell file).

- **insert_before**: Inserts the new file immediately before the target file
- **insert_after**: Inserts the new file immediately after the target file
- **insert_front**: Inserts the new file at the beginning of the firmware volume
- **insert_end**: Inserts the new file at the end of the firmware volume

These operations are useful for adding new drivers or applications to firmware without replacing existing components.

## Table Visitor Output Format

The `table` visitor produces hierarchical output showing the firmware structure. Understanding this format is essential for interpreting firmware layout.

### Standard Table Format

```
Node          GUID/Name                                     Type                Size
Image                                                                           0x1000000
  IFD                                                                           0x1000
  BIOS                                                                          0xc00000
    FV      7A9354D9-0468-444A-81CE-0BF617D890DF           EFI_FV_FILETYPE...  0x84000
      File  9E21FD93-9C72-4C15-8C4B-E77F1DB2D792           EFI_FV_FILETYPE_... 0x125637
        Sec                                                EFI_SECTION_GUID... 0x125617
          Sec                                              EFI_SECTION_RAW     0x20
          Sec                                              EFI_SECTION_FIRM... 0x1255f7
```

**Column Descriptions:**

| Column | Description |
|--------|-------------|
| Node | Firmware component type (Image, IFD, BIOS, FV, File, Sec, etc.) |
| GUID/Name | Component identifier (GUID for files, name for typed components) |
| Type | Specific type enumeration (e.g., `EFI_FV_FILETYPE_DRIVER`) |
| Size | Component size in hexadecimal bytes |

Indentation represents hierarchy: child components are indented further than their parents.

Sources: [pkg/visitors/table.go:18-187]()

### Layout Table Format

The `layout-table` operation adds offset information, useful for understanding physical firmware layout:

```
Node          GUID/Name/Type            Offset      Size
Image                                   0x00000000  0x1000000
  IFD                                   0x00000000  0x00001000
  BIOS                                  0x00001000  0x00c00000
    FV      7A9354D9-...                0x00001000  0x00084000
      Free                              0x0007e000  0x00007000
```

The offset column shows the absolute position in the flash image where each component begins.

Sources: [pkg/visitors/table.go:178-183](), [pkg/visitors/table.go:193-197]()

## Input Modes

`utk` supports two distinct input modes with different processing paths:

### File Input Mode

```mermaid
graph LR
    FileInput["firmware.rom<br/>(binary file)"]
    ReadFile["os.ReadFile()"]
    Buffer["[]byte buffer"]
    Parse["uefi.Parse(buffer)"]
    Tree["Firmware tree<br/>(in memory)"]
    Visitors["Apply visitors"]
    
    FileInput --> ReadFile
    ReadFile --> Buffer
    Buffer --> Parse
    Parse --> Tree
    Tree --> Visitors
```

When the input path is a file, `utk.Run()` reads the entire file into memory and parses it using `uefi.Parse()`. This function detects the firmware type (Intel flash image, UEFI image, etc.) and constructs an in-memory tree representation.

Sources: [pkg/utk/utk.go:45-54]()

### Directory Input Mode

```mermaid
graph LR
    DirInput["extracted/<br/>(directory)"]
    CheckDir["os.Stat()<br/>IsDir()"]
    ParseDir["visitors.ParseDir.Parse()"]
    ReadJSON["Read summary.json"]
    Unmarshal["uefi.UnmarshalFirmware()"]
    Tree["Firmware tree<br/>(structure only)"]
    ReadBinaries["Read binary files"]
    PopulateBuffers["Populate Buf() fields"]
    FullTree["Complete tree"]
    Assemble["visitors.Assemble.Run()"]
    Visitors["Apply visitors"]
    
    DirInput --> CheckDir
    CheckDir --> ParseDir
    ParseDir --> ReadJSON
    ReadJSON --> Unmarshal
    Unmarshal --> Tree
    Tree --> ReadBinaries
    ReadBinaries --> PopulateBuffers
    PopulateBuffers --> FullTree
    FullTree --> Assemble
    Assemble --> Visitors
```

When the input is a directory (created by a previous `extract` operation), the processing is more complex:

1. **Structure Reconstruction**: `ParseDir.Parse()` reads `summary.json` and uses `uefi.UnmarshalFirmware()` to reconstruct the firmware tree structure.

2. **Binary Population**: `ParseDir.Visit()` traverses the tree and reads binary files from disk to populate the `Buf()` field of each firmware component.

3. **Assembly**: The `Assemble` visitor is automatically applied to recompute sizes, checksums, and offsets based on the current tree structure.

4. **Operation Application**: Subsequent visitor operations are then applied to the fully-reconstructed firmware.

This mode enables the extract-modify-reassemble workflow, where firmware components are edited as files and then reconstructed.

Sources: [pkg/utk/utk.go:33-44](), [pkg/visitors/parsedir.go:25-96]()

## Error Handling and Validation

`utk` operations can fail at various stages. Understanding error conditions helps diagnose issues:

### Parsing Errors

If `uefi.Parse()` fails to recognize the firmware format, it returns an error. Common causes:
- Corrupted firmware image
- Unsupported firmware format
- Truncated file

### Visitor Errors

Each visitor's `Visit()` method can return an error. For example:
- `find` returns an error if no component matches the pattern
- `remove` returns an error if the target component is not found
- `save` returns an error if assembly fails or the output file cannot be written

### Validation Operation

The `validate` operation performs extensive integrity checks and accumulates all errors rather than failing on the first issue. This provides a comprehensive view of firmware problems:

```go
type Validate struct {
    W io.Writer
    Errors []error
}
```

After visiting the entire firmware tree, if `Validate.Errors` is non-empty, all errors are printed and the program exits with status 1.

Sources: [pkg/visitors/validate.go:17-259]()

## Performance Considerations

### Memory Usage

`utk` loads the entire firmware image into memory and constructs an in-memory tree. For large firmware images (e.g., 16MB+), this can consume significant memory. Each firmware component stores its buffer via the `Buf()` method, and nested components (e.g., compressed sections) may have multiple copies of data.

The `ReadOnly` mode (disabled by default) can reduce memory usage for inspection-only operations, but it must not be used for modification workflows.

Sources: [pkg/uefi/uefi.go:18-32]()

### Compression and Decompression

UEFI firmware extensively uses compression (LZMA, LZ4, Brotli). During parsing, compressed sections are automatically decompressed. During assembly, sections are recompressed. The compression/decompression cycle is the most CPU-intensive part of the extract-reassemble workflow.

The `DisableDecompression` flag (disabled by default) can skip decompression, but this prevents modification of compressed content.

Sources: [pkg/uefi/uefi.go:26-31]()

## Integration Testing

The `integration/utk_test.go` file provides comprehensive tests of `utk` workflows. These tests demonstrate expected behavior and serve as examples:

### TestExtractAssembleExtract

This test validates round-trip integrity:

1. Extract firmware to `dir1/`
2. Assemble `dir1/` to `tmp.rom`
3. Extract `tmp.rom` to `dir2/`
4. Compare `dir1/` and `dir2/` recursively

The test removes size fields from JSON files before comparison because reassembly may change component sizes due to different compression algorithms. If the directories match (ignoring size fields), the round-trip is successful.

Sources: [integration/utk_test.go:47-133]()

### TestRegressionJson

This test validates JSON output stability:

1. Parse a known firmware image
2. Generate JSON output
3. Compare against golden JSON file

When firmware parsing logic changes, the golden JSON files must be regenerated using:
```
utk integration/roms/OVMF.rom json > integration/roms/OVMF.json
```

This allows reviewers to see how code changes affect the parsed firmware tree.

Sources: [integration/utk_test.go:143-184]()

## Advanced Usage Patterns

### Scripted Firmware Analysis

`utk`'s JSON output can be processed by other tools for automated analysis:

```bash
# Extract all PE32 sections from firmware
utk firmware.rom json | jq '.Elements[].Value.Files[]? | 
    select(.Sections[]?.Type == "EFI_SECTION_PE32") | 
    .Header.GUID.GUID'
```

### Batch Processing

Multiple operations can be scripted:

```bash
#!/bin/bash
for rom in *.rom; do
    echo "Processing $rom"
    utk "$rom" table > "${rom}.table.txt"
    utk "$rom" validate || echo "$rom has validation errors"
done
```

### Conditional Modification

The `find` operation outputs JSON to stdout, which can be tested in scripts:

```bash
if utk firmware.rom find NetworkStack | grep -q "GUID"; then
    echo "Network stack present, removing..."
    utk firmware.rom remove NetworkStack save modified.rom
fi
```

## Relationship to Other Components

`utk` orchestrates several key components from the fiano repository:

- **UEFI Parser** ([#3.1](#3.1)): Converts binary firmware to in-memory tree structures
- **Visitor Framework** ([#4](#4)): Provides the extensible operation architecture
- **Firmware Types** ([#3.2](#3.2), [#3.3](#3.3), [#3.4](#3.4)): Defines the firmware component types that utk operates on
- **Assembly System** ([#4.4](#4.4)): Reconstructs binary firmware from modified trees

This modular architecture allows `utk` to be a thin CLI wrapper around powerful, reusable firmware manipulation libraries.

---

# Page: fmap - Flash Map Parser

# fmap - Flash Map Parser

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



The `fmap` command-line tool parses and manipulates flash map (FMAP) metadata structures embedded in firmware images. Flash maps provide a standardized way to describe the layout of regions within a flash chip, enabling tools to locate and extract specific firmware components without hardcoded offsets.

For UEFI firmware manipulation, see [utk - UEFI Tool Kit](#2.1). For Coreboot-specific operations, see [cbfs - Coreboot Tool](#2.3).

---

## Flash Map Concepts

A flash map is a data structure that describes the organization of a firmware image into named regions. Each region (called an "area") has an offset, size, name, and flags. Flash maps are commonly used in Coreboot and ChromeOS firmware to enable flexible firmware layouts and runtime region identification.

### Flash Map Structure Components

| Component | Description | Purpose |
|-----------|-------------|---------|
| Signature | Magic bytes identifying the flash map | Located via signature search in firmware |
| Base | Physical base address of the flash | Address translation for region access |
| Size | Total size of the flash chip | Bounds checking for regions |
| Name | Human-readable flash map name | Identification and documentation |
| Areas | Array of region descriptors | Defines the memory layout |

### Area (Region) Properties

| Property | Type | Description |
|----------|------|-------------|
| Offset | uint32 | Byte offset from flash start |
| Size | uint32 | Size of the region in bytes |
| Name | string | Region identifier (e.g., "BIOS", "RW_LEGACY") |
| Flags | uint16 | Region attributes (static, compressed, RO) |

**Diagram: Flash Map Structure**
```mermaid
graph TD
    Flash["Flash Image Binary"]
    Search["Signature Search"]
    FMap["FMap Structure"]
    Meta["Metadata"]
    Areas["Areas Array"]
    Area1["Area[0]<br/>Name: 'SI_BIOS'<br/>Offset: 0x200000<br/>Size: 0x400000"]
    Area2["Area[1]<br/>Name: 'RW_LEGACY'<br/>Offset: 0x600000<br/>Size: 0x100000"]
    Area3["Area[n]<br/>More regions..."]
    
    Flash --> Search
    Search --> FMap
    FMap --> Meta
    FMap --> Areas
    Areas --> Area1
    Areas --> Area2
    Areas --> Area3
    
    Meta -.contains.-> MetaFields["Signature<br/>Base Address<br/>Total Size<br/>Flash Name"]
```

Sources: [cmds/fmap/fmap.go:1-28](), [README.md:72-82]()

---

## Command Architecture

The `fmap` tool provides eight commands for working with flash maps. Each command has a specific purpose and operates on the flash map metadata or the underlying flash image.

**Diagram: fmap Command Structure**
```mermaid
graph LR
    User["User"]
    Main["main()"]
    CmdMap["cmds map"]
    
    Checksum["checksum<br/>Hash regions"]
    Extract["extract<br/>Read region data"]
    Jget["jget<br/>Export JSON"]
    Jput["jput<br/>Import JSON"]
    Summary["summary<br/>Human-readable"]
    Usage["usage<br/>Visual block map"]
    Jusage["jusage<br/>JSON block map"]
    Verify["verify<br/>Validate layout"]
    
    Read["fmap.Read()"]
    Write["fmap.Write()"]
    FMapStruct["*fmap.FMap"]
    MetaStruct["*fmap.Metadata"]
    
    User --> Main
    Main --> CmdMap
    CmdMap --> Checksum
    CmdMap --> Extract
    CmdMap --> Jget
    CmdMap --> Jput
    CmdMap --> Summary
    CmdMap --> Usage
    CmdMap --> Jusage
    CmdMap --> Verify
    
    Read --> FMapStruct
    Read --> MetaStruct
    Write --> FMapStruct
    Write --> MetaStruct
    
    Checksum -.uses.-> Read
    Extract -.uses.-> Read
    Jget -.uses.-> Read
    Jput -.uses.-> Write
    Summary -.uses.-> Read
    Usage -.reads.-> Flash["Flash File"]
    Jusage -.reads.-> Flash
    Verify -.uses.-> Read
```

Sources: [cmds/fmap/fmap.go:48-61](), [cmds/fmap/fmap.go:327-372]()

---

## Command Reference

### checksum

Computes a cryptographic hash of flash map regions.

**Synopsis:**
```
fmap checksum [md5|sha1|sha256] FILE
```

**Behavior:**
- Parses the flash map from `FILE`
- Computes the specified hash over all defined regions
- Prints the hexadecimal hash to stdout

**Implementation:** The command uses the `Checksum()` method from the `fmap.FMap` type, which accepts a hash function implementing the `hash.Hash` interface.

**Supported hash functions:**
- `md5`: MD5 hash (128-bit)
- `sha1`: SHA-1 hash (160-bit)
- `sha256`: SHA-256 hash (256-bit)

Sources: [cmds/fmap/fmap.go:70-74](), [cmds/fmap/fmap.go:82-97]()

---

### extract

Extracts the contents of a specific flash map region to stdout.

**Synopsis:**
```
fmap extract [index|name] FILE
```

**Parameters:**
- `index|name`: Either a numeric area index or an area name string
- `FILE`: Flash image containing the flash map

**Behavior:**
1. Attempts to parse the argument as an integer index
2. If parsing fails, treats it as an area name and searches for a matching region
3. Reads the region data using `ReadArea()`
4. Writes the raw bytes to stdout

**Example usage:**
```bash
# Extract by index
fmap extract 0 firmware.rom > region0.bin

# Extract by name
fmap extract RW_LEGACY firmware.rom > legacy.bin
```

Sources: [cmds/fmap/fmap.go:100-114]()

---

### jget

Exports the flash map structure to a JSON file.

**Synopsis:**
```
fmap jget JSONFILE FILE
```

**Output format:**
The JSON contains two top-level objects:
- `FMap`: The flash map structure with signature, base, size, name, and areas
- `Metadata`: Discovery metadata including the offset where the flash map was found

**JSON schema:**
```json
{
  "FMap": {
    "Signature": "...",
    "Base": 0,
    "Size": 0,
    "Name": "...",
    "Areas": [...]
  },
  "Metadata": {
    "Start": 0
  }
}
```

Sources: [cmds/fmap/fmap.go:117-124](), [cmds/fmap/fmap.go:76-79]()

---

### jput

Replaces the flash map in a firmware image with one from a JSON file.

**Synopsis:**
```
fmap jput JSONFILE FILE
```

**Behavior:**
1. Reads the JSON file created by `jget`
2. Unmarshals both `FMap` and `Metadata` structures
3. Writes the flash map back to the firmware image using `fmap.Write()`

**Warning:** This modifies the firmware image in-place. Ensure you have backups before using this command.

Sources: [cmds/fmap/fmap.go:127-143]()

---

### summary

Prints a human-readable summary of the flash map structure.

**Synopsis:**
```
fmap summary FILE
```

**Output format:**
```
Fmap found at 0x500:
    Signature:  __FMAP__
    VerMajor:   1
    VerMinor:   0
    Base:       0xff000000
    Size:       0x1000000
    Name:       FLASH
    NAreas:     5
    Areas[0]:
        Offset:  0x0
        Size:    0x200000
        Name:    SI_DESC
        Flags:   0x1 (STATIC)
    Areas[1]:
        ...
```

**Implementation:** Uses Go's `text/template` package to format the output, including a custom `FlagNames` function to decode flag bits into human-readable strings.

Sources: [cmds/fmap/fmap.go:146-172]()

---

### usage

Displays a visual block-level usage map of the flash chip.

**Synopsis:**
```
fmap usage FILE
```

**Output format:**
```
Legend: '.' - full (0xff), '0' - zero (0x00), '#' - mixed
0x000000: .......0......######..........
0x020000: ################..............
...
Blocks:       2560 (100.0%)
Full (0xff):  1024 (40.0%)
Empty (0x00): 512 (20.0%)
Mixed:        1024 (40.0%)
```

**Behavior:**
- Reads the flash in 4KB blocks
- Classifies each block as full (all 0xFF), empty (all 0x00), or mixed
- Displays 32 blocks per row with visual indicators
- Prints summary statistics

**Use case:** Quick visual assessment of flash utilization and identifying unused space.

Sources: [cmds/fmap/fmap.go:175-231]()

---

### jusage

Machine-readable version of the `usage` command, outputting JSON.

**Synopsis:**
```
fmap jusage FILE
```

**Output format:**
```json
{
  "layout": [
    {
      "address": "0x000000",
      "entries": ["full", "zero", "used", "used", ...]
    }
  ],
  "blocks": 2560,
  "full": 1024,
  "zero": 512,
  "used": 1024
}
```

**Use case:** Programmatic analysis of flash utilization patterns.

Sources: [cmds/fmap/fmap.go:246-304]()

---

### verify

Validates the flash map structure for consistency errors.

**Synopsis:**
```
fmap verify FILE
```

**Return codes:**
- `0`: Flash map is valid
- `1`: Flash map contains errors

**Validation checks:**
- Each area's offset + size does not exceed the flash map's total size
- Areas do not extend beyond the flash boundaries

**Output:** Errors are printed to stderr with details about which areas are out of range.

Sources: [cmds/fmap/fmap.go:307-316]()

---

## Data Flow

**Diagram: fmap Data Flow**
```mermaid
graph TB
    subgraph Input["Input Sources"]
        FW["Firmware Binary<br/>(FILE)"]
        JSON["JSON File<br/>(JSONFILE)"]
    end
    
    subgraph Parsing["Parsing Layer"]
        Read["fmap.Read()<br/>Searches for signature"]
        Parse["Unmarshal JSON"]
    end
    
    subgraph Core["Core Data Structures"]
        FMapObj["fmap.FMap<br/>In-memory representation"]
        MetaObj["fmap.Metadata<br/>Discovery information"]
    end
    
    subgraph Operations["Operations"]
        Checksum["Hash calculation"]
        ReadArea["Region extraction"]
        Transform["Modification"]
        Validate["Consistency checks"]
    end
    
    subgraph Output["Output"]
        StdOut["stdout<br/>Binary data"]
        JSONOut["JSON File"]
        Summary["Text report"]
        FWOut["Modified firmware"]
    end
    
    FW --> Read
    JSON --> Parse
    
    Read --> FMapObj
    Read --> MetaObj
    Parse --> FMapObj
    Parse --> MetaObj
    
    FMapObj --> Checksum
    FMapObj --> ReadArea
    FMapObj --> Transform
    FMapObj --> Validate
    
    MetaObj -.provides context.-> Operations
    
    Checksum --> StdOut
    ReadArea --> StdOut
    Transform --> JSONOut
    Transform --> FWOut
    Validate --> Summary
    Checksum --> Summary
```

Sources: [cmds/fmap/fmap.go:63-68](), [cmds/fmap/fmap.go:327-372]()

---

## Implementation Details

### Command Dispatch Table

The `fmap` tool uses a command dispatch table to route subcommands to their handler functions. Each entry specifies:
- Number of required arguments
- Whether to open the file
- Whether to parse the flash map
- Handler function

**Command table structure:**
```go
var cmds = map[string]struct {
    nArgs               int
    openFile, parseFMap bool
    f                   func(a cmdArgs) error
}
```

| Command | nArgs | openFile | parseFMap | Function |
|---------|-------|----------|-----------|----------|
| checksum | 1 | true | true | `checksum()` |
| extract | 1 | true | true | `extract()` |
| jget | 1 | true | true | `jsonGet()` |
| jput | 1 | false | false | `jsonPut()` |
| summary | 0 | true | true | `summary()` |
| usage | 0 | true | false | `usage()` |
| jusage | 0 | true | false | `jusage()` |
| verify | 0 | true | true | `verify()` |

**Optimization:** Commands like `usage` and `jusage` do not parse the flash map because they only need to read the raw flash contents for block-level analysis.

Sources: [cmds/fmap/fmap.go:48-61]()

---

### Command Arguments Structure

All command handlers receive a `cmdArgs` structure:

```go
type cmdArgs struct {
    args []string      // Command-specific arguments
    f    *fmap.FMap    // Parsed flash map (optional)
    m    *fmap.Metadata // Discovery metadata (optional)
    r    *os.File      // Open file handle (optional)
}
```

The `main()` function populates this structure based on the command's dispatch table entry before invoking the handler.

Sources: [cmds/fmap/fmap.go:63-68]()

---

### Flash Map Discovery

The `fmap.Read()` function searches for the flash map signature (`__FMAP__`) in the firmware binary and returns both the parsed structure and metadata about where it was found.

**Discovery process:**
1. Scan firmware binary for magic signature
2. Parse flash map structure at discovered offset
3. Return `*fmap.FMap` and `*fmap.Metadata` with discovery offset

Sources: [cmds/fmap/fmap.go:360-365]()

---

## Usage Patterns

### Inspecting Flash Layout

```bash
# Get human-readable summary
fmap summary firmware.rom

# Export to JSON for programmatic access
fmap jget layout.json firmware.rom

# Verify layout is valid
fmap verify firmware.rom
```

### Extracting Regions

```bash
# Extract by name
fmap extract BIOS firmware.rom > bios.bin

# Extract by index
fmap extract 0 firmware.rom > region0.bin

# Calculate hash of extracted region
fmap checksum sha256 firmware.rom
```

### Analyzing Flash Utilization

```bash
# Visual utilization map
fmap usage firmware.rom

# Machine-readable utilization data
fmap jusage firmware.rom > utilization.json
```

### Modifying Flash Maps

```bash
# Export current flash map
fmap jget original.json firmware.rom

# Edit the JSON file (modify offsets, sizes, names)
vim original.json

# Write modified flash map back
fmap jput modified.json firmware.rom
```

Sources: [README.md:72-82]()

---

## Integration with Other Tools

**Diagram: fmap in the Fiano Ecosystem**
```mermaid
graph LR
    subgraph Tools["Command-Line Tools"]
        UTK["utk<br/>UEFI manipulation"]
        FMAP["fmap<br/>Flash map parsing"]
        CBFS["cbfs<br/>Coreboot FS"]
        GLZMA["glzma<br/>Compression"]
    end
    
    subgraph Images["Firmware Images"]
        UEFI["UEFI Firmware<br/>with Flash Map"]
        Coreboot["Coreboot Firmware<br/>with FMAP"]
        Generic["Generic Flash<br/>with FMAP"]
    end
    
    subgraph Workflows["Common Workflows"]
        W1["1. Use fmap to locate regions"]
        W2["2. Use utk to parse UEFI content"]
        W3["3. Use cbfs for Coreboot content"]
    end
    
    FMAP --> UEFI
    FMAP --> Coreboot
    FMAP --> Generic
    
    UTK --> UEFI
    CBFS --> Coreboot
    GLZMA -.decompression.-> UTK
    GLZMA -.decompression.-> CBFS
    
    W1 --> W2
    W1 --> W3
```

### Relationship with utk

While `fmap` operates on flash-level metadata describing regions, `utk` operates on the UEFI structures within those regions. A typical workflow:

1. Use `fmap summary` to identify the BIOS region offset and size
2. Use `fmap extract BIOS` to extract the BIOS region
3. Use `utk` to parse and manipulate the UEFI firmware in that region

### Relationship with glzma

Some flash map regions may contain compressed data. The `glzma` tool can decompress LZMA-compressed regions extracted by `fmap`.

```bash
# Extract compressed region
fmap extract COMPRESSED_DATA firmware.rom > compressed.bin

# Decompress using glzma
glzma -d -o decompressed.bin compressed.bin
```

Sources: [README.md:19-94]()

---

## Error Handling

The `fmap` tool returns non-zero exit codes on errors:
- Invalid command name
- Wrong number of arguments
- File not found
- Flash map signature not found
- Invalid flash map structure
- Area out of bounds (for `verify` command)

Error messages are printed to stderr via the `log` package.

Sources: [cmds/fmap/fmap.go:327-372]()

---

## Installation

Install `fmap` using Go:

```bash
go install github.com/linuxboot/fiano/cmds/fmap@latest
```

The executable is installed in `$HOME/go/bin` (or `$GOPATH/bin`).

Sources: [README.md:84-95]()

---

# Page: cbfs - Coreboot Tool

# cbfs - Coreboot Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/golangci-lint.yml](.github/workflows/golangci-lint.yml)
- [.golangci.yml](.golangci.yml)
- [cmds/cbfs/cbfs.go](cmds/cbfs/cbfs.go)
- [cmds/cbfs/cbfs_test.go](cmds/cbfs/cbfs_test.go)
- [cmds/cbfs/testdata/coreboot.rom](cmds/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/cbfs.go](pkg/cbfs/cbfs.go)
- [pkg/cbfs/data.go](pkg/cbfs/data.go)
- [pkg/cbfs/empty.go](pkg/cbfs/empty.go)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/fns.go](pkg/cbfs/fns.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/master.go](pkg/cbfs/master.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



## Purpose and Scope

The `cbfs` command-line tool provides inspection and extraction capabilities for Coreboot File System (CBFS) images. CBFS is the file system used by Coreboot firmware to store and organize firmware components such as stages, payloads, configuration data, and microcode. This tool enables firmware analysts to examine CBFS contents, extract individual components, and understand the structure of Coreboot firmware images.

For manipulation of UEFI firmware, see [utk - UEFI Tool Kit](#2.1). For general Coreboot firmware parsing concepts, see [Coreboot Firmware System](#7).

## Command-Line Usage

The `cbfs` tool operates on firmware image files and supports three primary operations:

```
cbfs <firmware-file> <command>
```

**Available Commands:**

| Command | Description | Example |
|---------|-------------|---------|
| `list` | Display human-readable table of CBFS contents | `cbfs rom.bin list` |
| `json` | Output CBFS structure as JSON | `cbfs rom.bin json` |
| `extract <dir>` | Extract all CBFS files to directory | `cbfs rom.bin extract output/` |

The tool automatically decompresses files during extraction, supporting LZMA and LZ4 compression formats.

Sources: [cmds/cbfs/cbfs.go:26-86]()

## Architecture Overview

```mermaid
graph TB
    CLI["cbfs CLI Tool<br/>(cmds/cbfs/cbfs.go)"]
    Open["Open()<br/>(pkg/cbfs/cbfs.go)"]
    NewImage["NewImage()<br/>(pkg/cbfs/image.go)"]
    
    subgraph "CBFS Package Core"
        Image["Image struct<br/>- FMAP<br/>- FMAPMetadata<br/>- Area<br/>- Segs []ReadWriter<br/>- Data []byte"]
        File["File struct<br/>- FileHeader<br/>- RecordStart<br/>- Name<br/>- Attr<br/>- FData"]
    end
    
    subgraph "FMAP Integration"
        FMAPRead["fmap.Read()<br/>(pkg/fmap)"]
        FMAPArea["FMAP Area<br/>COREBOOT region"]
    end
    
    subgraph "File Type Registry"
        SegReader["SegReader<br/>Type -> Constructor"]
        RegisterFileReader["RegisterFileReader()"]
    end
    
    subgraph "File Type Handlers"
        Master["MasterRecord<br/>TypeMaster (0x2)"]
        Stage["StageRecord<br/>TypeStage (0x11)"]
        Payload["PayloadRecord<br/>TypeSELF (0x20)"]
        Empty["EmptyRecord<br/>TypeDeleted"]
        Unknown["UnknownRecord"]
    end
    
    CLI --> Open
    Open --> NewImage
    NewImage --> FMAPRead
    FMAPRead --> FMAPArea
    NewImage --> Image
    Image --> File
    
    NewImage --> SegReader
    SegReader --> Master
    SegReader --> Stage
    SegReader --> Payload
    SegReader --> Empty
    SegReader -.fallback.-> Unknown
    
    Master -.implements.-> ReadWriter["ReadWriter interface<br/>- GetFile()<br/>- String()<br/>- Read()<br/>- Write()"]
    Stage -.implements.-> ReadWriter
    Payload -.implements.-> ReadWriter
    Empty -.implements.-> ReadWriter
```

**Architecture Description:**

The tool uses a layered architecture where the CLI delegates to the CBFS package for parsing and manipulation. The core `Image` structure represents the entire CBFS, containing multiple segments (`Segs`) that implement the `ReadWriter` interface. Each file type (master header, stage, payload, etc.) has a dedicated record structure and handler registered in the `SegReaders` map.

Sources: [cmds/cbfs/cbfs.go:1-93](), [pkg/cbfs/image.go:1-206](), [pkg/cbfs/types.go:1-332]()

## CBFS Image Parsing Flow

```mermaid
sequenceDiagram
    participant CLI as cbfs CLI
    participant Open as Open()
    participant NewImage as NewImage()
    participant FMAP as fmap.Read()
    participant Loop as File Parse Loop
    participant NewFile as NewFile()
    participant SegReader as SegReader Registry
    participant Handler as File Type Handler
    
    CLI->>Open: os.Open(filename)
    Open->>NewImage: ReadSeeker
    NewImage->>NewImage: io.ReadAll()
    NewImage->>FMAP: Read flash map
    FMAP-->>NewImage: FMAP with Areas
    NewImage->>NewImage: Find "COREBOOT" area
    
    loop For each file in COREBOOT area
        NewImage->>Loop: Seek to offset
        Loop->>NewFile: Parse file header
        NewFile->>NewFile: Read FileHeader magic
        NewFile->>NewFile: ReadName()
        NewFile->>NewFile: ReadAttributes()
        NewFile->>NewFile: ReadData()
        NewFile-->>Loop: File struct
        Loop->>SegReader: Lookup by file type
        SegReader-->>Loop: SegReader.New constructor
        Loop->>Handler: Create record from File
        Handler->>Handler: Read() subheader
        Handler-->>Loop: ReadWriter record
        Loop->>NewImage: Append to Segs
    end
    
    NewImage-->>Open: Image struct
    Open-->>CLI: Image
```

**Parsing Process:**

1. **FMAP Discovery**: The tool first locates the Flash Map (FMAP) structure to identify firmware regions
2. **COREBOOT Region**: Within the FMAP, it specifically searches for the "COREBOOT" area containing CBFS data
3. **File Header Scanning**: Starting at offset 0, the tool scans for CBFS file headers (magic `LARCHIVE`)
4. **Type-Specific Parsing**: Each file type has a registered handler that reads type-specific subheaders
5. **Alignment**: Files are aligned to 16-byte boundaries; scanning continues until the end of the COREBOOT area

Sources: [pkg/cbfs/image.go:34-104](), [pkg/cbfs/file.go:30-67]()

## CBFS File Structure

```mermaid
graph LR
    subgraph "CBFS File Layout"
        FileHeader["FileHeader (24 bytes)<br/>- Magic: LARCHIVE<br/>- Size: uint32<br/>- Type: FileType<br/>- AttrOffset: uint32<br/>- SubHeaderOffset: uint32"]
        Name["Name<br/>(variable length,<br/>NULL-terminated)"]
        Attrs["Attributes<br/>(optional,<br/>variable length)"]
        SubHeader["Type-Specific<br/>SubHeader<br/>(e.g., StageHeader)"]
        Data["File Data<br/>(Size bytes)"]
    end
    
    FileHeader --> Name
    Name --> Attrs
    Attrs --> SubHeader
    SubHeader --> Data
    
    style FileHeader fill:#e1f5ff
    style SubHeader fill:#fff4e1
```

**File Header Fields:**

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| Magic | [8]byte | 0 | `"LARCHIVE"` (0x4C 0x41 0x52 0x43 0x48 0x49 0x56 0x45) |
| Size | uint32 | 8 | Size of file data in bytes |
| Type | FileType | 12 | File type identifier (see FileType constants) |
| AttrOffset | uint32 | 16 | Offset to attributes from header start (0 if none) |
| SubHeaderOffset | uint32 | 20 | Offset to file data/subheader from header start |

**File Types:**

| Type Constant | Value | Description |
|---------------|-------|-------------|
| TypeMaster | 0x2 | CBFS master header |
| TypeStage | 0x11 | Coreboot stage (executable) |
| TypeSELF | 0x20 | Simple ELF payload |
| TypeRaw | 0x50 | Raw data file |
| TypeMicroCode | 0x53 | Intel microcode update |
| TypeBootBlock | 0x1 | Bootblock code |
| TypeDeleted/TypeDeleted2 | 0x0/0xFFFFFFFF | Empty/deleted space |

Sources: [pkg/cbfs/types.go:70-96](), [pkg/cbfs/types.go:34-61](), [pkg/cbfs/file.go:30-67]()

## File Type Handler Registration

```mermaid
graph TB
    subgraph "Initialization Phase"
        Init1["init() in master.go<br/>RegisterFileReader()"]
        Init2["init() in stage.go<br/>RegisterFileReader()"]
        Init3["init() in payload.go<br/>RegisterFileReader()"]
        Init4["init() in empty.go<br/>RegisterFileReader()"]
    end
    
    subgraph "Registry"
        SegReaders["SegReaders map<br/>FileType -> *SegReader"]
    end
    
    subgraph "SegReader Structure"
        SR["SegReader{<br/>Type: FileType<br/>Name: string<br/>New: func(*File) ReadWriter<br/>}"]
    end
    
    subgraph "Constructors"
        NewMaster["NewMaster(*File)<br/>-> *MasterRecord"]
        NewStage["NewStageRecord(*File)<br/>-> *StageRecord"]
        NewPayload["NewPayloadRecord(*File)<br/>-> *PayloadRecord"]
        NewEmpty["NewEmptyRecord(*File)<br/>-> *EmptyRecord"]
    end
    
    Init1 --> SegReaders
    Init2 --> SegReaders
    Init3 --> SegReaders
    Init4 --> SegReaders
    
    SegReaders --> SR
    SR --> NewMaster
    SR --> NewStage
    SR --> NewPayload
    SR --> NewEmpty
```

**Registration Mechanism:**

Each file type handler registers itself during package initialization using `RegisterFileReader()`. This populates the `SegReaders` map which is consulted during parsing to determine which constructor to invoke for a given file type. If no handler is registered for a type, a generic `UnknownRecord` is created.

Sources: [pkg/cbfs/image.go:25-32](), [pkg/cbfs/master.go:13-17](), [pkg/cbfs/stage.go:13-19](), [pkg/cbfs/payload.go:14-18](), [pkg/cbfs/empty.go:12-19]()

## Compression Support

```mermaid
graph TB
    File["File struct<br/>FData []byte"]
    
    subgraph "Compression Detection"
        FindAttr["FindAttribute(Compressed)<br/>-> FileAttrCompression"]
        CompType["Compression()<br/>Returns: None, LZMA, LZ4"]
    end
    
    subgraph "Decompression"
        Decompress["Decompress()"]
        LZMA["compression.LZMA.Decode()"]
        LZ4["compression.LZ4.Decode()"]
        Raw["Return FData as-is"]
    end
    
    File --> FindAttr
    FindAttr --> CompType
    
    CompType --> Decompress
    Decompress --> LZMA
    Decompress --> LZ4
    Decompress --> Raw
    
    LZMA --> Decompressed["Decompressed []byte"]
    LZ4 --> Decompressed
    Raw --> Decompressed
```

**Compression Attributes:**

CBFS files may have a `Compressed` attribute tag (0x42435a4c) that indicates compression. The `FileAttrCompression` structure contains:
- `Compression`: Algorithm type (None=0, LZMA=1, LZ4=2)
- `DecompressedSize`: Original uncompressed size

The `Decompress()` method automatically detects compression and applies the appropriate decompressor.

Sources: [pkg/cbfs/file.go:166-197](), [pkg/cbfs/types.go:134-139]()

## Extraction Operation

```mermaid
sequenceDiagram
    participant CLI as cbfs extract
    participant Image as Image struct
    participant File as File struct
    participant Decompress as Decompress()
    participant FS as Filesystem
    
    CLI->>Image: Access Segs []ReadWriter
    
    loop For each segment
        Image->>File: GetFile()
        File->>File: Check Type (skip if Deleted)
        File->>File: Compression()
        File->>Decompress: Decompress FData
        Decompress-->>File: decompressed data
        File->>FS: WriteFile(filename, data)
        FS-->>File: success
    end
    
    Image-->>CLI: All files extracted
```

**Extraction Process:**

1. **Iterate Segments**: Loop through all `ReadWriter` segments in the image
2. **Skip Deleted**: Check if file type is `TypeDeleted` or `TypeDeleted2`, skip if true
3. **Get Metadata**: Extract file name, offset, and compression type
4. **Decompress**: Call `Decompress()` to get uncompressed data
5. **Write File**: Write to filesystem with sanitized filename (replace `/` with `_`)
6. **Log Progress**: Output extraction details including offset and compression

Sources: [cmds/cbfs/cbfs.go:49-80]()

## Output Formats

### List Format

The `list` command produces a human-readable table using the `String()` method of the `Image` struct:

```
FMAP REGIOName: COREBOOT
Name                           Offset     Type           Size   Comp
cbfs master header             0x0        cbfs header        32 none
fallback/romstage              0x80       stage           15812 none
fallback/ramstage              0x3ec0     stage           52417 none
```

Each row displays:
- **Name**: CBFS file name (32 characters wide)
- **Offset**: Starting offset within COREBOOT region (8 characters)
- **Type**: File type string (24 characters)
- **Size**: File data size in bytes (8 characters)
- **Comp**: Compression algorithm (4 characters)

Sources: [pkg/cbfs/image.go:149-157](), [pkg/cbfs/fns.go:117-119]()

### JSON Format

The `json` command produces structured JSON output via `MarshalJSON()` implementations:

```json
{
  "Offset": 512,
  "Segments": [
    {
      "Name": "cbfs master header",
      "Start": 0,
      "Size": 32,
      "Type": "cbfs header",
      "Compression": "none"
    },
    {
      "Name": "fallback/romstage",
      "Start": 128,
      "Size": 15812,
      "Type": "stage",
      "Compression": "none"
    }
  ]
}
```

Each record type implements custom `MarshalJSON()` to provide structured output with appropriate fields.

Sources: [pkg/cbfs/image.go:145-147](), [pkg/cbfs/file.go:20-28](), [pkg/cbfs/payload.go:73-82]()

## Master Header Structure

```mermaid
graph TB
    subgraph "MasterRecord"
        File["File<br/>FileHeader"]
        MasterHeader["MasterHeader<br/>- Magic: 0x4f524243 (ORBC)<br/>- Version: 0x31313132 (1112)<br/>- RomSize: uint32<br/>- BootBlockSize: uint32<br/>- Align: 64 bytes<br/>- Offset: uint32<br/>- Architecture: uint32"]
    end
    
    File --> MasterHeader
    
    style MasterHeader fill:#ffe1e1
```

The CBFS master header (type 0x2) is always the first file in a CBFS and contains metadata about the entire filesystem:

| Field | Type | Description |
|-------|------|-------------|
| Magic | uint32 | `0x4f524243` ("ORBC") |
| Version | uint32 | `0x31313132` (version 1.1.1.2) |
| RomSize | uint32 | Total ROM size |
| BootBlockSize | uint32 | Size of bootblock |
| Align | uint32 | File alignment (always 64 bytes) |
| Offset | uint32 | Offset to first file |
| Architecture | uint32 | CPU architecture (X86=1, ARM=0x10) |

Sources: [pkg/cbfs/types.go:178-192](), [pkg/cbfs/master.go:19-40]()

## Stage Records

Stage records represent executable Coreboot components (romstage, ramstage, etc.):

**Legacy Stage (TypeLegacyStage = 0x10):**
- Uses `StageHeader` with compression, entry point, load address
- Little-endian format for header
- Data follows header

**Modern Stage (TypeStage = 0x11):**
- Uses `FileAttrStageHeader` attribute instead of inline header
- Supports position-independent execution
- Contains `LoadAddress`, `EntryOffset`, `MemSize`

Sources: [pkg/cbfs/stage.go:1-95](), [pkg/cbfs/types.go:160-166](), [pkg/cbfs/types.go:201-219]()

## Payload Records

Payload records (TypeSELF = 0x20) contain bootable payloads like Linux kernels or other operating systems:

```mermaid
graph LR
    PayloadRecord["PayloadRecord"]
    
    subgraph "Multiple PayloadHeaders"
        PH1["PayloadHeader 1<br/>Type: CODE<br/>LoadAddress<br/>Size"]
        PH2["PayloadHeader 2<br/>Type: DATA<br/>LoadAddress<br/>Size"]
        PH3["PayloadHeader N<br/>Type: ENTRY<br/>EntryPoint"]
    end
    
    PayloadData["Payload Data<br/>(concatenated segments)"]
    
    PayloadRecord --> PH1
    PayloadRecord --> PH2
    PayloadRecord --> PH3
    PayloadRecord --> PayloadData
```

Each payload consists of:
- Multiple `PayloadHeader` structures defining segments (CODE, DATA, BSS, PARAMS)
- Final `ENTRY` header marking entry point
- Concatenated payload data for all segments

Segment types:
- `SegCode` (0x434F4445): Executable code
- `SegData` (0x44415441): Initialized data
- `SegBSS` (0x42535320): Uninitialized data
- `SegParams` (0x50415241): Boot parameters
- `SegEntry` (0x454E5452): Entry point marker

Sources: [pkg/cbfs/payload.go:1-134](), [pkg/cbfs/types.go:265-291]()

## Image Manipulation

The `Image` structure supports modification operations:

**Remove Operation:**

```
func (i *Image) Remove(n string) error
```

Removes a file by name, merging adjacent empty spaces:
1. Finds the file by name in `Segs` slice
2. Cannot remove master header (index 0) or bootblock (last segment)
3. Merges with adjacent deleted records
4. Creates new `EmptyRecord` spanning the freed space
5. Updates `Segs` slice

**Update Operation:**

```
func (i *Image) Update() error
```

Writes modified segments back to `Data` buffer:
1. Iterates through all segments
2. Serializes each segment using `Write()`
3. Copies serialized data to appropriate offset in `Data`
4. Validates region boundaries

Sources: [pkg/cbfs/image.go:164-205](), [pkg/cbfs/image.go:115-138]()

## Testing and Validation

The CBFS package includes comprehensive test coverage:

**Test Data:**
- `testdata/coreboot.rom`: Sample Coreboot firmware image
- Contains multiple file types for validation

**Test Cases:**
- `TestReadFile`: Basic parsing validation
- `TestCompression`: LZ4 and LZMA decompression validation
- `TestBogusArchives`: Error handling for malformed inputs
- `TestSimpleWrite`: Round-trip serialization test
- `TestRemovePayload`: File removal operation validation
- `TestConflict`: Registry conflict detection

Sources: [pkg/cbfs/image_test.go:1-242](), [cmds/cbfs/cbfs_test.go:1-89]()

---

# Page: Other Tools

# Other Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



## Purpose and Scope

This page documents auxiliary command-line utilities provided by fiano beyond the primary tools. For the main UEFI manipulation tool, see [utk - UEFI Tool Kit](#2.1). For flash map parsing, see [fmap - Flash Map Parser](#2.2). For Coreboot support, see [cbfs - Coreboot Tool](#2.3).

The primary tool documented here is `glzma`, a compression/decompression utility that handles LZMA-compressed data in the EDK2 format commonly used in UEFI firmware images.

---

## glzma - LZMA Compression Tool

### Overview

`glzma` is a command-line utility that compresses and decompresses binary data using the same LZMA format as EDK2's `LzmaCompress` tool. This tool is essential for working with UEFI firmware sections, which frequently use LZMA compression to reduce image size.

The tool supports two compression variants:
- Standard LZMA compression (`LZMAGUID`)
- LZMA with x86 branch/call/jump filter (`LZMAX86GUID`)

The x86 filter improves compression ratios for executable code by normalizing relative addresses in x86 machine code before compression.

**Sources:** [cmds/glzma/glzma.go:1-73]()

### Architecture

```mermaid
graph TB
    User["User / Script"]
    CLI["glzma CLI"]
    Flags["Flag Parser<br/>-d/-e/-f86/-o"]
    CompPkg["pkg/compression"]
    LZMA["LZMA Compressor"]
    LZMAX86["LZMA+x86 Compressor"]
    FileIO["File I/O"]
    
    User -->|command line| CLI
    CLI --> Flags
    Flags -->|select compressor| CompPkg
    CompPkg -->|LZMAGUID| LZMA
    CompPkg -->|LZMAX86GUID| LZMAX86
    Flags -->|read input| FileIO
    LZMA -->|encode/decode| FileIO
    LZMAX86 -->|encode/decode| FileIO
    FileIO -->|write output| User
```

**Sources:** [cmds/glzma/glzma.go:34-72]()

### Command-Line Interface

The `glzma` command accepts the following flags and arguments:

| Flag | Required | Description |
|------|----------|-------------|
| `-d` | Yes (mutually exclusive with `-e`) | Decode (decompress) the input file |
| `-e` | Yes (mutually exclusive with `-d`) | Encode (compress) the input file |
| `-f86` | No | Use the x86 branch/call/jump filter for better compression of x86 code |
| `-o OUTPUT_FILE` | Yes | Specify the output file path |
| `INPUT_FILE` | Yes | The input file to process (positional argument) |

**Sources:** [cmds/glzma/glzma.go:27-32](), [cmds/glzma/glzma.go:34-46]()

### Implementation Details

```mermaid
graph LR
    Input["Input File"]
    FlagParse["Parse Flags"]
    SelectComp["Select Compressor"]
    SelectOp["Select Operation"]
    Execute["Execute Operation"]
    Output["Output File"]
    
    Input --> FlagParse
    FlagParse -->|"-f86?"| SelectComp
    SelectComp -->|"yes"| LZMAX86["CompressorFromGUID<br/>&LZMAX86GUID"]
    SelectComp -->|"no"| LZMA["CompressorFromGUID<br/>&LZMAGUID"]
    FlagParse -->|"-d or -e?"| SelectOp
    SelectOp -->|"-d"| Decode["compressor.Decode"]
    SelectOp -->|"-e"| Encode["compressor.Encode"]
    LZMAX86 --> Execute
    LZMA --> Execute
    Decode --> Execute
    Encode --> Execute
    Execute --> Output
```

The implementation follows this flow:

1. **Flag Validation** [cmds/glzma/glzma.go:37-45](): Ensures exactly one of `-d` or `-e` is set and that `-o` is provided
2. **Compressor Selection** [cmds/glzma/glzma.go:47-52](): Based on the `-f86` flag, retrieves the appropriate `Compressor` instance from `compression.CompressorFromGUID()`
3. **Operation Selection** [cmds/glzma/glzma.go:54-59](): Sets the operation to either `Decode` or `Encode` method of the compressor
4. **File Processing** [cmds/glzma/glzma.go:61-71](): Reads the input file, applies the operation, and writes the output file

**Sources:** [cmds/glzma/glzma.go:34-72]()

### Usage Examples

#### Decompressing a UEFI Section

```bash
# Extract compressed section data from a UEFI firmware volume
# and decompress it
glzma -d -o decompressed.bin compressed_section.bin
```

#### Compressing a Binary for UEFI Inclusion

```bash
# Compress a PE32 executable for inclusion in a UEFI firmware volume
glzma -e -o compressed.bin driver.efi
```

#### Using x86 Filter for Better Compression

```bash
# Compress x86 executable code with the x86 filter
# This improves compression ratios for machine code
glzma -e -f86 -o compressed_x86.bin driver.efi
```

**Sources:** [cmds/glzma/glzma.go:5-16](), [README.md:1-111]()

### Integration with UEFI Parsing

The `glzma` tool complements the UEFI parsing infrastructure by providing standalone compression/decompression functionality. Within the fiano codebase, LZMA compression is automatically handled by:

- **GUID-Defined Sections** [pkg/uefi](#3.4): Sections with `EFI_SECTION_GUID_DEFINED` type that use LZMA compression GUIDs
- **Compression Package** [pkg/compression](): The shared compression infrastructure used by both `glzma` and the UEFI parsing code
- **Section Decompression**: When `utk` parses firmware images, it automatically decompresses LZMA sections using the same compression package

The `glzma` tool is useful when:
- Manual compression/decompression is needed outside of full firmware parsing
- Testing compression algorithms independently
- Preparing binary data for manual insertion into firmware images
- Debugging compression-related issues

**Sources:** [cmds/glzma/glzma.go:23](), [README.md:72-83]()

### Compression GUIDs

The tool works with two standard UEFI compression GUIDs:

| GUID | Constant | Description |
|------|----------|-------------|
| `EE4E5898-3914-4259-9D6E-DC7BD79403CF` | `LZMAGUID` | Standard LZMA compression |
| (x86-specific variant) | `LZMAX86GUID` | LZMA with x86 branch/call/jump filter |

These GUIDs are defined in the compression package and match the standard EDK2 compression format GUIDs used throughout UEFI firmware.

**Sources:** [cmds/glzma/glzma.go:47-52]()

---

## Additional Utilities

The fiano repository contains references to several other utilities visible in the build artifacts, though they may be in various stages of development:

| Tool | Purpose (Inferred) |
|------|-------------------|
| `guid2english` | Converts UEFI GUIDs to human-readable names |
| `create-ffs` | Creates FFS (Firmware File System) files |
| `futk` | Alternative or specialized firmware utility toolkit |
| `fspinfo` | Provides information about FSP (Firmware Support Package) structures |

These utilities are listed in the build configuration but may not be part of the primary fiano toolset. Users should focus on the main tools (`utk`, `fmap`, `cbfs`) and `glzma` for most firmware analysis and manipulation tasks.

**Sources:** [.gitignore:1-11](), [scripts/pre-commit:24-27]()

---

## Installation

The `glzma` tool is installed using the standard Go installation process:

```bash
# Install glzma
go install github.com/linuxboot/fiano/cmds/glzma@latest
```

The executable will be installed to `$HOME/go/bin` (or `$GOPATH/bin` if `GOPATH` is set).

**Sources:** [README.md:84-96]()

---

# Page: UEFI Firmware System

# UEFI Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)

</details>



The UEFI Firmware System represents the core functionality of fiano for parsing, analyzing, and manipulating UEFI firmware images. This system implements a hierarchical representation of firmware structure, from the top-level flash image down to individual sections within files.

This page provides an overview of how UEFI firmware is structured and how fiano represents it. For detailed information about specific components:
- Flash descriptor and region parsing, see [Flash Image Structure](#3.2)
- Firmware volume and file internals, see [Firmware Volumes and Files](#3.3)
- Section types and compression, see [Sections and Compression](#3.4)
- NVRAM variable storage, see [NVRAM and Variables](#3.5)
- Visitor pattern implementation, see [Visitor Pattern Framework](#4)

## UEFI Firmware Hierarchy

UEFI firmware images follow a strict hierarchical structure. Fiano parses this hierarchy into a tree of Go structures that can be traversed and manipulated using the visitor pattern.

```mermaid
graph TB
    FlashImage["FlashImage<br/>(flash.go)"]
    FlashDescriptor["FlashDescriptor<br/>(flash.go)"]
    BIOSRegion["BIOSRegion<br/>(biosregion.go)"]
    OtherRegions["Other Regions<br/>(ME, GbE, etc.)"]
    FirmwareVolume["FirmwareVolume<br/>(firmwarevolume.go)"]
    BIOSPadding["BIOSPadding<br/>(biosregion.go)"]
    File["File<br/>(file.go)"]
    Section["Section<br/>(section.go)"]
    NVarStore["NVarStore<br/>(nvram.go)"]
    
    FlashImage --> FlashDescriptor
    FlashImage --> BIOSRegion
    FlashImage --> OtherRegions
    BIOSRegion --> FirmwareVolume
    BIOSRegion --> BIOSPadding
    FirmwareVolume --> File
    File --> Section
    File --> NVarStore
    Section -.recursive.-> FirmwareVolume
    
    style FlashImage fill:#f9f9f9
    style FirmwareVolume fill:#f9f9f9
    style File fill:#f9f9f9
    style Section fill:#f9f9f9
```

**UEFI Firmware Component Hierarchy**

Sources: [pkg/uefi/flash.go:129-172](), [pkg/uefi/biosregion.go:49-62](), [pkg/uefi/firmwarevolume.go:88-105](), [pkg/uefi/file.go:267-280](), [pkg/uefi/section.go:188-214]()

## Core Data Structures

### FlashImage

The `FlashImage` struct represents the entire firmware image. It contains the Intel Flash Descriptor (IFD) and all regions defined within it.

| Field | Type | Description |
|-------|------|-------------|
| `buf` | `[]byte` | Raw flash image buffer |
| `IFD` | `FlashDescriptor` | Intel Flash Descriptor metadata |
| `Regions` | `[]*TypedFirmware` | Parsed flash regions (BIOS, ME, GbE, etc.) |
| `FlashSize` | `uint64` | Total size of flash image |

The flash descriptor contains three key sections:
- **DescriptorMap**: Defines layout and number of regions
- **Region**: Defines base and limit for each flash region
- **Master**: Defines access permissions for different masters

Sources: [pkg/uefi/flash.go:129-143](), [pkg/uefi/flash.go:29-41]()

### BIOSRegion

The `BIOSRegion` represents the BIOS flash region, which contains firmware volumes and padding between them.

| Field | Type | Description |
|-------|------|-------------|
| `buf` | `[]byte` | Raw region buffer |
| `Elements` | `[]*TypedFirmware` | FirmwareVolumes and BIOSPadding |
| `FRegion` | `*FlashRegion` | Pointer to IFD flash region entry |
| `Length` | `uint64` | Total region length |

The BIOS region is discovered by searching for firmware volume signatures using `FindFirmwareVolumeOffset`, which looks for the `_FVH` signature on 8-byte alignment.

Sources: [pkg/uefi/biosregion.go:49-62](), [pkg/uefi/firmwarevolume.go:175-192]()

### FirmwareVolume

The `FirmwareVolume` struct represents a UEFI Firmware Volume, which is a container for files.

```mermaid
graph LR
    FVHeader["Fixed Header<br/>56 bytes"]
    BlockMap["Block Map<br/>Variable"]
    ExtHeader["Extended Header<br/>Optional"]
    Files["Files<br/>Variable"]
    FreeSpace["Free Space<br/>Erased bytes"]
    
    FVHeader --> BlockMap
    BlockMap --> ExtHeader
    ExtHeader --> Files
    Files --> FreeSpace
```

**Firmware Volume Layout**

| Component | Description |
|-----------|-------------|
| **Signature** | `_FVH` (0x4856465F) at offset +40 |
| **FileSystemGUID** | FFS2 or FFS3 GUID indicating version |
| **Length** | Total volume size including header |
| **HeaderLen** | Length of fixed + extended headers |
| **Blocks** | Array describing block count and size |

Key firmware volume GUIDs:
- **FFS2**: `8c8ce578-8a3d-4f1c-9935-896185c32dd3` (standard)
- **FFS3**: `5473c07a-3dcb-4dca-bd6f-1e9689e7349a` (supports files >16MB)

Sources: [pkg/uefi/firmwarevolume.go:17-35](), [pkg/uefi/firmwarevolume.go:63-105](), [pkg/uefi/firmwarevolume.go:194-296]()

### File

The `File` struct represents a Firmware File System (FFS) file within a firmware volume.

| Field | Type | Description |
|-------|------|-------------|
| `Header` | `FileHeaderExtended` | File metadata including GUID and type |
| `Sections` | `[]*Section` | Contained sections (for most file types) |
| `NVarStore` | `*NVarStore` | NVRAM storage (for raw files with NVAR GUID) |
| `DataOffset` | `uint64` | Offset where file data begins |

File types include:
- `FVFileTypeSECCore`, `FVFileTypePEICore`, `FVFileTypeDXECore`: Firmware phase cores
- `FVFileTypeDriver`: DXE and SMM drivers  
- `FVFileTypeApplication`: UEFI applications
- `FVFileTypeRaw`: Raw data (may contain NVRAM)

The file header contains checksums for both the header and body, and supports alignment requirements from 1 byte to 16MB.

Sources: [pkg/uefi/file.go:18-46](), [pkg/uefi/file.go:267-280](), [pkg/uefi/file.go:428-509]()

### Section

The `Section` struct represents a section within a file. Sections contain the actual executable code, data, or encapsulated firmware.

| Section Type | Constant | Purpose |
|--------------|----------|---------|
| PE32 | `SectionTypePE32` | PE32/PE32+ executables |
| Raw | `SectionTypeRaw` | Raw binary data |
| User Interface | `SectionTypeUserInterface` | File name string |
| GUID Defined | `SectionTypeGUIDDefined` | Compressed or processed data |
| Firmware Volume Image | `SectionTypeFirmwareVolumeImage` | Nested firmware volume |
| DXE/PEI DepEx | `SectionTypeDXEDepEx`/`SectionTypePEIDepEx` | Dependency expressions |

GUID-defined sections use specific GUIDs to indicate compression:
- **LZMA**: `ee4e5898-3914-4259-9d6e-dc7bd79403cf`
- **Brotli**: `3d532050-5cda-4fd0-879e-0f7f630d5afb`
- **LZMAX86**: `d42ae6bd-1352-4bfb-909a-ca72a6eae889`

Sources: [pkg/uefi/section.go:28-67](), [pkg/uefi/section.go:356-482]()

## Parsing Flow

Fiano parses UEFI firmware in a top-down manner, constructing the hierarchical structure:

```mermaid
graph TD
    Parse["Parse(buf []byte)"]
    NewFlashImage["NewFlashImage()"]
    ParseFlashDescriptor["ParseFlashDescriptor()"]
    NewBIOSRegion["NewBIOSRegion()"]
    FindFV["FindFirmwareVolumeOffset()"]
    NewFV["NewFirmwareVolume()"]
    NewFile["NewFile()"]
    NewSection["NewSection()"]
    
    Parse --> NewFlashImage
    NewFlashImage --> ParseFlashDescriptor
    NewFlashImage --> NewBIOSRegion
    NewBIOSRegion --> FindFV
    FindFV --> NewFV
    NewFV --> NewFile
    NewFile --> NewSection
    NewSection -.encapsulated.-> NewFV
    
    style Parse fill:#f9f9f9
    style NewFlashImage fill:#f9f9f9
```

**UEFI Firmware Parsing Pipeline**

Key parsing functions:
- `NewFlashImage`: Entry point for flash image parsing [pkg/uefi/flash.go:241-307]()
- `NewBIOSRegion`: Parses BIOS region and discovers firmware volumes [pkg/uefi/biosregion.go:82-132]()
- `NewFirmwareVolume`: Parses firmware volume header and files [pkg/uefi/firmwarevolume.go:194-296]()
- `NewFile`: Parses file header and sections [pkg/uefi/file.go:428-509]()
- `NewSection`: Parses section header and handles compression [pkg/uefi/section.go:356-482]()

Sources: [pkg/uefi/flash.go:241-307](), [pkg/uefi/biosregion.go:82-132](), [pkg/uefi/firmwarevolume.go:194-296]()

## Firmware Interface and Visitor Pattern

All firmware components implement the `Firmware` interface, enabling uniform traversal and manipulation:

```go
type Firmware interface {
    Buf() []byte
    SetBuf([]byte)
    Apply(Visitor) error
    ApplyChildren(Visitor) error
}
```

This interface allows the visitor pattern to traverse and modify the firmware tree:

```mermaid
graph TB
    Firmware["Firmware Interface"]
    FlashImage["FlashImage"]
    BIOSRegion["BIOSRegion"]
    FirmwareVolume["FirmwareVolume"]
    File["File"]
    Section["Section"]
    
    Visitor["Visitor Interface"]
    Table["Table Visitor"]
    Assemble["Assemble Visitor"]
    Find["Find Visitor"]
    
    Firmware --> FlashImage
    Firmware --> BIOSRegion
    Firmware --> FirmwareVolume
    Firmware --> File
    Firmware --> Section
    
    Visitor --> Table
    Visitor --> Assemble
    Visitor --> Find
    
    Visitor -.Apply.-> Firmware
```

**Firmware Interface and Visitor Pattern**

The visitor pattern is described in detail in [Visitor Pattern Framework](#4).

Sources: [pkg/uefi/flash.go:144-172](), [pkg/uefi/biosregion.go:146-159](), [pkg/uefi/firmwarevolume.go:119-132]()

## Assembly and Reconstruction

The `Assemble` visitor reconstructs firmware from the parsed tree structure:

```mermaid
graph BT
    Section["Section Assembly"]
    File["File Assembly"]
    FV["FirmwareVolume Assembly"]
    BIOSRegion["BIOSRegion Assembly"]
    FlashImage["FlashImage Assembly"]
    
    Section --> File
    File --> FV
    FV --> BIOSRegion
    BIOSRegion --> FlashImage
    
    SectionOps["Generate section header<br/>Compress if needed"]
    FileOps["Calculate file size<br/>Checksum header/body<br/>Add padding for alignment"]
    FVOps["Insert files with padding<br/>Update FV header<br/>Checksum header"]
    
    Section -.-> SectionOps
    File -.-> FileOps
    FV -.-> FVOps
```

**Assembly Process (Bottom-Up)**

Key assembly operations:
- **Section**: Generates binary header with size fields [pkg/uefi/section.go:301-344]()
- **File**: Checksums header and body, handles alignment [pkg/uefi/file.go:338-377]()
- **FirmwareVolume**: Inserts files with padding, updates checksums [pkg/visitors/assemble.go:56-178]()
- **FlashImage**: Assembles regions in order, validates gaps [pkg/visitors/assemble.go:432-495]()

Sources: [pkg/visitors/assemble.go:20-501](), [pkg/uefi/section.go:301-344](), [pkg/uefi/file.go:338-377]()

## Key Characteristics

### Erase Polarity

UEFI firmware has an "erase polarity" attribute that determines what value erased flash bytes contain:
- **0xFF**: Most common, flash erased to all 1s
- **0x00**: Flash erased to all 0s

The erase polarity is stored in the firmware volume attributes and must be set before parsing using `SetErasePolarity()`. Free space and padding are filled with bytes matching the erase polarity.

Sources: [pkg/uefi/firmwarevolume.go:134-140](), [pkg/visitors/assemble.go:40-46]()

### Alignment Requirements

Files within firmware volumes have alignment requirements specified in the file header:
- Files are aligned to 8-byte boundaries minimum
- File data can require alignment from 1 byte to 16MB
- Pad files (type `0xF0`) are inserted to meet alignment requirements

Sections are aligned to 4-byte boundaries within files.

Sources: [pkg/uefi/file.go:126-144](), [pkg/visitors/assemble.go:88-118]()

### Size Fields

Firmware structures use both 3-byte and extended size fields:
- **3-byte size**: Standard, stored as `[3]uint8`, max size 16MB-1
- **Extended size**: Used when size ≥ 16MB, stored as `uint64`

When a structure exceeds 16MB, the 3-byte size is set to `0xFFFFFF` and an extended size field follows.

Sources: [pkg/uefi/file.go:192-265](), [pkg/uefi/section.go:86-98]()

### Checksums

Multiple checksum types are used:
- **FV Header Checksum**: 16-bit checksum covering fixed header [pkg/uefi/firmwarevolume.go:63-76]()
- **File Header Checksum**: 8-bit checksum over header fields [pkg/uefi/file.go:242-255]()
- **File Body Checksum**: Optional 8-bit checksum over file data [pkg/uefi/file.go:356-360]()
- **NVAR Checksums**: Fletcher checksum for NVRAM entries [pkg/uefi/nvram.go:295-318]()

Sources: [pkg/visitors/assemble.go:166-175](), [pkg/uefi/file.go:338-377]()

## NVRAM Variable Storage

Some UEFI firmware stores NVRAM variables in a special format called NVAR. These are stored in raw files with the NVAR GUID: `cef5b9a3-476d-497f-9fdc-e98143e0422c`.

NVAR entries form a linked list with the following characteristics:
- Each entry has a header with signature `NVAR` (0x5241564E)
- Entries can be full (name + GUID + data), data-only (linked to previous entry), or link entries
- A GUID store at the end of the region reduces duplication
- Extended headers support checksums and timestamps

For details on NVRAM parsing and manipulation, see [NVRAM and Variables](#3.5).

Sources: [pkg/uefi/nvram.go:45-120](), [pkg/uefi/nvram.go:439-492](), [pkg/uefi/file.go:476-487]()

## Type System

Fiano uses a `TypedFirmware` wrapper to enable JSON marshaling/unmarshaling of the firmware tree while preserving type information:

```go
type TypedFirmware struct {
    Type  string
    Value Firmware
}
```

This allows the heterogeneous firmware tree to be serialized and deserialized correctly. The `MakeTyped()` function creates a wrapper by inferring the type name from the Go type.

Sources: [pkg/uefi/uefi.go:88-136]()

## Usage Example

```go
// Parse a firmware image
image, err := uefi.Parse(firmwareBytes)
if err != nil {
    return err
}

// Cast to FlashImage
flashImage := image.(*uefi.FlashImage)

// Access BIOS region
biosRegion := flashImage.Regions[0].Value.(*uefi.BIOSRegion)

// Access first firmware volume
fv := biosRegion.Elements[0].Value.(*uefi.FirmwareVolume)

// Traverse all files
for _, file := range fv.Files {
    fmt.Printf("File GUID: %s, Type: %s\n", 
        file.Header.GUID, file.Type)
}

// Use visitor pattern for operations
tableVisitor := &visitors.Table{}
err = image.Apply(tableVisitor)
```

For more examples of using visitors to manipulate firmware, see [Visitor Pattern Framework](#4).

Sources: [pkg/uefi/uefi.go:138-172]()

---

# Page: UEFI Parsing Architecture

# UEFI Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)

</details>



## Purpose and Scope

This document describes the hierarchical parsing architecture used by fiano to parse UEFI firmware images into structured representations. It covers the core `Firmware` interface, the parsing entry points for each firmware component type, buffer management strategies, and how the parser handles recursive nesting of firmware structures.

For details on specific firmware component types and their binary formats, see [Flash Image Structure](#3.2), [Firmware Volumes and Files](#3.3), [Sections and Compression](#3.4), and [NVRAM and Variables](#3.5). For information on how the visitor pattern traverses and manipulates this parsed structure, see [Visitor Pattern Overview](#4.1).

## Core Architecture Overview

The UEFI parsing architecture implements a tree-based representation where each node implements the `Firmware` interface. The parser converts binary firmware images into this tree structure through a series of hierarchical parsers, each responsible for one level of the firmware hierarchy.

```mermaid
graph TB
    subgraph "Firmware Tree Structure"
        FlashImage["FlashImage<br/>Top-level container"]
        IFD["FlashDescriptor<br/>Intel Flash Descriptor"]
        BIOSRegion["BIOSRegion<br/>BIOS region container"]
        MERegion["MERegion<br/>ME region container"]
        RawRegion["RawRegion<br/>Generic region"]
        FV1["FirmwareVolume<br/>FFS2/FFS3 volume"]
        FV2["FirmwareVolume<br/>Nested volume"]
        File1["File<br/>FFS file"]
        File2["File<br/>FFS file"]
        Section1["Section<br/>PE32/RAW/etc"]
        Section2["Section<br/>GUID-defined"]
        NVarStore["NVarStore<br/>NVRAM store"]
        NVar["NVar<br/>NVRAM entry"]
    end
    
    FlashImage --> IFD
    FlashImage --> BIOSRegion
    FlashImage --> MERegion
    FlashImage --> RawRegion
    BIOSRegion --> FV1
    FV1 --> File1
    FV1 --> File2
    File1 --> Section1
    File2 --> Section2
    Section2 -.recursive.-> FV2
    File2 --> NVarStore
    NVarStore --> NVar
    
    style FlashImage fill:#f9f9f9
    style FV1 fill:#f9f9f9
    style File1 fill:#f9f9f9
    style Section1 fill:#f9f9f9
```

**Sources:** [pkg/uefi/flash.go:129-172](), [pkg/uefi/biosregion.go:49-62](), [pkg/uefi/firmwarevolume.go:86-105](), [pkg/uefi/file.go:267-280](), [pkg/uefi/section.go:188-214]()

## The Firmware Interface

All firmware components implement the `Firmware` interface, which provides uniform methods for buffer access and visitor pattern traversal.

### Interface Definition

| Method | Purpose |
|--------|---------|
| `Buf() []byte` | Returns the raw binary buffer for this component |
| `SetBuf(buf []byte)` | Sets the raw binary buffer |
| `Apply(v Visitor) error` | Applies a visitor to this node |
| `ApplyChildren(v Visitor) error` | Applies a visitor to all direct children |

**Sources:** [pkg/uefi/uefi.go:72-87]()

### Core Implementations

The following types implement the `Firmware` interface:

| Type | Location | Description |
|------|----------|-------------|
| `FlashImage` | [pkg/uefi/flash.go:131-142]() | Intel flash image with descriptor |
| `FlashDescriptor` | [pkg/uefi/flash.go:28-41]() | Intel Flash Descriptor (IFD) |
| `BIOSRegion` | [pkg/uefi/biosregion.go:49-62]() | BIOS region containing firmware volumes |
| `MERegion` | [pkg/uefi/meregion.go:169-182]() | Management Engine region |
| `RawRegion` | [pkg/uefi/rawregion.go:7-17]() | Generic raw data region |
| `FirmwareVolume` | [pkg/uefi/firmwarevolume.go:86-105]() | FFS2/FFS3 firmware volume |
| `File` | [pkg/uefi/file.go:267-280]() | FFS file with sections |
| `Section` | [pkg/uefi/section.go:188-214]() | FFS section (PE32, compressed, etc.) |
| `NVarStore` | [pkg/uefi/nvram.go:157-167]() | NVRAM variable store |
| `NVar` | [pkg/uefi/nvram.go:93-120]() | NVRAM variable entry |

**Sources:** [pkg/uefi/uefi.go:129-139]()

### TypedFirmware Wrapper

For JSON serialization, firmware nodes are wrapped in `TypedFirmware`, which preserves type information:

```mermaid
classDiagram
    class Firmware {
        <<interface>>
        +Buf() []byte
        +SetBuf(buf []byte)
        +Apply(v Visitor) error
        +ApplyChildren(v Visitor) error
    }
    
    class TypedFirmware {
        +Type string
        +Value Firmware
    }
    
    class FlashImage {
        -buf []byte
        +IFD FlashDescriptor
        +Regions []*TypedFirmware
        +FlashSize uint64
    }
    
    class BIOSRegion {
        -buf []byte
        +Elements []*TypedFirmware
        +FRegion *FlashRegion
    }
    
    class FirmwareVolume {
        -buf []byte
        +Files []*File
        +DataOffset uint64
        +FVOffset uint64
    }
    
    Firmware <|.. FlashImage
    Firmware <|.. BIOSRegion
    Firmware <|.. FirmwareVolume
    TypedFirmware --> Firmware : wraps
    FlashImage --> TypedFirmware : contains
    BIOSRegion --> TypedFirmware : contains
```

**Sources:** [pkg/uefi/uefi.go:90-121]()

## Hierarchical Parsing Model

The parser implements a top-down hierarchical model where each parser is responsible for one level of nesting and delegates to child parsers for nested structures.

### Parsing Entry Points

```mermaid
graph LR
    subgraph "Entry Points"
        Parse["Parse(buf)<br/>pkg/uefi/uefi.go:170"]
    end
    
    subgraph "Level 1: Flash Image"
        NewFlashImage["NewFlashImage(buf)<br/>pkg/uefi/flash.go:241"]
        FindSignature["FindSignature(buf)<br/>pkg/uefi/flash.go:44"]
    end
    
    subgraph "Level 2: Regions"
        NewBIOSRegion["NewBIOSRegion(buf, r, rt)<br/>pkg/uefi/biosregion.go:82"]
        NewMERegion["NewMERegion(buf, r, rt)<br/>pkg/uefi/meregion.go:195"]
        NewRawRegion["NewRawRegion(buf, r, rt)<br/>pkg/uefi/rawregion.go:30"]
    end
    
    subgraph "Level 3: Firmware Volumes"
        FindFirmwareVolumeOffset["FindFirmwareVolumeOffset(data)<br/>pkg/uefi/firmwarevolume.go:178"]
        NewFirmwareVolume["NewFirmwareVolume(data, offset, resizable)<br/>pkg/uefi/firmwarevolume.go:196"]
    end
    
    subgraph "Level 4: Files"
        NewFile["NewFile(buf)<br/>pkg/uefi/file.go:431"]
    end
    
    subgraph "Level 5: Sections"
        NewSection["NewSection(buf, fileOrder)<br/>pkg/uefi/section.go:358"]
    end
    
    subgraph "NVRAM"
        NewNVarStore["NewNVarStore(buf)<br/>pkg/uefi/nvram.go:571"]
        newNVar["newNVar(buf, offset, store)<br/>pkg/uefi/nvram.go:441"]
    end
    
    Parse --> FindSignature
    Parse --> NewFlashImage
    Parse --> NewBIOSRegion
    NewFlashImage --> NewBIOSRegion
    NewFlashImage --> NewMERegion
    NewFlashImage --> NewRawRegion
    NewBIOSRegion --> FindFirmwareVolumeOffset
    NewBIOSRegion --> NewFirmwareVolume
    NewFirmwareVolume --> NewFile
    NewFile --> NewSection
    NewFile --> NewNVarStore
    NewSection -.recursive.-> NewFirmwareVolume
    NewNVarStore --> newNVar
    newNVar -.recursive.-> NewNVarStore
```

**Sources:** [pkg/uefi/uefi.go:167-178](), [pkg/uefi/flash.go:241-307](), [pkg/uefi/biosregion.go:82-132](), [pkg/uefi/firmwarevolume.go:196-296](), [pkg/uefi/file.go:431-509](), [pkg/uefi/section.go:358-482]()

### Parsing Flow Details

#### FlashImage Parsing

The top-level `Parse` function attempts to detect Intel flash images by searching for the flash signature. If found, it creates a `FlashImage`; otherwise, it treats the entire buffer as a `BIOSRegion`.

```mermaid
sequenceDiagram
    participant Caller
    participant Parse
    participant FindSignature
    participant NewFlashImage
    participant ParseFlashDescriptor
    participant NewBIOSRegion
    
    Caller->>Parse: Parse(buf)
    Parse->>FindSignature: FindSignature(buf)
    
    alt Signature Found
        FindSignature-->>Parse: offset, nil
        Parse->>NewFlashImage: NewFlashImage(buf)
        NewFlashImage->>ParseFlashDescriptor: ParseFlashDescriptor()
        ParseFlashDescriptor-->>NewFlashImage: IFD parsed
        NewFlashImage->>NewBIOSRegion: NewBIOSRegion(biosBytes, region, type)
        NewBIOSRegion-->>NewFlashImage: BIOSRegion
        NewFlashImage-->>Parse: FlashImage
    else No Signature
        FindSignature-->>Parse: -1, error
        Parse->>NewBIOSRegion: NewBIOSRegion(buf, nil, RegionTypeBIOS)
        NewBIOSRegion-->>Parse: BIOSRegion
    end
    
    Parse-->>Caller: Firmware, error
```

**Sources:** [pkg/uefi/uefi.go:167-178](), [pkg/uefi/flash.go:44-63](), [pkg/uefi/flash.go:241-307]()

#### BIOSRegion Parsing

The `BIOSRegion` parser searches for firmware volume signatures and creates `FirmwareVolume` objects for each one found. It preserves padding between volumes as `BIOSPadding` objects.

**Key Steps:**
1. Search for firmware volume signature "_FVH" using `FindFirmwareVolumeOffset`
2. Store any preceding bytes as `BIOSPadding`
3. Parse the firmware volume with `NewFirmwareVolume`
4. Advance offset and repeat until no more volumes found

**Sources:** [pkg/uefi/biosregion.go:82-132](), [pkg/uefi/firmwarevolume.go:178-192]()

#### FirmwareVolume Parsing

The `FirmwareVolume` parser reads the fixed header, block map, and optional extended header, then parses contained files.

**Key Steps:**
1. Validate minimum size (`FirmwareVolumeMinSize = 64 bytes`)
2. Read `FirmwareVolumeFixedHeader` (56 bytes)
3. Read block map until terminating zero block
4. Set erase polarity from attributes
5. Parse extended header if `ExtHeaderOffset != 0`
6. Parse files starting at `DataOffset` using `NewFile`
7. Stop at first free space (all `0xFF` or `0x00`)

**Sources:** [pkg/uefi/firmwarevolume.go:196-296]()

#### File Parsing

The `File` parser reads the file header and parses contained sections. Special handling exists for NVRAM stores.

**Key Steps:**
1. Read `FileHeader` or `FileHeaderExtended`
2. Copy out buffer
3. Special case: detect NVRAM store by GUID and parse with `NewNVarStore`
4. For supported file types, parse sections with `NewSection`
5. Align section offsets to 4-byte boundaries

**Sources:** [pkg/uefi/file.go:431-509]()

#### Section Parsing

The `Section` parser handles various section types, including compressed sections and recursive firmware volumes.

**Key Steps:**
1. Read `SectionHeader` or `SectionExtHeader`
2. Parse type-specific data (GUID-defined, user interface, version, etc.)
3. For GUID-defined sections with compression:
   - Identify compression algorithm from GUID
   - Decompress data
   - Recursively parse encapsulated sections
4. For firmware volume image sections, recursively parse with `NewFirmwareVolume`
5. For dependency sections, parse dependency expression

**Sources:** [pkg/uefi/section.go:358-482]()

## Buffer Management

The parser implements two buffer management modes controlled by the global `ReadOnly` flag:

### Read-Only Mode

When `ReadOnly = true`, parsers store direct references to the input buffer without copying. This optimizes memory usage for read-only operations but prevents safe modification.

```go
if ReadOnly {
    fv.buf = data[:fv.Length]
} else {
    newBuf := data[:fv.Length]
    fv.buf = make([]byte, fv.Length)
    copy(fv.buf, newBuf)
}
```

**Warning:** Enabling `ReadOnly` and then modifying firmware may brick devices.

**Sources:** [pkg/uefi/uefi.go:17-32](), [pkg/uefi/firmwarevolume.go:256-263]()

### Copy-Out Mode (Default)

In the default mode (`ReadOnly = false`), each parser allocates new buffers and copies data, ensuring modifications don't affect the original input.

**Buffer Copying Locations:**
- `FlashImage`: [pkg/uefi/flash.go:247-251]()
- `BIOSRegion`: [pkg/uefi/biosregion.go:88-93]()
- `FirmwareVolume`: [pkg/uefi/firmwarevolume.go:256-263]()
- `File`: [pkg/uefi/file.go:467-474]()
- `Section`: [pkg/uefi/section.go:401-408]()

## Recursive Structures

The UEFI format supports recursive nesting where sections can contain firmware volumes, and NVRAM variables can contain NVRAM stores. The parser handles this through recursive calls.

### Section-Contained Firmware Volumes

Sections of type `SectionTypeFirmwareVolumeImage` contain complete firmware volumes:

```mermaid
graph TB
    File["File<br/>Type: FVFileTypeVolumeImage"]
    Section["Section<br/>Type: SectionTypeFirmwareVolumeImage"]
    FV["FirmwareVolume<br/>Recursively parsed"]
    File2["File<br/>Nested file"]
    Section2["Section<br/>Nested section"]
    
    File --> Section
    Section --> FV
    FV --> File2
    File2 --> Section2
```

**Implementation:** [pkg/uefi/section.go:461-469]()

```go
case SectionTypeFirmwareVolumeImage:
    fv, err := NewFirmwareVolume(s.buf[headerSize:], 0, true)
    if err != nil {
        return nil, err
    }
    s.Encapsulated = []*TypedFirmware{MakeTyped(fv)}
```

**Sources:** [pkg/uefi/section.go:461-469]()

### GUID-Defined Compressed Sections

GUID-defined sections with the `GUIDEDSectionProcessingRequired` attribute contain compressed data that, when decompressed, reveals additional sections:

```mermaid
graph TB
    Section["Section<br/>Type: SectionTypeGUIDDefined<br/>GUID: LZMA/Brotli/etc"]
    Decompressed["Decompressed Data"]
    Section1["Section 1"]
    Section2["Section 2"]
    Section3["Section 3"]
    
    Section -->|Decompress| Decompressed
    Decompressed --> Section1
    Decompressed --> Section2
    Decompressed --> Section3
```

**Implementation:** [pkg/uefi/section.go:420-446]()

**Sources:** [pkg/uefi/section.go:411-446]()

### Nested NVRAM Stores

NVRAM variables can contain entire NVRAM stores, creating recursive NVAR structures:

```mermaid
graph TB
    NVarStore1["NVarStore<br/>Top-level"]
    NVar1["NVar<br/>Regular variable"]
    NVar2["NVar<br/>Container variable"]
    NVarStore2["NVarStore<br/>Nested store"]
    NVar3["NVar<br/>Nested variable"]
    
    NVarStore1 --> NVar1
    NVarStore1 --> NVar2
    NVar2 --> NVarStore2
    NVarStore2 --> NVar3
```

**Implementation:** [pkg/uefi/nvram.go:422-436]()

**Sources:** [pkg/uefi/nvram.go:422-436]()

## Metadata and Recovery

During parsing, the parser preserves metadata necessary for extraction and reassembly operations.

### Offset Tracking

| Structure | Offset Fields | Purpose |
|-----------|---------------|---------|
| `FirmwareVolume` | `FVOffset`, `DataOffset` | Track position in BIOS region and data start |
| `File` | `DataOffset` | Offset to file payload after header |
| `Section` | Computed during parsing | Header size varies by type |
| `NVar` | `Offset`, `NextOffset`, `DataOffset` | Variable position, link chain, data start |
| `BIOSPadding` | `Offset` | Padding position in BIOS region |

**Sources:** [pkg/uefi/firmwarevolume.go:98-99](), [pkg/uefi/file.go:279](), [pkg/uefi/nvram.go:103-105](), [pkg/uefi/biosregion.go:16]()

### Extract Paths

All firmware nodes include an `ExtractPath` field populated by the `Extract` visitor to track where components were written during extraction. This enables the `ParseDir` visitor to reconstruct the tree from an extracted directory.

**Extraction Path Examples:**
- FirmwareVolume: `<bios_offset>/fvh.bin`
- File: `<guid>/<index>/`
- Section: `<file_order>/`
- NVar: `<guid>/<name>.bin`

**Sources:** [pkg/visitors/extract.go:92-167](), [pkg/visitors/parsedir.go:50-96]()

### File Ordering

Sections maintain a `FileOrder` field to track their position within a file. This is critical for reassembly since section order affects file layout.

**Sources:** [pkg/uefi/section.go:196](), [pkg/uefi/section.go:358-359]()

## Error Handling

The parser implements defensive error handling with size validation, signature checking, and graceful degradation.

### Size Validation

Every parser validates buffer sizes before accessing data:

```mermaid
graph TD
    Start["Start Parsing"]
    CheckMin["Check Minimum Size"]
    CheckHeader["Check Header Size"]
    CheckTotal["Check Total Size"]
    ParseContent["Parse Content"]
    Error["Return Error"]
    Success["Return Success"]
    
    Start --> CheckMin
    CheckMin -->|Too Small| Error
    CheckMin -->|OK| CheckHeader
    CheckHeader -->|Invalid| Error
    CheckHeader -->|OK| CheckTotal
    CheckTotal -->|Mismatch| Error
    CheckTotal -->|OK| ParseContent
    ParseContent -->|Error| Error
    ParseContent -->|OK| Success
```

**Examples:**
- FirmwareVolume: [pkg/uefi/firmwarevolume.go:199-204](), [pkg/uefi/firmwarevolume.go:230-233]()
- File: [pkg/uefi/file.go:462-465]()
- Section: [pkg/uefi/section.go:396-399]()

### Signature Validation

Firmware volumes and NVRAM stores validate signatures before attempting to parse:

| Type | Signature | Location |
|------|-----------|----------|
| FirmwareVolume | `"_FVH"` (0x5F465648) | [pkg/uefi/firmwarevolume.go:186-189]() |
| FlashImage | `{0x5a, 0xa5, 0xf0, 0x0f}` | [pkg/uefi/flash.go:19]() |
| NVar | `"NVAR"` (0x5241564E) | [pkg/uefi/nvram.go:228-230]() |
| MEFPT | `"$FPT"` | [pkg/uefi/meregion.go:28-29]() |

**Sources:** [pkg/uefi/firmwarevolume.go:117-119](), [pkg/uefi/flash.go:44-63](), [pkg/uefi/nvram.go:222-230]()

### Graceful Degradation

When encountering unsupported firmware types or parsing errors, the parser attempts to preserve data:

- **Unsupported FV types:** Parse header only, skip files [pkg/uefi/firmwarevolume.go:269-272]()
- **Unsupported file types:** Keep raw buffer [pkg/uefi/file.go:490-492]()
- **Invalid NVRAM:** Return partial store [pkg/uefi/nvram.go:582-585]()
- **Missing signatures:** Treat as raw region [pkg/uefi/biosregion.go:95-107]()

**Sources:** [pkg/uefi/firmwarevolume.go:269-272](), [pkg/uefi/file.go:490-492](), [pkg/uefi/meregion.go:199-203]()

---

# Page: Flash Image Structure

# Flash Image Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)

</details>



## Purpose and Scope

This document describes the **Flash Image** structure and **Intel Flash Descriptor (IFD)** parsing in fiano. A flash image represents the complete firmware binary as it appears on a flash chip, containing an Intel Flash Descriptor followed by multiple regions. This page covers the top-level flash structure and region layout.

For information about UEFI-specific structures contained within the BIOS region, see [Firmware Volumes and Files](#3.3). For the general parsing architecture, see [UEFI Parsing Architecture](#3.1).

---

## Flash Image Overview

The `FlashImage` struct represents an Intel firmware image operating in **descriptor mode**. It is the root of the firmware tree and contains:

- **Intel Flash Descriptor (IFD)**: A 4KB structure at offset 0 that defines region layout
- **Flash Regions**: Multiple regions (BIOS, ME, GbE, etc.) containing actual firmware data

**Key Structures:**

| Structure | Description | File Location |
|-----------|-------------|---------------|
| `FlashImage` | Root firmware container | [pkg/uefi/flash.go:129-142]() |
| `FlashDescriptor` | Intel Flash Descriptor (IFD) | [pkg/uefi/flash.go:28-41]() |
| `FlashDescriptorMap` | Descriptor map section | See flash descriptor structures |
| `FlashRegionSection` | Region layout section | See flash descriptor structures |
| `FlashMasterSection` | Master access control | See flash descriptor structures |

```mermaid
graph TB
    FlashImage["FlashImage<br/>(Root Node)"]
    IFD["FlashDescriptor<br/>(0x0-0x1000)"]
    Regions["Regions[]<br/>TypedFirmware"]
    
    BIOSReg["BIOSRegion"]
    MEReg["MERegion"]
    GbEReg["RawRegion<br/>(GbE)"]
    PDRReg["RawRegion<br/>(PDR)"]
    
    FlashImage --> IFD
    FlashImage --> Regions
    Regions --> BIOSReg
    Regions --> MEReg
    Regions --> GbEReg
    Regions --> PDRReg
    
    IFD --> DescMap["DescriptorMap"]
    IFD --> RegSec["RegionSection"]
    IFD --> MasterSec["MasterSection"]
    
    RegSec --> FlashRegions["FlashRegions[5]<br/>Base/Limit pairs"]
```

**Sources:** [pkg/uefi/flash.go:129-172]()

---

## Intel Flash Descriptor (IFD)

### Flash Signature Detection

Intel firmware images begin with a **flash signature** (`0x5AA5F00F`) that can appear in two locations depending on the platform:

| Platform | Signature Offset | Descriptor Offset | Detection Function |
|----------|------------------|-------------------|-------------------|
| **PCH** (newer) | 0x10 (16) | 0x14 (20) | `IsPCH()` |
| **ICH8/9/10** (older) | 0x00 | 0x04 | `FindSignature()` |

The `FindSignature()` function checks both locations and returns the descriptor start offset:

```mermaid
graph LR
    Buffer["Flash Buffer"]
    Check1["Check offset 0x10<br/>for signature"]
    Check2["Check offset 0x00<br/>for signature"]
    PCH["PCH Format<br/>Descriptor at 0x14"]
    ICH["ICH Format<br/>Descriptor at 0x04"]
    NotFound["Error:<br/>Signature not found"]
    
    Buffer --> Check1
    Check1 -->|"Found"| PCH
    Check1 -->|"Not Found"| Check2
    Check2 -->|"Found"| ICH
    Check2 -->|"Not Found"| NotFound
```

**Key Constants:**
- `FlashSignature = []byte{0x5a, 0xa5, 0xf0, 0x0f}` [pkg/uefi/flash.go:19]()
- `FlashDescriptorLength = 0x1000` (4KB) [pkg/uefi/flash.go:25]()

**Sources:** [pkg/uefi/flash.go:43-63](), [pkg/uefi/flash.go:182-191]()

### FlashDescriptor Structure

The Intel Flash Descriptor is a 4KB structure containing metadata about the flash layout:

```mermaid
graph TB
    subgraph "Flash Descriptor (0x1000 bytes)"
        Sig["Signature<br/>0x5AA5F00F"]
        DescMap["Descriptor Map<br/>(Region/Master/Component base)"]
        RegionSec["Region Section<br/>FlashRegions[5]<br/>Base/Limit for each region"]
        MasterSec["Master Section<br/>Access permissions"]
    end
    
    Sig --> DescMap
    DescMap --> RegionSec
    DescMap --> MasterSec
    
    DescMap -->|"RegionBase * 0x10"| RegionSec
    DescMap -->|"MasterBase * 0x10"| MasterSec
```

**FlashDescriptor Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `buf` | `[]byte` | Raw 4KB buffer |
| `DescriptorMapStart` | `uint` | Offset to descriptor map |
| `RegionStart` | `uint` | Offset to region section |
| `MasterStart` | `uint` | Offset to master section |
| `DescriptorMap` | `*FlashDescriptorMap` | Parsed descriptor map |
| `Region` | `*FlashRegionSection` | Parsed region layout |
| `Master` | `*FlashMasterSection` | Parsed master settings |

**Sources:** [pkg/uefi/flash.go:28-41](), [pkg/uefi/flash.go:87-127]()

---

## Flash Regions

### Region Interface

All flash regions implement the `Region` interface:

```go
type Region interface {
    Firmware  // Apply(), ApplyChildren(), Buf(), SetBuf()
    Type() FlashRegionType
    FlashRegion() *FlashRegion
    SetFlashRegion(*FlashRegion)
}
```

### FlashRegion Structure

Each region's position is defined by a `FlashRegion` struct with base and limit values:

```mermaid
graph LR
    FlashRegion["FlashRegion"]
    Base["Base (uint16)<br/>Base block index"]
    Limit["Limit (uint16)<br/>Limit block index"]
    
    FlashRegion --> Base
    FlashRegion --> Limit
    
    Base -->|"* 0x1000"| BaseOffset["BaseOffset()<br/>Byte offset"]
    Limit -->|"* 0x1000 + 0xFFF"| EndOffset["EndOffset()<br/>End byte offset"]
```

**Block Size:** Each unit represents 4KB (`RegionBlockSize = 0x1000`)

**Valid Regions:** A region is valid if `Base <= Limit`. Invalid regions (0xFFFF/0x0000) are skipped during parsing.

**Sources:** See flash region definitions in IFD structures

### Region Types

| Type | Value | Constructor | Description |
|------|-------|-------------|-------------|
| `RegionTypeBIOS` | 1 | `NewBIOSRegion()` | Contains UEFI firmware volumes |
| `RegionTypeME` | 2 | `NewMERegion()` | Management Engine firmware |
| `RegionTypeGbE` | 3 | `NewRawRegion()` | Gigabit Ethernet configuration |
| `RegionTypePDR` | 4 | `NewRawRegion()` | Platform Data Region |
| `RegionTypeUnknown` | -1 | `NewRawRegion()` | Gaps or unknown regions |

**Region Constructors Map:**

The `regionConstructors` map associates each region type with its constructor function:

```go
var regionConstructors = map[FlashRegionType]func([]byte, *FlashRegion, FlashRegionType) (Region, error){
    RegionTypeBIOS: NewBIOSRegion,
    RegionTypeME:   NewMERegion,
    // Others use NewRawRegion by default
}
```

**Sources:** [pkg/uefi/flash.go:256-294]()

---

## Region Implementations

### BIOSRegion

The BIOS region contains UEFI firmware volumes and padding:

```mermaid
graph TB
    BIOSRegion["BIOSRegion"]
    Elements["Elements[]<br/>TypedFirmware"]
    
    BIOSRegion --> Elements
    
    Elements --> Pad1["BIOSPadding"]
    Elements --> FV1["FirmwareVolume"]
    Elements --> Pad2["BIOSPadding"]
    Elements --> FV2["FirmwareVolume"]
    Elements --> Pad3["BIOSPadding"]
    
    style BIOSRegion fill:#f9f9f9
```

**BIOSRegion Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `buf` | `[]byte` | Raw region data |
| `Elements` | `[]*TypedFirmware` | FirmwareVolumes and padding |
| `FRegion` | `*FlashRegion` | Position in flash |
| `Length` | `uint64` | Total region size |

**Parsing Logic:**
1. Search for firmware volume signatures using `FindFirmwareVolumeOffset()`
2. Create `BIOSPadding` for gaps between volumes
3. Parse each `FirmwareVolume` starting at found offsets
4. Continue until no more volumes are found

**Sources:** [pkg/uefi/biosregion.go:49-170]()

### MERegion

The Management Engine region contains Intel ME firmware with an optional Flash Partition Table (FPT):

```mermaid
graph TB
    MERegion["MERegion"]
    FPT["MEFPT<br/>Flash Partition Table"]
    Entries["Entries[]<br/>MEPartitionEntry"]
    
    MERegion --> FPT
    FPT --> Entries
    
    Entries --> FTW["Entry: FTPR<br/>(Type: Code)"]
    Entries --> NFTP["Entry: NFTP<br/>(Type: Data)"]
    Entries --> ISHC["Entry: ISHC<br/>(Type: Code)"]
    
    MERegion --> FreeSpace["FreeSpaceOffset<br/>Computed padding"]
    
    style MERegion fill:#f9f9f9
```

**ME Flash Partition Table (MEFPT):**

The FPT begins with signature `$FPT` (`0x24465054`) and contains:

| Field | Description |
|-------|-------------|
| `PartitionCount` | Number of partition entries |
| `Entries` | Array of `MEPartitionEntry` structs |

**MEPartitionEntry Structure:**

| Field | Type | Description |
|-------|------|-------------|
| `Name` | `MEName` (4 bytes) | Partition name (e.g., "FTPR") |
| `Offset` | `uint32` | Offset from ME region base |
| `Length` | `uint32` | Partition size |
| `Flags` | `uint32` | Type flags (Code/Data/NVRAM/etc.) |

**Sources:** [pkg/uefi/meregion.go:1-247]()

### RawRegion

Generic region implementation for unknown or simple regions:

```mermaid
graph LR
    RawRegion["RawRegion"]
    Buf["buf []byte<br/>Raw region data"]
    FRegion["FRegion *FlashRegion<br/>Position"]
    RegionType["RegionType<br/>FlashRegionType"]
    
    RawRegion --> Buf
    RawRegion --> FRegion
    RawRegion --> RegionType
```

**Usage:**
- **GbE Region**: Gigabit Ethernet configuration
- **PDR Region**: Platform Data Region  
- **Unknown Regions**: Gaps filled during parsing

**Sources:** [pkg/uefi/rawregion.go:1-63]()

---

## Flash Image Parsing Flow

### NewFlashImage() Process

The `NewFlashImage()` function parses a complete flash image:

```mermaid
graph TB
    Start["NewFlashImage(buf)"]
    CheckSize["Check buffer size<br/>≥ 0x1000"]
    ParseIFD["Parse IFD<br/>ParseFlashDescriptor()"]
    CheckBIOS["Verify BIOS region valid"]
    IterRegions["Iterate FlashRegions[0-4]"]
    
    CheckRegion{"Region valid?<br/>Base ≤ Limit"}
    CheckBounds{"Within flash<br/>bounds?"}
    CallConstructor["Call region constructor<br/>NewBIOSRegion() etc."]
    AddRegion["Add to Regions[]"]
    
    SortRegions["Sort regions by Base offset"]
    FillGaps["fillRegionGaps()<br/>Insert RawRegions for gaps"]
    Done["Return FlashImage"]
    
    Start --> CheckSize
    CheckSize -->|"< 0x1000"| Error1["Error: Too short"]
    CheckSize -->|"≥ 0x1000"| ParseIFD
    ParseIFD --> CheckBIOS
    CheckBIOS -->|"Invalid"| Error2["Error: No BIOS region"]
    CheckBIOS -->|"Valid"| IterRegions
    
    IterRegions --> CheckRegion
    CheckRegion -->|"No"| IterRegions
    CheckRegion -->|"Yes"| CheckBounds
    CheckBounds -->|"No"| IterRegions
    CheckBounds -->|"Yes"| CallConstructor
    CallConstructor --> AddRegion
    AddRegion --> IterRegions
    
    IterRegions -->|"Done"| SortRegions
    SortRegions --> FillGaps
    FillGaps --> Done
```

**Sources:** [pkg/uefi/flash.go:238-307]()

### Region Gap Filling

After parsing all defined regions, `fillRegionGaps()` inserts `RawRegion` objects for any unallocated space:

```mermaid
graph LR
    subgraph "Flash Layout"
        IFD["IFD<br/>0x0-0x1000"]
        Gap1["Gap<br/>RawRegion<br/>0x1000-0x3000"]
        BIOS["BIOS Region<br/>0x3000-0x800000"]
        Gap2["Gap<br/>RawRegion<br/>0x800000-0x900000"]
        ME["ME Region<br/>0x900000-0xB00000"]
        Gap3["Gap<br/>RawRegion<br/>0xB00000-0x1000000"]
    end
    
    IFD --> Gap1
    Gap1 --> BIOS
    BIOS --> Gap2
    Gap2 --> ME
    ME --> Gap3
```

**Algorithm:**
1. Start at offset `0x1000` (after IFD)
2. For each region (sorted by base offset):
   - If `region.BaseOffset() > currentOffset`: Create gap `RawRegion`
   - Add actual region
   - Update `currentOffset = region.EndOffset()`
3. If `currentOffset < FlashSize`: Create final gap

**Error Detection:**
- Overlapping regions return error
- Gaps are expected and filled automatically

**Sources:** [pkg/uefi/flash.go:202-236]()

---

## Visitor Pattern Integration

Flash image structures integrate with the visitor pattern for traversal and manipulation:

```mermaid
graph TB
    Visitor["Visitor Interface"]
    FlashImage["FlashImage.Apply(v)"]
    VisitFlash["v.Visit(FlashImage)"]
    ApplyChildren["FlashImage.ApplyChildren(v)"]
    
    IFD["IFD.Apply(v)"]
    Regions["For each Region.Apply(v)"]
    
    Visitor --> FlashImage
    FlashImage --> VisitFlash
    VisitFlash --> ApplyChildren
    
    ApplyChildren --> IFD
    ApplyChildren --> Regions
    
    Regions --> BIOSVisit["BIOSRegion.Apply(v)"]
    Regions --> MEVisit["MERegion.Apply(v)"]
```

**Key Methods:**

| Method | Description |
|--------|-------------|
| `Apply(v Visitor)` | Calls `v.Visit(f)` on the node |
| `ApplyChildren(v Visitor)` | Calls `Apply(v)` on all children |
| `Visit(f Firmware)` | Visitor implementation for node type |

**Example Visitors:**
- **Table**: Displays flash layout with offsets [pkg/visitors/table.go:39-80]()
- **Extract**: Exports flash descriptor and regions [pkg/visitors/extract.go:140-162]()
- **Validate**: Verifies IFD structure and checksums [pkg/visitors/validate.go:47-87]()

**Sources:** [pkg/uefi/flash.go:156-172](), [pkg/uefi/uefi.go:72-87]()

---

## Code Entity Reference

**Primary Files:**
- [pkg/uefi/flash.go]() - FlashImage and FlashDescriptor
- [pkg/uefi/biosregion.go]() - BIOSRegion implementation
- [pkg/uefi/meregion.go]() - MERegion and MEFPT
- [pkg/uefi/rawregion.go]() - RawRegion implementation

**Key Functions:**
- `NewFlashImage(buf []byte)` - Main parsing entry point [pkg/uefi/flash.go:238-307]()
- `FindSignature(buf []byte)` - Detect flash signature [pkg/uefi/flash.go:43-63]()
- `ParseFlashDescriptor()` - Parse IFD structure [pkg/uefi/flash.go:87-127]()
- `fillRegionGaps()` - Insert gap regions [pkg/uefi/flash.go:202-236]()

**Test Files:**
- [pkg/uefi/flash_test.go]() - Flash signature and region gap tests
- [pkg/uefi/meregion_test.go]() - ME FPT parsing tests

---

# Page: Firmware Volumes and Files

# Firmware Volumes and Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)

</details>



## Purpose and Scope

This page provides a detailed technical reference for Firmware Volumes (FV) and FFS Files, which form the middle layers of the UEFI firmware hierarchy. A Firmware Volume is a container structure that holds multiple firmware files, each of which contains one or more sections with executable code, configuration data, or other firmware components.

For information about the overall parsing architecture and how these structures fit into the larger firmware image, see [UEFI Parsing Architecture](#3.1). For details about the Flash Image and region structures that contain firmware volumes, see [Flash Image Structure](#3.2). For information about the sections contained within files, see [Sections and Compression](#3.4).

---

## Firmware Volume Overview

A **Firmware Volume** (`FirmwareVolume`) is a structured container within the BIOS region that packages firmware files according to the UEFI Platform Initialization (PI) specification. Each firmware volume has a header, block map, optional extended header, and a sequence of firmware files.

### Firmware Volume Structure Hierarchy

```mermaid
graph TB
    FlashImage["FlashImage<br/>(Top Level)"]
    BIOSRegion["BIOSRegion<br/>(Flash Region)"]
    FV1["FirmwareVolume<br/>(Container)"]
    FV2["FirmwareVolume<br/>(Nested)"]
    File1["File<br/>(FFS File)"]
    File2["File<br/>(FFS File)"]
    File3["File<br/>(FFS File)"]
    Section1["Section"]
    Section2["Section"]
    FVNested["FirmwareVolume<br/>(Recursive)"]
    
    FlashImage --> BIOSRegion
    BIOSRegion --> FV1
    BIOSRegion --> FV2
    FV1 --> File1
    FV1 --> File2
    File1 --> Section1
    File1 --> Section2
    File2 --> File3
    Section2 --> FVNested
    
    style FV1 fill:#e8e8e8
    style File1 fill:#d0d0d0
    style Section1 fill:#b8b8b8
```

**Diagram: Firmware Volume Containment Hierarchy**

Sources: [pkg/uefi/firmwarevolume.go:1-297](), [pkg/uefi/file.go:1-510]()

---

## FirmwareVolume Structure

### Core Data Structure

The `FirmwareVolume` struct combines a fixed header, block map, optional extended header, and list of files:

```mermaid
classDiagram
    class FirmwareVolume {
        +FirmwareVolumeFixedHeader
        +Block[] Blocks
        +FirmwareVolumeExtHeader
        +File[] Files
        +uint64 DataOffset
        +string FVType
        +uint64 FVOffset
        +uint64 FreeSpace
        +bool Resizable
    }
    
    class FirmwareVolumeFixedHeader {
        +guid.GUID FileSystemGUID
        +uint64 Length
        +uint32 Signature
        +uint32 Attributes
        +uint16 HeaderLen
        +uint16 Checksum
        +uint16 ExtHeaderOffset
        +uint8 Revision
    }
    
    class Block {
        +uint32 Count
        +uint32 Size
    }
    
    class FirmwareVolumeExtHeader {
        +guid.GUID FVName
        +uint32 ExtHeaderSize
    }
    
    FirmwareVolume *-- FirmwareVolumeFixedHeader
    FirmwareVolume *-- Block
    FirmwareVolume *-- FirmwareVolumeExtHeader
```

**Diagram: FirmwareVolume Class Structure**

Sources: [pkg/uefi/firmwarevolume.go:17-105]()

### Fixed Header Fields

The fixed header is 56 bytes and contains essential volume metadata:

| Field | Type | Offset | Description |
|-------|------|--------|-------------|
| ZeroVector | [16]uint8 | 0x00 | Reserved, must be zero |
| FileSystemGUID | guid.GUID | 0x10 | Identifies FV type (FFS2, FFS3, etc.) |
| Length | uint64 | 0x20 | Total volume size in bytes |
| Signature | uint32 | 0x28 | Must be "_FVH" (0x4856465F) |
| Attributes | uint32 | 0x2C | Volume attributes including erase polarity |
| HeaderLen | uint16 | 0x30 | Length of FV header |
| Checksum | uint16 | 0x32 | 16-bit checksum of header |
| ExtHeaderOffset | uint16 | 0x34 | Offset to extended header (0 if none) |
| Reserved | uint8 | 0x36 | Reserved |
| Revision | uint8 | 0x37 | Must be 2 per PI spec |

Sources: [pkg/uefi/firmwarevolume.go:63-77]()

### Firmware Volume Types

The `FileSystemGUID` field identifies the volume type. Fiano recognizes these standard types:

| GUID | Type | Supported |
|------|------|-----------|
| `8c8ce578-8a3d-4f1c-9935-896185c32dd3` | FFS2 | Yes (most common) |
| `5473c07a-3dcb-4dca-bd6f-1e9689e7349a` | FFS3 | Yes (for files ≥16MB) |
| `7a9354d9-0468-444a-81ce-0bf617d890df` | FFS1 | No |
| `cef5b9a3-476d-497f-9fdc-e98143e0422c` | NVRAM_NVAR | No (parsed separately) |
| `fff12b8d-7696-4c8b-a985-2747075b4f50` | NVRAM_EVSA | No |
| `04adeead-61ff-4d31-b6ba-64f8bf901f5a` | APPLE_BOOT | No |

The `supportedFVs` map at [pkg/uefi/firmwarevolume.go:52-55]() defines which types are fully parsed. Only FFS2 and FFS3 firmware volumes have their files parsed; others are treated as opaque binary blobs.

Sources: [pkg/uefi/firmwarevolume.go:25-48]()

### Block Map

The block map immediately follows the fixed header and describes the physical layout of the volume. Each `Block` entry specifies a count and size:

```
Block { Count: 4, Size: 0x10000 }  // 4 blocks of 64KB each
Block { Count: 0, Size: 0 }         // Terminating null block
```

The block map is used primarily for flash erase operations and must be terminated with a null block (both fields zero).

Sources: [pkg/uefi/firmwarevolume.go:57-61](), [pkg/uefi/firmwarevolume.go:210-222]()

### Extended Header

If `ExtHeaderOffset` is non-zero, an extended header exists at that offset:

```mermaid
graph LR
    FixedHeader["Fixed Header<br/>56 bytes"]
    BlockMap["Block Map<br/>Variable"]
    ExtHeader["Extended Header<br/>≥20 bytes"]
    Files["File Data"]
    
    FixedHeader --> BlockMap
    BlockMap --> ExtHeader
    ExtHeader --> Files
```

**Diagram: Firmware Volume Layout with Extended Header**

The extended header provides a human-readable name (`FVName` GUID) and can include additional manufacturer-specific data.

Sources: [pkg/uefi/firmwarevolume.go:80-84](), [pkg/uefi/firmwarevolume.go:237-248]()

### Data Offset Calculation

The `DataOffset` field indicates where file data begins. It is calculated as:

1. If no extended header: `DataOffset = HeaderLen`
2. If extended header exists: `DataOffset = ExtHeaderOffset + ExtHeaderSize`
3. Align `DataOffset` to 8-byte boundary

Sources: [pkg/uefi/firmwarevolume.go:236-251]()

### Parsing a Firmware Volume

The `NewFirmwareVolume` function parses a firmware volume from a byte buffer:

```mermaid
graph TD
    Start["NewFirmwareVolume<br/>(buf, offset, resizable)"]
    ValidateSize["Validate buffer ≥<br/>FirmwareVolumeMinSize"]
    ReadFixed["Read Fixed Header<br/>(56 bytes)"]
    ReadBlocks["Read Block Map<br/>(until null block)"]
    SetPolarity["SetErasePolarity<br/>(from Attributes)"]
    ParseExtHeader["Parse Extended Header<br/>(if ExtHeaderOffset ≠ 0)"]
    CalcDataOffset["Calculate DataOffset<br/>(aligned to 8 bytes)"]
    CheckType["Check FileSystemGUID<br/>in supportedFVs"]
    ParseFiles["Parse Files<br/>(NewFile loop)"]
    Done["Return FirmwareVolume"]
    
    Start --> ValidateSize
    ValidateSize --> ReadFixed
    ReadFixed --> ReadBlocks
    ReadBlocks --> SetPolarity
    SetPolarity --> ParseExtHeader
    ParseExtHeader --> CalcDataOffset
    CalcDataOffset --> CheckType
    CheckType -->|Supported| ParseFiles
    CheckType -->|Unsupported| Done
    ParseFiles --> Done
```

**Diagram: Firmware Volume Parsing Flow**

Sources: [pkg/uefi/firmwarevolume.go:194-296]()

### Erase Polarity

The erase polarity (bit 11 of `Attributes`) determines the value of erased flash memory:
- Bit set (0x800): Erase polarity is 0xFF
- Bit clear: Erase polarity is 0x00

This affects how free space and pad files are recognized.

Sources: [pkg/uefi/firmwarevolume.go:134-140]()

---

## File Structure

### FFS File Overview

A **File** represents a single firmware file (FFS = Firmware File System) within a firmware volume. Each file has a header with a unique GUID identifier and contains one or more sections with code or data.

```mermaid
classDiagram
    class File {
        +FileHeaderExtended Header
        +string Type
        +Section[] Sections
        +NVarStore* NVarStore
        +[]byte buf
        +string ExtractPath
        +uint64 DataOffset
    }
    
    class FileHeaderExtended {
        +FileHeader
        +uint64 ExtendedSize
    }
    
    class FileHeader {
        +guid.GUID GUID
        +IntegrityCheck Checksum
        +FVFileType Type
        +fileAttr Attributes
        +ThreeUint8 Size
        +FileState State
    }
    
    class IntegrityCheck {
        +uint8 Header
        +uint8 File
    }
    
    File *-- FileHeaderExtended
    FileHeaderExtended *-- FileHeader
    FileHeader *-- IntegrityCheck
```

**Diagram: File Class Structure**

Sources: [pkg/uefi/file.go:192-280]()

### File Header Formats

Files can have either a standard header (24 bytes) or an extended header (32 bytes):

| Format | Size | When Used |
|--------|------|-----------|
| Standard (FileHeader) | 24 bytes | File size < 16MB |
| Extended (FileHeaderExtended) | 32 bytes | File size ≥ 16MB (size field is 0xFFFFFF) |

The extended header is required when `ExtendedSize ≥ 0xFFFFFF` and the large file attribute bit must be set.

Sources: [pkg/uefi/file.go:146-200](), [pkg/uefi/file.go:234-239]()

### File Types

The `Type` field identifies the file's role in the firmware:

| Value | Type | Description |
|-------|------|-------------|
| 0x00 | FVFileTypeAll | All files |
| 0x01 | FVFileTypeRaw | Raw data (may contain NVarStore) |
| 0x02 | FVFileTypeFreeForm | Freeform data |
| 0x03 | FVFileTypeSECCore | Security core |
| 0x04 | FVFileTypePEICore | PEI phase core |
| 0x05 | FVFileTypeDXECore | DXE phase core |
| 0x06 | FVFileTypePEIM | PEI module |
| 0x07 | FVFileTypeDriver | DXE driver |
| 0x08 | FVFileTypeCombinedPEIMDriver | Combined PEI/DXE |
| 0x09 | FVFileTypeApplication | UEFI application |
| 0x0A | FVFileTypeSMM | SMM driver |
| 0x0B | FVFileTypeVolumeImage | Nested firmware volume |
| 0x0C | FVFileTypeCombinedSMMDXE | Combined SMM/DXE |
| 0x0D | FVFileTypeSMMCore | SMM core |
| 0x0E | FVFileTypeSMMStandalone | SMM standalone |
| 0x0F | FVFileTypeSMMCoreStandalone | SMM core standalone |
| 0xF0 | FVFileTypePad | Padding file |

The `SupportedFiles` map at [pkg/uefi/file.go:50-69]() defines which file types have their sections parsed. Raw files and PEIM files are typically not parsed to avoid decompression issues during reassembly.

Sources: [pkg/uefi/file.go:18-117]()

### File Attributes

The `Attributes` field is an 8-bit bitfield:

| Bits | Field | Description |
|------|-------|-------------|
| 0 | Large File | Set if extended header is used |
| 1-2 | Alignment (bits 0-1) | Part of alignment value |
| 3-5 | Alignment (bits 2-4) | Combined with bits 1-2 for alignment |
| 6 | Checksum | Set if file data is checksummed |
| 7 | Reserved | Must be 0 |

The alignment field encodes the required data alignment for the file:

```go
alignVal := (attributes & 0x38) >> 3     // Bits 3-5
alignVal |= (attributes & 0x02) << 2     // Bit 1
alignment := fileAlignments[alignVal]     // Lookup in table
```

Valid alignments range from 1 byte to 16MB as defined in [pkg/uefi/file.go:126-144]().

Sources: [pkg/uefi/file.go:202-226]()

### File State

The `State` field tracks the file's lifecycle state. The raw value must be XORed with the erase polarity to get the actual state:

| Bit | State | Description |
|-----|-------|-------------|
| 0 | HeaderConstruction | Header is being written |
| 1 | HeaderValid | Header is complete |
| 2 | DataValid | Data is complete |
| 3 | MarkedForUpdate | File is marked for update |
| 4 | Deleted | File is deleted |
| 5 | HeaderInvalid | Header is invalid |

A valid file has bits 0, 1, and 2 set: `FileStateValid = 0x07`

Sources: [pkg/uefi/file.go:164-176](), [pkg/uefi/file.go:228-231]()

### File GUID

Each file (except pad files) has a unique GUID identifier in the `GUID` field. Pad files use special GUIDs:
- `00000000-0000-0000-0000-000000000000` when erase polarity is 0x00
- `FFFFFFFF-FFFF-FFFF-FFFF-FFFFFFFFFFFF` when erase polarity is 0xFF

Sources: [pkg/uefi/file.go:119-123](), [pkg/uefi/file.go:380-426]()

### File Checksums

Files have two checksums:

1. **Header Checksum** (`Checksum.Header`): 8-bit checksum of the header excluding the `State` and `Checksum.File` fields
2. **File Checksum** (`Checksum.File`): 8-bit checksum of the file data (only if checksum attribute is set)

When the checksum attribute is not set, `Checksum.File` is set to `EmptyBodyChecksum` (0xAA).

Sources: [pkg/uefi/file.go:152-159](), [pkg/uefi/file.go:242-255](), [pkg/uefi/file.go:338-377]()

### Parsing a File

The `NewFile` function parses a file from a byte buffer within a firmware volume:

```mermaid
graph TD
    Start["NewFile(buf)"]
    ReadHeader["Read FileHeader<br/>(24 bytes)"]
    CheckSize["Check Size field"]
    ExtHeader{"Size ==<br/>0xFFFFFF?"}
    ReadExt["Read ExtendedSize<br/>(8 bytes)"]
    SetSize["ExtendedSize =<br/>Read3Size(Size)"]
    CheckFree{"ExtendedSize ==<br/>0xFFFFFFFFFFFFFFFF?"}
    ReturnNil["Return nil<br/>(free space)"]
    CheckNVAR{"Type == Raw<br/>&& GUID == NVAR?"}
    ParseNVAR["Parse NVarStore"]
    CheckSupported{"Type in<br/>SupportedFiles?"}
    ParseSections["Parse Sections<br/>(NewSection loop)"]
    ReturnFile["Return File"]
    
    Start --> ReadHeader
    ReadHeader --> CheckSize
    CheckSize --> ExtHeader
    ExtHeader -->|Yes| ReadExt
    ExtHeader -->|No| SetSize
    ReadExt --> CheckFree
    CheckFree -->|Yes| ReturnNil
    CheckFree -->|No| CheckNVAR
    SetSize --> CheckNVAR
    CheckNVAR -->|Yes| ParseNVAR
    CheckNVAR -->|No| CheckSupported
    ParseNVAR --> CheckSupported
    CheckSupported -->|Yes| ParseSections
    CheckSupported -->|No| ReturnFile
    ParseSections --> ReturnFile
```

**Diagram: File Parsing Flow**

Key parsing logic:
1. Read standard header (24 bytes)
2. Check if extended header is needed (size field == 0xFFFFFF)
3. Detect free space (extended size == 0xFFFFFFFFFFFFFFFF)
4. Special case: Raw files with NVAR GUID contain variable stores
5. Parse sections only for supported file types
6. Align sections to 4-byte boundaries

Sources: [pkg/uefi/file.go:428-509]()

---

## File and Volume Relationships

### File Alignment Requirements

Files within a firmware volume must be aligned according to their `Attributes` field. During assembly, the assembler:

1. Aligns the file offset to 8 bytes minimum
2. Checks the file's alignment requirement
3. If alignment is greater than the current offset, inserts a pad file
4. Ensures pad file gaps are ≥ 8 bytes (minimum pad file size)

```mermaid
graph LR
    File1["File 1<br/>End at 0x1000"]
    Pad["Pad File<br/>8 bytes"]
    File2["File 2<br/>Aligned to 0x10000"]
    
    File1 -->|"Align to<br/>0x10000"| Pad
    Pad --> File2
```

**Diagram: File Alignment with Pad File**

Sources: [pkg/visitors/assemble.go:80-118]()

### Free Space Detection

Free space at the end of a firmware volume is detected when:
- A file header with size 0xFFFFFF and extended size 0xFFFFFFFFFFFFFFFF is encountered
- The parser returns `nil` for the file pointer

The `FreeSpace` field in `FirmwareVolume` tracks the amount of unused space.

Sources: [pkg/uefi/file.go:450-454](), [pkg/uefi/firmwarevolume.go:273-287]()

### File Data Offset

The `DataOffset` field indicates where the file's payload (sections) begin:
- Standard header: `DataOffset = 24` (FileHeaderMinLength)
- Extended header: `DataOffset = 32` (FileHeaderExtMinLength)

Sources: [pkg/uefi/file.go:433](), [pkg/uefi/file.go:455]()

---

## Assembly and Reconstruction

### Assembling Firmware Volumes

The `Assemble` visitor reconstructs firmware volumes from their parsed representation:

```mermaid
graph TD
    Start["Assemble FirmwareVolume"]
    AssembleChildren["Recursively assemble<br/>all child Files"]
    PrepareBuffer["Prepare buffer with<br/>existing header"]
    LoopFiles["For each File"]
    CalcAlign["Calculate alignment<br/>requirements"]
    InsertPad{"Need<br/>pad file?"}
    CreatePad["CreatePadFile"]
    InsertFile["InsertFile at<br/>aligned offset"]
    CheckSize{"New size ><br/>FV Length?"}
    Resize{"Resizable?"}
    ResizeFV["Resize FV Length<br/>and block count"]
    Error["Return error<br/>(out of space)"]
    PadEnd["Pad to FV Length<br/>with ErasePolarity"]
    UpdateHeader["Update header<br/>(length, GUID, checksum)"]
    Done["Return"]
    
    Start --> AssembleChildren
    AssembleChildren --> PrepareBuffer
    PrepareBuffer --> LoopFiles
    LoopFiles --> CalcAlign
    CalcAlign --> InsertPad
    InsertPad -->|Yes| CreatePad
    InsertPad -->|No| InsertFile
    CreatePad --> InsertFile
    InsertFile --> LoopFiles
    LoopFiles -->|Done| CheckSize
    CheckSize -->|Yes| Resize
    CheckSize -->|No| PadEnd
    Resize -->|Yes| ResizeFV
    Resize -->|No| Error
    ResizeFV --> PadEnd
    PadEnd --> UpdateHeader
    UpdateHeader --> Done
```

**Diagram: Firmware Volume Assembly Flow**

Key assembly steps:
1. Recursively assemble all child files first (bottom-up)
2. Remove old file data from buffer (keep only header)
3. Insert files at properly aligned offsets
4. Create pad files as needed for alignment gaps ≥ 8 bytes
5. Resize volume if necessary (when `Resizable = true`)
6. Pad remaining space with erase polarity
7. Update header fields (length, block count, checksum)
8. Switch to FFS3 GUID if any file/section ≥ 16MB

Sources: [pkg/visitors/assemble.go:56-179]()

### Assembling Files

File assembly process:

```mermaid
graph TD
    Start["Assemble File"]
    CheckSections{"Sections<br/>exist?"}
    UseBuffer["Use existing buffer<br/>(unsupported type)"]
    AssembleData["Assemble file data<br/>from sections"]
    CalcSize["Calculate file size<br/>(header + data)"]
    CheckLarge{"Size ≥<br/>16MB?"}
    SetFFS3["Set useFFS3 flag"]
    Checksum["ChecksumAndAssemble"]
    Done["Return"]
    
    Start --> CheckSections
    CheckSections -->|No| UseBuffer
    CheckSections -->|Yes| AssembleData
    UseBuffer --> Done
    AssembleData --> CalcSize
    CalcSize --> CheckLarge
    CheckLarge -->|Yes| SetFFS3
    CheckLarge -->|No| Checksum
    SetFFS3 --> Checksum
    Checksum --> Done
```

**Diagram: File Assembly Flow**

File data assembly:
1. Concatenate sections with 4-byte alignment (padded with 0x00)
2. Calculate total size (header + data)
3. Determine if extended header is needed
4. Compute header and body checksums
5. Write header with checksums to buffer
6. Append file data

Sources: [pkg/visitors/assemble.go:180-236](), [pkg/uefi/file.go:316-377]()

### FFS3 Detection

When assembling, if any file or section has size ≥ 16MB (0xFFFFFF), the `useFFS3` flag is set. This causes the enclosing firmware volume to use the FFS3 GUID instead of FFS2:

- FFS2: `8c8ce578-8a3d-4f1c-9935-896185c32dd3`
- FFS3: `5473c07a-3dcb-4dca-bd6f-1e9689e7349a`

Sources: [pkg/visitors/assemble.go:23-28](), [pkg/visitors/assemble.go:156-162](), [pkg/visitors/assemble.go:225-227]()

---

## Visitor Operations on Volumes and Files

### Table Visitor

The `Table` visitor displays firmware volume and file information:

```mermaid
graph LR
    Visit["Visit(Firmware)"]
    FV["FirmwareVolume:<br/>Print GUID, offset, size"]
    File["File:<br/>Print GUID, type, size"]
    Section["Section:<br/>Print type, offset"]
    Children["ApplyChildren<br/>(recurse)"]
    
    Visit --> FV
    Visit --> File
    Visit --> Section
    FV --> Children
    File --> Children
    Section --> Children
```

**Diagram: Table Visitor Display Flow**

For firmware volumes, the table visitor prints:
- Node type: "FV"
- GUID/Name: Either `FVName` (if extended header) or `FileSystemGUID`
- Type: FV type string (FFS2, FFS3, etc.)
- Offset: `FVOffset + DataOffset`
- Size: Buffer length

For files, it prints:
- Node type: "File"
- GUID: File GUID string
- Type: File type string
- Offset: Current offset in volume
- Size: `ExtendedSize`

Sources: [pkg/visitors/table.go:36-80](), [pkg/visitors/table.go:97-175]()

### Extract Visitor

The `Extract` visitor exports firmware volumes and files to disk:

```mermaid
graph TD
    FV["FirmwareVolume"]
    FVHeader["fvh.bin<br/>(header only)"]
    FVBin["fv.bin<br/>(full volume)"]
    File["File"]
    FileBin["GUID.ffs<br/>(file binary)"]
    Section["Section"]
    SecBin["N.sec<br/>(section binary)"]
    
    FV -->|"Has files"| FVHeader
    FV -->|"No files"| FVBin
    File -->|"Has sections"| FileBin
    Section --> SecBin
```

**Diagram: Extract Visitor File Structure**

Directory structure:
```
basepath/
├── 0x1000/           # FV at offset 0x1000
│   ├── fvh.bin       # FV header
│   ├── {GUID}/       # File by GUID
│   │   ├── 0/        # First instance
│   │   │   ├── 0/    # Section 0
│   │   │   │   └── 0.sec
│   │   │   └── 1/    # Section 1
│   │   │       └── 1.sec
│   │   └── 1/        # Second instance (same GUID)
│   └── {GUID2}/
└── summary.json      # JSON metadata
```

Sources: [pkg/visitors/extract.go:91-167]()

### Validate Visitor

The `Validate` visitor performs integrity checks:

For `FirmwareVolume`:
- Minimum size check (≥ 56 bytes)
- Header length validation
- Signature verification ("_FVH")
- Revision check (must be 2)
- Length consistency (header vs buffer)
- Header checksum validation

For `File`:
- Minimum size check (≥ 24 bytes)
- Size field consistency
- Extended header validation
- Header checksum verification
- Body checksum verification (if attribute set)

Sources: [pkg/visitors/validate.go:89-234]()

---

## Key Constants and Sizes

| Constant | Value | Description |
|----------|-------|-------------|
| FirmwareVolumeFixedHeaderSize | 56 | Size of fixed FV header |
| FirmwareVolumeMinSize | 64 | Minimum FV size (header + null block) |
| FirmwareVolumeExtHeaderMinSize | 20 | Minimum extended header size |
| FileHeaderMinLength | 0x18 (24) | Standard file header size |
| FileHeaderExtMinLength | 0x20 (32) | Extended file header size |
| EmptyBodyChecksum | 0xAA | Placeholder when body not checksummed |

Sources: [pkg/uefi/firmwarevolume.go:17-22](), [pkg/uefi/file.go:146-153]()

---

## Code Entity Reference

### Primary Structures

| Structure | File | Lines |
|-----------|------|-------|
| `FirmwareVolume` | pkg/uefi/firmwarevolume.go | 88-105 |
| `FirmwareVolumeFixedHeader` | pkg/uefi/firmwarevolume.go | 64-77 |
| `FirmwareVolumeExtHeader` | pkg/uefi/firmwarevolume.go | 80-84 |
| `Block` | pkg/uefi/firmwarevolume.go | 58-61 |
| `File` | pkg/uefi/file.go | 268-280 |
| `FileHeader` | pkg/uefi/file.go | 193-200 |
| `FileHeaderExtended` | pkg/uefi/file.go | 262-265 |
| `IntegrityCheck` | pkg/uefi/file.go | 156-159 |

### Key Functions

| Function | File | Lines | Purpose |
|----------|------|-------|---------|
| `NewFirmwareVolume` | pkg/uefi/firmwarevolume.go | 194-296 | Parse FV from buffer |
| `FindFirmwareVolumeOffset` | pkg/uefi/firmwarevolume.go | 178-192 | Search for FV signature |
| `InsertFile` | pkg/uefi/firmwarevolume.go | 151-173 | Add file to FV buffer |
| `NewFile` | pkg/uefi/file.go | 428-509 | Parse file from buffer |
| `CreatePadFile` | pkg/uefi/file.go | 380-426 | Create alignment pad file |
| `ChecksumAndAssemble` | pkg/uefi/file.go | 338-377 | Compute checksums and assemble file |
| `ChecksumHeader` | pkg/uefi/file.go | 242-255 | Compute file header checksum |
| `SetSize` | pkg/uefi/file.go | 318-335 | Set file size with extended header logic |

### Important Constants

| Constant | File | Lines |
|----------|------|-------|
| `FFS2`, `FFS3`, `NVAR`, etc. | pkg/uefi/firmwarevolume.go | 25-35 |
| `FVGUIDs` | pkg/uefi/firmwarevolume.go | 38-48 |
| `supportedFVs` | pkg/uefi/firmwarevolume.go | 52-55 |
| `fileTypeNames` | pkg/uefi/file.go | 71-87 |
| `SupportedFiles` | pkg/uefi/file.go | 50-69 |
| `fileAlignments` | pkg/uefi/file.go | 126-144 |
| `ZeroGUID`, `FFGUID` | pkg/uefi/file.go | 120-123 |

Sources: [pkg/uefi/firmwarevolume.go:1-297](), [pkg/uefi/file.go:1-510]()

---

# Page: Sections and Compression

# Sections and Compression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)

</details>



## Purpose and Scope

This page documents the Section layer of UEFI firmware, which represents the innermost level of the firmware hierarchy. Sections are the fundamental data units contained within Files (see [Firmware Volumes and Files](#3.3)). This page covers:

- Section header formats and size encoding
- Section types (PE32 executables, compressed data, UI strings, etc.)
- Compression mechanisms using GUID-defined sections
- Recursive structures where sections can contain firmware volumes
- Special-purpose sections (dependency expressions, version information)
- Section parsing, assembly, and extraction workflows

For information about the Files that contain Sections, see [Firmware Volumes and Files](#3.3). For the overall parsing architecture, see [UEFI Parsing Architecture](#3.1).

## Section Structure and Headers

### Header Formats

Sections use a common header structure that supports both standard (up to 16 MB) and extended (up to 16 EB) sizes.

```mermaid
graph TB
    subgraph "Section Header Types"
        STD["SectionHeader<br/>4 bytes<br/>Size[3] + Type"]
        EXT["SectionExtHeader<br/>8 bytes<br/>Size[3]=0xFFFFFF + Type + ExtendedSize"]
    end
    
    subgraph "Size Encoding"
        SMALL["Size < 16MB<br/>Use 3-byte Size field<br/>lines 89-91"]
        LARGE["Size >= 16MB<br/>Size = 0xFFFFFF<br/>Use ExtendedSize field<br/>lines 93-98"]
    end
    
    subgraph "Type-Specific Headers"
        GUID["SectionGUIDDefinedHeader<br/>GUID + DataOffset + Attributes<br/>lines 101-106"]
    end
    
    SMALL --> STD
    LARGE --> EXT
    EXT --> GUID
    
    subgraph "Section Struct - lines 188-214"
        HEADER["Header: SectionExtHeader"]
        TYPE["Type: string"]
        BUF["buf: []byte"]
        TYPESPEC["TypeSpecific: *TypeSpecificHeader"]
        ENCAP["Encapsulated: []*TypedFirmware"]
    end
    
    STD -.stored in.-> HEADER
    EXT -.stored in.-> HEADER
    GUID -.stored in.-> TYPESPEC
```

**Sources:** [pkg/uefi/section.go:86-98](), [pkg/uefi/section.go:188-214]()

The `Section` struct [pkg/uefi/section.go:188-214]() maintains the header in extended format internally (`SectionExtHeader`), automatically converting from 3-byte sizes during parsing [pkg/uefi/section.go:375-388](). When the size field is `0xFFFFFF`, the parser reads the 4-byte `ExtendedSize` field [pkg/uefi/section.go:376-383]().

### Size Handling and Alignment

Sections within a file are aligned to 4-byte boundaries [pkg/uefi/file.go:503-505](), with null bytes used for padding [pkg/visitors/assemble.go:208-214](). During assembly, the `GenSecHeader()` function [pkg/uefi/section.go:305-344]() calculates the total section size including headers and automatically uses the extended header format if the size exceeds `0xFFFFFF` [pkg/uefi/section.go:313-316]().

## Section Types

UEFI defines multiple section types for different purposes. The `SectionType` enumeration [pkg/uefi/section.go:29-49]() identifies each type.

### Section Type Reference

| Type | Constant | Purpose | Special Handling |
|------|----------|---------|------------------|
| 0x01 | `SectionTypeCompression` | Legacy compression | Deprecated in favor of GUID-defined |
| 0x02 | `SectionTypeGUIDDefined` | GUID-identified encapsulation/compression | See Compression System below |
| 0x03 | `SectionTypeDisposable` | Temporary data | - |
| 0x10 | `SectionTypePE32` | PE32 executable | Binary executable code |
| 0x11 | `SectionTypePIC` | Position-independent code | - |
| 0x12 | `SectionTypeTE` | Terse executable | Compact PE32 format |
| 0x13 | `SectionTypeDXEDepEx` | DXE dependency expression | Parsed as DepEx opcodes |
| 0x14 | `SectionTypeVersion` | Version information | BuildNumber + UCS-2 string |
| 0x15 | `SectionTypeUserInterface` | UI name string | UCS-2 encoded name |
| 0x16 | `SectionTypeCompatibility16` | Legacy 16-bit code | - |
| 0x17 | `SectionTypeFirmwareVolumeImage` | Nested firmware volume | Recursive parsing |
| 0x18 | `SectionTypeFreeformSubtypeGUID` | GUID-tagged data | - |
| 0x19 | `SectionTypeRaw` | Raw binary data | No special processing |
| 0x1b | `SectionTypePEIDepEx` | PEI dependency expression | Parsed as DepEx opcodes |
| 0x1c | `SectionMMDepEx` | MM dependency expression | Parsed as DepEx opcodes |

**Sources:** [pkg/uefi/section.go:31-49](), [pkg/uefi/section.go:51-67]()

### Executable Sections (PE32, TE)

PE32 sections [pkg/uefi/section.go:37]() contain Portable Executable format binaries for UEFI drivers and applications. TE (Terse Executable) sections [pkg/uefi/section.go:39]() use a compact header format to reduce space.

These sections are commonly targeted by modification visitors like `ReplacePE32` for injecting custom code.

**Sources:** [pkg/uefi/section.go:37-39]()

### User Interface and Version Sections

User Interface sections store module names as UCS-2 encoded strings:

```mermaid
graph LR
    UI["SectionTypeUserInterface<br/>Type = 0x15"] --> PARSE["Parse UCS-2 string<br/>lines 448-452"]
    PARSE --> NAME["Section.Name<br/>UTF-8 string"]
    
    VER["SectionTypeVersion<br/>Type = 0x14"] --> PARSE2["Parse BuildNumber + UCS-2<br/>lines 454-459"]
    PARSE2 --> BUILD["Section.BuildNumber<br/>uint16"]
    PARSE2 --> VSTR["Section.Version<br/>UTF-8 string"]
```

**Sources:** [pkg/uefi/section.go:448-459](), [pkg/uefi/section.go:202-208]()

During parsing, `NewSection()` automatically converts UCS-2 data to UTF-8 for the `Name` field [pkg/uefi/section.go:452](). During assembly, the `Assemble` visitor converts back to UCS-2 [pkg/visitors/assemble.go:247]().

## Compression System

### GUID-Defined Section Architecture

Compression in UEFI firmware is implemented through GUID-defined sections, where the GUID identifies the compression algorithm or encapsulation method.

```mermaid
graph TB
    subgraph "GUID-Defined Section Structure"
        HEADER["SectionGUIDDefinedHeader<br/>lines 101-106"]
        GUID["GUID: guid.GUID<br/>Identifies algorithm"]
        OFFSET["DataOffset: uint16<br/>Header length"]
        ATTR["Attributes: uint16<br/>Processing flags"]
    end
    
    HEADER --> GUID
    HEADER --> OFFSET
    HEADER --> ATTR
    
    subgraph "Compression GUIDs - pkg/compression"
        LZMA["LZMAGUID<br/>LZMA compression"]
        LZMAX86["LZMAX86GUID<br/>LZMA with x86 filter"]
        BROTLI["BROTLIGUID<br/>Brotli compression"]
    end
    
    GUID -.identifies.-> LZMA
    GUID -.identifies.-> LZMAX86
    GUID -.identifies.-> BROTLI
    
    subgraph "Processing Attributes - lines 80-84"
        PROC["GUIDEDSectionProcessingRequired<br/>0x01 - Must decompress"]
        AUTH["GUIDEDSectionAuthStatusValid<br/>0x02 - Authentication valid"]
    end
    
    ATTR --> PROC
    ATTR --> AUTH
```

**Sources:** [pkg/uefi/section.go:100-115](), [pkg/uefi/section.go:78-84]()

### Decompression Flow

When `NewSection()` encounters a GUID-defined section with the `GUIDEDSectionProcessingRequired` attribute set, it performs decompression:

```mermaid
graph TB
    START["NewSection() parsing<br/>line 412"] --> CHECK["Type == SectionTypeGUIDDefined?<br/>line 412"]
    CHECK -->|No| OTHER["Process other types"]
    CHECK -->|Yes| READ["Read SectionGUIDDefinedHeader<br/>lines 413-417"]
    
    READ --> ATTR_CHECK["Attributes & ProcessingRequired?<br/>line 421"]
    ATTR_CHECK -->|No| SKIP["Skip decompression"]
    ATTR_CHECK -->|Yes| DISABLE["DisableDecompression flag?<br/>line 421"]
    
    DISABLE -->|Yes| SKIP
    DISABLE -->|No| LOOKUP["CompressorFromGUID()<br/>line 422"]
    
    LOOKUP -->|Found| DECODE["compressor.Decode()<br/>lines 425-430"]
    LOOKUP -->|Not Found| UNKNOWN["Compression = UNKNOWN<br/>line 432"]
    
    DECODE -->|Success| PARSE_ENCAP["Parse encapsulated sections<br/>lines 436-446"]
    DECODE -->|Error| LOG["Log error<br/>Set empty buffer"]
    
    PARSE_ENCAP --> ALIGN["Align to 4 bytes<br/>line 444"]
    ALIGN --> RECURSIVE["NewSection() recursive<br/>lines 437-441"]
    RECURSIVE --> STORE["Append to Encapsulated[]<br/>line 445"]
```

**Sources:** [pkg/uefi/section.go:412-446]()

The decompression system uses the `compression` package to obtain a `Compressor` interface based on the GUID [pkg/uefi/section.go:422](). The decompressed data is then recursively parsed as a sequence of sections [pkg/uefi/section.go:436-446]().

### Supported Compression Formats

The codebase references three compression formats through GUIDs:

1. **LZMA** (`compression.LZMAGUID`) - Standard LZMA compression [pkg/uefi/section.go:288]()
2. **LZMA with x86 filter** (`compression.LZMAX86GUID`) - LZMA optimized for x86 code [pkg/uefi/section.go:290]()
3. **Brotli** (`compression.BROTLIGUID`) - Brotli compression [pkg/uefi/section.go:286]()

During section creation, the `CreateSection()` function [pkg/uefi/section.go:263-299]() sets the compression metadata based on the provided GUID [pkg/uefi/section.go:284-293]().

### Compression During Assembly

The `Assemble` visitor re-compresses GUID-defined sections during firmware reconstruction:

```mermaid
graph TB
    ASSEMBLE["Visit Section<br/>lines 238-332"] --> HAS_ENCAP["Has Encapsulated sections?<br/>line 239"]
    
    HAS_ENCAP -->|No| SIMPLE["Generate header only<br/>lines 243-290"]
    HAS_ENCAP -->|Yes| BUILD["Build section data<br/>lines 294-306"]
    
    BUILD --> CHECK_TYPE["Type == GUIDDefined?<br/>line 310"]
    CHECK_TYPE -->|No| SET_BUF["SetBuf(secData)<br/>line 324"]
    
    CHECK_TYPE -->|Yes| CHECK_ATTR["Attributes & ProcessingRequired?<br/>line 312"]
    CHECK_ATTR -->|No| SET_BUF
    CHECK_ATTR -->|Yes| GET_COMP["CompressorFromGUID()<br/>line 313"]
    
    GET_COMP -->|Found| ENCODE["compressor.Encode()<br/>line 317"]
    GET_COMP -->|Not Found| ERROR["Return error<br/>lines 315-316"]
    
    ENCODE -->|Success| SET_COMPRESSED["SetBuf(compressed)<br/>line 318"]
    ENCODE -->|Error| ERROR
    
    SET_COMPRESSED --> GEN["GenSecHeader()<br/>line 328"]
    SET_BUF --> GEN
    SIMPLE --> GEN
    
    GEN --> SIZE_CHECK["ExtendedSize > 0xFFFFFF?<br/>line 329"]
    SIZE_CHECK -->|Yes| SET_FFS3["Set useFFS3 flag<br/>line 330"]
```

**Sources:** [pkg/visitors/assemble.go:238-332]()

The assembly process [pkg/visitors/assemble.go:310-322]() re-compresses encapsulated sections using the same GUID-identified compressor that was used during decompression, ensuring the firmware can be properly reconstructed after modifications.

## Recursive Encapsulation

### Firmware Volume Image Sections

The `SectionTypeFirmwareVolumeImage` type [pkg/uefi/section.go:44]() enables nested firmware volume structures, where a section contains a complete firmware volume with its own files and sections.

```mermaid
graph TB
    FILE["File<br/>GUID: xxx"] --> SEC1["Section<br/>Type: GUIDDefined<br/>Compression: LZMA"]
    SEC1 --> DECOMP["Decompressed data"]
    DECOMP --> SEC2["Section<br/>Type: FirmwareVolumeImage<br/>line 461"]
    
    SEC2 --> FV["NewFirmwareVolume()<br/>line 465"]
    FV --> NESTED_FV["FirmwareVolume<br/>Nested structure"]
    
    NESTED_FV --> NESTED_FILE1["File"]
    NESTED_FV --> NESTED_FILE2["File"]
    NESTED_FILE1 --> NESTED_SEC["Section..."]
    
    SEC2 -.stored in.-> ENCAP["Section.Encapsulated[0]<br/>line 469"]
```

**Sources:** [pkg/uefi/section.go:461-469]()

The parsing logic [pkg/uefi/section.go:461-469]() calls `NewFirmwareVolume()` with the section data starting after the header [pkg/uefi/section.go:465](). The resulting firmware volume is stored in the `Encapsulated` array as a `TypedFirmware` wrapper [pkg/uefi/section.go:469]().

### GUID-Defined Encapsulation

GUID-defined sections provide a second form of recursive structure through compression:

```mermaid
graph LR
    OUTER["GUIDDefined Section<br/>GUID: LZMAGUID"] --> COMPRESSED["Compressed data<br/>buf[DataOffset:]"]
    COMPRESSED --> DECOMPRESS["Decompress<br/>line 425"]
    DECOMPRESS --> INNER_DATA["Decompressed buffer"]
    
    INNER_DATA --> SEC1["Section 1<br/>Parsed at offset 0"]
    INNER_DATA --> SEC2["Section 2<br/>Parsed at offset N"]
    INNER_DATA --> SEC3["Section 3<br/>Parsed at offset M"]
    
    SEC1 -.stored in.-> ENCAP1["Encapsulated[0]"]
    SEC2 -.stored in.-> ENCAP2["Encapsulated[1]"]
    SEC3 -.stored in.-> ENCAP3["Encapsulated[2]"]
```

**Sources:** [pkg/uefi/section.go:436-446]()

The decompressed buffer is parsed as a sequence of sections with 4-byte alignment [pkg/uefi/section.go:444](). Each encapsulated section is parsed recursively using `NewSection()` [pkg/uefi/section.go:437]().

## Dependency Expressions

### DepEx Section Types

Three section types contain dependency expressions that control module loading order:
- `SectionTypeDXEDepEx` (0x13) - DXE driver dependencies
- `SectionTypePEIDepEx` (0x1b) - PEI module dependencies  
- `SectionMMDepEx` (0x1c) - Management Mode dependencies

### DepEx Format and Operations

```mermaid
graph TB
    subgraph "DepEx OpCodes - lines 156-171"
        BEFORE["BEFORE (0x0)<br/>Load before GUID"]
        AFTER["AFTER (0x1)<br/>Load after GUID"]
        PUSH["PUSH (0x2)<br/>Push GUID on stack"]
        AND["AND (0x3)<br/>Boolean AND"]
        OR["OR (0x4)<br/>Boolean OR"]
        NOT["NOT (0x5)<br/>Boolean NOT"]
        TRUE["TRUE (0x6)<br/>Always true"]
        FALSE["FALSE (0x7)<br/>Always false"]
        END["END (0x8)<br/>Terminate"]
        SOR["SOR (0x9)<br/>Schedule OR"]
    end
    
    subgraph "DepExOp Structure - lines 182-186"
        OP["OpCode: DepExOpCode"]
        GUID_PTR["GUID: *guid.GUID<br/>For BEFORE/AFTER/PUSH"]
    end
    
    BEFORE --> OP
    PUSH --> OP
    GUID_PTR -.used by.-> BEFORE
    GUID_PTR -.used by.-> AFTER
    GUID_PTR -.used by.-> PUSH
```

**Sources:** [pkg/uefi/section.go:156-186]()

The `parseDepEx()` function [pkg/uefi/section.go:484-509]() reads opcodes sequentially, extracting GUIDs for BEFORE, AFTER, and PUSH operations [pkg/uefi/section.go:494-498](). The parsing continues until it encounters the END opcode [pkg/uefi/section.go:501-502]().

### DepEx Assembly

During assembly, the `Assemble` visitor reconstructs dependency expressions from the `DepEx` array:

```mermaid
graph TB
    START["Visit Section<br/>DepEx type"] --> LOOP["For each DepExOp<br/>line 258"]
    LOOP --> MAP["Map OpCode to byte<br/>DepExNamesToOpCodes<br/>lines 259-262"]
    
    MAP --> APPEND["Append opcode byte<br/>line 264"]
    APPEND --> CHECK["OpCode type?<br/>lines 266-280"]
    
    CHECK -->|"BEFORE/AFTER/PUSH"| GUID_CHECK["GUID != nil?<br/>line 269"]
    GUID_CHECK -->|Yes| APPEND_GUID["Append GUID bytes<br/>line 273"]
    GUID_CHECK -->|No| ERROR["Return error<br/>lines 270-271"]
    
    CHECK -->|"Other"| GUID_NIL["GUID == nil?<br/>line 276"]
    GUID_NIL -->|No| ERROR2["Return error<br/>lines 277-279"]
    GUID_NIL -->|Yes| NEXT["Continue to next"]
    
    APPEND_GUID --> NEXT
    NEXT --> LOOP
    
    LOOP -->|Done| SETBUF["SetBuf(newBuf)<br/>line 282"]
```

**Sources:** [pkg/visitors/assemble.go:253-282]()

## Section Processing Workflows

### Parsing Workflow

```mermaid
graph TB
    START["NewSection(buf, fileOrder)<br/>line 358"] --> READ_HDR["Read SectionHeader<br/>lines 361-364"]
    
    READ_HDR --> MAP_TYPE["Map Type to string<br/>line 367"]
    MAP_TYPE --> SIZE_CHECK["Size == 0xFFFFFF?<br/>line 375"]
    
    SIZE_CHECK -->|Yes| READ_EXT["Read ExtendedSize<br/>lines 376-383"]
    SIZE_CHECK -->|No| COPY_SIZE["ExtendedSize = Read3Size()<br/>line 387"]
    
    READ_EXT --> VALIDATE["Validate size vs buffer<br/>lines 396-399"]
    COPY_SIZE --> VALIDATE
    
    VALIDATE --> COPY_BUF["Copy buffer<br/>lines 401-408"]
    COPY_BUF --> TYPE_SWITCH["Switch on Type<br/>line 411"]
    
    TYPE_SWITCH -->|GUIDDefined| DECOMPRESS["Handle compression<br/>lines 412-446"]
    TYPE_SWITCH -->|UserInterface| PARSE_UI["Parse UCS-2 name<br/>lines 448-452"]
    TYPE_SWITCH -->|Version| PARSE_VER["Parse version<br/>lines 454-459"]
    TYPE_SWITCH -->|FirmwareVolumeImage| PARSE_FV["Parse nested FV<br/>lines 461-469"]
    TYPE_SWITCH -->|DepEx| PARSE_DEPEX["Parse dependencies<br/>lines 471-478"]
    
    DECOMPRESS --> RETURN["Return Section"]
    PARSE_UI --> RETURN
    PARSE_VER --> RETURN
    PARSE_FV --> RETURN
    PARSE_DEPEX --> RETURN
```

**Sources:** [pkg/uefi/section.go:358-482]()

### Assembly Workflow

The assembly process reconstructs sections from their parsed representation, handling compression and encapsulation:

```mermaid
graph TB
    START["Assemble.Visit(Section)<br/>line 238"] --> ENCAP_CHECK["Has Encapsulated?<br/>line 239"]
    
    ENCAP_CHECK -->|No| TYPE_CHECK["Check special types<br/>lines 243-283"]
    TYPE_CHECK --> GEN1["GenSecHeader()<br/>line 286"]
    
    ENCAP_CHECK -->|Yes| BUILD["Build section data<br/>lines 294-306"]
    BUILD --> COMPRESS_CHECK["Need compression?<br/>lines 310-322"]
    
    COMPRESS_CHECK -->|Yes| ENCODE["Compress data<br/>line 317"]
    COMPRESS_CHECK -->|No| DIRECT["Use data directly<br/>line 324"]
    
    ENCODE --> GEN2["GenSecHeader()<br/>line 328"]
    DIRECT --> GEN2
    GEN1 --> SIZE_CHECK["Size > 16MB?<br/>line 329"]
    GEN2 --> SIZE_CHECK
    
    SIZE_CHECK -->|Yes| FFS3["Set useFFS3 flag<br/>line 330"]
    SIZE_CHECK -->|No| DONE["Complete"]
    FFS3 --> DONE
```

**Sources:** [pkg/visitors/assemble.go:238-332]()

The `GenSecHeader()` function [pkg/uefi/section.go:305-344]() generates the appropriate header (standard or extended) based on the final size [pkg/uefi/section.go:313-316](). For GUID-defined sections, it also updates the `DataOffset` field [pkg/uefi/section.go:320-329]().

### Display and Extraction

The `Table` visitor displays section information hierarchically:

```mermaid
graph LR
    VISIT["Table.Visit(Section)<br/>line 49"] --> PRINT["printFirmware()<br/>line 51"]
    
    PRINT --> SHOW["Display: Sec, Name, Type, Size<br/>lines 97-118"]
    
    SHOW --> SCAN_CHECK["Scan mode enabled?<br/>line 124"]
    SCAN_CHECK -->|Yes| SCAN_TYPE["Check section type<br/>lines 127-140"]
    
    SCAN_TYPE -->|"FVImage"| SKIP["Skip scanning"]
    SCAN_TYPE -->|DepEx| SHOW_DEPEX["Display DepEx<br/>line 130"]
    SCAN_TYPE -->|Other| SCAN_GUID["Scan for GUIDs<br/>line 132"]
    
    SKIP --> CHILDREN["ApplyChildren()<br/>line 145"]
    SHOW_DEPEX --> CHILDREN
    SCAN_GUID --> CHILDREN
```

**Sources:** [pkg/visitors/table.go:49-51](), [pkg/visitors/table.go:124-140]()

The `Extract` visitor [pkg/visitors/extract.go:118-123]() saves sections with no encapsulated content directly to disk, using the `FileOrder` as the directory name [pkg/visitors/extract.go:120]() and file name [pkg/visitors/extract.go:122]().

---

# Page: NVRAM and Variables

# NVRAM and Variables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)

</details>



## Purpose and Scope

This document describes fiano's support for parsing and manipulating UEFI NVRAM (Non-Volatile RAM) variable storage using the NVAR format. NVRAM storage contains firmware settings, boot configuration, and runtime variables that persist across system resets. Fiano implements the NVAR storage format used by certain UEFI implementations to store these variables.

For information about other firmware storage formats, see [Firmware Volumes and Files](#3.3) and [Sections and Compression](#3.4).

## NVAR Storage Overview

NVAR (Non-Volatile Variable) storage is a proprietary format used by some UEFI firmware implementations to store variables. Unlike the standard UEFI variable services defined by the UEFI specification, NVAR uses a custom on-disk format with specific signatures, headers, and linking mechanisms.

The NVAR format organizes variables into stores (`NVarStore`) containing individual variable entries (`NVar`). Each entry has a header identifying it with the signature `NVAR` (0x5241564E) and contains the variable's GUID, name, attributes, and data.

**Key Characteristics:**

- **Signature-based identification**: Each entry begins with `0x4E 0x56 0x41 0x52` ("NVAR")
- **Linked list structure**: Entries can link to newer versions of the same variable
- **GUID indexing**: Uses a GUID store at the end to reduce space for repeated GUIDs
- **Multiple entry types**: Full entries, data-only entries, and link entries

Sources: [pkg/uefi/nvram.go:1-595]()

## NVAR Store Structure

```mermaid
graph TB
    NVarStore["NVarStore<br/>(pkg/uefi/nvram.go:157)"]
    Entries["Entries: []*NVar<br/>Variable list"]
    GUIDStore["GUIDStore: []guid.GUID<br/>Shared GUID pool"]
    Buffer["buf: []byte<br/>Raw binary data"]
    Offsets["FreeSpaceOffset<br/>GUIDStoreOffset<br/>Length"]
    
    NVarStore --> Entries
    NVarStore --> GUIDStore
    NVarStore --> Buffer
    NVarStore --> Offsets
    
    Entries --> NVar1["NVar Entry 1"]
    Entries --> NVar2["NVar Entry 2"]
    Entries --> NVarN["NVar Entry N"]
    
    NVar1 -.references.-> GUIDStore
    NVar2 -.references.-> GUIDStore
    
    GUIDStore --> GUIDEnd["Stored at end of buffer<br/>in reverse order"]
```

**NVarStore Structure**

The `NVarStore` struct represents the top-level NVRAM storage container:

| Field | Type | Description |
|-------|------|-------------|
| `Entries` | `[]*NVar` | Array of NVAR variable entries |
| `GUIDStore` | `[]guid.GUID` | Shared GUID pool stored at end of buffer |
| `buf` | `[]byte` | Raw binary representation |
| `FreeSpaceOffset` | `uint64` | Offset where free space begins |
| `GUIDStoreOffset` | `uint64` | Offset where GUID store begins |
| `Length` | `uint64` | Total length of the store |

The GUID store is located at the end of the buffer and stores GUIDs in reverse order. Individual entries can reference GUIDs by index rather than embedding them, reducing storage overhead for variables sharing the same GUID.

Sources: [pkg/uefi/nvram.go:157-194](), [pkg/uefi/nvram.go:569-595]()

## NVAR Entry Structure

```mermaid
graph TB
    subgraph "NVar Entry Layout"
        Header["NVarHeader (10 bytes)<br/>Signature + Size + Next + Attributes"]
        GUID["GUID/GUID Index<br/>(16 bytes or 1 byte)"]
        Name["Variable Name<br/>(ASCII or UCS-2)"]
        Data["Variable Data<br/>(application-specific)"]
        ExtHeader["Extended Header (optional)<br/>Timestamp, Hash, Checksum"]
    end
    
    Header --> GUID
    GUID --> Name
    Name --> Data
    Data --> ExtHeader
    
    subgraph "NVarHeader Fields"
        Sig["Signature: 0x5241564E"]
        Size["Size: uint16"]
        Next["Next: [3]uint8<br/>Offset to next version"]
        Attr["Attributes: NVarAttribute"]
    end
```

**NVarHeader Structure**

Each NVAR entry begins with a fixed-size header:

| Field | Type | Size | Description |
|-------|------|------|-------------|
| `Signature` | `uint32` | 4 bytes | Must be 0x5241564E ("NVAR") |
| `Size` | `uint16` | 2 bytes | Total size of entry including header |
| `Next` | `[3]uint8` | 3 bytes | 24-bit offset to next linked entry |
| `Attributes` | `NVarAttribute` | 1 byte | Entry attribute flags |

**NVar Entry Fields**

| Field | Type | Description |
|-------|------|-------------|
| `Header` | `NVarHeader` | Fixed header structure |
| `GUID` | `guid.GUID` | Variable GUID (if NVarEntryGUID set) |
| `GUIDIndex` | `*uint8` | Index into GUID store (if NVarEntryGUID not set) |
| `Name` | `string` | Variable name (parsed from buffer) |
| `Type` | `NVarEntryType` | Computed entry type |
| `Offset` | `uint64` | Position in store |
| `NextOffset` | `uint64` | Position of linked entry (if any) |
| `DataOffset` | `int64` | Offset where variable data begins |

Sources: [pkg/uefi/nvram.go:48-53](), [pkg/uefi/nvram.go:94-120]()

## NVAR Entry Types

```mermaid
graph LR
    subgraph "Entry Type Hierarchy"
        Invalid["InvalidNVarEntry<br/>Invalid/corrupted entry"]
        InvalidLink["InvalidLinkNVarEntry<br/>Data-only with no link"]
        Link["LinkNVarEntry<br/>Points to newer version"]
        Data["DataNVarEntry<br/>Data-only with valid link"]
        Full["FullNVarEntry<br/>Complete GUID + Name + Data"]
    end
    
    Full -.update.-> Link
    Link -.references.-> Data
    Full -.compact.-> Data
    
    Invalid -.marked by.-> InvalidAttr["Attributes.IsValid() == false"]
    InvalidLink -.missing.-> NoLink["No matching Link entry"]
```

**Entry Types**

The `NVarEntryType` enum defines five distinct entry types:

| Type | Value | Description |
|------|-------|-------------|
| `InvalidNVarEntry` | 0 | Entry is invalid or corrupted |
| `InvalidLinkNVarEntry` | 1 | Data-only entry without valid link |
| `LinkNVarEntry` | 2 | Entry linking to a newer version |
| `DataNVarEntry` | 3 | Data-only entry with valid link |
| `FullNVarEntry` | 4 | Complete entry with GUID, name, and data |

**Type Determination Logic**

Entry type is determined during parsing based on attributes and linking:

1. If `Attributes.IsValid()` returns false → `InvalidNVarEntry`
2. If `NVarEntryDataOnly` is set:
   - Search for link entry with matching `NextOffset`
   - If found → `DataNVarEntry`
   - If not found → `InvalidLinkNVarEntry`
3. If `Next` offset is set → `LinkNVarEntry`
4. Otherwise → `FullNVarEntry`

The linking mechanism allows firmware to update variables without erasing the old value immediately. A `FullNVarEntry` or `LinkNVarEntry` points via `NextOffset` to a `DataNVarEntry` containing the new data.

Sources: [pkg/uefi/nvram.go:56-80](), [pkg/uefi/nvram.go:348-374](), [pkg/uefi/nvram.go:239-246]()

## Attributes and Extended Attributes

```mermaid
graph TB
    subgraph "Standard Attributes (NVarAttribute)"
        Runtime["NVarEntryRuntime (0x01)<br/>Accessible at runtime"]
        ASCIIName["NVarEntryASCIIName (0x02)<br/>Name is ASCII vs UCS-2"]
        GUID["NVarEntryGUID (0x04)<br/>GUID embedded vs indexed"]
        DataOnly["NVarEntryDataOnly (0x08)<br/>Data-only entry"]
        ExtHeader["NVarEntryExtHeader (0x10)<br/>Has extended header"]
        HWError["NVarEntryHWErrorRecord (0x20)<br/>Hardware error record"]
        AuthWrite["NVarEntryAuthWrite (0x40)<br/>Authenticated write"]
        Valid["NVarEntryValid (0x80)<br/>Entry is valid"]
    end
    
    subgraph "Extended Attributes (NVarExtAttribute)"
        Checksum["NVarEntryExtChecksum (0x01)<br/>Contains checksum"]
        ExtAuthWrite["NVarEntryExtAuthWrite (0x10)<br/>Extended auth"]
        TimeBased["NVarEntryExtTimeBased (0x20)<br/>Time-based auth"]
    end
    
    ExtHeader --> ExtAttrField["ExtAttributes field"]
    ExtAttrField --> Checksum
    ExtAttrField --> ExtAuthWrite
    ExtAttrField --> TimeBased
```

**Standard Attributes (NVarAttribute)**

Standard attributes are stored in the header's `Attributes` field:

| Attribute | Value | Description |
|-----------|-------|-------------|
| `NVarEntryRuntime` | 0x01 | Variable accessible at runtime |
| `NVarEntryASCIIName` | 0x02 | Name encoded as ASCII (vs UCS-2) |
| `NVarEntryGUID` | 0x04 | GUID embedded in entry (vs indexed) |
| `NVarEntryDataOnly` | 0x08 | Entry contains only data, no GUID/name |
| `NVarEntryExtHeader` | 0x10 | Entry has extended header |
| `NVarEntryHWErrorRecord` | 0x20 | Hardware error record entry |
| `NVarEntryAuthWrite` | 0x40 | Authenticated write variable |
| `NVarEntryValid` | 0x80 | Entry is valid (not deleted) |

**Extended Attributes (NVarExtAttribute)**

When `NVarEntryExtHeader` is set, extended attributes and data are stored at the end of the entry:

| Field | Type | Condition | Description |
|-------|------|-----------|-------------|
| `ExtAttributes` | `NVarExtAttribute` | Always | Extended attribute flags |
| `Checksum` | `uint8` | If `NVarEntryExtChecksum` | 8-bit checksum |
| `TimeStamp` | `uint64` | If not `AuthWrite` | Time-based timestamp |
| `Hash` | `[32]byte` | If `DataOnly` not set | SHA-256 hash |

The extended header is stored at the end of the entry buffer, with size specified in the last 2 bytes before the extended header.

Sources: [pkg/uefi/nvram.go:24-42](), [pkg/uefi/nvram.go:83-91](), [pkg/uefi/nvram.go:267-346]()

## Parsing NVAR Storage

```mermaid
graph TD
    Start["NewNVarStore(buf)"]
    Init["Initialize NVarStore<br/>Copy buffer, set length"]
    Loop["Loop: offset < GUIDStoreOffset"]
    
    Start --> Init
    Init --> Loop
    
    Loop --> Check["Check if erased<br/>IsErased()"]
    Check -->|Yes| Done["Break: free space found"]
    Check -->|No| ParseEntry["newNVar(buf[offset:], offset, store)"]
    
    ParseEntry --> ParseHdr["parseHeader()<br/>Read signature + size"]
    ParseHdr --> ValidCheck["Check Attributes.IsValid()"]
    
    ValidCheck -->|Invalid| Invalid["Set Type = InvalidNVarEntry"]
    ValidCheck -->|Valid| ParseNext["parseNext()<br/>Check Next offset"]
    
    ParseNext --> ParseExt["parseExtendedHeader()"]
    ParseExt --> ParseData["parseDataOnly(store)"]
    
    ParseData -->|DataOnly| SearchLink["Search for link in store.Entries"]
    ParseData -->|Full| ParseGUID["parseGUID(store)"]
    
    ParseGUID --> ParseName["parseName()"]
    ParseName --> ParseContent["parseContent()<br/>Check for nested NVarStore"]
    
    SearchLink --> Type["Set entry Type"]
    ParseContent --> Type
    Invalid --> Type
    
    Type --> Append["Append to store.Entries"]
    Append --> NextOffset["offset += entry.Size"]
    NextOffset --> UpdateGUID["Update GUIDStoreOffset"]
    UpdateGUID --> Loop
    
    Done --> Return["Return NVarStore"]
```

**Parsing Flow**

The parsing process implemented in `NewNVarStore` follows these steps:

1. **Initialization**: Create `NVarStore`, copy buffer, set initial offsets
2. **Entry iteration**: Loop through buffer from offset 0
3. **Free space detection**: Check if remaining buffer is erased
4. **Header parsing**: Read NVAR signature, size, next pointer, attributes
5. **Validity check**: Verify `NVarEntryValid` attribute
6. **Extended header**: Parse optional extended header from end of entry
7. **Data-only resolution**: For data-only entries, search for link entry
8. **GUID extraction**: Read GUID from entry or index from GUID store
9. **Name extraction**: Parse ASCII or UCS-2 encoded name
10. **Nested store**: Attempt to parse entry data as nested NVarStore
11. **Offset update**: Advance to next entry, update GUID store offset

**Key Functions**

- `NewNVarStore(buf []byte) (*NVarStore, error)` - Main parsing entry point
- `newNVar(buf []byte, offset uint64, s *NVarStore) (*NVar, error)` - Parse single entry
- `parseHeader(buf []byte) error` - Parse NVAR header
- `parseNext() error` - Parse Next offset field
- `parseExtendedHeader() error` - Parse extended header at end of entry
- `parseDataOnly(s *NVarStore) bool` - Resolve data-only entry by finding link
- `parseGUID(s *NVarStore) error` - Extract GUID or index
- `parseName() error` - Extract variable name
- `parseContent(buf []byte) error` - Attempt to parse nested store

Sources: [pkg/uefi/nvram.go:569-595](), [pkg/uefi/nvram.go:439-492](), [pkg/uefi/nvram.go:222-236](), [pkg/uefi/nvram.go:248-265](), [pkg/uefi/nvram.go:267-346](), [pkg/uefi/nvram.go:348-374](), [pkg/uefi/nvram.go:377-396](), [pkg/uefi/nvram.go:398-419](), [pkg/uefi/nvram.go:421-437]()

## GUID Store and Indexing

```mermaid
graph TB
    subgraph "GUID Store Layout"
        Buffer["NVRAM Buffer"]
        Entries["Variable Entries"]
        Free["Free Space"]
        GUIDs["GUID Store"]
        
        Buffer --> Entries
        Entries --> Free
        Free --> GUIDs
    end
    
    subgraph "GUID Store Details"
        LastGUID["GUID N (16 bytes)"]
        PrevGUID["GUID N-1 (16 bytes)"]
        FirstGUID["GUID 0 (16 bytes)"]
        
        LastGUID --> PrevGUID
        PrevGUID --> FirstGUID
    end
    
    subgraph "Entry Referencing"
        Entry1["Entry: GUIDIndex = 0"]
        Entry2["Entry: GUIDIndex = 1"]
        Entry3["Entry: GUIDIndex = N"]
        
        Entry1 -.reads.-> FirstGUID
        Entry2 -.reads.-> PrevGUID
        Entry3 -.reads.-> LastGUID
    end
```

**GUID Store Mechanism**

The GUID store is a space optimization technique where GUIDs are stored once at the end of the NVRAM buffer instead of embedding them in every entry. Entries reference GUIDs by index rather than storing them inline.

**Storage Layout**

- GUIDs are stored at the end of the buffer
- GUIDs are written in **reverse order** (last index first)
- Each GUID occupies 16 bytes
- `GUIDStoreOffset` marks the beginning of the GUID store
- The store grows backward from the end of the buffer

**Indexing**

When an entry's `NVarEntryGUID` attribute is **not set**:
- Entry contains a single-byte `GUIDIndex` field
- Index 0 refers to the first GUID (closest to buffer end)
- Index N refers to the Nth GUID

When the attribute **is set**:
- Entry embeds the full 16-byte GUID
- No indexing is used

**GUID Lookup**

The `getGUIDFromStore(i uint8)` method:

1. Checks if index `i` is already in cached `GUIDStore`
2. If not, seeks to position `len(buf) - (i+1)*16` from buffer end
3. Reads GUID in little-endian format
4. Caches GUID in `GUIDStore` array
5. Returns GUID

**Assembly**

The `GetGUIDStoreBuf()` method reconstructs the binary GUID store:

1. Creates buffer for all GUIDs
2. Writes GUIDs in **reverse order** (highest index first)
3. Each GUID written in little-endian format
4. Returns buffer to append to NVRAM data

Sources: [pkg/uefi/nvram.go:196-220](), [pkg/uefi/nvram.go:597-607]()

## Assembly and Modification

```mermaid
graph TD
    Start["Assemble(content, checkOnly)"]
    
    Start --> ValidCheck["Check IsValid()"]
    ValidCheck -->|Invalid| Error1["Return error:<br/>cannot construct Invalid NVAR"]
    ValidCheck -->|Valid| LinkCheck["Check NextOffset != 0"]
    
    LinkCheck -->|True, !checkOnly| Error2["Return error:<br/>cannot update link"]
    LinkCheck -->|False or checkOnly| WriteHdr["Write Header to buffer"]
    
    WriteHdr --> DataOnlyCheck["Check NVarEntryDataOnly"]
    DataOnlyCheck -->|Set| WriteContent["Write content to buffer"]
    DataOnlyCheck -->|Not set| WriteGUID["Write GUID/GUIDIndex"]
    
    WriteGUID --> WriteName["Write Name<br/>(ASCII or UCS-2)"]
    WriteName --> UpdateOffset["Update/Check DataOffset"]
    UpdateOffset --> WriteContent
    
    WriteContent --> UpdateSize["Update/Check Header.Size"]
    UpdateSize --> SetBuf["SetBuf(buffer)"]
    SetBuf --> Return["Return nil"]
    
    Error1 --> End
    Error2 --> End
    Return --> End
```

**Assembly Process**

The `Assemble(content []byte, checkOnly bool)` method reconstructs or validates an NVAR entry:

**Parameters:**
- `content`: Variable data (everything after header/GUID/name)
- `checkOnly`: If true, validate structure; if false, update fields

**Process:**

1. **Validation**: Verify entry is valid type (not Invalid)
2. **Link check**: Ensure entry is not a link (NextOffset == 0) when updating
3. **Header construction**: 
   - Set signature to `NVarEntrySignature`
   - Set Next based on NextOffset or erase polarity
   - Write header to buffer
4. **GUID handling**:
   - If not DataOnly: Write GUID or GUIDIndex based on attributes
5. **Name handling**:
   - If not DataOnly: Write ASCII or UCS-2 name with null terminator
6. **Offset management**:
   - In checkOnly mode: verify DataOffset matches
   - In update mode: set DataOffset to current position
7. **Content writing**: Append provided content
8. **Size management**:
   - In checkOnly mode: verify Size matches
   - In update mode: set Size to total length

**Important Notes:**

- Entries with `NextOffset != 0` (links) cannot be updated directly
- Use "compact" operation to resolve links before modification
- After assembly with `checkOnly=false`, entry must be assembled again to fix header
- The method only handles the entry itself, not extended headers

Sources: [pkg/uefi/nvram.go:494-567]()

## Integration with Firmware Tree

```mermaid
graph TB
    subgraph "Firmware Hierarchy"
        FlashImage["FlashImage"]
        BIOSRegion["BIOSRegion"]
        FirmwareVolume["FirmwareVolume"]
        File["File"]
        NVarStore["NVarStore"]
        NVar["NVar"]
    end
    
    FlashImage --> BIOSRegion
    BIOSRegion --> FirmwareVolume
    FirmwareVolume --> File
    File --> NVarStore
    NVar --> NestedStore["NVarStore (nested)"]
    
    subgraph "Visitor Operations"
        Table["Table Visitor<br/>Display structure"]
        Extract["Extract Visitor<br/>Export to disk"]
        ParseDir["ParseDir Visitor<br/>Reconstruct from disk"]
        Validate["Validate Visitor<br/>Integrity checks"]
    end
    
    NVarStore -.visited by.-> Table
    NVarStore -.visited by.-> Extract
    NVarStore -.visited by.-> ParseDir
    
    NVar -.visited by.-> Table
    NVar -.visited by.-> Extract
    NVar -.visited by.-> ParseDir
```

**Firmware Interface Implementation**

Both `NVarStore` and `NVar` implement the `Firmware` interface:

**NVarStore Methods:**
- `Buf() []byte` - Returns raw buffer
- `SetBuf(buf []byte)` - Sets raw buffer
- `Apply(v Visitor) error` - Applies visitor to store
- `ApplyChildren(v Visitor) error` - Applies visitor to all entries

**NVar Methods:**
- `Buf() []byte` - Returns entry buffer
- `SetBuf(buf []byte)` - Sets entry buffer
- `Apply(v Visitor) error` - Applies visitor to entry
- `ApplyChildren(v Visitor) error` - Applies visitor to nested store (if any)

**Visitor Support**

The NVRAM structures are integrated with fiano's visitor pattern:

**Table Visitor** - Displays NVRAM structure:
```
NVAR Store                      0x12000  0x10000
 NVAR  {guid}  [Full] VarName   0x12000  0x100
 NVAR  {guid}  [Link] VarName   0x12100  0x50
 Free                           0x12150  0xeb0
 GUIDStore     5 GUID            0x12ff0  0x50
```

**Extract Visitor** - Exports NVRAM to disk:
- NVarStore: Creates directory for store
- Valid NVar: Exports data to `{GUID}/{Name}.bin`
- Link NVar: Exports to `{GUID}/{Name}-{offset}.bin`
- Invalid NVar: Exports full entry to `{offset}.nvar`

**ParseDir Visitor** - Reconstructs from extracted files:
- Reads entry data from disk
- Prepends header bytes based on `DataOffset`
- Restores full entry structure

Sources: [pkg/uefi/nvram.go:122-155](), [pkg/uefi/nvram.go:169-194](), [pkg/visitors/table.go:61-64](), [pkg/visitors/table.go:156-159](), [pkg/visitors/extract.go:125-138](), [pkg/visitors/parsedir.go:65-72]()

## Checksum Calculation

```mermaid
graph LR
    subgraph "Checksum Algorithm"
        Start["Start: checksum = 0"]
        Range1["Add bytes [4-5]<br/>Size + Flags"]
        Skip["Skip bytes [6-8]<br/>Next field"]
        Range2["Add byte [9]<br/>Attributes"]
        Range3["Add bytes [10-Size]<br/>Data + Ext Header"]
        Negate["If sum != 0:<br/>checksum = -checksum"]
    end
    
    Start --> Range1
    Range1 --> Skip
    Skip --> Range2
    Range2 --> Range3
    Range3 --> Negate
    
    subgraph "Excluded from Checksum"
        Sig["Bytes [0-3]<br/>Signature 'NVAR'"]
        Next["Bytes [6-8]<br/>Next pointer"]
    end
```

**Checksum Algorithm**

When `NVarEntryExtChecksum` is set in the extended attributes, an 8-bit checksum is calculated and stored:

**Checksum Calculation:**

1. Initialize sum to 0
2. **Include** bytes [4-5]: Size field
3. **Skip** bytes [6-8]: Next field (links don't affect checksum)
4. **Include** byte [9]: Attributes field
5. **Include** bytes [10-Size]: All data including extended header
6. If sum ≠ 0: negate sum (`checksum = -sum`)
7. Store checksum in extended header

**Excluded Fields:**

- **Signature [0-3]**: Always "NVAR", not checksummed
- **Next [6-8]**: Linking metadata, excluded so linking doesn't invalidate checksum

**Storage Location:**

The checksum byte is stored in the extended header at position `Size - sizeof(ExtendedHeaderSize) - 1`, just before the extended header size field.

**Verification:**

To verify, recalculate checksum over the same ranges. The result should be 0 if the checksum is valid.

Sources: [pkg/uefi/nvram.go:294-318]()

## Common Operations

**Creating an NVarStore from Buffer:**
```
store, err := uefi.NewNVarStore(buffer)
if err != nil {
    return err
}
// Access entries
for _, entry := range store.Entries {
    if entry.IsValid() {
        fmt.Printf("Variable: %s = %x\n", entry.Name, entry.Buf()[entry.DataOffset:])
    }
}
```

**Extracting GUID Store:**
```
guidStoreBytes, err := store.GetGUIDStoreBuf()
if err != nil {
    return err
}
// guidStoreBytes contains GUIDs in reverse order
```

**Modifying Variable Data:**
```
// Find variable by name
for _, entry := range store.Entries {
    if entry.Name == "TargetVar" && entry.Type == uefi.FullNVarEntry {
        newData := []byte{0x01, 0x02, 0x03}
        // Assemble with new data (update mode)
        err := entry.Assemble(newData, false)
        if err != nil {
            return err
        }
        // Re-assemble to fix header
        err = entry.Assemble(entry.Buf()[entry.DataOffset:], false)
        if err != nil {
            return err
        }
    }
}
```

**Traversing with Visitor:**
```
// Display NVRAM structure
table := &visitors.Table{}
err := store.Apply(table)

// Extract to disk
extract := &visitors.Extract{BasePath: "output", DirPath: ".", Index: new(uint64)}
err := store.Apply(extract)
```

Sources: [pkg/uefi/nvram.go:569-595](), [pkg/uefi/nvram.go:597-607](), [pkg/uefi/nvram.go:494-567](), [pkg/visitors/table.go:61-64](), [pkg/visitors/extract.go:125-138]()

---

# Page: Visitor Pattern Framework

# Visitor Pattern Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



The Visitor Pattern Framework is the core architectural pattern used throughout fiano for traversing and manipulating firmware structures. It provides a uniform interface for operations like display, extraction, validation, and modification of firmware components without modifying the firmware type definitions themselves.

For information about specific firmware types that visitors operate on, see [UEFI Firmware System](#3). For command-line tools that use visitors, see [utk - UEFI Tool Kit](#2.1).

## Purpose and Design

The visitor pattern separates operations from the firmware data structures, enabling:

- **Extensibility**: New operations can be added without modifying firmware types
- **Modularity**: Each operation is isolated in its own visitor implementation
- **Composability**: Multiple visitors can be chained together in sequence
- **Uniform Interface**: All operations follow the same traversal mechanism

The framework consists of two primary interfaces that work together:

1. **`Visitor`**: Defines operations that can be applied to firmware
2. **`Firmware`**: Defines firmware types that accept visitor operations

Sources: [pkg/uefi/visitor.go:1-36](), [pkg/uefi/uefi.go:72-87]()

## Core Interfaces

### Visitor Interface

```mermaid
classDiagram
    class Visitor {
        <<interface>>
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Table {
        +W *tabwriter.Writer
        +Scan bool
        +Layout bool
        +Depth int
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Assemble {
        -useFFS3 bool
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Extract {
        +BasePath string
        +DirPath string
        +Index *uint64
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    class Validate {
        +W io.Writer
        +Errors []error
        +Run(Firmware) error
        +Visit(Firmware) error
    }
    
    Visitor <|.. Table
    Visitor <|.. Assemble
    Visitor <|.. Extract
    Visitor <|.. Validate
```

**`Visitor` Interface Methods**

| Method | Purpose | When to Use |
|--------|---------|-------------|
| `Run(Firmware) error` | Entry point with setup/teardown | Called by external code to start visitor execution |
| `Visit(Firmware) error` | Core traversal logic | Called recursively during tree traversal |

The `Run()` method wraps `Visit()` and performs initialization tasks like setting up output writers or resetting state. The `Visit()` method contains the type-specific logic and recursion control.

Sources: [pkg/uefi/visitor.go:7-36]()

### Firmware Interface

```mermaid
classDiagram
    class Firmware {
        <<interface>>
        +Buf() []byte
        +SetBuf([]byte)
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class FirmwareVolume {
        +Files []*File
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class File {
        +Sections []*Section
        +NVarStore *NVarStore
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class Section {
        +Encapsulated []*TypedFirmware
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class MERegion {
        +FPT *MEFPT
        +Buf() []byte
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    Firmware <|.. FirmwareVolume
    Firmware <|.. File
    Firmware <|.. Section
    Firmware <|.. MERegion
```

**`Firmware` Interface Methods**

| Method | Purpose | Behavior |
|--------|---------|----------|
| `Buf() []byte` | Access raw binary data | Returns the underlying buffer |
| `SetBuf([]byte)` | Update binary data | Sets the underlying buffer |
| `Apply(Visitor) error` | Accept a visitor | Calls `visitor.Visit(this)` |
| `ApplyChildren(Visitor) error` | Visit children | Iterates children and calls `child.Apply(visitor)` |

The `Apply()` method delegates to the visitor's `Visit()` method, passing itself as an argument. The `ApplyChildren()` method provides controlled recursion by iterating over child nodes.

Sources: [pkg/uefi/uefi.go:72-87](), [pkg/uefi/firmwarevolume.go:119-132](), [pkg/uefi/file.go:294-313](), [pkg/uefi/section.go:246-259]()

## Visitor Execution Model

### Traversal Flow

```mermaid
sequenceDiagram
    participant Client
    participant Visitor
    participant FirmwareRoot as "Firmware (Root)"
    participant Child1 as "Firmware (Child 1)"
    participant Child2 as "Firmware (Child 2)"
    
    Client->>Visitor: Run(FirmwareRoot)
    activate Visitor
    Note over Visitor: Setup phase
    Visitor->>FirmwareRoot: Apply(Visitor)
    activate FirmwareRoot
    FirmwareRoot->>Visitor: Visit(FirmwareRoot)
    activate Visitor
    Note over Visitor: Process root node
    Visitor->>FirmwareRoot: ApplyChildren(Visitor)
    FirmwareRoot->>Child1: Apply(Visitor)
    activate Child1
    Child1->>Visitor: Visit(Child1)
    Note over Visitor: Process child 1
    Visitor-->>Child1: return
    Child1-->>FirmwareRoot: return
    deactivate Child1
    FirmwareRoot->>Child2: Apply(Visitor)
    activate Child2
    Child2->>Visitor: Visit(Child2)
    Note over Visitor: Process child 2
    Visitor-->>Child2: return
    Child2-->>FirmwareRoot: return
    deactivate Child2
    FirmwareRoot-->>Visitor: return
    deactivate Visitor
    FirmwareRoot-->>Visitor: return
    deactivate FirmwareRoot
    Note over Visitor: Teardown phase
    Visitor-->>Client: return
    deactivate Visitor
```

The traversal follows a depth-first pattern where each node:
1. Receives the visitor via `Apply()`
2. Passes itself to `Visit()` for processing
3. Optionally recurses via `ApplyChildren()`

Visitors control recursion by choosing whether to call `ApplyChildren()` in their `Visit()` implementation.

Sources: [pkg/uefi/visitor.go:7-26](), [pkg/uefi/firmwarevolume.go:119-132]()

### Recursion Control Patterns

**Full Recursion (Default)**
```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    // Process current node
    // ...
    // Recurse to all children
    return f.ApplyChildren(v)
}
```

**Selective Recursion**
```go
func (v *Table) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.File:
        // Process file
        // Only recurse if depth allows
        if v.Depth <= 0 || v.indent < v.Depth {
            return f.ApplyChildren(v)
        }
        return nil
    default:
        return f.ApplyChildren(v)
    }
}
```

**No Recursion**
```go
func (v *Extract) Visit(f uefi.Firmware) error {
    if len(f.Encapsulated) == 0 {
        // Leaf node, extract binary
        return v.extractBinary(f.Buf(), "filename")
    }
    // Has children, but don't extract; let children handle themselves
    return f.ApplyChildren(v)
}
```

Sources: [pkg/visitors/table.go:36-80](), [pkg/visitors/extract.go:92-167]()

## CLI Registration System

### Registration Architecture

```mermaid
graph TB
    subgraph "Package Init Functions"
        TableInit["init() in table.go"]
        AssembleInit["init() in assemble.go"]
        ExtractInit["init() in extract.go"]
        ValidateInit["init() in validate.go"]
    end
    
    subgraph "Visitor Registry"
        RegisterCLI["RegisterCLI()"]
        VisitorRegistry["visitorRegistry map[string]visitorEntry"]
    end
    
    subgraph "CLI Parsing"
        ParseCLI["ParseCLI(args)"]
        CreateVisitor["createVisitor(args)"]
    end
    
    subgraph "CLI Execution"
        ExecuteCLI["ExecuteCLI(firmware, visitors)"]
        RunVisitor["visitor.Run(firmware)"]
    end
    
    TableInit -->|"RegisterCLI('table', ...)"| RegisterCLI
    AssembleInit -->|"RegisterCLI('save', ...)"| RegisterCLI
    ExtractInit -->|"RegisterCLI('extract', ...)"| RegisterCLI
    ValidateInit -->|"RegisterCLI('validate', ...)"| RegisterCLI
    
    RegisterCLI -->|stores| VisitorRegistry
    
    ParseCLI -->|looks up| VisitorRegistry
    ParseCLI -->|calls| CreateVisitor
    CreateVisitor -->|returns| ParseCLI
    
    ExecuteCLI -->|for each visitor| RunVisitor
```

**Registration Example**

Each visitor registers itself in an `init()` function:

```go
func init() {
    RegisterCLI("table", "print out important information in a pretty table", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Table{}, nil
        })
}
```

The `RegisterCLI()` function signature:

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | `string` | CLI command name (e.g., "table", "extract") |
| `help` | `string` | Help text shown to users |
| `numArgs` | `int` | Number of arguments required |
| `createVisitor` | `func([]string) (uefi.Visitor, error)` | Factory function |

Sources: [pkg/visitors/cli.go:29-42](), [pkg/visitors/table.go:189-202](), [pkg/visitors/extract.go:169-178](), [pkg/visitors/validate.go:255-259]()

### CLI Execution Pipeline

```mermaid
flowchart LR
    Args["Command Args<br/>'rom.bin table extract dir'"]
    Parse["ParseCLI()<br/>Creates visitor list"]
    Load["Load Firmware<br/>uefi.Parse() or ParseDir"]
    Execute["ExecuteCLI()<br/>Run each visitor"]
    Result["Modified Firmware<br/>or Output"]
    
    Args --> Parse
    Parse --> Load
    Load --> Execute
    Execute --> Result
    
    Parse -.->|"[Table, Extract]"| Execute
```

**Step-by-Step Execution**

1. **Parse Arguments**: `ParseCLI(args)` converts command-line arguments into a list of visitors
2. **Load Firmware**: Either parse binary image or load from directory structure
3. **Execute Visitors**: `ExecuteCLI(firmware, visitors)` runs each visitor in sequence
4. **Output/Save**: Visitors produce output (display, files) or modify firmware tree

Sources: [pkg/visitors/cli.go:44-76](), [pkg/utk/utk.go:16-59](), [cmds/utk/utk.go:99-114]()

## Built-in Visitor Implementations

### Table Visitor

**Purpose**: Display firmware structure as human-readable tables

```mermaid
graph TB
    Table["Table Visitor"]
    
    Table -->|"Layout=false"| StandardTable["Standard Table<br/>GUID, Type, Size"]
    Table -->|"Layout=true"| LayoutTable["Layout Table<br/>Offset, Size"]
    Table -->|"Scan=true"| ScanTable["Scan Table<br/>+ GUID References"]
    
    StandardTable -->|Row Format| StdFormat["'Node  GUID/Name  Type  Size'"]
    LayoutTable -->|Row Format| LayFormat["'Node  GUID/Name/Type  Offset  Size'"]
    ScanTable -->|Additional| ScanGuids["Scans binary for<br/>known GUIDs"]
```

**Table Visitor Configuration**

| Field | Type | Purpose |
|-------|------|---------|
| `W` | `*tabwriter.Writer` | Output destination |
| `Scan` | `bool` | Enable GUID scanning in raw data |
| `Layout` | `bool` | Include offset information |
| `Depth` | `int` | Maximum recursion depth (0 = unlimited) |

**Visitor Registration**

The Table visitor registers three CLI commands:

| Command | Configuration | Description |
|---------|---------------|-------------|
| `table` | `Layout=false, Depth=0` | Standard table view |
| `layout-table` | `Layout=true, Depth=1` | Top-level FV offsets only |
| `layout-table-full` | `Layout=true, Depth=0` | Full offset information |
| `scan` | `Scan=true` | Table with GUID scanning |

**Type-Specific Handling**

```go
switch f := f.(type) {
case *uefi.FlashImage:
    return v.printFirmware(f, "Image", "", "", 0, 0)
case *uefi.FirmwareVolume:
    return v.printFirmware(f, "FV", f.String(), f.FVType, 
                          v.offset+f.FVOffset, v.offset+f.FVOffset+f.DataOffset)
case *uefi.File:
    return v.printFirmware(f, "File", f.Header.GUID.String(), f.Header.Type,
                          v.curOffset, v.curOffset+f.DataOffset)
// ... more cases
}
```

Sources: [pkg/visitors/table.go:18-202]()

### Assemble Visitor

**Purpose**: Reconstruct binary firmware from the parsed tree structure

```mermaid
flowchart TB
    Root["Firmware Tree<br/>(Modified Structure)"]
    
    Assemble["Assemble Visitor"]
    
    Root --> Assemble
    
    Assemble --> Leaf["Process Leaves<br/>Sections/Files"]
    Leaf --> Parent["Process Parents<br/>Files/FVs"]
    Parent --> Top["Process Root<br/>FlashImage"]
    
    Leaf -.->|"Generate Headers"| LeafBin["Section Binary + Header"]
    Parent -.->|"Concatenate + Pad"| ParentBin["File Binary + Header"]
    Top -.->|"Checksum + Layout"| TopBin["Final Binary Image"]
    
    LeafBin --> ParentBin
    ParentBin --> TopBin
```

**Assembly Process by Type**

| Firmware Type | Assembly Steps |
|---------------|----------------|
| `Section` | 1. Process encapsulated sections<br/>2. Apply compression if GUID-defined<br/>3. Generate section header<br/>4. Set extended header flag if size ≥ 16 MiB |
| `File` | 1. Assemble all sections<br/>2. Pad sections to 4-byte alignment<br/>3. Calculate file size<br/>4. Compute header/body checksums<br/>5. Generate file header |
| `FirmwareVolume` | 1. Insert files with alignment<br/>2. Add pad files if needed<br/>3. Extend/shrink to block boundaries<br/>4. Update FFS3 GUID if large files present<br/>5. Recompute FV header checksum |
| `FlashImage` | 1. Sort regions by offset<br/>2. Verify no gaps/overlaps<br/>3. Concatenate IFD + regions |

**FFS3 Detection Logic**

The Assemble visitor automatically upgrades firmware volumes to FFS3 format when files or sections exceed 16 MiB:

```go
f.SetSize(uefi.FileHeaderMinLength+dLen, true)
if f.Header.ExtendedSize > 0xFFFFFF {
    v.useFFS3 = true  // Signal to enclosing FV
}
```

The enclosing firmware volume then updates its GUID:

```go
if v.useFFS3 && f.FileSystemGUID == *uefi.FFS2 {
    f.FileSystemGUID = *uefi.FFS3
    copy(fBuf[16:32], f.FileSystemGUID[:])
}
v.useFFS3 = false  // Reset for next FV
```

Sources: [pkg/visitors/assemble.go:21-501]()

### Extract Visitor

**Purpose**: Export firmware components to a directory hierarchy

```mermaid
graph TB
    Firmware["Firmware Tree"]
    
    Extract["Extract Visitor"]
    
    Firmware --> Extract
    
    Extract -->|"Creates"| DirStructure["Directory Structure"]
    Extract -->|"Writes"| Summary["summary.json"]
    
    subgraph "Directory Layout"
        Root["BasePath/"]
        Root --> FV["0x0/<br/>FirmwareVolume"]
        FV --> File1["GUID/<br/>File"]
        File1 --> Sec1["0/<br/>Section"]
        Root --> IFD["ifd/<br/>FlashDescriptor"]
        Root --> BIOS["bios/<br/>BIOSRegion"]
    end
    
    DirStructure -.->|mirrors| Root
```

**Path Construction Rules**

| Firmware Type | Directory Name | File Name | Example Path |
|---------------|----------------|-----------|--------------|
| `FirmwareVolume` | `{FVOffset}` | `fvh.bin` or `fv.bin` | `0x540000/fvh.bin` |
| `File` | `{GUID}/{Index}` | `{GUID}.ffs` | `7CB8BDC9-F8EB-4F34-AAEA-3EE4AF6516A1/0/` |
| `Section` | `{FileOrder}` | `{FileOrder}.sec` | `0/0.sec` |
| `NVar` | `{GUID}` | `{Name}.bin` or `{Name}-{Offset}.bin` | `CEF5B9A3-476D-497F-9FDC-E98143E0422C/Setup.bin` |
| `FlashDescriptor` | `ifd` | `flashdescriptor.bin` | `ifd/flashdescriptor.bin` |
| `BIOSRegion` | `bios` | `biosregion.bin` | `bios/` |
| `MERegion` | `me` | `meregion.bin` | `me/meregion.bin` |

**Extract Workflow**

```mermaid
sequenceDiagram
    participant Client
    participant Extract
    participant FW as "Firmware Node"
    participant FS as "Filesystem"
    
    Client->>Extract: Run(firmware)
    Extract->>Extract: Check --force flag
    Extract->>Extract: Reset index counter
    Extract->>FW: Apply(Extract)
    
    loop For each node
        FW->>Extract: Visit(node)
        Extract->>Extract: Update DirPath
        alt Has children
            Extract->>FS: Write header only
        else Leaf node
            Extract->>FS: Write full binary
        end
        Extract->>FW: ApplyChildren(Extract)
    end
    
    Extract->>FS: Write summary.json
    Extract-->>Client: return
```

**Options**

| Flag | Effect |
|------|--------|
| `--force` | Allow extraction to non-empty directory |
| `--remove` | Delete existing directory before extraction |

Sources: [pkg/visitors/extract.go:22-178]()

### Validate Visitor

**Purpose**: Perform integrity checks on firmware structures

```mermaid
graph TB
    Validate["Validate Visitor"]
    
    Validate --> FlashChecks["Flash Image Checks"]
    Validate --> IFDChecks["IFD Checks"]
    Validate --> FVChecks["Firmware Volume Checks"]
    Validate --> FileChecks["File Checks"]
    Validate --> SectionChecks["Section Checks"]
    
    FlashChecks -->|Signature| SigCheck["Verify 0x0FF0A55A signature"]
    
    IFDChecks -->|Offsets| BaseCheck["MasterBase != RegionBase<br/>RegionBase != ComponentBase"]
    IFDChecks -->|Bounds| BoundCheck["Bases < MaxBase (0xFC0)"]
    
    FVChecks -->|Header| HdrCheck["HeaderLen ≥ MinSize<br/>Signature == '_FVH'"]
    FVChecks -->|Length| LenCheck["Length == Buffer Size"]
    FVChecks -->|Checksum| CksumCheck["Header Checksum == 0"]
    FVChecks -->|Version| VerCheck["Revision == 2"]
    
    FileChecks -->|Size| FSizeCheck["ExtendedSize == Buf Size"]
    FileChecks -->|Header| FHdrCheck["Header Checksum == 0"]
    FileChecks -->|Body| FBodyCheck["Body Checksum == 0<br/>(if HasChecksum)"]
    
    SectionChecks -->|Size| SSizeCheck["ExtendedSize == Buf Size"]
```

**Validation Error Collection**

The Validate visitor accumulates errors rather than failing immediately:

```go
type Validate struct {
    W      io.Writer   // Optional error output
    Errors []error     // Accumulated errors
}

func (v *Validate) Visit(f uefi.Firmware) error {
    // Perform checks
    if condition {
        v.Errors = append(v.Errors, fmt.Errorf("..."))
    }
    return f.ApplyChildren(v)  // Continue validation
}
```

**Checksum Verification Examples**

Firmware Volume Header:
```go
sum, err := uefi.Checksum16(f.Buf()[:f.HeaderLen])
if sum != 0 {
    v.Errors = append(v.Errors, fmt.Errorf("header did not sum to 0, got: %#x", sum))
}
```

File Header:
```go
if sum := f.ChecksumHeader(); sum != 0 {
    v.Errors = append(v.Errors, fmt.Errorf("file %v header checksum failure", fh.GUID))
}
```

File Body:
```go
if fh.Attributes.HasChecksum() {
    if sum := uefi.Checksum8(f.Buf()[headerSize:]); sum != 0 {
        v.Errors = append(v.Errors, fmt.Errorf("file %v body checksum failure", fh.GUID))
    }
}
```

Sources: [pkg/visitors/validate.go:17-259]()

### ParseDir Visitor

**Purpose**: Reconstruct firmware tree from extracted directory structure

```mermaid
flowchart LR
    Dir["Extracted Directory"]
    JSON["summary.json"]
    
    Dir --> Parse["ParseDir.Parse()"]
    JSON --> Parse
    
    Parse -->|"Unmarshal"| Tree["Firmware Tree<br/>(no buffers)"]
    
    Tree -->|"Apply(ParseDir)"| Visit["ParseDir.Visit()"]
    
    Visit -->|"For each node"| ReadBuf["Read binary from<br/>ExtractPath"]
    
    ReadBuf -->|"SetBuf()"| Hydrate["Hydrated Tree<br/>(with buffers)"]
```

**Parse Workflow**

1. **Read JSON**: Load `summary.json` containing tree structure
2. **Unmarshal**: Use `uefi.UnmarshalFirmware()` to create tree skeleton
3. **Visit Tree**: Apply ParseDir visitor to populate buffers
4. **Read Files**: For each node, read binary from its `ExtractPath`
5. **Set Buffers**: Call `SetBuf()` on each node

**Buffer Loading Logic**

```go
func (v *ParseDir) Visit(f uefi.Firmware) error {
    var fBuf []byte
    
    switch f := f.(type) {
    case *uefi.FirmwareVolume:
        fBuf, err = v.readBuf(f.ExtractPath)
    case *uefi.File:
        fBuf, err = v.readBuf(f.ExtractPath)
    case *uefi.Section:
        fBuf, err = v.readBuf(f.ExtractPath)
    // ... more cases
    }
    
    f.SetBuf(fBuf)
    return f.ApplyChildren(v)
}
```

**Usage Pattern**

Typically paired with Assemble to round-trip firmware:
```
utk rom.bin extract dir/       # Extract + save JSON
# ... modify files in dir/ ...
utk dir/ save modified.rom     # ParseDir + Assemble
```

Sources: [pkg/visitors/parsedir.go:15-97]()

## Creating Custom Visitors

### Implementation Template

```mermaid
flowchart TB
    Define["1. Define Visitor Struct"]
    Implement["2. Implement Visitor Interface"]
    Register["3. Register CLI Command"]
    
    Define --> Implement
    Implement --> Register
    
    Implement -->|Required| RunMethod["Run(Firmware) error"]
    Implement -->|Required| VisitMethod["Visit(Firmware) error"]
    
    RunMethod -.->|Setup| Init["Initialize state"]
    RunMethod -.->|Execute| CallApply["Call f.Apply(v)"]
    RunMethod -.->|Teardown| Cleanup["Cleanup/output"]
    
    VisitMethod -.->|Switch| TypeSwitch["switch f := f.(type)"]
    TypeSwitch -.->|Process| HandleTypes["Handle specific types"]
    HandleTypes -.->|Recurse| ApplyChildren["f.ApplyChildren(v)"]
```

**Minimal Visitor Implementation**

```go
package visitors

import "github.com/linuxboot/fiano/pkg/uefi"

// MyVisitor does something to firmware
type MyVisitor struct {
    // State fields
    OutputPath string
}

// Run initializes the visitor and calls Apply
func (v *MyVisitor) Run(f uefi.Firmware) error {
    // Setup phase
    
    // Execute visitor
    if err := f.Apply(v); err != nil {
        return err
    }
    
    // Teardown phase
    return nil
}

// Visit processes each firmware node
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    
    case *uefi.File:
        // Process files
        // ...
        return f.ApplyChildren(v)
    
    case *uefi.Section:
        // Process sections
        // ...
        return f.ApplyChildren(v)
    
    default:
        // Default: recurse to children
        return f.ApplyChildren(v)
    }
}

// Register the visitor for CLI use
func init() {
    RegisterCLI("mycommand", "description of what it does", 1,
        func(args []string) (uefi.Visitor, error) {
            return &MyVisitor{
                OutputPath: args[0],
            }, nil
        })
}
```

**Visitor State Management**

When recursing, create a copy if you need independent state per subtree:

```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.FirmwareVolume:
        // Create a copy with modified state
        v2 := *v
        v2.Depth++
        v2.CurrentPath = filepath.Join(v.CurrentPath, "subdir")
        
        // Process with modified state
        return f.ApplyChildren(&v2)
    
    default:
        return f.ApplyChildren(v)
    }
}
```

Sources: [pkg/visitors/table.go:18-202](), [pkg/visitors/extract.go:22-178]()

### Type Switching Patterns

**Basic Type Switch**

```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.FlashImage:
        // Handle flash image
    case *uefi.FirmwareVolume:
        // Handle firmware volume
    case *uefi.File:
        // Handle file
    case *uefi.Section:
        // Handle section
    default:
        // Handle unknown types
    }
    return f.ApplyChildren(v)
}
```

**Conditional Recursion**

```go
func (v *MyVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.File:
        if shouldProcessFile(f) {
            process(f)
            return f.ApplyChildren(v)  // Recurse
        }
        return nil  // Skip subtree
    
    default:
        return f.ApplyChildren(v)
    }
}
```

**Early Termination**

```go
func (v *FindVisitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.File:
        if matches(f, v.Pattern) {
            v.Found = append(v.Found, f)
            if v.First {
                return nil  // Stop traversal
            }
        }
    }
    return f.ApplyChildren(v)
}
```

Sources: [pkg/visitors/table.go:36-80]()

## Integration Examples

### Command-Line Pipeline

```mermaid
flowchart LR
    Input["Input:<br/>firmware.rom"]
    
    Parse["uefi.Parse()"]
    
    Input --> Parse
    
    Parse --> V1["Visitor 1:<br/>Find 'Shell'"]
    V1 --> V2["Visitor 2:<br/>Remove 'DxeCore'"]
    V2 --> V3["Visitor 3:<br/>Assemble"]
    V3 --> V4["Visitor 4:<br/>Save to disk"]
    
    V4 --> Output["Output:<br/>modified.rom"]
```

**Example: Complex Modification Pipeline**

```bash
utk firmware.rom \
  find Shell \
  remove DxeCore \
  replace_pe32 Shell linux.efi \
  validate \
  save modified.rom
```

This executes visitors in sequence:
1. `find`: Locates files matching "Shell"
2. `remove`: Removes files matching "DxeCore"
3. `replace_pe32`: Replaces PE32 section in "Shell" with `linux.efi`
4. `validate`: Checks integrity of modified tree
5. `save`: Assembles and writes to `modified.rom`

Sources: [pkg/utk/utk.go:16-59](), [pkg/visitors/cli.go:68-76](), [cmds/utk/utk.go:29-56]()

### Programmatic Usage

```go
package main

import (
    "os"
    "github.com/linuxboot/fiano/pkg/uefi"
    "github.com/linuxboot/fiano/pkg/visitors"
)

func main() {
    // Load firmware
    image, _ := os.ReadFile("firmware.rom")
    parsedRoot, _ := uefi.Parse(image)
    
    // Create visitors
    table := &visitors.Table{Layout: true}
    validate := &visitors.Validate{}
    
    // Execute visitors
    _ = table.Run(parsedRoot)
    _ = validate.Run(parsedRoot)
    
    // Check validation results
    if len(validate.Errors) > 0 {
        // Handle errors
    }
}
```

Sources: [integration/utk_test.go:155-174]()

### Round-Trip Pattern

```mermaid
flowchart TB
    Original["Original ROM"]
    
    Parse1["Parse Binary"]
    Original --> Parse1
    
    Parse1 --> Tree1["Firmware Tree"]
    
    Tree1 --> Extract["Extract Visitor"]
    Extract --> Dir["Directory + JSON"]
    
    Dir --> ParseDir["ParseDir Visitor"]
    ParseDir --> Tree2["Reconstructed Tree"]
    
    Tree2 --> Assemble["Assemble Visitor"]
    Assemble --> Binary["Binary Image"]
    
    Binary --> Parse2["Parse Binary"]
    Parse2 --> Tree3["Firmware Tree"]
    
    Tree1 -.->|"Should Equal"| Tree3
```

**Testing Round-Trip Integrity**

```go
// Extract
extract := &visitors.Extract{BasePath: "dir1"}
extract.Run(parsedRoot)

// Assemble from directory
pd := visitors.ParseDir{BasePath: "dir1"}
reconstructed, _ := pd.Parse()
assemble := visitors.Assemble{}
assemble.Run(reconstructed)

// Extract again
extract2 := &visitors.Extract{BasePath: "dir2"}
extract2.Run(reconstructed)

// Compare directories
// dir1 and dir2 should be identical
```

Sources: [integration/utk_test.go:47-133]()

---

# Page: Visitor Pattern Overview

# Visitor Pattern Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



## Purpose and Scope

This document explains the Visitor Pattern architecture used throughout fiano for traversing and manipulating firmware structures. The pattern provides a uniform interface for operations (visitors) to be applied to firmware nodes (implementations of the `Firmware` interface) in a tree structure. This page covers the core `Visitor` and `Firmware` interfaces, the double-dispatch mechanism, tree traversal semantics, and CLI registration.

For information about specific visitor implementations for display and analysis, see [Display and Analysis Visitors](#4.2). For modification operations, see [Modification Visitors](#4.3). For serialization operations, see [Assembly and Extraction](#4.4).

## Architecture Overview

The visitor pattern enables separation of firmware structure representation from operations performed on that structure. The pattern uses double dispatch to allow both the visitor type and the firmware node type to influence behavior.

```mermaid
graph TB
    subgraph "Visitor Interface"
        VisitorIF["Visitor<br/>(interface)"]
        RunMethod["Run(Firmware) error<br/>Setup/teardown wrapper"]
        VisitMethod["Visit(Firmware) error<br/>Core operation logic"]
    end
    
    subgraph "Firmware Interface"
        FirmwareIF["Firmware<br/>(interface)"]
        ApplyMethod["Apply(Visitor) error<br/>Accept visitor"]
        ApplyChildrenMethod["ApplyChildren(Visitor) error<br/>Recurse to children"]
        BufMethods["Buf() / SetBuf()"]
    end
    
    subgraph "Concrete Visitors"
        TableV["Table"]
        ExtractV["Extract"]
        ValidateV["Validate"]
        FindV["Find"]
        AssembleV["Assemble"]
    end
    
    subgraph "Concrete Firmware"
        FVol["FirmwareVolume"]
        File["File"]
        Section["Section"]
        MERegion["MERegion"]
        FlashImage["FlashImage"]
    end
    
    VisitorIF --> RunMethod
    VisitorIF --> VisitMethod
    
    FirmwareIF --> ApplyMethod
    FirmwareIF --> ApplyChildrenMethod
    FirmwareIF --> BufMethods
    
    TableV -.implements.-> VisitorIF
    ExtractV -.implements.-> VisitorIF
    ValidateV -.implements.-> VisitorIF
    FindV -.implements.-> VisitorIF
    AssembleV -.implements.-> VisitorIF
    
    FVol -.implements.-> FirmwareIF
    File -.implements.-> FirmwareIF
    Section -.implements.-> FirmwareIF
    MERegion -.implements.-> FirmwareIF
    FlashImage -.implements.-> FirmwareIF
    
    ApplyMethod -.calls.-> VisitMethod
    VisitMethod -.may call.-> ApplyChildrenMethod
    ApplyChildrenMethod -.calls.-> ApplyMethod
```

**Diagram: Core Visitor Pattern Interfaces and Implementations**

Sources: [pkg/uefi/visitor.go:27-36](), [pkg/uefi/uefi.go:77-87]()

## Visitor Interface

The `Visitor` interface defines operations that can be applied to firmware nodes. It consists of two methods that work together to provide both operational flexibility and consistent setup/teardown behavior.

```mermaid
graph LR
    User["User Code"] --> RunMethod["Visitor.Run(firmware)"]
    RunMethod --> Setup["Visitor-specific<br/>setup logic"]
    Setup --> ApplyMethod["firmware.Apply(visitor)"]
    ApplyMethod --> VisitMethod["Visitor.Visit(firmware)"]
    VisitMethod --> Teardown["Visitor-specific<br/>teardown logic"]
    Teardown --> Return["Return error"]
```

**Diagram: Visitor Method Call Flow**

Sources: [pkg/uefi/visitor.go:27-36]()

### Run Method

The `Run(Firmware) error` method serves as the entry point for executing a visitor. It wraps the `Visit` call with setup and teardown operations specific to each visitor implementation. This method should be called by consumers of the visitor pattern.

**Common setup tasks:**
- Initialize output writers (e.g., [pkg/visitors/table.go:99-108]())
- Reset state counters or indices (e.g., [pkg/visitors/extract.go:78]())
- Create directories or files (e.g., [pkg/visitors/extract.go:73-75]())
- Validate preconditions (e.g., [pkg/visitors/extract.go:59-70]())

**Common teardown tasks:**
- Flush output buffers (e.g., [pkg/visitors/table.go:101]())
- Write summary files (e.g., [pkg/visitors/extract.go:83-88]())
- Report validation results (e.g., [pkg/visitors/validate.go:34-39]())

### Visit Method

The `Visit(Firmware) error` method contains the core operational logic. It typically uses a type switch to handle different firmware types differently:

```go
func (v *Visitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.FirmwareVolume:
        // Handle firmware volume
    case *uefi.File:
        // Handle file
    default:
        // Default: recurse to children
        return f.ApplyChildren(v)
    }
}
```

Sources: [pkg/uefi/visitor.go:8-26](), [pkg/visitors/table.go:36-80]()

## Firmware Interface

The `Firmware` interface represents nodes in the firmware tree structure. Each concrete firmware type (e.g., `FirmwareVolume`, `File`, `Section`) implements this interface to participate in the visitor pattern.

```mermaid
classDiagram
    class Firmware {
        <<interface>>
        +Buf() []byte
        +SetBuf([]byte)
        +Apply(Visitor) error
        +ApplyChildren(Visitor) error
    }
    
    class FirmwareVolume {
        +Files []File
        +Apply(v Visitor) error
        +ApplyChildren(v Visitor) error
    }
    
    class File {
        +Sections []Section
        +Apply(v Visitor) error
        +ApplyChildren(v Visitor) error
    }
    
    class MERegion {
        +FPT *MEFPT
        +Apply(v Visitor) error
        +ApplyChildren(v Visitor) error
    }
    
    class MEFPT {
        +Entries []MEPartitionEntry
        +Apply(v Visitor) error
        +ApplyChildren(v Visitor) error
    }
    
    Firmware <|.. FirmwareVolume : implements
    Firmware <|.. File : implements
    Firmware <|.. MERegion : implements
    Firmware <|.. MEFPT : implements
    
    FirmwareVolume --> File : contains
    MERegion --> MEFPT : contains
```

**Diagram: Firmware Interface Hierarchy**

Sources: [pkg/uefi/uefi.go:77-87]()

### Buffer Management Methods

The `Buf()` and `SetBuf(buf []byte)` methods provide access to the binary representation of firmware nodes:

- **`Buf() []byte`**: Returns the raw binary buffer for this node
- **`SetBuf(buf []byte)`**: Sets the binary buffer, used during reconstruction

These methods are used by parsers to build the tree and by visitors to access or modify binary data (e.g., [pkg/visitors/parsedir.go:93]()).

Sources: [pkg/uefi/uefi.go:78-79]()

## Double Dispatch Mechanism

The visitor pattern uses double dispatch to enable behavior selection based on both the visitor type and the firmware node type. This is achieved through the interaction between `Apply` and `Visit` methods.

```mermaid
sequenceDiagram
    participant User
    participant Visitor as "Visitor<br/>(e.g., Table)"
    participant Node as "Firmware Node<br/>(e.g., File)"
    
    User->>Visitor: Run(node)
    Visitor->>Visitor: Setup
    Visitor->>Node: Apply(visitor)
    Note over Node: First dispatch:<br/>node type known
    Node->>Visitor: Visit(node)
    Note over Visitor: Second dispatch:<br/>visitor and node types known
    Visitor->>Visitor: Type switch on node
    Visitor->>Visitor: Handle File case
    Visitor->>Node: ApplyChildren(visitor)
    Node->>Node: Iterate children
    Visitor->>Visitor: Teardown
    Visitor-->>User: Return error
```

**Diagram: Double Dispatch Sequence**

Sources: [pkg/uefi/visitor.go:27-36](), [pkg/uefi/meregion.go:126-134]()

### Apply Method Implementation

Each firmware type implements `Apply(v Visitor) error` by calling `v.Visit(this)`. This simple delegation enables the double dispatch:

**Example from MERegion:**
```go
func (rr *MERegion) Apply(v Visitor) error {
    return v.Visit(rr)
}
```

**Example from MEFPT:**
```go
func (fp *MEFPT) Apply(v Visitor) error {
    return v.Visit(fp)
}
```

Sources: [pkg/uefi/meregion.go:127-129](), [pkg/uefi/meregion.go:236-238]()

### Visit Method Pattern

The `Visit` method receives the firmware node with its concrete type, allowing type-specific handling:

```mermaid
graph TD
    VisitEntry["Visit(f Firmware)"] --> TypeSwitch["Type switch on f"]
    TypeSwitch --> FVCase["case *FirmwareVolume"]
    TypeSwitch --> FileCase["case *File"]
    TypeSwitch --> SectionCase["case *Section"]
    TypeSwitch --> MECase["case *MERegion"]
    TypeSwitch --> DefaultCase["default"]
    
    FVCase --> FVLogic["FV-specific logic"]
    FileCase --> FileLogic["File-specific logic"]
    SectionCase --> SectionLogic["Section-specific logic"]
    MECase --> MELogic["ME-specific logic"]
    DefaultCase --> DefaultLogic["f.ApplyChildren(v)"]
    
    FVLogic --> MayRecurse["May call f.ApplyChildren(v)"]
    FileLogic --> MayRecurse
    SectionLogic --> MayRecurse
    MELogic --> MayRecurse
```

**Diagram: Visit Method Type Switch Pattern**

Sources: [pkg/visitors/table.go:36-80]()

## Tree Traversal with ApplyChildren

The `ApplyChildren(v Visitor) error` method enables recursive tree traversal. Each firmware type implements this to visit its children in the appropriate order.

### ApplyChildren Implementation Pattern

**FirmwareVolume with simple child list:**
```go
// Pseudo-code based on typical pattern
func (fv *FirmwareVolume) ApplyChildren(v Visitor) error {
    for _, file := range fv.Files {
        if err := file.Apply(v); err != nil {
            return err
        }
    }
    return nil
}
```

**MERegion with optional child:**
```go
func (rr *MERegion) ApplyChildren(v Visitor) error {
    if rr.FPT == nil {
        return nil
    }
    return rr.FPT.Apply(v)
}
```

**MEFPT with no children:**
```go
func (fp *MEFPT) ApplyChildren(v Visitor) error {
    return nil
}
```

Sources: [pkg/uefi/meregion.go:131-134](), [pkg/uefi/meregion.go:240-245]()

### Traversal Control

Visitors control traversal by choosing whether to call `ApplyChildren`:

| Pattern | Example | Purpose |
|---------|---------|---------|
| **Recurse all types** | `return f.ApplyChildren(v)` | Default case in most visitors |
| **Selective recursion** | Call `ApplyChildren` only for certain types | Process only specific subtrees |
| **No recursion** | `return nil` without calling `ApplyChildren` | Stop at current node |
| **Conditional recursion** | Check depth/flags before `ApplyChildren` | Limit traversal depth |

Example from Table visitor with depth control:
```go
if v.Depth <= 0 || v.indent < v.Depth {
    if err := f.ApplyChildren(&v2); err != nil {
        return err
    }
}
```

Sources: [pkg/visitors/table.go:144-148]()

### Visitor State During Traversal

Visitors can maintain state across nodes. Common patterns include:

**Cloning visitor for child traversal:**
```go
v2 := *v
v2.indent++
v2.DirPath = filepath.Join(v.DirPath, "subdir")
return f.ApplyChildren(&v2)
```

**Sharing state across all nodes:**
```go
// All nodes share the same Index pointer
type Extract struct {
    Index *uint64  // Shared counter
}
```

Sources: [pkg/visitors/table.go:119-123](), [pkg/visitors/extract.go:23-27]()

## CLI Registration and Execution

The visitor pattern integrates with the command-line interface through a registration system that maps command names to visitor constructors.

```mermaid
graph TB
    subgraph "Registration Phase"
        Init["init() functions"] --> RegisterCLI["RegisterCLI(name, help, numArgs, factory)"]
        RegisterCLI --> Registry["visitorRegistry<br/>map[string]visitorEntry"]
    end
    
    subgraph "Parsing Phase"
        CLIArgs["CLI arguments"] --> ParseCLI["ParseCLI(args)"]
        ParseCLI --> LookupRegistry["Lookup in registry"]
        LookupRegistry --> CreateVisitors["Call factory functions"]
        CreateVisitors --> VisitorList["[]Visitor"]
    end
    
    subgraph "Execution Phase"
        Firmware["Parsed Firmware"] --> ExecuteCLI["ExecuteCLI(firmware, visitors)"]
        VisitorList --> ExecuteCLI
        ExecuteCLI --> Loop["For each visitor"]
        Loop --> RunVisitor["visitor.Run(firmware)"]
        RunVisitor --> NextVisitor["Next visitor"]
        NextVisitor --> Loop
    end
    
    Registry -.used by.-> LookupRegistry
```

**Diagram: CLI Visitor Registration and Execution Flow**

Sources: [pkg/visitors/cli.go:17-76]()

### RegisterCLI Function

Visitors register themselves with the CLI system during initialization using `RegisterCLI`:

```go
func RegisterCLI(
    name string,              // Command name (e.g., "table")
    help string,              // Help text
    numArgs int,              // Number of required arguments
    createVisitor func([]string) (uefi.Visitor, error)
) 
```

**Example registrations:**

| Command | NumArgs | Factory Function | Location |
|---------|---------|------------------|----------|
| `table` | 0 | Returns `&Table{}` | [pkg/visitors/table.go:190-192]() |
| `layout-table` | 0 | Returns `&Table{Layout: true, Depth: 1}` | [pkg/visitors/table.go:193-195]() |
| `extract` | 1 | Returns `&Extract{BasePath: args[0], ...}` | [pkg/visitors/extract.go:171-177]() |
| `validate` | 0 | Returns `&Validate{}` | [pkg/visitors/validate.go:256-258]() |
| `scan` | 0 | Returns `&Table{Scan: true}` | [pkg/visitors/table.go:199-201]() |

Sources: [pkg/visitors/cli.go:29-42]()

### Registry Implementation

The registry is a global map storing visitor metadata:

```go
var visitorRegistry = map[string]visitorEntry{}

type visitorEntry struct {
    numArgs       int
    help          string
    createVisitor func([]string) (uefi.Visitor, error)
}
```

Sources: [pkg/visitors/cli.go:17-23]()

### ParseCLI Function

The `ParseCLI(args []string)` function converts command-line arguments into visitor instances:

```mermaid
graph TB
    ArgsInput["args = ['table', 'extract', 'dir1', 'save', 'out.rom']"]
    --> ParseLoop["Parse loop"]
    
    ParseLoop --> Cmd1["Command: 'table'"]
    Cmd1 --> Lookup1["Lookup 'table' in registry"]
    Lookup1 --> Check1["numArgs = 0"]
    Check1 --> Create1["createVisitor([])"]
    Create1 --> V1["&Table{}"]
    
    ParseLoop --> Cmd2["Command: 'extract'"]
    Cmd2 --> Lookup2["Lookup 'extract' in registry"]
    Lookup2 --> Check2["numArgs = 1"]
    Check2 --> Create2["createVisitor(['dir1'])"]
    Create2 --> V2["&Extract{BasePath: 'dir1'}"]
    
    ParseLoop --> Cmd3["Command: 'save'"]
    Cmd3 --> Lookup3["Lookup 'save' in registry"]
    Lookup3 --> Check3["numArgs = 1"]
    Check3 --> Create3["createVisitor(['out.rom'])"]
    Create3 --> V3["&Save{Path: 'out.rom'}"]
    
    V1 --> Result["[]Visitor{&Table{}, &Extract{...}, &Save{...}}"]
    V2 --> Result
    V3 --> Result
```

**Diagram: ParseCLI Argument Processing**

Sources: [pkg/visitors/cli.go:44-66]()

### ExecuteCLI Function

The `ExecuteCLI(f Firmware, v []Visitor)` function executes visitors sequentially:

```go
func ExecuteCLI(f uefi.Firmware, v []uefi.Visitor) error {
    for i := range v {
        if err := v[i].Run(f); err != nil {
            return err
        }
    }
    return nil
}
```

This sequential execution allows operations to be chained. For example:
```
utk rom.bin find Shell remove DxeCore save modified.rom
```

Executes:
1. Parse `rom.bin`
2. Find visitor (prints matching files)
3. Remove visitor (removes DxeCore from tree)
4. Save visitor (writes modified tree to `modified.rom`)

Sources: [pkg/visitors/cli.go:68-76](), [pkg/utk/utk.go:57-59]()

## Visitor Implementation Examples

### Table Visitor Structure

The `Table` visitor demonstrates common visitor patterns:

```go
type Table struct {
    W         *tabwriter.Writer  // Output writer
    Scan      bool               // Feature flag
    Layout    bool               // Feature flag
    Depth     int                // Traversal control
    indent    int                // State during traversal
    offset    uint64             // State during traversal
    curOffset uint64             // State during traversal
    printRow  func(...)          // Strategy pattern
}
```

**Key patterns:**
- **Setup in Run:** Initialize writer, print header ([pkg/visitors/table.go:31-33]())
- **Type switch in Visit:** Handle each firmware type differently ([pkg/visitors/table.go:36-80]())
- **State cloning:** Clone visitor for child traversal ([pkg/visitors/table.go:119-123]())
- **Selective recursion:** Check depth before recursing ([pkg/visitors/table.go:144-148]())

Sources: [pkg/visitors/table.go:19-28]()

### Extract Visitor Structure

The `Extract` visitor shows file I/O integration:

```go
type Extract struct {
    BasePath string   // Root directory
    DirPath  string   // Current relative path
    Index    *uint64  // Shared file counter
}
```

**Key patterns:**
- **Precondition validation in Run:** Check directory state ([pkg/visitors/extract.go:59-70]())
- **Path construction:** Build hierarchical paths ([pkg/visitors/extract.go:101-112]())
- **Conditional extraction:** Extract only leaf nodes ([pkg/visitors/extract.go:102-106]())
- **Metadata persistence:** Save JSON summary ([pkg/visitors/extract.go:83-88]())

Sources: [pkg/visitors/extract.go:23-27]()

### Validate Visitor Structure

The `Validate` visitor accumulates errors:

```go
type Validate struct {
    W      io.Writer   // Optional error writer
    Errors []error     // Accumulated errors
}
```

**Key patterns:**
- **Error accumulation:** Collect all errors instead of failing fast ([pkg/visitors/validate.go:50]())
- **Post-processing in Run:** Report all errors at end ([pkg/visitors/validate.go:34-39]())
- **Type-specific validation:** Different checks per firmware type ([pkg/visitors/validate.go:44-252]())

Sources: [pkg/visitors/validate.go:18-26]()

## Common Implementation Patterns

### Pattern: Default Case Recursion

Most visitors use this pattern in their type switch:

```go
func (v *Visitor) Visit(f uefi.Firmware) error {
    switch f := f.(type) {
    case *uefi.Type1:
        // Handle Type1
    case *uefi.Type2:
        // Handle Type2
    default:
        // Recurse for unhandled types
        return f.ApplyChildren(v)
    }
}
```

Sources: [pkg/visitors/table.go:77-79]()

### Pattern: Visitor Cloning for State Isolation

Clone the visitor to maintain separate state for subtrees:

```go
v2 := *v          // Clone visitor
v2.indent++       // Modify clone's state
v2.offset = ...   // More state modifications
return f.ApplyChildren(&v2)
```

Sources: [pkg/visitors/table.go:119-123](), [pkg/visitors/extract.go:95]()

### Pattern: Conditional Traversal

Control recursion based on visitor state:

```go
// Only recurse if depth limit not reached
if v.Depth <= 0 || v.indent < v.Depth {
    if err := f.ApplyChildren(&v2); err != nil {
        return err
    }
}
```

Sources: [pkg/visitors/table.go:144-148]()

### Pattern: Early Return for Leaf Nodes

Skip `ApplyChildren` for types with no children:

```go
case *uefi.MEFPT:
    // MEFPT has no children to traverse
    return v.printFirmware(f, ...)
```

The `MEFPT.ApplyChildren` implementation confirms this:
```go
func (fp *MEFPT) ApplyChildren(v Visitor) error {
    return nil  // No children
}
```

Sources: [pkg/visitors/table.go:70-71](), [pkg/uefi/meregion.go:132-134]()

### Pattern: Manual Child Traversal

Some visitors traverse children manually instead of calling `ApplyChildren`:

```go
for i, e := range f.Elements {
    if err := e.Value.Apply(v); err != nil {
        return err
    }
    // Additional processing per child
}
return nil  // Don't call ApplyChildren
```

Sources: [pkg/visitors/validate.go:217-234]()

## Integration with UTK Command

The visitor pattern integrates seamlessly with the `utk` command-line tool:

```mermaid
graph TB
    User["User runs: utk rom.bin table extract dir"] --> UTKMain["utk.Run(args)"]
    
    UTKMain --> ParseArgs["Parse arguments"]
    ParseArgs --> ParseCLI["visitors.ParseCLI(['table', 'extract', 'dir'])"]
    
    ParseCLI --> CreateTable["Create &Table{}"]
    ParseCLI --> CreateExtract["Create &Extract{BasePath: 'dir'}"]
    
    CreateTable --> VisitorList["visitors = [&Table{}, &Extract{}]"]
    CreateExtract --> VisitorList
    
    UTKMain --> ParseFirmware["Parse rom.bin into Firmware tree"]
    
    ParseFirmware --> ExecCLI["visitors.ExecuteCLI(firmware, visitors)"]
    VisitorList --> ExecCLI
    
    ExecCLI --> RunTable["visitors[0].Run(firmware)"]
    RunTable --> RunExtract["visitors[1].Run(firmware)"]
    RunExtract --> Done["Done"]
```

**Diagram: UTK Command Visitor Integration**

Sources: [pkg/utk/utk.go:16-59](), [cmds/utk/utk.go:111-113]()

## Summary Table: Key Interfaces and Their Roles

| Interface/Type | Key Methods | Responsibility | Example Implementations |
|----------------|-------------|----------------|-------------------------|
| `Visitor` | `Run()`, `Visit()` | Define operations on firmware | `Table`, `Extract`, `Validate`, `Find`, `Assemble` |
| `Firmware` | `Apply()`, `ApplyChildren()`, `Buf()` | Represent firmware nodes | `FirmwareVolume`, `File`, `Section`, `MERegion`, `MEFPT` |
| `visitorRegistry` | - | Map command names to visitor factories | Global registry in [pkg/visitors/cli.go:17]() |
| `RegisterCLI` | - | Register visitor for CLI use | Called in visitor `init()` functions |
| `ParseCLI` | - | Convert CLI args to visitor instances | Used by [pkg/utk/utk.go:22]() |
| `ExecuteCLI` | - | Run visitors sequentially | Used by [pkg/utk/utk.go:58]() |

Sources: [pkg/uefi/visitor.go:27-36](), [pkg/uefi/uefi.go:77-87](), [pkg/visitors/cli.go:17-76]()

---

# Page: Display and Analysis Visitors

# Display and Analysis Visitors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



## Purpose and Scope

This page documents the visitors used for inspecting and analyzing firmware images without modifying them. These visitors enable both human-readable and machine-readable output of firmware structure, content analysis, and integrity validation.

The display and analysis visitors covered here are:
- **Table Visitor**: Generates human-readable tabular output of firmware structure
- **JSON Visitor**: Produces machine-readable JSON representation of firmware
- **Validate Visitor**: Performs integrity checks and structural validation

For information about modifying firmware content, see [Modification Visitors](#4.3). For extracting firmware to disk and reassembly, see [Assembly and Extraction](#4.4).

---

## Display and Analysis Visitor Architecture

```mermaid
graph TB
    subgraph "User Interface"
        UTK["utk CLI<br/>cmds/utk/utk.go"]
        CMD_TABLE["table command"]
        CMD_JSON["json command"]
        CMD_VALIDATE["validate command"]
    end
    
    subgraph "Visitor Implementations"
        TABLE["Table Visitor<br/>pkg/visitors/table.go"]
        JSON["JSON Visitor"]
        VALIDATE["Validate Visitor<br/>pkg/visitors/validate.go"]
    end
    
    subgraph "Output Formats"
        STDOUT_TABLE["Human-Readable Table<br/>tabwriter output"]
        STDOUT_JSON["Machine-Readable JSON"]
        ERROR_LIST["Validation Errors"]
    end
    
    subgraph "Firmware Tree"
        FLASH["FlashImage"]
        FV["FirmwareVolume"]
        FILE["File"]
        SECTION["Section"]
        REGION["Regions"]
    end
    
    UTK --> CMD_TABLE
    UTK --> CMD_JSON
    UTK --> CMD_VALIDATE
    
    CMD_TABLE --> TABLE
    CMD_JSON --> JSON
    CMD_VALIDATE --> VALIDATE
    
    TABLE --> STDOUT_TABLE
    JSON --> STDOUT_JSON
    VALIDATE --> ERROR_LIST
    
    TABLE --> FLASH
    JSON --> FLASH
    VALIDATE --> FLASH
    
    FLASH --> FV
    FLASH --> REGION
    FV --> FILE
    FILE --> SECTION
```

Sources: [pkg/visitors/table.go:1-203](), [pkg/visitors/validate.go:1-260](), [cmds/utk/utk.go:1-115]()

---

## Table Visitor

### Overview

The `Table` visitor traverses the firmware tree and produces formatted tabular output using Go's `text/tabwriter` package. It provides multiple display modes optimized for different analysis needs.

```mermaid
graph LR
    subgraph "Table Visitor Configuration"
        TABLE_STRUCT["Table struct"]
        W["W *tabwriter.Writer"]
        SCAN["Scan bool"]
        LAYOUT["Layout bool"]
        DEPTH["Depth int"]
    end
    
    subgraph "Display Modes"
        STD["Standard Mode<br/>GUID | Name | Type | Size"]
        LAY["Layout Mode<br/>GUID | Name | Offset | Size"]
        SCAN_MODE["Scan Mode<br/>+ GUID detection"]
    end
    
    subgraph "Output Functions"
        PRINT_STD["printRowStd()"]
        PRINT_LAY["printRowLayout()"]
        SCAN_GUID["scanGUID()"]
    end
    
    TABLE_STRUCT --> W
    TABLE_STRUCT --> SCAN
    TABLE_STRUCT --> LAYOUT
    TABLE_STRUCT --> DEPTH
    
    LAYOUT --> LAY
    LAYOUT -.false.-> STD
    
    STD --> PRINT_STD
    LAY --> PRINT_LAY
    SCAN --> SCAN_GUID
```

Sources: [pkg/visitors/table.go:19-28](), [pkg/visitors/table.go:178-187]()

### Table Structure

The `Table` visitor maintains state during traversal:

```go
type Table struct {
    W         *tabwriter.Writer  // Output writer
    Scan      bool               // Enable GUID scanning
    Layout    bool               // Enable layout mode (offset/size)
    Depth     int                // Maximum traversal depth (0 = unlimited)
    indent    int                // Current indentation level
    offset    uint64             // Current offset in firmware
    curOffset uint64             // Current working offset
    printRow  func(...)          // Selected print function
}
```

Sources: [pkg/visitors/table.go:19-28]()

### Display Modes

#### Standard Mode

Standard mode displays firmware structure with logical information:

| Column | Description |
|--------|-------------|
| Node | Type of firmware element (Image, FV, File, Sec) |
| GUID/Name | GUID for files, name for sections, type for regions |
| Type | Firmware type or section type |
| Size | Size in hexadecimal |

Example output:
```
Node    GUID/Name                              Type                                Size
Image                                                                              0x1000000
 FV     d9bd1de0-bbda-4f8a-9464-24d0c5cc6         FFS2                            0x840000
  File  9e21fd93-9c72-4c15-8c4b-e77f1db2d792     EFI_FV_FILETYPE_FIRMWARE_VOLUME_IMAGE  0x125627
```

Sources: [pkg/visitors/table.go:106-108](), [pkg/visitors/table.go:185-187]()

#### Layout Mode

Layout mode displays physical layout information with offsets:

| Column | Description |
|--------|-------------|
| Node | Type of firmware element |
| GUID/Name/Type | Combined identifier |
| Offset | Physical offset in firmware image |
| Size | Size in hexadecimal |

Usage: `utk firmware.rom layout-table` for top-level volumes, or `utk firmware.rom layout-table-full` for complete tree.

Sources: [pkg/visitors/table.go:102-105](), [pkg/visitors/table.go:178-183](), [pkg/visitors/table.go:193-198]()

#### Scan Mode

Scan mode searches for known GUIDs in raw data sections, detecting both binary GUID representations and ASCII GUID strings:

```go
func scanGUID(v *Table, b []byte) {
    for g := range knownguids.GUIDs {
        if bytes.Contains(b, g[:]) {
            fmt.Fprintf(v.W, "%s\t(RAW)\t%s\n", indent(v.indent), g.String())
        }
        if strings.Contains(string(b), g.String()) {
            fmt.Fprintf(v.W, "%s\t(STRING)\t%s\n", indent(v.indent), g.String())
        }
    }
}
```

Sources: [pkg/visitors/table.go:86-95](), [pkg/visitors/table.go:124-141]()

### Visit Implementation

The `Visit` method handles each firmware type with appropriate formatting:

```mermaid
graph TD
    VISIT["Visit(f Firmware)"]
    
    VISIT --> FLASH_CHECK{"FlashImage?"}
    VISIT --> FV_CHECK{"FirmwareVolume?"}
    VISIT --> FILE_CHECK{"File?"}
    VISIT --> SECTION_CHECK{"Section?"}
    VISIT --> REGION_CHECK{"Region types?"}
    
    FLASH_CHECK -->|Yes| PRINT_IMAGE["Print as Image<br/>increment depth"]
    FV_CHECK -->|Yes| PRINT_FV["Print FV<br/>with type and offset"]
    FILE_CHECK -->|Yes| PRINT_FILE["Print File<br/>with GUID and type"]
    SECTION_CHECK -->|Yes| PRINT_SECTION["Print Section<br/>with type"]
    REGION_CHECK -->|Yes| PRINT_REGION["Print Region<br/>with offset"]
    
    PRINT_IMAGE --> RECURSE["ApplyChildren()"]
    PRINT_FV --> FOOTER{"Footer needed?"}
    PRINT_FILE --> FOOTER
    PRINT_SECTION --> RECURSE
    PRINT_REGION --> RECURSE
    
    FOOTER -->|FV| PRINT_FREE["Print free space"]
    FOOTER -->|NVarStore| PRINT_GUID_STORE["Print GUID store"]
    FOOTER -->|MERegion| PRINT_ME_FREE["Print ME free space"]
    FOOTER -->|MEFPT| PRINT_FPT_ENTRIES["Print FPT entries"]
    FOOTER --> RECURSE
```

Sources: [pkg/visitors/table.go:36-80](), [pkg/visitors/table.go:97-176]()

### Command-Line Registration

The Table visitor registers four CLI commands:

| Command | Purpose | Depth |
|---------|---------|-------|
| `table` | Standard format, all levels | Unlimited |
| `layout-table` | Layout format, top-level FVs only | 1 |
| `layout-table-full` | Layout format, all levels | Unlimited |
| `scan` | Standard format with GUID scanning | Unlimited |

Sources: [pkg/visitors/table.go:189-202]()

---

## JSON Visitor

### Overview

The `JSON` visitor serializes the entire firmware tree to JSON format, enabling machine-readable output for automation and further processing. Unlike the Table visitor, JSON preserves complete structural information including all metadata and relationships.

### Usage

Command-line usage:
```bash
# Dump entire firmware to JSON
utk firmware.rom json

# Dump specific file to JSON (with find)
utk firmware.rom find Shell json
```

Sources: [cmds/utk/utk.go:38](), [integration/utk_test.go:165-166]()

### JSON Output Structure

The JSON output uses the `TypedFirmware` structure to preserve type information during serialization:

```go
type TypedFirmware struct {
    Type  string      // e.g., "*uefi.FirmwareVolume"
    Value Firmware    // The actual firmware object
}
```

Example JSON output structure:
```json
{
  "Elements": [
    {
      "Type": "*uefi.FirmwareVolume",
      "Value": {
        "FileSystemGUID": {"GUID": "8c8ce578-8a3d-4f1c-9935-896185c32dd3"},
        "Length": 3440640,
        "Signature": 1213613663,
        "Files": [...]
      }
    }
  ]
}
```

Sources: [pkg/uefi/uefi.go:91-102](), [integration/roms/OVMF.json:1-50]()

### JSON Marshalling

The firmware uses typed marshalling to handle interface serialization:

```mermaid
graph LR
    subgraph "Marshalling Process"
        FIRMWARE["Firmware interface"]
        MAKE_TYPED["MakeTyped()"]
        TYPED["TypedFirmware struct"]
        MARSHAL["json.Marshal()"]
        OUTPUT["JSON bytes"]
    end
    
    subgraph "Type Registry"
        FACTORY["firmwareTypes map"]
        TYPES["*uefi.File<br/>*uefi.Section<br/>*uefi.FirmwareVolume<br/>..."]
    end
    
    FIRMWARE --> MAKE_TYPED
    MAKE_TYPED --> TYPED
    TYPED --> MARSHAL
    MARSHAL --> OUTPUT
    
    TYPED -.uses.-> FACTORY
    FACTORY --> TYPES
```

Sources: [pkg/uefi/uefi.go:97-102](), [pkg/uefi/uefi.go:129-150]()

### Integration Testing

JSON output is used for regression testing to detect unintended changes in firmware parsing:

```go
// TestRegressionJson compares parsed firmware JSON against golden files
func TestRegressionJson(t *testing.T) {
    parsedRoot, err := uefi.Parse(image)
    buf := &bytes.Buffer{}
    json := &visitors.JSON{W: buf}
    if err := json.Run(parsedRoot); err != nil {
        t.Fatal(err)
    }
    // Compare with golden file
    cmd := exec.Command("diff", goldenJSONFile, newJSONFile)
}
```

Sources: [integration/utk_test.go:143-184]()

---

## Validate Visitor

### Overview

The `Validate` visitor performs structural and integrity checks on the firmware tree, detecting corruption, invalid headers, checksum failures, and structural inconsistencies.

```mermaid
graph TB
    subgraph "Validate Visitor"
        VALIDATE_STRUCT["Validate struct"]
        WRITER["W io.Writer"]
        ERRORS["Errors []error"]
    end
    
    subgraph "Validation Categories"
        STRUCTURAL["Structural Checks"]
        CHECKSUM["Checksum Validation"]
        SIZE["Size Validation"]
        SIGNATURE["Signature Checks"]
    end
    
    subgraph "Validated Types"
        FLASH["FlashImage"]
        DESC["FlashDescriptor"]
        FV["FirmwareVolume"]
        FILE["File"]
        SECTION["Section"]
        REGION["Regions"]
    end
    
    VALIDATE_STRUCT --> WRITER
    VALIDATE_STRUCT --> ERRORS
    
    VALIDATE_STRUCT --> STRUCTURAL
    VALIDATE_STRUCT --> CHECKSUM
    VALIDATE_STRUCT --> SIZE
    VALIDATE_STRUCT --> SIGNATURE
    
    STRUCTURAL --> FV
    CHECKSUM --> FV
    CHECKSUM --> FILE
    SIZE --> FILE
    SIZE --> SECTION
    SIGNATURE --> FLASH
```

Sources: [pkg/visitors/validate.go:18-26](), [pkg/visitors/validate.go:44-253]()

### Validation Checks by Type

#### FlashImage Validation

```go
case *uefi.FlashImage:
    _, err := f.FindSignature()
    if err != nil {
        v.Errors = append(v.Errors, err)
    }
```

Validates the Intel flash descriptor signature is present.

Sources: [pkg/visitors/validate.go:47-51]()

#### FlashDescriptor Validation

Checks descriptor map base addresses:
- `MasterBase` within valid range (≤ `FlashDescriptorMapMaxBase`)
- `RegionBase` within valid range
- `ComponentBase` within valid range
- All three bases are distinct from each other

Sources: [pkg/visitors/validate.go:53-87]()

#### FirmwareVolume Validation

| Check | Description |
|-------|-------------|
| Minimum size | Buffer ≥ `FirmwareVolumeMinSize` (48 bytes) |
| Header length | `HeaderLen` ≥ minimum size |
| Signature | Must equal `_FVH` (0x4856465F) |
| File system GUID | Must be known FV type |
| Revision | Must be 2 (UEFI PI spec) |
| Length match | `Length` field matches buffer length |
| Header checksum | 16-bit checksum of header must sum to 0 |

```go
// Check header checksum
sum, err := uefi.Checksum16(f.Buf()[:f.HeaderLen])
if err != nil {
    v.Errors = append(v.Errors, fmt.Errorf("unable to checksum FV header: %v", err))
} else if sum != 0 {
    v.Errors = append(v.Errors, fmt.Errorf("header did not sum to 0, got: %#x", sum))
}
```

Sources: [pkg/visitors/validate.go:89-132]()

#### File Validation

```mermaid
graph TD
    FILE_VAL["File Validation"]
    
    FILE_VAL --> SIZE_CHECK["Size Check"]
    FILE_VAL --> ATTR_CHECK["Attributes Check"]
    FILE_VAL --> HDR_SUM["Header Checksum"]
    FILE_VAL --> BODY_SUM["Body Checksum"]
    
    SIZE_CHECK --> LARGE_CHECK{"Large file?"}
    LARGE_CHECK -->|Yes| EXT_SIZE["ExtendedSize used<br/>Size = 0xFFFFFF"]
    LARGE_CHECK -->|No| STD_SIZE["Size in Size field"]
    
    ATTR_CHECK --> LARGE_ATTR{"Large attribute set?"}
    LARGE_ATTR -->|Yes| VERIFY_LARGE["Verify Size = 0xFFFFFF"]
    LARGE_ATTR -->|No| VERIFY_STD["Verify Size != 0xFFFFFF"]
    
    HDR_SUM --> CALC_HDR["Calculate header checksum"]
    CALC_HDR --> VERIFY_HDR["Must sum to 0"]
    
    BODY_SUM --> CHK_ATTR{"Checksum attribute?"}
    CHK_ATTR -->|Set| CALC_BODY["Calculate body checksum"]
    CHK_ATTR -->|Not set| VERIFY_EMPTY["Checksum must be 0xAA"]
    CALC_BODY --> VERIFY_BODY["Must sum to 0"]
```

Sources: [pkg/visitors/validate.go:133-185]()

File validation includes:
1. **Size validation**: Verifies buffer length matches header size
2. **Large file handling**: Checks consistency between `Size` field and `ExtendedSize`
3. **Header checksum**: 8-bit checksum must sum to 0
4. **Body checksum**: If enabled in attributes, 8-bit checksum must sum to 0

Sources: [pkg/visitors/validate.go:133-185]()

#### Section Validation

Validates section size consistency:
- Extended sections: `Size` field = 0xFFFFFF, actual size in `ExtendedSize`
- Standard sections: `Size` field matches `ExtendedSize`
- Buffer length matches declared size

Sources: [pkg/visitors/validate.go:186-207]()

#### Region Validation

For `BIOSRegion`, `MERegion`, and `RawRegion`:
1. FlashRegion pointer is not nil
2. Region is marked valid in flash descriptor
3. First firmware volume is parseable (for BIOS region)
4. Erase polarity consistency across multiple firmware volumes

```go
case *uefi.BIOSRegion:
    if f.FlashRegion() != nil && !f.FlashRegion().Valid() {
        v.Errors = append(v.Errors, fmt.Errorf("BIOSRegion is not valid, region was %v", 
            *f.FlashRegion()))
    }
    
    if _, err := f.FirstFV(); err != nil {
        v.Errors = append(v.Errors, err)
    }
    
    // Check erase polarity consistency
    for i, e := range f.Elements {
        if ep := f.GetErasePolarity(); ep != uefi.Attributes.ErasePolarity {
            v.Errors = append(v.Errors, fmt.Errorf("erase polarity mismatch! fv 0 has %#x and fv %d has %#x",
                uefi.Attributes.ErasePolarity, i, ep))
        }
    }
```

Sources: [pkg/visitors/validate.go:208-251]()

### Error Handling

The `Validate` visitor accumulates errors rather than failing fast:

```go
type Validate struct {
    W      io.Writer  // Optional writer for error output
    Errors []error    // Accumulated validation errors
}
```

When `W` is set, the `Run` method prints all errors and exits with code 1:

```go
func (v *Validate) Run(f uefi.Firmware) error {
    if err := f.Apply(v); err != nil {
        return err
    }
    
    if v.W != nil && len(v.Errors) != 0 {
        for _, e := range v.Errors {
            fmt.Println(e)
        }
        os.Exit(1)
    }
    return nil
}
```

Sources: [pkg/visitors/validate.go:18-26](), [pkg/visitors/validate.go:29-41]()

### Command-Line Usage

```bash
# Validate firmware integrity
utk firmware.rom validate

# Validate and continue processing
utk firmware.rom validate table

# Exit code 1 if validation fails, 0 if successful
```

Sources: [pkg/visitors/validate.go:256-259]()

---

## Visitor Integration Pattern

All display and analysis visitors follow a common integration pattern:

```mermaid
graph TD
    subgraph "Visitor Lifecycle"
        REGISTER["RegisterCLI()<br/>init() function"]
        PARSE["ParseCLI()<br/>parse arguments"]
        CREATE["createVisitor()<br/>instantiate visitor"]
        RUN["Run()<br/>setup"]
        VISIT["Visit()<br/>traverse tree"]
        CHILDREN["ApplyChildren()<br/>recurse"]
        TEARDOWN["Run teardown<br/>flush output"]
    end
    
    subgraph "CLI Integration"
        ARGS["Command-line args"]
        REGISTRY["visitorRegistry map"]
        EXECUTE["ExecuteCLI()"]
    end
    
    REGISTER --> REGISTRY
    ARGS --> PARSE
    PARSE --> REGISTRY
    REGISTRY --> CREATE
    CREATE --> EXECUTE
    EXECUTE --> RUN
    RUN --> VISIT
    VISIT --> CHILDREN
    CHILDREN --> VISIT
    VISIT --> TEARDOWN
```

Sources: [pkg/visitors/cli.go:29-42](), [pkg/visitors/cli.go:44-76]()

### Visitor Registration

Each visitor registers itself in `init()`:

```go
func init() {
    RegisterCLI("table", "print out important information in a pretty table", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Table{}, nil
        })
    
    RegisterCLI("validate", "perform extra validation checks", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Validate{}, nil
        })
}
```

The registration includes:
- Command name (e.g., "table", "validate")
- Help text
- Number of required arguments
- Factory function to create visitor instance

Sources: [pkg/visitors/table.go:189-202](), [pkg/visitors/validate.go:256-259](), [pkg/visitors/cli.go:29-42]()

### Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant UTK as utk.Run()
    participant ParseCLI
    participant Visitor
    participant Firmware
    
    User->>UTK: utk firmware.rom table
    UTK->>ParseCLI: Parse ["table"]
    ParseCLI->>Visitor: Create Table visitor
    ParseCLI-->>UTK: Return visitor list
    UTK->>UTK: Parse firmware image
    UTK->>Visitor: Run(parsedRoot)
    Visitor->>Visitor: Initialize (setup writer, etc)
    Visitor->>Firmware: Apply(visitor)
    Firmware->>Visitor: Visit(this)
    Visitor->>Visitor: Type-specific handling
    Visitor->>Firmware: ApplyChildren(visitor)
    Firmware->>Visitor: Visit(child1)
    Visitor->>Visitor: Process child
    Firmware->>Visitor: Visit(child2)
    Visitor->>Visitor: Process child
    Visitor->>Visitor: Teardown (flush output)
    Visitor-->>UTK: Return error or nil
    UTK-->>User: Display output / exit code
```

Sources: [pkg/utk/utk.go:17-59](), [pkg/visitors/cli.go:68-76](), [pkg/uefi/uefi.go:82-86]()

---

## Usage Examples

### Inspecting Firmware Structure

```bash
# Human-readable table of all components
utk firmware.rom table

# Top-level layout with physical offsets
utk firmware.rom layout-table

# Complete layout with all nested components
utk firmware.rom layout-table-full

# Scan for embedded GUIDs in raw sections
utk firmware.rom scan
```

### Machine-Readable Output

```bash
# Full JSON dump
utk firmware.rom json > firmware.json

# Find specific component and output as JSON
utk firmware.rom find Shell json > shell.json

# Pipeline processing with jq
utk firmware.rom json | jq '.Elements[0].Value.Files'
```

### Validation

```bash
# Check firmware integrity
utk firmware.rom validate

# Validate before extraction
utk firmware.rom validate extract output_dir/

# Validate assembled firmware
utk assembled_dir/ validate save new_firmware.rom
```

Sources: [cmds/utk/utk.go:8-57]()

### Combining Visitors

Visitors can be chained in a pipeline:

```bash
# Validate, display table, extract
utk firmware.rom validate table extract output/

# Find component, validate it, output JSON
utk firmware.rom find DxeCore validate json

# Multiple operations in sequence
utk firmware.rom table validate extract dir/ json
```

The visitors execute left-to-right, each operating on the current firmware state.

Sources: [pkg/utk/utk.go:57-59](), [pkg/visitors/cli.go:68-76]()

---

# Page: Modification Visitors

# Modification Visitors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cat.go](pkg/visitors/cat.go)
- [pkg/visitors/cat_test.go](pkg/visitors/cat_test.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/dxecleaner.go](pkg/visitors/dxecleaner.go)
- [pkg/visitors/dxecleaner_test.go](pkg/visitors/dxecleaner_test.go)
- [pkg/visitors/find.go](pkg/visitors/find.go)
- [pkg/visitors/find_test.go](pkg/visitors/find_test.go)
- [pkg/visitors/helpers_test.go](pkg/visitors/helpers_test.go)
- [pkg/visitors/remove.go](pkg/visitors/remove.go)
- [pkg/visitors/remove_test.go](pkg/visitors/remove_test.go)
- [pkg/visitors/replacepe32.go](pkg/visitors/replacepe32.go)
- [pkg/visitors/replacepe32_test.go](pkg/visitors/replacepe32_test.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



## Purpose and Scope

Modification Visitors are visitors that alter the structure and content of parsed UEFI firmware. This page documents the visitors that search for and modify firmware components: `Find`, `Remove`, `ReplacePE32`, and `DXECleaner`. These visitors enable operations like removing unwanted drivers, replacing executables, and automated firmware minimization.

For visitors that display or analyze firmware without modification, see [Display and Analysis Visitors](#4.2). For visitors that serialize or reconstruct firmware from disk, see [Assembly and Extraction](#4.4).

## Visitor Architecture Overview

```mermaid
graph TB
    subgraph "Modification Pipeline"
        Input["Parsed Firmware<br/>(uefi.Firmware)"]
        Find["Find Visitor<br/>pkg/visitors/find.go"]
        Matches["[]uefi.Firmware<br/>Matched components"]
        Modify["Modification Operation"]
        Output["Modified Firmware"]
    end
    
    subgraph "Modification Visitors"
        Remove["Remove<br/>pkg/visitors/remove.go"]
        ReplacePE32["ReplacePE32<br/>pkg/visitors/replacepe32.go"]
        DXECleaner["DXECleaner<br/>pkg/visitors/dxecleaner.go"]
    end
    
    subgraph "Predicate System"
        FindPredicate["FindPredicate<br/>func(uefi.Firmware) bool"]
        FileGUID["FindFileGUIDPredicate"]
        FileType["FindFileTypePredicate"]
        FileName["FindFilePredicate"]
        NVarName["FindNVarPredicate"]
    end
    
    Input --> Find
    Find --> Matches
    
    FindPredicate --> Find
    FileGUID --> FindPredicate
    FileType --> FindPredicate
    FileName --> FindPredicate
    NVarName --> FindPredicate
    
    Matches --> Remove
    Matches --> ReplacePE32
    Matches --> DXECleaner
    
    Remove --> Modify
    ReplacePE32 --> Modify
    DXECleaner --> Modify
    
    Modify --> Output
```

**Sources:** [pkg/visitors/find.go:1-262](), [pkg/visitors/remove.go:1-163](), [pkg/visitors/replacepe32.go:1-100](), [pkg/visitors/dxecleaner.go:1-219]()

All modification visitors follow a common pattern:
1. Use the `Find` visitor with a predicate to locate target components
2. Store matches in a `Matches []uefi.Firmware` field
3. Apply modifications to the matched components
4. Return any errors encountered during modification

## Find Visitor

The `Find` visitor is the foundation for all modification operations. It traverses the firmware tree and collects components that match a predicate function.

### Find Visitor Structure

```mermaid
classDiagram
    class Find {
        +FindPredicate Predicate
        +[]uefi.Firmware Matches
        +io.Writer W
        -*uefi.File currentFile
        +Run(uefi.Firmware) error
        +Visit(uefi.Firmware) error
    }
    
    class FindPredicate {
        <<function>>
        func(uefi.Firmware) bool
    }
    
    Find --> FindPredicate : uses
    
    note for Find "Collects firmware components\nmatching the predicate.\nOutputs JSON when W is set."
```

**Sources:** [pkg/visitors/find.go:19-95]()

The `Find` struct has special behavior for matching sections within files:
- When a `*uefi.File` matches, the file itself is added to `Matches`
- When a `*uefi.Section` matches, the parent file (tracked in `currentFile`) is added to `Matches`
- This prevents duplicate matches when multiple sections in the same file match

### Predicate Functions

The find system provides several predicate factory functions:

| Function | Purpose | Example |
|----------|---------|---------|
| `FindFileGUIDPredicate` | Match files by GUID | `FindFileGUIDPredicate(guid.MustParse("..."))` |
| `FindFileTypePredicate` | Match files by type | `FindFileTypePredicate(uefi.FVFileTypeDXECore)` |
| `FindFilePredicate` | Match files/sections by regex | `FindFilePredicate("Shell")` |
| `FindFileFVPredicate` | Match FVs/files/sections by regex | `FindFileFVPredicate("DxeCore")` |
| `FindNVarPredicate` | Match NVRAM variables by name | `FindNVarPredicate("BootOrder")` |
| `FindNotPredicate` | Logical NOT of predicate | `FindNotPredicate(pred)` |
| `FindAndPredicate` | Logical AND of predicates | `FindAndPredicate(pred1, pred2)` |

**Sources:** [pkg/visitors/find.go:97-165]()

```mermaid
graph LR
    subgraph "Predicate Examples"
        GUID["FindFileGUIDPredicate<br/>Matches: *uefi.File<br/>by Header.GUID"]
        Type["FindFileTypePredicate<br/>Matches: *uefi.File<br/>by Header.Type"]
        Name["FindFilePredicate<br/>Matches: *uefi.File by GUID<br/>*uefi.Section by Name"]
        NVar["FindNVarPredicate<br/>Matches: *uefi.NVar<br/>by Name"]
    end
    
    subgraph "Combinators"
        Not["FindNotPredicate<br/>Inverts predicate"]
        And["FindAndPredicate<br/>Combines two predicates"]
    end
    
    GUID -.regex match.-> Name
    Type --> And
    Name --> And
    Name --> Not
```

**Sources:** [pkg/visitors/find.go:97-165]()

### Helper Functions

The `find.go` file provides utility functions for common search patterns:

```mermaid
graph TB
    subgraph "Find Helper Functions"
        FindExactlyOne["FindExactlyOne<br/>Ensures exactly one match<br/>Returns error on 0 or >1"]
        FindEnclosingFV["FindEnclosingFV<br/>Finds FV containing a file<br/>Returns *uefi.FirmwareVolume"]
        FindDXEFV["FindDXEFV<br/>Finds FV containing DxeCore<br/>Returns *uefi.FirmwareVolume"]
    end
    
    FindExactlyOne -.used by.-> FindDXEFV
    FindEnclosingFV -.used by.-> FindDXEFV
    
    note for FindDXEFV "Common pattern: locate the DXE<br/>firmware volume by finding<br/>the volume with DxeCore"
```

**Sources:** [pkg/visitors/find.go:167-224]()

### CLI Registration

The `Find` visitor registers CLI commands in its `init()` function:

- `find <GUID|NAME>`: Finds files/sections matching the regex pattern, outputs JSON to stdout
- `find_nvar <NAME>`: Finds NVRAM variables matching the regex pattern

**Sources:** [pkg/visitors/find.go:241-262]()

## Remove Visitor

The `Remove` visitor deletes firmware files from firmware volumes. It has three operating modes: direct removal, pad file replacement, and DXE-only removal.

### Remove Visitor Structure

```mermaid
classDiagram
    class Remove {
        +FindPredicate Predicate
        +bool Pad
        +bool RemoveDxes
        +[]uefi.Firmware Matches
        +func() Undo
        +io.Writer W
        +Run(uefi.Firmware) error
        +Visit(uefi.Firmware) error
        -printf(string, ...interface{})
    }
    
    class FirmwareVolume {
        +[]*File Files
    }
    
    Remove --> FirmwareVolume : modifies Files array
    
    note for Remove "Three modes:\n1. Direct removal (Pad=false)\n2. Replace with pad file (Pad=true)\n3. Remove all except matches (RemoveDxes=true)"
```

**Sources:** [pkg/visitors/remove.go:15-117]()

### Removal Modes

| Mode | Configuration | Behavior |
|------|--------------|----------|
| Direct Removal | `Pad=false` | Removes file from `FV.Files` array entirely |
| Pad Replacement | `Pad=true` | Replaces file with `EFI_FV_FILETYPE_FFS_PAD` of same size |
| DXE Inversion | `RemoveDxes=true` | Keeps only matched files, removes all others in DXE FV |

**Sources:** [pkg/visitors/remove.go:15-117]()

### Removal Algorithm

```mermaid
graph TB
    Start["Run(f)"]
    CheckMode{"RemoveDxes<br/>mode?"}
    FindDXE["Find DXE FV using<br/>FindDXEFV()"]
    FindMatches["Run Find visitor<br/>with Predicate"]
    InvertMatches["Invert matches:<br/>keep matched files,<br/>mark others for removal"]
    VisitDXE["Visit DXE FV only"]
    VisitAll["Visit entire tree"]
    
    VisitFV["Visit(FirmwareVolume)"]
    IterateFiles["Iterate f.Files"]
    CheckMatch{"File in<br/>Matches?"}
    CheckPad{"Pad or<br/>PEIM type?"}
    CreatePad["Create pad file<br/>with CreatePadFile()"]
    RemoveFile["Remove from Files array"]
    SetupUndo["Setup Undo function"]
    Continue["Continue iteration"]
    
    Start --> CheckMode
    CheckMode -->|true| FindDXE
    CheckMode -->|false| FindMatches
    FindDXE --> FindMatches
    FindMatches -->|RemoveDxes| InvertMatches
    InvertMatches --> VisitDXE
    FindMatches -->|normal| VisitAll
    VisitDXE --> VisitFV
    VisitAll --> VisitFV
    
    VisitFV --> IterateFiles
    IterateFiles --> CheckMatch
    CheckMatch -->|yes| CheckPad
    CheckMatch -->|no| Continue
    CheckPad -->|yes| CreatePad
    CheckPad -->|no| RemoveFile
    CreatePad --> SetupUndo
    RemoveFile --> SetupUndo
    SetupUndo --> Continue
```

**Sources:** [pkg/visitors/remove.go:36-117]()

### Undo Functionality

The `Remove` visitor provides an `Undo()` function that can revert all removals:

```mermaid
sequenceDiagram
    participant User
    participant Remove
    participant FV as FirmwareVolume
    
    User->>Remove: Run(firmware)
    Remove->>FV: Save originalList = Files
    Remove->>FV: Modify Files array
    Remove->>Remove: Create Undo closure
    Remove-->>User: Return with Undo set
    
    User->>Remove: Call Undo()
    Remove->>FV: Restore Files = originalList
    Remove->>Remove: Restore previous Undo
```

**Sources:** [pkg/visitors/remove.go:89-110]()

The `Undo` function creates a stack of closures, allowing multiple FirmwareVolume modifications to be undone in reverse order.

### CLI Registration

The `Remove` visitor registers three CLI commands:

- `remove <GUID|NAME>`: Removes matching files entirely
- `remove_pad <GUID|NAME>`: Replaces matching files with pad files
- `remove_dxes_except <BLACKLIST_FILE>`: Removes all DXE drivers except those in the blacklist file

**Sources:** [pkg/visitors/remove.go:119-163]()

### Blacklist File Format

The `remove_dxes_except` command uses a blacklist file where each line is a GUID or name regex:

```
# Comments start with #
DxeCore
Shell
D6A2CB7F-6A18-4E2F-B43B-9920A733700A
```

The `parseBlackList()` function converts this to a single regex with OR operators: `(DxeCore)|(Shell)|(D6A2CB7F-6A18-4E2F-B43B-9920A733700A)`

**Sources:** [pkg/visitors/dxecleaner.go:121-141]()

## ReplacePE32 Visitor

The `ReplacePE32` visitor replaces PE32 executable sections within firmware files with new binaries.

### ReplacePE32 Structure

```mermaid
classDiagram
    class ReplacePE32 {
        +FindPredicate Predicate
        +[]byte NewPE32
        +[]uefi.Firmware Matches
        +Run(uefi.Firmware) error
        +Visit(uefi.Firmware) error
    }
    
    class Section {
        +Header SectionHeader
        +[]byte buf
        +[]Firmware Encapsulated
        +SetBuf([]byte)
        +GenSecHeader() error
    }
    
    ReplacePE32 --> Section : modifies PE32 sections
    
    note for ReplacePE32 "Validates PE32 signature\nAllows exactly one match\nRegenerates section header"
```

**Sources:** [pkg/visitors/replacepe32.go:15-78]()

### Replacement Algorithm

```mermaid
graph TB
    Start["Run(f)"]
    CheckPE32["Verify NewPE32<br/>starts with 'MZ'"]
    FindMatch["Run Find visitor<br/>with Predicate"]
    CheckCount{"Match<br/>count"}
    ApplyVisit["Apply Visit to match"]
    
    VisitStart["Visit(f)"]
    TypeSwitch{"Type?"}
    VisitFile["File: ApplyChildren(v)"]
    CheckSection{"Section.Type<br/>== PE32?"}
    SetBuf["SetBuf(NewPE32)"]
    ClearEnc["Clear Encapsulated"]
    GenHeader["GenSecHeader()"]
    VisitChildren["ApplyChildren(v)"]
    
    Start --> CheckPE32
    CheckPE32 -->|valid| FindMatch
    CheckPE32 -->|invalid| Error1["Error: not PE32"]
    FindMatch --> CheckCount
    CheckCount -->|0| Error2["Error: no matches"]
    CheckCount -->|>1| Error3["Error: multiple matches"]
    CheckCount -->|1| ApplyVisit
    ApplyVisit --> VisitStart
    
    VisitStart --> TypeSwitch
    TypeSwitch -->|File| VisitFile
    TypeSwitch -->|Section| CheckSection
    TypeSwitch -->|Other| Return
    CheckSection -->|yes| SetBuf
    CheckSection -->|no| VisitChildren
    SetBuf --> ClearEnc
    ClearEnc --> GenHeader
    GenHeader --> VisitChildren
```

**Sources:** [pkg/visitors/replacepe32.go:25-78]()

### Section Buffer Update

When replacing a PE32 section, the visitor performs these steps:

1. **SetBuf**: Replaces the section's buffer with `NewPE32` bytes
2. **Clear Encapsulated**: Sets `Encapsulated = nil` (PE32 sections have no encapsulated content)
3. **GenSecHeader**: Regenerates the section header with the new size

**Sources:** [pkg/visitors/replacepe32.go:64-71]()

### CLI Registration

The `ReplacePE32` visitor registers one CLI command:

- `replace_pe32 <GUID|NAME> <FILE>`: Replaces the PE32 section in the matching file with contents of FILE

**Sources:** [pkg/visitors/replacepe32.go:80-99]()

### Usage Example

```bash
# Replace Shell executable with Linux EFI stub
utk firmware.rom \
  find Shell \
  replace_pe32 Shell linux.efi \
  save modified.rom
```

**Sources:** [cmds/utk/utk.go:28-33]()

## DXECleaner Visitor

The `DXECleaner` visitor automates the removal of DXE drivers through iterative testing. It removes drivers one at a time and uses a test function to determine if the firmware still boots.

### DXECleaner Structure

```mermaid
classDiagram
    class DXECleaner {
        +func(uefi.Firmware)(bool, error) Test
        +FindPredicate Predicate
        +[]guid.GUID Removals
        +io.Writer W
        +Run(uefi.Firmware) error
        +Visit(uefi.Firmware) error
    }
    
    class TestFunction {
        <<interface>>
        (uefi.Firmware) (bool, error)
    }
    
    DXECleaner --> TestFunction : uses
    
    note for TestFunction "Returns:\n(false, nil): boot failed\n(true, nil): boot succeeded\n(true, err): test error"
```

**Sources:** [pkg/visitors/dxecleaner.go:24-116]()

### Multi-Round Algorithm

The DXECleaner uses a multi-round approach because removing one driver may enable removal of others:

```mermaid
graph TB
    Start["Run(f)"]
    FindDXEs["Find all DXE drivers<br/>using Predicate"]
    InitLoop["Round counter = 0"]
    
    RoundStart["Start new round"]
    MoreNeeded["moreRoundsNeeded = false"]
    IterDXEs["For each DXE in list"]
    
    TryRemove["Remove DXE<br/>using Remove visitor"]
    TestBoot["Call Test(f)"]
    CheckResult{"Boot<br/>success?"}
    
    Success["Keep removal<br/>Add to Removals list<br/>Remove from DXE list<br/>Set moreRoundsNeeded"]
    Failure["Undo removal"]
    
    CheckMore{"More rounds<br/>needed?"}
    PrintSummary["Print removal summary"]
    
    Start --> FindDXEs
    FindDXEs --> InitLoop
    InitLoop --> RoundStart
    RoundStart --> MoreNeeded
    MoreNeeded --> IterDXEs
    
    IterDXEs --> TryRemove
    TryRemove --> TestBoot
    TestBoot --> CheckResult
    CheckResult -->|yes| Success
    CheckResult -->|no| Failure
    Success --> IterDXEs
    Failure --> IterDXEs
    
    IterDXEs --> CheckMore
    CheckMore -->|yes| RoundStart
    CheckMore -->|no| PrintSummary
```

**Sources:** [pkg/visitors/dxecleaner.go:80-110]()

### Test Function Implementation

The default test function implementation:

```mermaid
sequenceDiagram
    participant DXE as DXECleaner
    participant Test as Test Function
    participant TMP as Temp Directory
    participant Save as Save Visitor
    participant CMD as External Command
    
    DXE->>Test: Call Test(firmware)
    Test->>TMP: Create temp directory
    Test->>Save: Save(firmware, tmpfile)
    Test->>CMD: exec.Command(script, tmpfile)
    CMD->>CMD: Execute test script
    CMD-->>Test: Exit code
    Test->>Test: Parse exit code:<br/>0=success, 2=fail, 1=error
    Test->>TMP: Remove temp directory
    Test-->>DXE: (success, error)
```

**Sources:** [pkg/visitors/dxecleaner.go:179-210]()

The test command must return:
- **Exit 0**: Firmware boots successfully
- **Exit 2**: Firmware fails to boot (expected for bad removal)
- **Exit 1**: Test infrastructure error

### Blacklist Support

The DXECleaner can use blacklist files to exclude certain drivers from removal:

```mermaid
graph LR
    AllDXEs["All DXE Drivers<br/>FindFileTypePredicate<br/>(FVFileTypeDriver)"]
    BlackList["Blacklist File<br/>parseBlackList()"]
    BlackPred["Blacklist Predicate<br/>FindFilePredicate"]
    NotBlack["FindNotPredicate"]
    FinalPred["Final Predicate<br/>FindAndPredicate"]
    
    AllDXEs --> FinalPred
    BlackList --> BlackPred
    BlackPred --> NotBlack
    NotBlack --> FinalPred
    
    FinalPred --> DXECleaner
```

**Sources:** [pkg/visitors/dxecleaner.go:156-176]()

### CLI Registration

The DXECleaner registers two commands:

- `dxecleaner <TEST_SCRIPT>`: Removes DXE drivers using the test script
- `dxecleaner_blacklist <TEST_SCRIPT> <BLACKLIST_FILE>`: Same but excludes drivers in blacklist

**Sources:** [pkg/visitors/dxecleaner.go:143-218]()

### Usage Example

```bash
# Create test script (test_boot.sh)
#!/bin/bash
# Test if firmware boots in QEMU
qemu-system-x86_64 -bios "$1" -nographic -serial stdio -monitor none \
  | grep -q "Shell>" && exit 0 || exit 2

# Run DXECleaner
utk firmware.rom dxecleaner ./test_boot.sh save cleaned.rom

# Or with blacklist
echo "DxeCore" > keep.txt
echo "Shell" >> keep.txt
utk firmware.rom dxecleaner_blacklist ./test_boot.sh keep.txt save cleaned.rom
```

**Sources:** [pkg/visitors/dxecleaner.go:143-218]()

## Common Modification Patterns

### Chaining Modifications

The UTK command-line tool allows chaining multiple modifications:

```bash
# Find, remove, replace, and save in one command
utk firmware.rom \
  find Shell \
  remove OldDriver \
  remove_pad UnusedDriver \
  replace_pe32 Shell newshell.efi \
  save modified.rom
```

**Sources:** [cmds/utk/utk.go:28-33](), [pkg/utk/utk.go:16-59]()

### Testing Modifications

```mermaid
graph LR
    Original["Original ROM"]
    Parse["uefi.Parse()"]
    Modify["Apply Modifications"]
    Assemble["Assemble Visitor"]
    Save["Save to disk"]
    Test["Test boot"]
    
    Original --> Parse
    Parse --> Modify
    Modify --> Assemble
    Assemble --> Save
    Save --> Test
    
    Test -->|fail| Modify
    Test -->|pass| Done["Done"]
```

**Sources:** [integration/utk_test.go:35-133]()

### Extract-Modify-Assemble Workflow

The integration tests demonstrate the extract-assemble roundtrip pattern:

1. **Extract**: Parse ROM and extract to directory
2. **Modify**: Make changes to extracted files
3. **Assemble**: Reconstruct ROM from directory
4. **Verify**: Extract again and compare

**Sources:** [integration/utk_test.go:35-133]()

### Undo Pattern

The Remove visitor's Undo functionality enables try-and-revert patterns:

```mermaid
sequenceDiagram
    participant Code
    participant Remove
    participant FV
    
    Code->>Remove: Run(firmware)
    Remove->>FV: Modify Files
    Remove-->>Code: Return with Undo
    
    Code->>Code: Test modification
    
    alt Test Failed
        Code->>Remove: Call Undo()
        Remove->>FV: Restore original Files
    else Test Passed
        Code->>Code: Keep modifications
    end
```

**Sources:** [pkg/visitors/remove.go:89-110](), [pkg/visitors/dxecleaner.go:93-107]()

## Integration with CLI

All modification visitors register themselves with the CLI system through `RegisterCLI()`:

```mermaid
graph TB
    Init["init() function"]
    Register["RegisterCLI(name, help, numArgs, factory)"]
    Registry["visitorRegistry map"]
    Parse["ParseCLI(args)"]
    Execute["ExecuteCLI(firmware, visitors)"]
    
    Init --> Register
    Register --> Registry
    Registry --> Parse
    Parse --> Execute
    
    note for Registry "Global registry maps<br/>command names to<br/>visitor factory functions"
```

**Sources:** [pkg/visitors/cli.go:29-42](), [pkg/visitors/find.go:241-262](), [pkg/visitors/remove.go:119-163](), [pkg/visitors/replacepe32.go:80-99](), [pkg/visitors/dxecleaner.go:143-218]()

The CLI system creates visitor instances from command-line arguments and executes them sequentially against the parsed firmware.

---

# Page: Assembly and Extraction

# Assembly and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



## Purpose and Scope

This page documents the Assembly and Extraction subsystem, which provides bidirectional conversion between the in-memory firmware tree representation and filesystem-based storage. The `Extract` visitor serializes parsed firmware to a directory structure with binary files and JSON metadata, while the `Assemble` visitor reconstructs binary firmware from the parsed tree. The `ParseDir` visitor completes the cycle by reading the extracted directory back into memory.

For information about other visitor operations such as modification and analysis, see [Modification Visitors](#4.3) and [Display and Analysis Visitors](#4.2).

## System Overview

```mermaid
graph TB
    subgraph "Round-Trip Workflow"
        ROM["firmware.rom<br/>(Binary)"]
        PARSE["Parse<br/>uefi.Parse()"]
        TREE["In-Memory Tree<br/>FlashImage → FV → File → Section"]
        EXTRACT["Extract Visitor<br/>visitors.Extract"]
        DIR["Directory Structure<br/>summary.json + binaries"]
        PARSEDIR["ParseDir Visitor<br/>visitors.ParseDir"]
        ASSEMBLE["Assemble Visitor<br/>visitors.Assemble"]
        SAVE["save command<br/>Write to disk"]
    end
    
    ROM -->|"Read binary"| PARSE
    PARSE --> TREE
    TREE -->|"Serialize to filesystem"| EXTRACT
    EXTRACT --> DIR
    DIR -->|"Deserialize from filesystem"| PARSEDIR
    PARSEDIR --> TREE
    TREE -->|"Reconstruct binary"| ASSEMBLE
    ASSEMBLE -->|"Write output"| SAVE
    SAVE --> ROM
```

**Round-Trip Assembly and Extraction Workflow**

Sources: [integration/utk_test.go:35-133](), [pkg/visitors/extract.go:1-178](), [pkg/visitors/assemble.go:1-502](), [pkg/visitors/parsedir.go:1-97]()

The assembly and extraction system enables three primary workflows:

1. **Extraction**: Binary firmware → Directory with binaries and JSON
2. **Assembly**: In-memory tree → Binary firmware  
3. **Round-trip**: Extract → Assemble → Extract (for validation)

## Extract Visitor

```mermaid
graph TB
    subgraph "Extract Visitor Operation"
        EXTRACT_VISIT["Extract.Visit(f Firmware)"]
        TYPE_SWITCH["Type Switch"]
        FV_CASE["FirmwareVolume:<br/>Extract header to fvh.bin"]
        FILE_CASE["File:<br/>Extract to GUID/index/*.ffs"]
        SECTION_CASE["Section:<br/>Extract to fileOrder/*.sec"]
        NVAR_CASE["NVar:<br/>Extract to GUID/Name.bin"]
        EXTRACT_BIN["extractBinary()<br/>Write buf to file"]
        APPLY_CHILDREN["ApplyChildren()<br/>Recurse on children"]
    end
    
    EXTRACT_VISIT --> TYPE_SWITCH
    TYPE_SWITCH --> FV_CASE
    TYPE_SWITCH --> FILE_CASE
    TYPE_SWITCH --> SECTION_CASE
    TYPE_SWITCH --> NVAR_CASE
    FV_CASE --> EXTRACT_BIN
    FILE_CASE --> EXTRACT_BIN
    SECTION_CASE --> EXTRACT_BIN
    NVAR_CASE --> EXTRACT_BIN
    EXTRACT_BIN --> APPLY_CHILDREN
```

**Extract Visitor Execution Flow**

The `Extract` visitor traverses the firmware tree and writes each component to disk with a specific directory structure:

### Directory Structure

| Firmware Type | Path Pattern | Example |
|--------------|--------------|---------|
| FirmwareVolume | `{FVOffset}/fvh.bin` | `0x800000/fvh.bin` |
| File | `{FVOffset}/{GUID}/{Index}/*.ffs` | `0x800000/12345678-9abc-.../0/file.ffs` |
| Section | `{parent}/{FileOrder}/*.sec` | `0x800000/.../0/0/section.sec` |
| NVar | `{parent}/{GUID}/{Name}.bin` | `.../cef5b9a3-.../MyVar.bin` |
| FlashDescriptor | `ifd/flashdescriptor.bin` | `ifd/flashdescriptor.bin` |
| BIOSRegion | `bios/*.bin` | `bios/biosregion.bin` |

Sources: [pkg/visitors/extract.go:92-167]()

### Key Implementation Details

The `Extract` struct maintains state during traversal:

```
type Extract struct {
    BasePath string  // Root output directory
    DirPath  string  // Current path relative to BasePath
    Index    *uint64 // Counter for unique file IDs
}
```

Sources: [pkg/visitors/extract.go:23-27]()

**Extraction Process**:

1. **Initialization** ([pkg/visitors/extract.go:50-89]()):
   - Check if directory exists (optionally force or remove)
   - Create base directory
   - Reset index counter

2. **Tree Traversal** ([pkg/visitors/extract.go:92-167]()):
   - Visit each firmware node via `Visit(f Firmware)`
   - Clone visitor state for children to maintain correct paths
   - Extract leaf nodes (components without children) to binary files
   - Recurse on children via `f.ApplyChildren(v2)`

3. **Binary Extraction** ([pkg/visitors/extract.go:33-48]()):
   - Create directory if needed: `os.MkdirAll(dirPath, 0755)`
   - Write buffer to file: `os.WriteFile(fp, buf, 0666)`
   - Return relative path for serialization into `ExtractPath` field

4. **Metadata Serialization** ([pkg/visitors/extract.go:83-88]()):
   - Marshal entire firmware tree to JSON via `uefi.MarshalFirmware(f)`
   - Write to `summary.json` in base directory
   - Includes all structural information and `ExtractPath` references

### Special Cases

**FirmwareVolume**: Only extracts the header (`fvh.bin`) if it contains files; otherwise extracts the entire volume ([pkg/visitors/extract.go:100-106]())

**File**: Uses GUID and index to create unique paths, preventing collisions ([pkg/visitors/extract.go:108-116]())

**NVar**: Distinguishes between valid entries (extracted by name) and invalid entries (extracted by offset) ([pkg/visitors/extract.go:125-138]())

Sources: [pkg/visitors/extract.go:1-178](), [cmds/utk/utk.go:54-56]()

## ParseDir Visitor

```mermaid
graph LR
    subgraph "ParseDir Process"
        JSON["summary.json"]
        UNMARSHAL["uefi.UnmarshalFirmware()"]
        TREE["In-Memory Tree<br/>(empty buffers)"]
        VISIT["ParseDir.Visit()"]
        READBUF["readBuf(ExtractPath)"]
        SETBUF["SetBuf(buffer)"]
        COMPLETE["Complete Tree<br/>(populated buffers)"]
    end
    
    JSON --> UNMARSHAL
    UNMARSHAL --> TREE
    TREE --> VISIT
    VISIT --> READBUF
    READBUF --> SETBUF
    SETBUF --> COMPLETE
```

**ParseDir Reconstruction Process**

The `ParseDir` visitor reconstructs the firmware tree from an extracted directory:

### Parsing Workflow

1. **JSON Deserialization** ([pkg/visitors/parsedir.go:26-40]()):
   - Read `summary.json` from `BasePath`
   - Unmarshal using `uefi.UnmarshalFirmware()` to reconstruct tree structure
   - Tree contains metadata but empty buffers

2. **Buffer Population** ([pkg/visitors/parsedir.go:50-96]()):
   - Visit each node via `Visit(f Firmware)`
   - Read binary file from `f.ExtractPath` if non-empty
   - Call `f.SetBuf(fBuf)` to populate buffer
   - Recurse on children via `f.ApplyChildren(v)`

3. **Type-Specific Handling** ([pkg/visitors/parsedir.go:54-88]()):
   - **Standard nodes**: Read entire buffer from `ExtractPath`
   - **Valid NVar**: Reconstruct buffer with header + data from `ExtractPath`
   - **Invalid NVar**: Read entire malformed entry from `ExtractPath`

### Implementation

```
type ParseDir struct {
    BasePath string
}

func (v *ParseDir) Parse() (uefi.Firmware, error) {
    // Read and unmarshal summary.json
    jsonbuf, err := os.ReadFile(filepath.Join(v.BasePath, "summary.json"))
    f, err := uefi.UnmarshalFirmware(jsonbuf)
    
    // Populate buffers by visiting tree
    err = f.Apply(v)
    return f, nil
}
```

Sources: [pkg/visitors/parsedir.go:1-97](), [pkg/utk/utk.go:34-44]()

### Usage in utk

The `utk` command automatically detects directory inputs and uses `ParseDir`:

```
if m := f.Mode(); m.IsDir() {
    pd := visitors.ParseDir{BasePath: path}
    parsedRoot, err = pd.Parse()
    
    // Must assemble before save
    a := visitors.Assemble{}
    err = a.Run(parsedRoot)
}
```

Sources: [pkg/utk/utk.go:34-44]()

## Assemble Visitor

```mermaid
graph TB
    subgraph "Assemble Visitor Execution"
        START["Assemble.Visit(f)"]
        CHILDREN["ApplyChildren(v)<br/>Assemble children first"]
        TYPE_SWITCH["Type Switch"]
        
        FV["FirmwareVolume<br/>Reassemble files"]
        FV_FILES["Insert files with alignment"]
        FV_PAD["Create pad files"]
        FV_RESIZE["Resize if needed"]
        FV_CHECKSUM["Recalculate FV checksum"]
        
        FILE["File<br/>Reassemble sections"]
        FILE_SECTIONS["Concatenate sections"]
        FILE_SIZE["Calculate size"]
        FILE_CHECKSUM["Calculate checksums"]
        
        SECTION["Section<br/>Reassemble encapsulated"]
        SECTION_DATA["Concatenate encapsulated"]
        SECTION_COMPRESS["Compress if GUID-defined"]
        SECTION_HEADER["Generate header"]
        
        FLASH["FlashImage<br/>Reassemble regions"]
        FLASH_SORT["Sort regions by offset"]
        FLASH_CHECK["Check for gaps/overlaps"]
    end
    
    START --> CHILDREN
    CHILDREN --> TYPE_SWITCH
    TYPE_SWITCH --> FV
    TYPE_SWITCH --> FILE
    TYPE_SWITCH --> SECTION
    TYPE_SWITCH --> FLASH
    
    FV --> FV_FILES
    FV_FILES --> FV_PAD
    FV_PAD --> FV_RESIZE
    FV_RESIZE --> FV_CHECKSUM
    
    FILE --> FILE_SECTIONS
    FILE_SECTIONS --> FILE_SIZE
    FILE_SIZE --> FILE_CHECKSUM
    
    SECTION --> SECTION_DATA
    SECTION_DATA --> SECTION_COMPRESS
    SECTION_COMPRESS --> SECTION_HEADER
    
    FLASH --> FLASH_SORT
    FLASH_SORT --> FLASH_CHECK
```

**Assemble Visitor Processing Flow**

The `Assemble` visitor reconstructs binary firmware by processing the tree bottom-up:

### Assembly Algorithm

**Core Principle**: Children are always assembled before their parents, ensuring correct size calculations and checksums.

### FirmwareVolume Assembly

The most complex assembly operation, handling file insertion with alignment and padding:

**Algorithm** ([pkg/visitors/assemble.go:56-178]()):

1. **Verify existing header** in buffer (`buf[:DataOffset]`)
2. **Insert files sequentially**:
   - Calculate aligned offset: `uefi.Align8(fileOffset)`
   - Apply file-specific alignment: `file.Header.Attributes.GetAlignment()`
   - Insert pad file if gap is too small for valid FFS file (< 8 bytes)
   - Call `fv.InsertFile(alignedOffset, fileBuf)`
3. **Handle FV resizing**:
   - Check if new size exceeds `fv.Length`
   - If `Resizable == true`, expand to next block boundary
   - If `Resizable == false`, return error
4. **Pad to length** with erase polarity bytes
5. **Update FFS version**: Switch to FFS3 if `useFFS3` flag set
6. **Recalculate header checksum**: Zero existing, calculate with `uefi.Checksum16()`, negate

Sources: [pkg/visitors/assemble.go:56-178]()

### File Assembly

**Algorithm** ([pkg/visitors/assemble.go:180-236]()):

1. **Check for sections**: If none, buffer is already complete
2. **Concatenate sections**:
   - Align each section to 4-byte boundary with 0x00 bytes
   - Append section buffer
3. **Calculate file size**: Header + section data length
4. **Set FFS3 flag** if size ≥ 16 MiB: `v.useFFS3 = true`
5. **Calculate checksums**:
   - Write temporary header to get header checksum
   - Negate header checksum: `fh.Checksum.Header -= f.ChecksumHeader()`
   - Calculate body checksum if attribute set: `fh.Checksum.File = 0 - Checksum8(fileData)`
6. **Write final header and data**

```
func (f *File) ChecksumAndAssemble(fileData []byte) error {
    // Write temp header
    binary.Write(header, binary.LittleEndian, fh)
    f.buf = header.Bytes()
    
    // Negate to make sum zero
    fh.Checksum.Header -= f.ChecksumHeader()
    
    // Body checksum
    if fh.Attributes.HasChecksum() {
        fh.Checksum.File = 0 - Checksum8(fileData)
    }
    
    // Write final
    binary.Write(header, binary.LittleEndian, fh)
    f.buf = append(header.Bytes(), fileData...)
}
```

Sources: [pkg/visitors/assemble.go:180-236](), [pkg/uefi/file.go:337-377]()

### Section Assembly

**Algorithm** ([pkg/visitors/assemble.go:238-332]()):

1. **Check for encapsulated sections**:
   - If none, handle special cases (UI, Version, DepEx sections)
   - If present, concatenate with 4-byte alignment
2. **Handle GUID-defined sections**:
   - Check if compression required: `GUIDEDSectionProcessingRequired` attribute
   - Get compressor: `compression.CompressorFromGUID(&ts.GUID)`
   - Compress data: `compressor.Encode(secData)`
3. **Generate section header**:
   - Calculate total size including type-specific header
   - Set extended size if ≥ 16 MiB
   - Write header with `f.GenSecHeader()`

**Special Section Types**:
- **UserInterface**: Convert UTF-8 name to UCS-2: `unicode.UTF8ToUCS2(f.Name)`
- **Version**: Serialize build number + UCS-2 version string
- **DepEx**: Serialize dependency expression opcodes and GUIDs

Sources: [pkg/visitors/assemble.go:238-332](), [pkg/uefi/section.go:301-344]()

### FlashImage Assembly

**Algorithm** ([pkg/visitors/assemble.go:432-495]()):

1. **Update FlashRegion pointers** in each region
2. **Sort regions** by base offset
3. **Validate layout**:
   - Check for gaps between regions
   - Check for overlapping regions
   - Check for gap at end of flash
4. **Concatenate**: IFD + sorted region buffers

Sources: [pkg/visitors/assemble.go:432-495]()

### FFS3 Support

The `Assemble` visitor automatically handles FFS3 (UEFI PI 1.6) for large files/sections:

**Mechanism** ([pkg/visitors/assemble.go:22-28]()):
- `useFFS3` flag set when file/section ExtendedSize ≥ 0xFFFFFF
- Enclosing FirmwareVolume switches FileSystemGUID from FFS2 to FFS3
- Flag reset after processing each FV

```
if v.useFFS3 && f.FileSystemGUID == *uefi.FFS2 {
    f.FileSystemGUID = *uefi.FFS3
    copy(fBuf[16:32], f.FileSystemGUID[:])
}
v.useFFS3 = false
```

Sources: [pkg/visitors/assemble.go:22-28](), [pkg/visitors/assemble.go:156-162]()

## Round-Trip Validation

```mermaid
graph LR
    subgraph "TestExtractAssembleExtract"
        ROM1["original.rom"]
        DIR1["dir1/<br/>extract #1"]
        TMP["tmp.rom<br/>assembled"]
        DIR2["dir2/<br/>extract #2"]
        COMPARE["Compare<br/>dir1 == dir2"]
    end
    
    ROM1 -->|"utk extract"| DIR1
    DIR1 -->|"utk save"| TMP
    TMP -->|"utk extract"| DIR2
    DIR1 --> COMPARE
    DIR2 --> COMPARE
```

**Round-Trip Validation Test**

The integration test validates the assembly/extraction cycle:

### Test Workflow

1. **Extract original ROM** to `dir1` ([integration/utk_test.go:70-73]())
2. **Assemble from dir1** and save to `tmp.rom` ([integration/utk_test.go:74-77]())
3. **Extract tmp.rom** to `dir2` ([integration/utk_test.go:78-81]())
4. **Compare dir1 and dir2** recursively ([integration/utk_test.go:94-129]())

### Why Not Bitwise Comparison?

The test compares extracted directories rather than binary ROM files because:

1. **Compression differences**: Assembly may use different compression algorithm parameters
2. **Padding variations**: Different alignment decisions may create different padding
3. **Logical equivalence**: Structure and data are identical even if binary representation differs

**Comparison excludes** the `Size` JSON field which varies due to compression ([integration/utk_test.go:50-54](), [integration/utk_test.go:117-122]())

Sources: [integration/utk_test.go:35-133]()

## Usage Examples

### Extract Firmware

```bash
# Extract to directory
utk firmware.rom extract output/

# Extract with force (overwrites existing)
utk firmware.rom extract --force output/
```

Creates:
- `output/summary.json` - Complete firmware tree
- `output/0x800000/fvh.bin` - Firmware volume header
- `output/0x800000/12345678-.../0/file.ffs` - Individual files
- etc.

### Assemble from Directory

```bash
# Assemble and save
utk output/ save modified.rom
```

Process:
1. `ParseDir` reads `output/summary.json` and binaries
2. `Assemble` reconstructs firmware tree bottom-up
3. `save` command writes final binary

### Modify Workflow

```bash
# Extract
utk original.rom extract work/

# Modify extracted files manually
# (edit binaries or JSON)

# Reassemble
utk work/ save modified.rom
```

Sources: [cmds/utk/utk.go:1-114](), [pkg/visitors/cli.go:1-94]()

## Key Data Structures

### Extract Visitor State

```
type Extract struct {
    BasePath string  // Root output directory
    DirPath  string  // Current relative path
    Index    *uint64 // Counter for unique IDs
}
```

### Assemble Visitor State

```
type Assemble struct {
    useFFS3 bool // Set when file/section ≥16MiB encountered
}
```

### ExtractPath Field

Every firmware node includes an `ExtractPath` field populated during extraction:

- **FirmwareVolume**: Path to `fvh.bin`
- **File**: Path to `.ffs` file (if no sections)
- **Section**: Path to `.sec` file (if no encapsulation)
- **NVar**: Path to `.bin` file

This field is serialized in `summary.json` and used by `ParseDir` to locate binaries.

Sources: [pkg/uefi/firmwarevolume.go:102](), [pkg/uefi/file.go:278](), [pkg/uefi/section.go:195]()

## Error Handling

### Assembly Errors

| Error | Cause | Location |
|-------|-------|----------|
| "out of space in firmware volume" | Files don't fit in non-resizable FV | [pkg/visitors/assemble.go:122-124]() |
| "gap between regions" | Region layout has holes | [pkg/visitors/assemble.go:483-485]() |
| "overlapping regions" | Region layout has overlaps | [pkg/visitors/assemble.go:477-481]() |
| "unknown guid defined section" | Cannot find compressor for GUID | [pkg/visitors/assemble.go:313-317]() |

### Extraction Errors

| Error | Cause | Location |
|-------|-------|----------|
| "existing directory not empty" | Directory exists without --force | [pkg/visitors/extract.go:63-65]() |

Sources: [pkg/visitors/assemble.go:1-502](), [pkg/visitors/extract.go:1-178]()

---

# Page: AMD Firmware System

# AMD Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/amd/manifest/bios_directory_table.go](pkg/amd/manifest/bios_directory_table.go)
- [pkg/amd/manifest/bios_directory_table_test.go](pkg/amd/manifest/bios_directory_table_test.go)
- [pkg/amd/manifest/checksum.go](pkg/amd/manifest/checksum.go)
- [pkg/amd/manifest/checksum_test.go](pkg/amd/manifest/checksum_test.go)
- [pkg/amd/manifest/embedded_firmware_structure.go](pkg/amd/manifest/embedded_firmware_structure.go)
- [pkg/amd/manifest/embedded_firmware_structure_test.go](pkg/amd/manifest/embedded_firmware_structure_test.go)
- [pkg/amd/manifest/firmware.go](pkg/amd/manifest/firmware.go)
- [pkg/amd/manifest/internal.go](pkg/amd/manifest/internal.go)
- [pkg/amd/manifest/psp_directory_table.go](pkg/amd/manifest/psp_directory_table.go)
- [pkg/amd/manifest/psp_directory_table_test.go](pkg/amd/manifest/psp_directory_table_test.go)
- [pkg/amd/manifest/psp_header.go](pkg/amd/manifest/psp_header.go)
- [pkg/amd/manifest/psp_header_test.go](pkg/amd/manifest/psp_header_test.go)
- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/common.go](pkg/amd/psb/common.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/entries_test.go](pkg/amd/psb/entries_test.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)

</details>



## Purpose and Scope

This page provides an overview of AMD-specific firmware components and structures within the fiano repository. AMD firmware for modern processors (Family 17h and 19h) contains multiple security-critical components including the Platform Security Processor (PSP), cryptographic key management, and configuration data. This document introduces the architectural organization and parsing infrastructure.

For detailed information on specific subsystems, see:
- **Platform Secure Boot (PSB) key management and signature validation**: [5.1](#5.1) and [5.2](#5.2)
- **Firmware manifest structures and directory tables**: [5.3](#5.3)
- **APCB configuration parsing**: [5.4](#5.4)

For UEFI firmware parsing, see [3](#3). For Intel-specific firmware, see [6](#6).

## Architecture Overview

AMD firmware consists of multiple hierarchical structures that reference firmware components stored in the flash image. The system centers around directory tables that point to various firmware entries.

**AMD Firmware Component Architecture**

```mermaid
graph TB
    subgraph "Entry Point"
        ParseAMDFirmware["ParseAMDFirmware()"]
        AMDFirmware["AMDFirmware"]
    end
    
    subgraph "Core Structures"
        PSPFirmware["PSPFirmware"]
        Firmware["Firmware interface"]
    end
    
    subgraph "Discovery"
        EFS["EmbeddedFirmwareStructure"]
    end
    
    subgraph "Directory Tables"
        PSPDir1["PSPDirectoryTable Level 1"]
        PSPDir2["PSPDirectoryTable Level 2"]
        BIOSDir1["BIOSDirectoryTable Level 1"]
        BIOSDir2["BIOSDirectoryTable Level 2"]
    end
    
    subgraph "Security Components"
        KeyDB["Key Database"]
        KeySet["KeySet"]
        PSBEntries["PSB-signed Entries"]
    end
    
    subgraph "Configuration"
        APCB["APCB Data"]
    end
    
    ParseAMDFirmware --> AMDFirmware
    AMDFirmware --> PSPFirmware
    AMDFirmware --> Firmware
    
    PSPFirmware --> EFS
    PSPFirmware --> PSPDir1
    PSPFirmware --> PSPDir2
    PSPFirmware --> BIOSDir1
    PSPFirmware --> BIOSDir2
    
    EFS --> PSPDir1
    EFS --> BIOSDir1
    PSPDir1 --> PSPDir2
    BIOSDir1 --> BIOSDir2
    
    PSPDir2 --> KeyDB
    KeyDB --> KeySet
    KeySet --> PSBEntries
    
    BIOSDir2 --> APCB
```

Sources: [pkg/amd/manifest/firmware.go:1-186](), [pkg/amd/psb/common.go:1-21]()

## Firmware Layout

AMD firmware images contain structures at predefined physical addresses. The `EmbeddedFirmwareStructure` serves as the discovery mechanism, providing pointers to PSP and BIOS directory tables.

**Physical Memory Layout**

```mermaid
graph TD
    subgraph "Flash Image Physical Addresses"
        EFS_Addrs["EmbeddedFirmwareStructure<br/>Searched at:<br/>0xFFFA0000<br/>0xFFF20000<br/>0xFFE20000<br/>0xFFC20000<br/>0xFF820000<br/>0xFF020000"]
        
        PSPDir1_Ptr["PSPDirectoryTablePointer<br/>Points to PSP Level 1"]
        
        BIOSDir_Ptrs["BIOS Directory Pointers<br/>Family 17h Models 00h-0Fh<br/>Family 17h Models 10h-1Fh<br/>Family 17h Models 30h-3Fh<br/>Family 17h Models 60h-6Fh"]
    end
    
    subgraph "Directory Tables"
        PSP1["PSP Directory Level 1<br/>Cookie: 0x50535024 '$PSP'"]
        PSP2["PSP Directory Level 2<br/>Cookie: 0x324C5024 '$PL2'"]
        BIOS1["BIOS Directory Level 1<br/>Cookie: 0x44484224 '$BHD'"]
        BIOS2["BIOS Directory Level 2<br/>Cookie: 0x324C4224 '$BL2'"]
    end
    
    EFS_Addrs --> PSPDir1_Ptr
    EFS_Addrs --> BIOSDir_Ptrs
    PSPDir1_Ptr --> PSP1
    BIOSDir_Ptrs --> BIOS1
    PSP1 --> PSP2
    BIOS1 --> BIOS2
```

The firmware search process scans known physical addresses for the `EmbeddedFirmwareStructureSignature` (`0x55aa55aa`). The `Firmware` interface provides `PhysAddrToOffset()` to convert physical addresses to image offsets.

**EmbeddedFirmwareStructure Fields**

| Field | Type | Purpose |
|-------|------|---------|
| `Signature` | uint32 | Magic value `0x55aa55aa` |
| `PSPDirectoryTablePointer` | uint32 | Offset to PSP Directory Level 1 |
| `BIOSDirectoryTableFamily17hModels*` | uint32 | Offsets to BIOS Directory for specific CPU models |

Sources: [pkg/amd/manifest/embedded_firmware_structure.go:1-77](), [pkg/amd/manifest/firmware.go:163-186]()

## Directory Tables

Directory tables enumerate firmware components with their types, sizes, and locations. Each table has a header with a cookie value, checksum, and entry count, followed by variable-length entry arrays.

**PSP Directory Structure**

```mermaid
graph LR
    subgraph "PSPDirectoryTable"
        Header["PSPDirectoryTableHeader<br/>PSPCookie: uint32<br/>Checksum: uint32<br/>TotalEntries: uint32<br/>AdditionalInfo: uint32"]
        
        Entries["Entries []PSPDirectoryTableEntry"]
    end
    
    subgraph "PSPDirectoryTableEntry"
        Type["Type: PSPDirectoryTableEntryType<br/>0x00: AMD Public Key<br/>0x0A: ABL Public Key<br/>0x40: Level 2 Pointer<br/>0x50: Key Database<br/>..."]
        Subprogram["Subprogram: uint8"]
        ROMId["ROMId: uint8"]
        Size["Size: uint32"]
        LocationOrValue["LocationOrValue: uint64"]
    end
    
    Header --> Entries
    Entries --> Type
    Entries --> Subprogram
    Entries --> ROMId
    Entries --> Size
    Entries --> LocationOrValue
```

**BIOS Directory Structure**

```mermaid
graph LR
    subgraph "BIOSDirectoryTable"
        BHeader["BIOSDirectoryTableHeader<br/>BIOSCookie: uint32<br/>Checksum: uint32<br/>TotalEntries: uint32"]
        
        BEntries["Entries []BIOSDirectoryTableEntry"]
    end
    
    subgraph "BIOSDirectoryTableEntry"
        BType["Type: BIOSDirectoryTableEntryType<br/>0x05: OEM Signing Key<br/>0x60: APCB Data<br/>0x62: RTM Volume<br/>0x70: Level 2 Pointer<br/>..."]
        BFlags["ResetImage, CopyImage,<br/>ReadOnly, Compressed: bool<br/>Instance: uint8"]
        BAddrs["SourceAddress: uint64<br/>DestinationAddress: uint64<br/>Size: uint32"]
    end
    
    BHeader --> BEntries
    BEntries --> BType
    BEntries --> BFlags
    BEntries --> BAddrs
```

Checksums use the Fletcher CRC32 algorithm implemented in `fletcherCRC32()`.

Sources: [pkg/amd/manifest/psp_directory_table.go:1-182](), [pkg/amd/manifest/bios_directory_table.go:1-231](), [pkg/amd/manifest/checksum.go:1-54]()

## Major Components

### Platform Secure Boot (PSB)

The PSB subsystem handles cryptographic key management and signature validation for firmware components. Keys are organized in a hierarchy and stored in multiple locations.

**Key Types and Storage**

| Key Type | Source | Validation |
|----------|--------|------------|
| AMD Root Key | PSP Directory Entry `0x00` | Self-signed (KeyID == CertifyingKeyID) |
| Token Keys | PSP/BIOS Directory entries | Signed by parent key in KeySet |
| Database Keys | PSP Directory Entry `0x50` | Database signed by AMD Root Key |
| OEM Key | BIOS Directory Entry `0x05` | Signed by AMD Root Key |
| ABL Key | PSP Directory Entry `0x0A` | Signed by AMD Root Key |

The `KeySet` structure maintains a mapping of `KeyID` to `Key` objects and categorizes keys by `KeyType` for lookup operations.

Sources: [pkg/amd/psb/keys.go:1-511](), [pkg/amd/psb/keyset.go:1-215]()

### Firmware Entries and Validation

PSP and BIOS directory entries point to signed firmware components. Each component has a PSP header containing signature metadata.

**PSPBinary Structure**

```mermaid
graph TD
    subgraph "PSPBinary Components"
        Header["PspHeader<br/>256 bytes"]
        SignedData["Signed Payload<br/>Variable size"]
        Signature["RSA-PSS Signature<br/>Size from signing key modulus"]
    end
    
    subgraph "PspHeader Key Fields"
        SizeSigned["SizeSigned: uint32<br/>Length of signed data"]
        SignatureParameters["SignatureParameters: Buf16B<br/>Signing KeyID"]
        CompressionOptions["CompressionOptions: uint32<br/>0 = uncompressed"]
    end
    
    Header --> SignedData
    SignedData --> Signature
    
    Header --> SizeSigned
    Header --> SignatureParameters
    Header --> CompressionOptions
```

The validation flow:
1. Extract entry using `ExtractPSPEntry()` or `ExtractBIOSEntry()`
2. Create `PSPBinary` with `newPSPBinary()`
3. Call `getSignedBlob()` which:
   - Extracts signing `KeyID` from header
   - Looks up key in `KeySet`
   - Validates signature using `NewSignedBlob()`
   - Returns `SignedBlob` on success

Sources: [pkg/amd/psb/psbbinary.go:1-180](), [pkg/amd/psb/signature.go:1-148](), [pkg/amd/psb/pspentries.go:249-299]()

## Parsing Flow

The main entry point for parsing AMD firmware is `ParseAMDFirmware()`, which constructs an `AMDFirmware` object.

**Parsing Sequence**

```mermaid
graph TD
    Start["ParseAMDFirmware(image []byte)"]
    
    CreateFW["Create FirmwareImage from bytes"]
    NewAMD["NewAMDFirmware(firmware)"]
    ParsePSP["parsePSPFirmware(firmware)"]
    
    FindEFS["FindEmbeddedFirmwareStructure()"]
    
    subgraph "Parse PSP Directories"
        ParsePSP1["ParsePSPDirectoryTable()<br/>from EFS pointer"]
        FindPSP2["Find Level 2 entry (0x40)<br/>in Level 1"]
        ParsePSP2["ParsePSPDirectoryTable()<br/>Level 2"]
    end
    
    subgraph "Parse BIOS Directories"
        ParseBIOS1["ParseBIOSDirectoryTable()<br/>from EFS pointers"]
        FindBIOS2["Find Level 2 entry (0x70)<br/>in Level 1"]
        ParseBIOS2["ParseBIOSDirectoryTable()<br/>Level 2"]
    end
    
    BuildPSPFW["Build PSPFirmware<br/>with all structures"]
    ReturnAMD["Return AMDFirmware"]
    
    Start --> CreateFW
    CreateFW --> NewAMD
    NewAMD --> ParsePSP
    ParsePSP --> FindEFS
    FindEFS --> ParsePSP1
    ParsePSP1 --> FindPSP2
    FindPSP2 --> ParsePSP2
    
    FindEFS --> ParseBIOS1
    ParseBIOS1 --> FindBIOS2
    FindBIOS2 --> ParseBIOS2
    
    ParsePSP2 --> BuildPSPFW
    ParseBIOS2 --> BuildPSPFW
    BuildPSPFW --> ReturnAMD
```

Sources: [pkg/amd/psb/common.go:13-20](), [pkg/amd/manifest/firmware.go:154-161](), [pkg/amd/manifest/firmware.go:59-151]()

## Core Data Structures

### AMDFirmware and PSPFirmware

The `AMDFirmware` struct wraps a `Firmware` interface and holds parsed PSP firmware metadata.

```
AMDFirmware
├── firmware: Firmware          // Generic firmware interface
└── pspFirmware: *PSPFirmware   // AMD-specific structures

PSPFirmware
├── EmbeddedFirmware: EmbeddedFirmwareStructure
├── EmbeddedFirmwareRange: bytes2.Range
├── PSPDirectoryLevel1: *PSPDirectoryTable
├── PSPDirectoryLevel1Range: bytes2.Range
├── PSPDirectoryLevel2: *PSPDirectoryTable
├── PSPDirectoryLevel2Range: bytes2.Range
├── BIOSDirectoryLevel1: *BIOSDirectoryTable
├── BIOSDirectoryLevel1Range: bytes2.Range
├── BIOSDirectoryLevel2: *BIOSDirectoryTable
└── BIOSDirectoryLevel2Range: bytes2.Range
```

The `Firmware` interface defines:
- `ImageBytes()` - returns raw firmware bytes
- `PhysAddrToOffset(physAddr uint64)` - converts physical address to offset
- `OffsetToPhysAddr(offset uint64)` - converts offset to physical address

The `FirmwareImage` type implements this interface with a simple 4GB-based mapping where the image is assumed to be mapped at `(4GB - imageSize)`.

Sources: [pkg/amd/manifest/firmware.go:14-55](), [pkg/amd/manifest/firmware.go:163-186]()

### Entry Extraction

Helper functions extract specific entries from directory tables:

**PSP Entry Extraction Functions**

| Function | Purpose |
|----------|---------|
| `GetPSPEntry()` | Get single entry by type, errors if multiple found |
| `GetPSPEntries()` | Get all entries of a given type |
| `ExtractPSPEntry()` | Extract raw bytes for an entry |
| `DumpPSPEntry()` | Write entry bytes to io.Writer |
| `PatchPSPEntry()` | Replace entry contents in firmware image |

**BIOS Entry Extraction Functions**

| Function | Purpose |
|----------|---------|
| `GetBIOSEntry()` | Get single entry by type and instance |
| `GetBIOSEntries()` | Get all entries of a given type |
| `ExtractBIOSEntry()` | Extract raw bytes for an entry |
| `DumpBIOSEntry()` | Write entry bytes to io.Writer |
| `PatchBIOSEntry()` | Replace entry contents in firmware image |

The `DirectoryType` enum identifies which directory to operate on:
- `PSPDirectoryLevel1`
- `PSPDirectoryLevel2`
- `BIOSDirectoryLevel1`
- `BIOSDirectoryLevel2`

Sources: [pkg/amd/psb/entries.go:1-409](), [pkg/amd/psb/pspentries.go:1-300](), [pkg/amd/psb/biosentries.go:1-286]()

## Error Handling

The PSB subsystem defines specialized error types for different failure conditions:

**Error Types**

| Error Type | Purpose | Key Fields |
|------------|---------|------------|
| `ErrNotFound` | Item not present in firmware | `item: FirmwareItem` |
| `ErrInvalidFormat` | Parsing failure | `item: FirmwareItem`, `err: error` |
| `SignatureCheckError` | Signature validation failed | `signingKey: *Key`, `signedElement: FirmwareItem` |
| `UnknownSigningKeyError` | KeyID not in KeySet | `keyID: KeyID`, `signedElement: FirmwareItem` |

The `FirmwareItem` interface can be:
- `DirectoryType` - references a directory table
- `PSPDirectoryEntryItem` - specific PSP entry (level, type)
- `BIOSDirectoryEntryItem` - specific BIOS entry (level, type, instance)

This provides context about which firmware component caused an error.

Sources: [pkg/amd/psb/errors.go:1-195]()

## Usage Examples

### Parsing Firmware

```go
// Load firmware image
image := []byte{...} // firmware bytes

// Parse AMD structures
amdFw, err := ParseAMDFirmware(image)
if err != nil {
    return err
}

// Access directory tables
pspDir1 := amdFw.PSPFirmware().PSPDirectoryLevel1
biosDir2 := amdFw.PSPFirmware().BIOSDirectoryLevel2
```

### Extracting Keys

```go
// Get all keys from firmware (Level 2 directories)
keySet, err := GetKeys(amdFw, 2)
if err != nil {
    return err
}

// Get specific key by ID
keyID := KeyID{0x94, 0xc3, 0x8e, ...}
key := keySet.GetKey(keyID)

// Get keys by type
oemKeySet, err := keySet.KeysetFromType(OEMKey)
```

### Validating Signatures

```go
// Validate specific PSP entries
validationResults, err := ValidatePSPEntries(
    amdFw, 
    keySet, 
    PSPDirectoryLevel2, 
    []uint32{0x12, 0x39}, // SMU firmware, SEV code
)

for _, result := range validationResults {
    if result.Error() != nil {
        fmt.Printf("Validation failed: %v\n", result)
    } else {
        fmt.Printf("Valid signature by key: %s\n", 
            result.SigningKey().data.KeyID.Hex())
    }
}
```

### Extracting Entry Data

```go
// Extract key database from PSP Directory Level 2
keyDB, err := ExtractPSPEntry(amdFw, 2, KeyDatabaseEntry)

// Extract APCB data from BIOS Directory Level 2, instance 0
apcb, err := ExtractBIOSEntry(amdFw, 2, APCBDataEntry, 0)
```

Sources: [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/pspentries.go:249-271](), [pkg/amd/psb/entries.go:281-312]()

## Entry Type Reference

### Common PSP Directory Entry Types

| Type | Name | Description |
|------|------|-------------|
| 0x00 | AMD_PUBLIC_KEY | AMD root public key |
| 0x0A | ABL_PUBLIC_KEY | ABL signing key |
| 0x12 | SMU_OFF_CHIP_FIRMWARE | SMU firmware image |
| 0x24 | SEC_POLICY_BINARY | Security policy |
| 0x39 | SEV_CODE | SEV firmware code |
| 0x40 | PSP_DIRECTORY_LEVEL_2 | Pointer to Level 2 directory |
| 0x50 | SPI_ROM_PUBLIC_KEYS | Key database |

### Common BIOS Directory Entry Types

| Type | Name | Description |
|------|------|-------------|
| 0x05 | BIOS_PUBLIC_KEY | OEM signing key |
| 0x07 | BIOS_RTM_SIGNATURE | RTM volume signature |
| 0x60 | AGESA_PSP_CUSTOMIZATION_BLOCK | APCB data |
| 0x62 | BIOS_BINARY | RTM volume |
| 0x66 | MICROCODE_PATCH | CPU microcode |
| 0x70 | BIOS_DIRECTORY_TABLE_LEVEL_2 | Pointer to Level 2 directory |

Sources: [pkg/amd/psb/pspentries.go:18-189](), [pkg/amd/psb/biosentries.go:18-67]()

---

# Page: AMD Platform Security Processor (PSB)

# AMD Platform Security Processor (PSB)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/amd/manifest/firmware.go](pkg/amd/manifest/firmware.go)
- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/common.go](pkg/amd/psb/common.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/entries_test.go](pkg/amd/psb/entries_test.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)

</details>



## Purpose and Scope

This document covers the AMD Platform Security Processor (PSB) firmware structure, key management system, and cryptographic signature validation implementation in fiano. PSB is AMD's platform secure boot system for Family 17h and 19h processors that provides hierarchical key management and RSA-PSS signature verification for firmware components.

For information about AMD firmware manifests and directory structures, see [AMD Firmware Manifests](#5.3). For detailed signature verification algorithms, see [Cryptographic Verification](#8.1). For APCB configuration data, see [AMD APCB Configuration](#5.4).

## Overview

The PSB subsystem implements a hierarchical trust model where an AMD root key signs a key database containing signing keys for various firmware components. Each firmware component is signed and validated against its corresponding key. The implementation is based on the AMD Platform Security Processor BIOS Architecture Design Guide (Publication #55758, Revision 1.11).

Key characteristics:
- RSA-PSS signature scheme (2048-bit and 4096-bit keys)
- Hierarchical key management with root of trust
- Per-component signature validation
- Support for OEM and AMD signing keys
- Platform binding and security feature vectors

Sources: [pkg/amd/psb/keys.go:1-23](), [pkg/amd/psb/signature.go:1-14]()

## Key Management System

### Key Types and Trust Hierarchy

The PSB system defines four key types organized in a trust hierarchy:

```mermaid
graph TB
    AMD_ROOT["AMDRootKey<br/>KeyID: certifying = key<br/>Self-signed root"]
    
    TOKEN_KEYS["Token Keys<br/>Signed by AMD root"]
    DB_KEYS["Key Database<br/>Signed as collection"]
    
    OEM_KEY["OEMKey<br/>Entry 0x05 BIOS Dir<br/>Signs BIOS/RTM"]
    ABL_KEY["ABLKey<br/>Entry 0x0A PSP Dir<br/>Signs ABL firmware"]
    
    SMU_KEY["KeyDatabaseKey<br/>Signs SMU firmware"]
    PSP_KEY["KeyDatabaseKey<br/>Signs PSP components"]
    SEV_KEY["KeyDatabaseKey<br/>Signs SEV code"]
    
    AMD_ROOT -->|"Signs signature of"| DB_KEYS
    AMD_ROOT -->|"Signs"| TOKEN_KEYS
    
    TOKEN_KEYS --> OEM_KEY
    TOKEN_KEYS --> ABL_KEY
    
    DB_KEYS --> SMU_KEY
    DB_KEYS --> PSP_KEY
    DB_KEYS --> SEV_KEY
    
    OEM_KEY -.->|"Validates"| BIOS_RTM["BIOS RTM Volume<br/>Entry 0x62"]
    ABL_KEY -.->|"Validates"| ABL_FW["ABL Firmware"]
    SMU_KEY -.->|"Validates"| SMU_FW["SMU Off-Chip<br/>Entries 0x08, 0x12"]
    PSP_KEY -.->|"Validates"| PSP_FW["PSP Components"]
    SEV_KEY -.->|"Validates"| SEV_CODE["SEV Code<br/>Entry 0x39"]
```

Sources: [pkg/amd/psb/keyset.go:17-29](), [pkg/amd/psb/keys.go:465-510]()

### Key Structure and Identification

Each key is identified by a `KeyID` (16-byte hash) and contains the following structure:

| Field | Type | Size | Description |
|-------|------|------|-------------|
| `VersionID` | uint32 | 4 | Key format version (typically 0x01) |
| `KeyID` | [16]byte | 16 | Unique key identifier hash |
| `CertifyingKeyID` | [16]byte | 16 | ID of key that signed this key |
| `KeyUsageFlag` | uint32 | 4 | Authorized signing operations |
| `Reserved` | [16]byte | 16 | Platform binding or feature flags |
| `ExponentSize` | uint32 | 4 | RSA exponent size in bits |
| `ModulusSize` | uint32 | 4 | RSA modulus size in bits (2048/4096) |
| `Exponent` | []byte | Variable | RSA public exponent (little-endian) |
| `Modulus` | []byte | Variable | RSA public modulus (little-endian) |

The `Key` structure is defined in `KeyData` and exposed through getter methods:

```
type Key struct {
    data KeyData
}
```

Sources: [pkg/amd/psb/keys.go:80-96](), [pkg/amd/psb/keys.go:25-38]()

### Key Usage Flags

The `KeyUsageFlag` field determines what firmware components a key is authorized to sign:

| Flag Value | Constant | Authorized to Sign |
|------------|----------|-------------------|
| 0x0 | `SignAMDBootloaderPSPSMU` | AMD PSP Boot Loader, PSP FW, SMU FW |
| 0x1 | `SignBIOS` | BIOS firmware |
| 0x2 | `SignAMDOEMPSP` | PSP FW (AMD and OEM developed) |
| 0x8 | `PSBSignBIOS` | BIOS for platform secure boot |

For `PSBSignBIOS` keys, the `Reserved` field contains:
- **Platform Binding Info**: Vendor ID, Key Revision ID, Platform Model ID
- **Security Feature Vector**: Flags for disabling anti-rollback, AMD key use, debug unlock

Sources: [pkg/amd/psb/keys.go:57-78](), [pkg/amd/psb/keys.go:98-158]()

### Key Creation and Format Detection

Three key creation functions handle different binary formats:

**1. NewRootKey** - Self-signed AMD root key:
```mermaid
graph LR
    BUFFER["Buffer<br/>(raw key bytes)"]
    PARSE["newTokenOrRootKey()<br/>Parse common fields"]
    VALIDATE["Check KeyID ==<br/>CertifyingKeyID"]
    ROOT["Root Key<br/>(trusted)"]
    
    BUFFER --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> ROOT
```

**2. NewTokenKey** - Signed token keys (OEM, ABL):
```mermaid
graph LR
    BUFFER["Buffer<br/>(signed token)"]
    PARSE["newTokenOrRootKey()<br/>64B header + exp + mod"]
    EXTRACT["Extract signature<br/>(modulus-sized)"]
    VALIDATE["NewSignedBlob()<br/>Validate signature"]
    TOKEN["Token Key<br/>(validated)"]
    
    BUFFER --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE --> TOKEN
```

**3. NewKeyFromDatabase** - Database keys:
```mermaid
graph LR
    BUFFER["Buffer<br/>(database entry)"]
    READ_SIZE["Read dataSize field"]
    READ_FIELDS["Read version, usage,<br/>exponent, keyID, keySize"]
    READ_MOD["Read modulus"]
    DB_KEY["Database Key<br/>(no signature)"]
    
    BUFFER --> READ_SIZE
    READ_SIZE --> READ_FIELDS
    READ_FIELDS --> READ_MOD
    READ_MOD --> DB_KEY
```

Key differences:
- **Token format**: VersionID + KeyID + CertifyingKeyID + KeyUsageFlag + Reserved + sizes + Exponent + Modulus + Signature
- **Database format**: dataSize + version + KeyUsageFlag + publicExponent[4] + KeyID + keySize + reserved[44] + modulus

Sources: [pkg/amd/psb/keys.go:266-278](), [pkg/amd/psb/keys.go:280-325](), [pkg/amd/psb/keys.go:327-397](), [pkg/amd/psb/keys.go:160-189]()

### KeySet Management

The `KeySet` structure provides a registry for all known keys:

```mermaid
graph TB
    subgraph "KeySet Internal Structure"
        KS["KeySet struct"]
        DB["db: map[KeyID]*Key<br/>Fast lookup by KeyID"]
        TYPE["keyType: map[KeyType][]KeyID<br/>Filter by key type"]
    end
    
    KS --> DB
    KS --> TYPE
    
    subgraph "Operations"
        ADD["AddKey(key, keyType)<br/>Register new key"]
        GET["GetKey(keyID)<br/>Lookup by ID"]
        ALL["AllKeyIDs()<br/>List all keys"]
        FILTER["KeysetFromType(keyType)<br/>Filter by type"]
    end
    
    DB --> GET
    DB --> ALL
    TYPE --> FILTER
```

The `GetKeys` function orchestrates key extraction from firmware:

1. Extract AMD root key from PSP Directory Level 1, entry 0x00
2. Create `KeySet` and add root key as `AMDRootKey`
3. Extract key database from PSP Directory, entry 0x50
4. Validate database signature using root key
5. Parse all keys from database, add as `KeyDatabaseKey`
6. Extract ABL key from PSP Directory, entry 0x0A, validate and add as `ABLKey`
7. Extract OEM key from BIOS Directory, entry 0x05 (if present), validate and add as `OEMKey`

Sources: [pkg/amd/psb/keyset.go:31-68](), [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/keyset.go:164-214]()

## Signature Validation System

### RSA-PSS Implementation

PSB uses RSA-PSS (Probabilistic Signature Scheme) with hash algorithm selection based on key size:

| Key Size | Hash Algorithm | Reference |
|----------|----------------|-----------|
| 2048-bit (256 bytes) | SHA-256 | `crypto.SHA256` |
| 4096-bit (512 bytes) | SHA-384 | `crypto.SHA384` |

```mermaid
graph TB
    SIGNED_DATA["Signed Data<br/>(firmware binary)"]
    SIGNATURE["Signature Bytes<br/>(reversed byte order)"]
    KEY["Signing Key<br/>(RSA public key)"]
    
    SIGNED_DATA --> HASH["Compute Hash<br/>SHA-256 or SHA-384"]
    
    KEY --> SIZE["Determine key size"]
    SIZE -->|"2048-bit"| ALG256["Use SHA-256"]
    SIZE -->|"4096-bit"| ALG384["Use SHA-384"]
    
    HASH --> DIGEST["Hash Digest"]
    SIGNATURE --> SIG_BYTES["Signature Bytes"]
    ALG256 --> VERIFY["rsa.VerifyPSS()"]
    ALG384 --> VERIFY
    
    DIGEST --> VERIFY
    SIG_BYTES --> VERIFY
    KEY --> VERIFY
    
    VERIFY -->|"Success"| BLOB["SignedBlob"]
    VERIFY -->|"Failure"| ERR["SignatureCheckError"]
```

Sources: [pkg/amd/psb/signature.go:32-67]()

### SignedBlob Structure

A `SignedBlob` represents data whose signature has been successfully validated:

```
type SignedBlob struct {
    signature  *Signature  // Validated signature metadata
    signedData []byte      // The signed content
}
```

The `NewSignedBlob` function performs signature verification:

1. Extract RSA public key from `Key` structure
2. Determine hash algorithm from key size (2048→SHA256, 4096→SHA384)
3. Compute hash digest of signed data
4. Call `rsa.VerifyPSS(rsaKey, hashAlg, digest, signature, nil)`
5. On success: return `SignedBlob` with signature metadata
6. On failure: return `SignatureCheckError` with signing key and error

Sources: [pkg/amd/psb/signature.go:16-30](), [pkg/amd/psb/signature.go:32-67]()

### Multi-Key Validation

For components that may be signed by multiple keys, `NewMultiKeySignedBlob` attempts validation with each key:

```mermaid
graph TB
    START["NewMultiKeySignedBlob<br/>(signature, signedData, keySet)"]
    GET["allKeyIDs = keySet.AllKeyIDs()"]
    LOOP{"For each<br/>keyID"}
    TRY["Try NewSignedBlob<br/>(signature, signedData, key)"]
    CHECK{"Validation<br/>success?"}
    RETURN_OK["Return SignedBlob, key, nil"]
    NEXT["Continue to next key"]
    RETURN_ERR["Return nil, nil, error<br/>'cannot validate with any key'"]
    
    START --> GET
    GET --> LOOP
    LOOP -->|"Next key"| TRY
    TRY --> CHECK
    CHECK -->|"Yes"| RETURN_OK
    CHECK -->|"No"| NEXT
    NEXT --> LOOP
    LOOP -->|"No more keys"| RETURN_ERR
```

Sources: [pkg/amd/psb/signature.go:69-86]()

### Signature Validation Result

The `SignatureValidationResult` structure encapsulates validation outcomes:

| Field | Type | Description |
|-------|------|-------------|
| `signingKey` | *Key | Key used for validation (nil if unknown) |
| `signedElement` | string | Description of validated element |
| `err` | error | Error if validation failed, nil if successful |

Possible error types:
- `SignatureCheckError`: Signature verification failed with known key
- `UnknownSigningKeyError`: Required signing key not found in KeySet
- Other errors: Binary parsing failures, boundary violations

Sources: [pkg/amd/psb/signature.go:113-148]()

## PSP Binary Format

### Header Structure

Every PSP firmware component begins with a 256-byte (0x100) `PspHeader`:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0x00 | `Nonce` | [16]byte | Random nonce for encryption |
| 0x10 | `HeaderVersion` | uint32 | Header format version (0x31535024 = "$PS1") |
| 0x14 | `SizeSigned` | uint32 | Size of signed data (excluding header) |
| 0x18 | `EncryptionOptions` | uint32 | Encryption flags |
| 0x1C | `IKEKType` | uint8 | Key encryption type |
| 0x20 | `EncryptionParameters` | [16]byte | Encryption metadata |
| 0x30 | `SignatureOption` | uint32 | Signature type |
| 0x34 | `SignatureAlgorithmID` | uint32 | Algorithm identifier (0x01 = RSA, 0x02 = RSA-PSS) |
| 0x38 | **`SignatureParameters`** | [16]byte | **Contains signing KeyID** |
| 0x48 | `CompressionOptions` | uint32 | Compression flags (0x0 = none, 0x1 = zlib) |
| 0x4C | `SecurityPatchLevel` | uint32 | Security version number |
| 0x50 | `UncompressedImageSize` | uint32 | Original payload size |
| 0x54 | `CompressedImageSize` | uint32 | Compressed payload size |
| 0x58 | `CompressionParameters` | [8]byte | Compression metadata |
| ... | Additional fields | ... | Image version, load address, etc. |

The `SignatureParameters` field at offset 0x38 is critical—it contains the `KeyID` of the signing key.

Sources: [pkg/amd/psb/psbbinary.go:19-60](), [pkg/amd/psb/psbbinary.go:63-75]()

### Binary Layout

```mermaid
graph TB
    subgraph "PSP Binary Components"
        H["PSP Header<br/>256 bytes (0x100)<br/>Contains signing KeyID"]
        
        P["Payload<br/>(firmware code/data)"]
        
        PAD["Padding<br/>(if compressed)<br/>Align to 16 bytes"]
        
        SIG["RSA Signature<br/>(ModulusSize / 8 bytes)<br/>512 bytes for 4096-bit"]
    end
    
    H --> P
    P --> PAD
    PAD --> SIG
    
    subgraph "Signed Region"
        SIGNED["Signed Data =<br/>Header + Payload (+ Padding)"]
    end
    
    H -.-> SIGNED
    P -.-> SIGNED
    PAD -.-> SIGNED
    
    subgraph "Validation Process"
        SIGNED --> HASH["Compute Hash"]
        SIG --> VERIFY["Verify against<br/>signing key"]
        HASH --> VERIFY
    end
```

For **uncompressed binaries**:
- Signed data length = `SizeSigned` + 0x100 (header size)
- Signature position = `SizeImage` - (ModulusSize / 8)

For **compressed binaries**:
- Signed data length = (`CompressedImageSize` + 15) & ~15 + 0x100 (16-byte aligned)
- Signature position = signed data end

Sources: [pkg/amd/psb/psbbinary.go:13-14](), [pkg/amd/psb/psbbinary.go:120-136]()

### Extracting and Validating PSP Binaries

The `PSPBinary.getSignedBlob` method performs complete signature extraction and validation:

```mermaid
sequenceDiagram
    participant Caller
    participant getSignedBlob
    participant KeySet
    participant NewSignedBlob
    
    Caller->>getSignedBlob: getSignedBlob(keyDB)
    
    getSignedBlob->>getSignedBlob: Extract KeyID from<br/>header.SignatureParameters[0x38]
    
    getSignedBlob->>KeySet: GetKey(signingKeyID)
    KeySet-->>getSignedBlob: signingKey or nil
    
    alt Key not found
        getSignedBlob-->>Caller: UnknownSigningKeyError
    end
    
    getSignedBlob->>getSignedBlob: Calculate signature position<br/>based on key size and compression
    
    getSignedBlob->>getSignedBlob: Extract signature bytes<br/>(at end of binary)
    
    getSignedBlob->>getSignedBlob: Extract signed data<br/>(header + payload)
    
    getSignedBlob->>NewSignedBlob: NewSignedBlob(signature,<br/>signedData, signingKey)
    
    NewSignedBlob->>NewSignedBlob: Compute hash<br/>(SHA-256/384)
    
    NewSignedBlob->>NewSignedBlob: rsa.VerifyPSS()
    
    alt Verification succeeds
        NewSignedBlob-->>getSignedBlob: SignedBlob
        getSignedBlob-->>Caller: SignedBlob
    else Verification fails
        NewSignedBlob-->>getSignedBlob: SignatureCheckError
        getSignedBlob-->>Caller: SignatureCheckError
    end
```

Critical implementation details:
1. Signing KeyID is read from `header.SignatureParameters` field at offset 0x38
2. Key must exist in provided `KeySet` or `UnknownSigningKeyError` is returned
3. Signature size equals key modulus size (256 bytes for 2048-bit, 512 bytes for 4096-bit)
4. Signed data includes the 256-byte header
5. Signature bytes are stored in little-endian format (reversed in `NewSignedBlob`)

Sources: [pkg/amd/psb/psbbinary.go:94-159](), [pkg/amd/psb/psbbinary.go:162-179]()

## Directory Structure and Entry Management

### Directory Hierarchy

PSB firmware organizes components in four directory tables:

```mermaid
graph TB
    EFS["EmbeddedFirmwareStructure<br/>Discovery pointer structure"]
    
    PSP_L1["PSPDirectoryLevel1<br/>PSPCookie: 0x50535024"]
    PSP_L2["PSPDirectoryLevel2<br/>Referenced from L1"]
    
    BIOS_L1["BIOSDirectoryLevel1<br/>BIOSCookie: 0x44484224"]
    BIOS_L2["BIOSDirectoryLevel2<br/>Referenced from L1"]
    
    EFS -->|"PSPDirectoryTablePointer"| PSP_L1
    PSP_L1 -->|"Entry 0x40:<br/>PSPDirectoryTableLevel2Entry"| PSP_L2
    
    EFS -->|"BIOSDirectoryTable*Pointer"| BIOS_L1
    BIOS_L1 -->|"Entry 0x70:<br/>BIOSDirectoryTableLevel2Entry"| BIOS_L2
    
    subgraph "DirectoryType Enum"
        DT1["PSPDirectoryLevel1 (0)"]
        DT2["PSPDirectoryLevel2 (1)"]
        DT3["BIOSDirectoryLevel1 (2)"]
        DT4["BIOSDirectoryLevel2 (3)"]
    end
```

Sources: [pkg/amd/psb/entries.go:17-46](), [pkg/amd/manifest/firmware.go:20-55]()

### PSP Directory Entries

Key entry types in PSP directories (defined in `pkg/amd/psb/pspentries.go`):

| Entry Type | Hex | Constant | Description |
|------------|-----|----------|-------------|
| 0x00 | `AMDPublicKeyEntry` | AMD Public Key | AMD root signing key (Level 1 only) |
| 0x03 | `PSPRecoveryBootloader` | PSP Recovery | Recovery mode bootloader |
| 0x08 | `SMUOffChipFirmwareEntry` | SMU Firmware | SMU off-chip firmware image |
| 0x0A | `ABLPublicKey` | ABL Key | ABL signing key (signed token) |
| 0x12 | `SMUOffChipFirmware2Entry` | SMU Firmware 2 | Alternate SMU firmware |
| 0x13 | `UnlockDebugImageEntry` | Debug Unlock | Secure debug unlock image |
| 0x24 | `SecurityPolicyBinaryEntry` | Security Policy | Security policy configuration |
| 0x2A | `MP5FirmwareEntry` | MP5 Firmware | MP5 processor firmware |
| 0x30 | `AGESABinary0Entry` | AGESA Binary | AGESA initialization code |
| 0x39 | `SEVCodeEntry` | SEV Code | SEV secure processor code |
| 0x42 | `DXIOPHYSRAMFirmwareEntry` | DXIO PHY | DXIO PHY SRAM firmware |
| 0x47 | `DRTMTAEntry` | DRTM TA | DRTM trusted application |
| 0x50 | `KeyDatabaseEntry` | Key Database | Signed collection of keys |

Each entry includes `Type`, `Subprogram`, `ROMId`, `Size`, and `LocationOrValue` fields.

Sources: [pkg/amd/psb/pspentries.go:18-66](), [pkg/amd/psb/pspentries.go:80-191]()

### BIOS Directory Entries

Key entry types in BIOS directories (defined in `pkg/amd/psb/biosentries.go`):

| Entry Type | Hex | Constant | Description |
|------------|-----|----------|-------------|
| 0x05 | `OEMSigningKeyEntry` | OEM Key | OEM BIOS signing key (signed token) |
| 0x07 | `BIOSRTMSignatureEntry` | RTM Signature | Signature of RTM volume + BIOS directory |
| 0x62 | `BIOSRTMVolumeEntry` | RTM Volume | Root of Trust Measurement volume |

BIOS entries include additional fields: `RegionType`, `ResetImage`, `CopyImage`, `ReadOnly`, `Compressed`, `Instance`, `Subprogram`, `RomID`, `Size`, `SourceAddress`, `DestinationAddress`.

Sources: [pkg/amd/psb/biosentries.go:18-67]()

### Entry Extraction Functions

The entry management API provides structured access to directory entries:

```mermaid
graph TB
    subgraph "High-Level Functions"
        GET_PSP["GetPSPEntry(pspFirmware, level, entryID)<br/>Returns single entry or error"]
        GET_BIOS["GetBIOSEntry(pspFirmware, level, entryID, instance)<br/>Returns single entry or error"]
        GET_PSPS["GetPSPEntries(pspFirmware, level, entryID)<br/>Returns all matching entries"]
        GET_BIOSS["GetBIOSEntries(pspFirmware, level, entryID)<br/>Returns all matching entries (sorted)"]
    end
    
    subgraph "Extraction Functions"
        EXTRACT_PSP["ExtractPSPEntry(amdFw, level, entryID)<br/>Returns raw bytes"]
        EXTRACT_BIOS["ExtractBIOSEntry(amdFw, level, entryID, instance)<br/>Returns raw bytes"]
    end
    
    subgraph "Low-Level Access"
        GET_RANGE["GetRangeBytes(image, offset, length)<br/>Extract from firmware image"]
    end
    
    GET_PSP --> EXTRACT_PSP
    GET_BIOS --> EXTRACT_BIOS
    GET_PSPS --> EXTRACT_PSP
    GET_BIOSS --> EXTRACT_BIOS
    
    EXTRACT_PSP --> GET_RANGE
    EXTRACT_BIOS --> GET_RANGE
```

Example usage:
```
// Extract OEM signing key
keyBytes, err := ExtractBIOSEntry(amdFw, 2, OEMSigningKeyEntry, 0)

// Extract SMU firmware
smuBytes, err := ExtractPSPEntry(amdFw, 2, SMUOffChipFirmware2Entry)
```

Sources: [pkg/amd/psb/entries.go:123-189](), [pkg/amd/psb/entries.go:191-241](), [pkg/amd/psb/entries.go:281-312]()

### Entry Validation Functions

Validation functions verify signatures of directory entries:

**ValidatePSPEntry**: Validates a single PSP entry at a specific offset/length:
```mermaid
sequenceDiagram
    participant User
    participant ValidatePSPEntry
    participant newPSPBinary
    participant getSignedBlob
    
    User->>ValidatePSPEntry: ValidatePSPEntry(amdFw, keyDB, offset, length)
    ValidatePSPEntry->>ValidatePSPEntry: data = GetRangeBytes(image, offset, length)
    ValidatePSPEntry->>newPSPBinary: newPSPBinary(data)
    newPSPBinary-->>ValidatePSPEntry: PSPBinary
    ValidatePSPEntry->>getSignedBlob: binary.getSignedBlob(keyDB)
    getSignedBlob-->>ValidatePSPEntry: SignedBlob or error
    ValidatePSPEntry-->>User: SignatureValidationResult
```

**ValidatePSPEntries**: Validates multiple entries by type:
```
results, err := ValidatePSPEntries(amdFw, keyDB, PSPDirectoryLevel2, []uint32{0x12, 0x2A})
for _, result := range results {
    fmt.Println(result.String())  // Shows validation status
}
```

Sources: [pkg/amd/psb/pspentries.go:273-299](), [pkg/amd/psb/pspentries.go:249-271]()

### Entry Modification Functions

The PSB package supports patching directory entries:

```mermaid
graph TB
    USER["User calls PatchPSPEntry/<br/>PatchBIOSEntry"]
    GET["GetPSPEntry/GetBIOSEntry<br/>Lookup entry metadata"]
    READ["Read modified entry<br/>from io.Reader"]
    CHECK["Check size matches<br/>original entry"]
    WRITE1["Write firmware[0:start]"]
    WRITE2["Write modified entry"]
    WRITE3["Write firmware[end:]"]
    
    USER --> GET
    GET --> READ
    READ --> CHECK
    CHECK --> WRITE1
    WRITE1 --> WRITE2
    WRITE2 --> WRITE3
```

Functions: `PatchPSPEntry`, `PatchBIOSEntry`, `DumpPSPEntry`, `DumpBIOSEntry`

Note: Firmware image bytes are read-only memory-mapped by default. The patch functions write to an `io.Writer` rather than modifying in-place to avoid segmentation faults.

Sources: [pkg/amd/psb/entries.go:332-408]()

## PSB-Specific Features

### Platform Binding Information

For keys with `KeyUsageFlag == PSBSignBIOS` (0x8), the `Reserved` field encodes platform binding data:

| Byte | Bits | Field | Description |
|------|------|-------|-------------|
| 0 | [7:0] | `VendorID` | Vendor identifier (e.g., 0x8D for specific vendor) |
| 1 | [2:0] | `KeyRevisionID` | Key revision number for anti-rollback |
| 1 | [7:3] | `PlatformModelID` | Platform model identifier |

Extraction function:
```go
info, err := GetPlatformBindingInfo(key)
// Returns: PlatformBindingInfo{VendorID, KeyRevisionID, PlatformModelID}
```

Sources: [pkg/amd/psb/keys.go:98-127]()

### Security Feature Vector

The `Reserved` field also encodes security features for PSBSignBIOS keys:

| Byte | Bit | Feature | Description |
|------|-----|---------|-------------|
| 3 | 0 | `DisableBIOSKeyAntiRollback` | Disable BIOS key anti-rollback protection |
| 3 | 1 | `DisableAMDBIOSKeyUse` | Disable use of AMD BIOS key |
| 3 | 2 | `DisableSecureDebugUnlock` | Disable secure debug unlock feature |

Extraction function:
```go
features, err := GetSecurityFeatureVector(key)
// Returns: SecurityFeatureVector{bool, bool, bool}
```

Sources: [pkg/amd/psb/keys.go:129-158]()

### RTM Volume Validation

The RTM (Root of Trust Measurement) volume validation is unique—it signs the **concatenation** of multiple components:

**For BIOS Directory Level 1:**
1. RTM Volume (entry 0x62)
2. BIOS Directory Level 1 header and entries

**For BIOS Directory Level 2:**
1. RTM Volume (entry 0x62)
2. BIOS Directory Level 1 header and entries
3. BIOS Directory Level 2 header and entries

```mermaid
graph LR
    RTM["RTM Volume<br/>Entry 0x62"]
    BIOS_L1["BIOS Dir L1<br/>Header + Entries"]
    BIOS_L2["BIOS Dir L2<br/>Header + Entries"]
    
    CONCAT["Concatenated Data"]
    SIG["RTM Signature<br/>Entry 0x07"]
    OEM_KEY["OEM Key<br/>PSBSignBIOS"]
    
    RTM --> CONCAT
    BIOS_L1 --> CONCAT
    BIOS_L2 --> CONCAT
    
    CONCAT --> VERIFY["Verify Signature"]
    SIG --> VERIFY
    OEM_KEY --> VERIFY
    
    VERIFY --> RESULT["SignatureValidationResult"]
```

The `ValidateRTM` function handles this complex validation:
1. Extract RTM volume from BIOS directory
2. Extract BIOS directory tables as raw bytes
3. Concatenate: RTM + BIOSDir1 (+ BIOSDir2 for level 2)
4. Extract RTM signature
5. Validate concatenated data against OEM key

Sources: [pkg/amd/psb/biosentries.go:159-228]()

### PSB Enablement Detection

PSB is considered enabled if an OEM signing key exists:

```go
func IsPSBEnabled(amdFw *amd_manifest.AMDFirmware) (bool, error)
```

Check order:
1. Look for OEM signing key (entry 0x05) in BIOS Directory Level 2
2. If not found, check BIOS Directory Level 1
3. If found: PSB is enabled
4. If `ErrNotFound`: PSB is disabled
5. Other errors: return error

Sources: [pkg/amd/psb/biosentries.go:264-285]()

## Error Handling and Diagnostics

### Error Type Hierarchy

```mermaid
graph TB
    subgraph "Signature Validation Errors"
        SIG_ERR["SignatureCheckError<br/>Signature verification failed"]
        UNKNOWN_KEY["UnknownSigningKeyError<br/>Signing key not in KeySet"]
    end
    
    subgraph "Firmware Structure Errors"
        NOT_FOUND["ErrNotFound<br/>Entry or key not found"]
        INVALID_FMT["ErrInvalidFormat<br/>Binary parsing failed"]
    end
    
    subgraph "Error Context"
        ITEM["FirmwareItem<br/>- DirectoryType<br/>- PSPDirectoryEntryItem<br/>- BIOSDirectoryEntryItem"]
    end
    
    SIG_ERR -->|"Contains"| KEY["signingKey *Key"]
    SIG_ERR -->|"Contains"| ITEM
    SIG_ERR -->|"Wraps"| ERR1["err error"]
    
    UNKNOWN_KEY -->|"Contains"| KEYID["keyID KeyID"]
    UNKNOWN_KEY -->|"Contains"| ITEM
    
    NOT_FOUND -->|"Contains"| ITEM
    
    INVALID_FMT -->|"Contains"| ITEM
    INVALID_FMT -->|"Wraps"| ERR2["err error"]
```

Sources: [pkg/amd/psb/errors.go:14-195]()

### SignatureCheckError

Indicates that signature verification failed with a known key:

| Field | Type | Description |
|-------|------|-------------|
| `signingKey` | *Key | The key used for verification attempt |
| `signedElement` | FirmwareItem | Context (e.g., "PSP entry 0x3000-0x4000") |
| `err` | error | Underlying error from `rsa.VerifyPSS` |

Example error message:
```
signature of element 'entry 0x12 (SMU_OFF_CHIP_FIRMWARE) of psp directory level 2' 
does not validate against signing key 6e97eee086bd4b41b58201ce9fe30873: 
crypto/rsa: verification error
```

Sources: [pkg/amd/psb/errors.go:14-36]()

### UnknownSigningKeyError

Indicates that the required signing key (specified in `SignatureParameters`) is not present in the `KeySet`:

| Field | Type | Description |
|-------|------|-------------|
| `keyID` | KeyID | The missing key's identifier |
| `signedElement` | FirmwareItem | Context of what was being validated |

This typically occurs when:
1. Key database is incomplete
2. `SignatureParameters` field is corrupted
3. Firmware uses a newer key not in the database

Sources: [pkg/amd/psb/errors.go:43-60]()

### ErrNotFound and ErrInvalidFormat

**ErrNotFound**: Firmware item does not exist (e.g., PSB disabled, entry missing)
- Contains: `item FirmwareItem`
- Example: "entry '0x5' (BIOS_PUBLIC_KEY) instance 0 of bios directory level 2 is not found"

**ErrInvalidFormat**: Binary parsing failed due to:
- Size mismatches (e.g., `ModulusSize` not divisible by 8)
- Boundary violations (offset exceeds image size)
- Invalid magic values or checksums
- Contains: `item FirmwareItem`, `err error` (wrapped)

Sources: [pkg/amd/psb/errors.go:106-155]()

### FirmwareItem Context Types

Errors can be associated with specific firmware locations:

```mermaid
graph TB
    ITEM["FirmwareItem interface"]
    
    DIR["DirectoryType<br/>PSPDirectoryLevel1<br/>PSPDirectoryLevel2<br/>BIOSDirectoryLevel1<br/>BIOSDirectoryLevel2"]
    
    PSP_ENTRY["PSPDirectoryEntryItem<br/>Level: uint8<br/>Entry: PSPDirectoryTableEntryType"]
    
    BIOS_ENTRY["BIOSDirectoryEntryItem<br/>Level: uint8<br/>Entry: BIOSDirectoryTableEntryType<br/>Instance: uint8"]
    
    ITEM --> DIR
    ITEM --> PSP_ENTRY
    ITEM --> BIOS_ENTRY
```

Helper functions: `newDirectoryItem`, `newPSPDirectoryEntryItem`, `newBIOSDirectoryEntryItem`, `addFirmwareItemToError`

Sources: [pkg/amd/psb/errors.go:62-104](), [pkg/amd/psb/errors.go:157-194]()

## Implementation Architecture

### Module Organization

```mermaid
graph TB
    subgraph "Key Management [keys.go, keyset.go]"
        KEYS["Key, KeyData, KeyID<br/>NewRootKey()<br/>NewTokenKey()<br/>NewKeyFromDatabase()"]
        KEYSET["KeySet<br/>AddKey()<br/>GetKey()<br/>GetKeys()"]
    end
    
    subgraph "Signature System [signature.go]"
        SIG["SignedBlob, Signature<br/>NewSignedBlob()<br/>NewMultiKeySignedBlob()"]
    end
    
    subgraph "Binary Parsing [psbbinary.go]"
        BINARY["PSPBinary, PspHeader<br/>newPSPBinary()<br/>getSignedBlob()"]
    end
    
    subgraph "Entry Management [entries.go, pspentries.go, biosentries.go]"
        ENTRIES["DirectoryType<br/>ExtractPSPEntry()<br/>ExtractBIOSEntry()<br/>PatchPSPEntry()"]
        PSP_ENT["ValidatePSPEntry()<br/>ValidatePSPEntries()<br/>OutputPSPEntries()"]
        BIOS_ENT["ValidateRTM()<br/>IsPSBEnabled()<br/>GetPSBSignBIOSKey()"]
    end
    
    subgraph "Error Handling [errors.go]"
        ERRORS["SignatureCheckError<br/>UnknownSigningKeyError<br/>ErrNotFound<br/>ErrInvalidFormat"]
    end
    
    subgraph "Utilities [util.go, common.go]"
        UTIL["reverse()<br/>checkBoundaries()<br/>ParseAMDFirmware()"]
    end
    
    subgraph "External Dependencies"
        AMD_MAN["pkg/amd/manifest<br/>AMDFirmware<br/>PSPFirmware<br/>DirectoryTables"]
        CRYPTO["crypto/rsa<br/>rsa.VerifyPSS<br/>crypto/sha256/sha512"]
    end
    
    KEYS --> KEYSET
    KEYSET --> PSP_ENT
    KEYSET --> BIOS_ENT
    
    KEYS --> SIG
    SIG --> BINARY
    BINARY --> PSP_ENT
    BINARY --> BIOS_ENT
    
    ENTRIES --> PSP_ENT
    ENTRIES --> BIOS_ENT
    
    SIG --> CRYPTO
    BINARY --> UTIL
    ENTRIES --> AMD_MAN
    PSP_ENT --> ERRORS
    BIOS_ENT --> ERRORS
    KEYS --> ERRORS
```

Sources: All files in [pkg/amd/psb/]()

### Complete Validation Workflow

End-to-end firmware validation process:

```mermaid
graph TB
    START["Firmware Image<br/>(16MB binary)"]
    
    PARSE["ParseAMDFirmware(image)<br/>Parse directory structures"]
    AMD_FW["AMDFirmware object"]
    
    GET_KEYS["GetKeys(amdFw, level)<br/>Extract all keys"]
    
    subgraph "Key Extraction Steps"
        ROOT["1. Extract AMD root key<br/>PSP L1 entry 0x00"]
        VALIDATE_DB["2. Extract + validate<br/>key database entry 0x50"]
        ABL["3. Extract + validate<br/>ABL key entry 0x0A"]
        OEM["4. Extract + validate<br/>OEM key entry 0x05"]
    end
    
    KEYSET["KeySet<br/>(all known keys)"]
    
    VALIDATE["ValidatePSPEntries()<br/>Validate firmware components"]
    
    subgraph "Component Validation"
        V1["Validate SMU firmware 0x12"]
        V2["Validate MP5 firmware 0x2A"]
        V3["Validate SEV code 0x39"]
        V4["Validate RTM volume"]
    end
    
    RESULTS["SignatureValidationResult[]<br/>Validation outcomes"]
    
    START --> PARSE
    PARSE --> AMD_FW
    AMD_FW --> GET_KEYS
    
    GET_KEYS --> ROOT
    ROOT --> VALIDATE_DB
    VALIDATE_DB --> ABL
    ABL --> OEM
    OEM --> KEYSET
    
    KEYSET --> VALIDATE
    
    VALIDATE --> V1
    VALIDATE --> V2
    VALIDATE --> V3
    VALIDATE --> V4
    
    V1 --> RESULTS
    V2 --> RESULTS
    V3 --> RESULTS
    V4 --> RESULTS
```

Sources: [pkg/amd/psb/common.go:13-20](), [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/pspentries.go:249-271]()

## Testing Infrastructure

The PSB package includes comprehensive test coverage:

### Test Files and Coverage

| Test File | Focus Area | Key Tests |
|-----------|------------|-----------|
| [keys_test.go]() | Key parsing and KeySet | Root key fields, OEM key validation, key database parsing |
| [psbbinary_test.go]() | Binary validation | PSP header parsing, signature validation, corruption detection |
| [entries_test.go]() | Directory operations | DirectoryType enum, string conversions |

### Test Fixtures

Compressed test firmware image (`firmwareImageCompressed`):
- 16 MiB firmware with key sections extracted
- Includes: EFS, directories (PSP L1/L2, BIOS L1/L2), key entries, firmware components
- Compressed with zstd for storage efficiency

Extracted components:
- `smuOffChipFirmware`: SMU off-chip firmware binary (544 bytes)
- `keyDB`: Key database binary
- `amdRootKey`: AMD root key binary
- `oemSigningKey`: OEM signing key binary

Sources: [pkg/amd/psb/keys_test.go:18-41](), [pkg/amd/psb/psbbinary_test.go:23-34](), [pkg/amd/psb/pspbinary_artifacts_test.go]()

### Key Test Scenarios

**Positive validation**:
```
TestPSBBinaryPSPDirectoryLevel2EntryValidation
- Extract SMU firmware from test image
- Build KeySet from firmware
- Validate signature
- Assert: validation succeeds, signing key matches expected KeyID
```

**Negative validation (corrupted signature)**:
```
TestPSBBinaryPSPDirectoryLevel2EntryWrongSignature
- Corrupt first byte of SMU firmware
- Attempt validation
- Assert: SignatureCheckError returned
```

**Negative validation (unknown key)**:
```
TestPSBBinaryPSPDirectoryLevel2EntryWrongKeys
- Modify SignatureParameters field (offset 0x38) in firmware
- Attempt validation
- Assert: UnknownSigningKeyError returned
```

Sources: [pkg/amd/psb/psbbinary_test.go:99-214]()

---

# Page: Key Management and Signature Validation

# Key Management and Signature Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/types.go](pkg/amd/psb/types.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)

</details>



## Purpose and Scope

This document describes the key management and cryptographic signature validation system for AMD Platform Security Processor (PSP) firmware. The system implements a hierarchical trust model using RSA-PSS signatures to validate firmware components including PSP directory entries, BIOS directory entries, and the RTM (Root of Trust for Measurement) volume.

For information about the overall AMD PSB firmware structure and directory tables, see [AMD Platform Security Processor (PSB)](#5.1). For details on AMD firmware manifests and directory parsing, see [AMD Firmware Manifests](#5.3).

## Key Types and Hierarchy

The AMD PSP firmware implements a three-tier key hierarchy to establish a chain of trust from the AMD root key down to individual firmware component signing keys.

### Key Type Definitions

The system defines three distinct key creation paths:

**Root Keys** are self-signed keys that serve as the trust anchor. The AMD root key is extracted from the firmware and must be validated against a known-good reference (typically a hash burned into the CPU).

**Token Keys** are signed by another key (typically the root key) and contain a signature that must be validated during extraction. Token keys include the OEM signing key and ABL (AMD Bootloader) public key.

**Database Keys** are stored in the key database entry and signed by the AMD root key at the database level rather than individually. These keys sign various PSP firmware components.

Sources: [pkg/amd/psb/keys.go:160-189]()

### Key Hierarchy Diagram

```mermaid
graph TB
    subgraph "Trust Anchor"
        AMDRoot["AMD Root Key<br/>(Self-signed, 0x00 entry)"]
    end
    
    subgraph "Token Keys - Signed by Root"
        OEMKey["OEM Signing Key<br/>(0x05 BIOS entry)<br/>KeyUsageFlag: PSBSignBIOS"]
        ABLKey["ABL Public Key<br/>(0x0A PSP entry)<br/>Signs AMD Bootloader"]
    end
    
    subgraph "Database Keys - In Key Database (0x50)"
        KeyDB["Key Database Entry<br/>(Signed by AMD Root)"]
        SMUKey["SMU Firmware Key<br/>Signs 0x08, 0x12, 0x2A"]
        SEVKey["SEV Code Key<br/>Signs 0x39"]
        SecurityKey["Security Policy Key<br/>Signs 0x24"]
        DXIOKey["DXIO PHY Key<br/>Signs 0x42"]
        DRTMKey["DRTM TA Key<br/>Signs 0x47"]
    end
    
    subgraph "Signed Firmware Components"
        RTMVOL["RTM Volume<br/>(0x62 BIOS entry)"]
        PSPEntries["PSP Directory Entries<br/>(Multiple types)"]
        BIOSEntries["BIOS Directory Entries<br/>(Multiple types)"]
    end
    
    AMDRoot -->|"Signs"| KeyDB
    AMDRoot -->|"Certifies"| OEMKey
    AMDRoot -->|"Certifies"| ABLKey
    
    KeyDB -->|"Contains"| SMUKey
    KeyDB -->|"Contains"| SEVKey
    KeyDB -->|"Contains"| SecurityKey
    KeyDB -->|"Contains"| DXIOKey
    KeyDB -->|"Contains"| DRTMKey
    
    OEMKey -->|"Signs"| RTMVOL
    SMUKey -->|"Signs"| PSPEntries
    SEVKey -->|"Signs"| PSPEntries
    ABLKey -->|"Signs"| BIOSEntries
```

Sources: [pkg/amd/psb/keys.go:25-78](), [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/keyset.go:17-29]()

### Key Data Structure

All keys are represented by the `Key` structure which wraps a `KeyData` binary format:

| Field | Type | Description |
|-------|------|-------------|
| `VersionID` | `uint32` | Key version identifier |
| `KeyID` | `KeyID` (16 bytes) | Unique identifier for this key |
| `CertifyingKeyID` | `Buf16B` | ID of the key that signed this key |
| `KeyUsageFlag` | `KeyUsageFlag` | Defines what this key is authorized to sign |
| `Reserved` | `Buf16B` | Reserved area (contains platform binding for PSB keys) |
| `ExponentSize` | `uint32` | Size of RSA exponent in bits |
| `ModulusSize` | `uint32` | Size of RSA modulus in bits |
| `Exponent` | `[]byte` | RSA public exponent (little-endian) |
| `Modulus` | `[]byte` | RSA public modulus (little-endian) |

Sources: [pkg/amd/psb/keys.go:80-96]()

### Key Usage Flags

The `KeyUsageFlag` field determines what each key is authorized to sign:

| Flag Value | Constant | Purpose |
|------------|----------|---------|
| 0x0 | `SignAMDBootloaderPSPSMU` | AMD PSP Boot Loader, PSP FW, and SMU FW |
| 0x1 | `SignBIOS` | BIOS components (legacy) |
| 0x2 | `SignAMDOEMPSP` | PSP FW (both AMD and OEM developed) |
| 0x8 | `PSBSignBIOS` | BIOS for Platform Secure Boot |

Sources: [pkg/amd/psb/keys.go:57-78]()

### Platform Binding Information

For keys with `KeyUsageFlag == PSBSignBIOS`, the `Reserved` field contains platform-specific binding information:

| Bytes | Field | Description |
|-------|-------|-------------|
| 0 | `VendorID` | OEM vendor identifier |
| 1[0:3] | `KeyRevisionID` | Key revision (anti-rollback) |
| 1[4:7] | `PlatformModelID` | Platform model identifier |
| 3 | Security Features | Bit flags for security options |

The security feature vector includes:
- Bit 0: `DisableBIOSKeyAntiRollback`
- Bit 1: `DisableAMDBIOSKeyUse`
- Bit 2: `DisableSecureDebugUnlock`

Sources: [pkg/amd/psb/keys.go:98-158]()

## Key Extraction and Parsing

### Key Creation Functions

The system provides three distinct key creation functions corresponding to the three key types:

**NewRootKey**: Creates a root key from a binary buffer. Validates that `KeyID == CertifyingKeyID` (self-signed).

**NewTokenKey**: Creates a token key from a signed token blob. Extracts the key data and validates the signature using the certifying key from the provided `KeySet`.

**NewKeyFromDatabase**: Creates a key from a key database entry. Uses a different binary format with a prepended `dataSize` field.

Sources: [pkg/amd/psb/keys.go:229-277](), [pkg/amd/psb/keys.go:280-325](), [pkg/amd/psb/keys.go:327-397]()

### Key Extraction Flow

```mermaid
flowchart TD
    FW["Firmware Image"]
    
    FW -->|"Extract 0x00"| RootEntry["AMD Root Key Entry<br/>(PSP Directory Level 1)"]
    FW -->|"Extract 0x50"| KeyDBEntry["Key Database Entry<br/>(PSP Directory Level 2)"]
    FW -->|"Extract 0x0A"| ABLEntry["ABL Public Key Entry<br/>(PSP Directory Level 2)"]
    FW -->|"Extract 0x05"| OEMEntry["OEM Signing Key Entry<br/>(BIOS Directory Level 2)"]
    
    RootEntry -->|"NewRootKey()"| RootKey["AMD Root Key<br/>(Trusted Anchor)"]
    
    RootKey --> KeySet["KeySet<br/>(In-memory key storage)"]
    
    KeyDBEntry -->|"Validate signature<br/>using Root Key"| ValidatedKDB["Validated Key Database"]
    ValidatedKDB -->|"parseKeyDatabase()<br/>NewKeyFromDatabase()"| DBKeys["Database Keys<br/>(7 keys)"]
    
    ABLEntry -->|"NewTokenKey()<br/>Validate with Root"| ABLKey["ABL Public Key"]
    OEMEntry -->|"NewTokenKey()<br/>Validate with Root"| OEMKey["OEM Signing Key"]
    
    DBKeys --> KeySet
    ABLKey --> KeySet
    OEMKey --> KeySet
    
    KeySet --> Validation["Entry Validation<br/>ValidatePSPEntry()<br/>ValidateRTM()"]
```

Sources: [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/keyset.go:140-214]()

### GetKeys Function

The `GetKeys()` function is the primary entry point for extracting all keys from firmware:

1. Extracts AMD root key from PSP Directory Level 1 (entry 0x00)
2. Adds root key to KeySet as trusted anchor
3. Extracts and validates key database (entry 0x50) using root key
4. Parses all database keys using `parseKeyDatabase()`
5. Extracts and validates ABL public key (entry 0x0A) as token key
6. Extracts and validates OEM signing key (entry 0x05) as token key (if PSB enabled)
7. Returns populated KeySet with all discovered keys

Sources: [pkg/amd/psb/keys.go:465-510]()

## KeySet Management

### KeySet Structure

The `KeySet` provides a container for all keys known to the system with efficient lookup by `KeyID`:

```go
type KeySet struct {
    db      map[KeyID]*Key        // Primary lookup by KeyID
    keyType map[KeyType][]KeyID   // Secondary index by key type
}
```

**Key Methods:**

| Method | Purpose |
|--------|---------|
| `NewKeySet()` | Creates an empty KeySet |
| `AddKey(k *Key, keyType KeyType)` | Adds a key with its type classification |
| `GetKey(id KeyID)` | Retrieves a key by its KeyID |
| `AllKeyIDs()` | Returns all KeyIDs in the set |
| `KeysetFromType(keyType KeyType)` | Creates a subset containing only keys of a specific type |

Sources: [pkg/amd/psb/keyset.go:31-105]()

### Key Type Classification

Keys are classified into four types for organizational purposes:

| KeyType | Usage |
|---------|-------|
| `AMDRootKey` | The AMD root public key (trust anchor) |
| `OEMKey` | OEM signing keys for BIOS/RTM |
| `ABLKey` | ABL (AMD Bootloader) signing key |
| `KeyDatabaseKey` | Keys extracted from the key database |

Sources: [pkg/amd/psb/keyset.go:17-29]()

### Key Database Parsing

The key database has the following binary format:

**Header (80 bytes):**
- `DataSize` (4 bytes): Total size of database including header
- `Version` (4 bytes): Database version
- `Cookie` (4 bytes): Magic value for identification
- `Reserved` (36 bytes): Reserved area
- `CustomerDefined` (32 bytes): Customer-specific data

**Entries (variable):**
Each entry contains:
- `dataSize` (4 bytes): Size of this entry
- Key data in database format (different from token format)

The `parseKeyDatabase()` function iterates through entries calling `NewKeyFromDatabase()` for each key until the buffer is exhausted.

Sources: [pkg/amd/psb/keyset.go:107-162]()

## Signature Validation

### RSA-PSS Signature Verification

The system uses RSA-PSS (Probabilistic Signature Scheme) for all signature validation:

**Supported Key Sizes:**
- **4096-bit RSA keys**: Use SHA384 hash algorithm
- **2048-bit RSA keys**: Use SHA256 hash algorithm

**Signature Format:**
All signatures are stored in **little-endian** byte order and must be reversed before verification.

Sources: [pkg/amd/psb/signature.go:32-67]()

### SignedBlob Structure

The `SignedBlob` structure represents data that has been successfully validated:

```go
type SignedBlob struct {
    signature  *Signature    // The validated signature
    signedData []byte        // The data that was signed
}
```

**Creation:**
`NewSignedBlob(signature []byte, signedData []byte, signingKey *Key)` validates the signature and returns a `SignedBlob` only if validation succeeds.

Sources: [pkg/amd/psb/signature.go:16-67]()

### Multi-Key Validation

For cases where multiple potential signing keys exist, `NewMultiKeySignedBlob()` attempts validation with each key in the KeySet until one succeeds:

```mermaid
flowchart TD
    Start["NewMultiKeySignedBlob<br/>(signature, data, keySet)"]
    Start --> GetIDs["Get all KeyIDs<br/>from KeySet"]
    GetIDs --> Loop["For each KeyID"]
    
    Loop --> GetKey["Get Key<br/>from KeySet"]
    GetKey --> TryValidate["NewSignedBlob<br/>(signature, data, key)"]
    
    TryValidate -->|"Success"| Return["Return<br/>(blob, key, nil)"]
    TryValidate -->|"Fail"| NextKey["Try next key"]
    
    NextKey --> Loop
    Loop -->|"No more keys"| Error["Return error:<br/>Cannot validate with<br/>any available key"]
```

Sources: [pkg/amd/psb/signature.go:69-86]()

### Signature Validation Result

The `SignatureValidationResult` structure captures the outcome of validation:

| Field | Type | Description |
|-------|------|-------------|
| `signingKey` | `*Key` | The key that signed the element (nil if unknown) |
| `signedElement` | `string` | Description of what was signed |
| `err` | `error` | Validation error if any |

The `String()` method formats results as:
```
Signed element: PSP entry 0x123400-0x125678
Signing key ID: 0x6e97eee086bd4b41b58201ce9fe30873
Signature: OK
```

Sources: [pkg/amd/psb/signature.go:113-147]()

## PSP Binary Structure and Validation

### PSP Binary Format

PSP firmware components use a standardized binary format with a 256-byte (0x100) header:

**PSPHeaderData Structure:**

| Offset | Field | Size | Description |
|--------|-------|------|-------------|
| 0x00 | `Nonce` | 16 | Random nonce |
| 0x10 | `HeaderVersion` | 4 | Header format version |
| 0x14 | `SizeSigned` | 4 | Size of signed data (excluding signature) |
| 0x18 | `EncryptionOptions` | 4 | Encryption flags |
| 0x1C | `IKEKType` | 1 | Key encryption key type |
| 0x20 | `EncryptionParameters` | 16 | Encryption parameters |
| 0x30 | `SignatureOption` | 4 | Signature options |
| 0x34 | `SignatureAlgorithmID` | 4 | Algorithm identifier |
| 0x38 | `SignatureParameters` | 16 | **Contains signing KeyID** |
| 0x48 | `CompressionOptions` | 4 | Compression flags |
| ... | ... | ... | (Additional fields) |

The `SignatureParameters` field at offset 0x38 contains the **KeyID** of the signing key, which is critical for looking up the correct key in the KeySet.

Sources: [pkg/amd/psb/psbbinary.go:19-60]()

### Signed Blob Extraction

The `getSignedBlob()` method extracts and validates a PSP binary:

```mermaid
flowchart TD
    Start["getSignedBlob(keyDB)"]
    
    Start --> ExtractKeyID["Extract KeyID from<br/>SignatureParameters<br/>(offset 0x38)"]
    ExtractKeyID --> LookupKey["keyDB.GetKey(keyID)"]
    
    LookupKey -->|"Not found"| UnknownKey["Return<br/>UnknownSigningKeyError"]
    LookupKey -->|"Found"| GetSigSize["signingKey.SignatureSize()"]
    
    GetSigSize --> CalcOffsets["Calculate offsets:<br/>signedDataEnd = 0 + SizeSigned + 0x100<br/>signatureStart = SizeImage - sigSize<br/>signatureEnd = SizeImage"]
    
    CalcOffsets --> CheckCompress{"CompressionOptions<br/>!= 0?"}
    
    CheckCompress -->|"Yes"| UseCompressed["Use CompressedImageSize<br/>(aligned to 16 bytes)"]
    CheckCompress -->|"No"| UseSigned["Use SizeSigned<br/>from header"]
    
    UseCompressed --> Extract
    UseSigned --> Extract["Extract:<br/>signature = raw[sigStart:sigEnd]<br/>signedData = raw[0:signedDataEnd]"]
    
    Extract --> Validate["NewSignedBlob<br/>(signature, signedData, key)"]
    
    Validate -->|"Success"| Return["Return<br/>SignedBlob"]
    Validate -->|"Fail"| SigError["Return<br/>SignatureCheckError"]
```

**Key Points:**
- The signature is stored at the **end** of the image
- Signed data includes the header and payload but **excludes** the signature
- Compressed images use `CompressedImageSize` aligned to 16 bytes
- Uncompressed images use `SizeSigned` from the header

Sources: [pkg/amd/psb/psbbinary.go:94-160]()

### PSP Binary Validation Example

For a typical PSP entry validation:

1. Extract raw bytes from firmware at entry's `LocationOrValue` offset
2. Create `PSPBinary` using `newPSPBinary(data)`
3. Call `binary.getSignedBlob(keySet)` to validate
4. On success, returns `SignedBlob` containing validated data
5. On failure, returns `SignatureCheckError` with details

Sources: [pkg/amd/psb/pspentries.go:273-299]()

## Entry Validation

### PSP Entry Validation

The `ValidatePSPEntry()` function validates a single PSP directory entry:

**Process:**
1. Extract raw bytes from firmware using entry's offset and length
2. Create PSP binary structure from raw data
3. Call `binary.getSignedBlob(keySet)` to validate signature
4. Return `SignatureValidationResult` with outcome

**Function Signature:**
```go
func ValidatePSPEntry(
    amdFw *amd_manifest.AMDFirmware,
    keyDB KeySet,
    offset, length uint64
) (SignatureValidationResult, error)
```

Sources: [pkg/amd/psb/pspentries.go:273-299]()

### Batch PSP Entry Validation

The `ValidatePSPEntries()` function validates multiple entries of the same type:

**Process:**
1. Get all entries of specified type from directory
2. For each entry, call `ValidatePSPEntry()`
3. Collect all results into slice
4. Return slice of `SignatureValidationResult`

**Example Usage:**
```go
// Validate all SMU off-chip firmware entries (type 0x12)
results, err := ValidatePSPEntries(
    amdFw,
    keyDB,
    PSPDirectoryLevel2,
    []uint32{0x12}
)
```

Sources: [pkg/amd/psb/pspentries.go:249-271]()

### RTM Volume Validation

The RTM (Root of Trust for Measurement) volume has special validation requirements:

**Signed Data Composition:**
- RTM Volume content (entry 0x62)
- **Plus** BIOS Directory Table Level 1 (if validating Level 2)
- **Plus** BIOS Directory Table Level 2

**Validation Process:**

```mermaid
flowchart TD
    Start["ValidateRTM(amdFw, biosLevel)"]
    
    Start --> ExtractVol["Extract RTM Volume<br/>(BIOS entry 0x62)"]
    Start --> ExtractSig["Extract RTM Signature<br/>(BIOS entry 0x07)"]
    Start --> GetKey["GetPSBSignBIOSKey()<br/>Get OEM key with<br/>KeyUsageFlag == PSBSignBIOS"]
    
    ExtractVol --> CheckLevel{"biosLevel<br/>== 2?"}
    
    CheckLevel -->|"Yes"| AppendL1["Append BIOS Dir Level 1<br/>bytes to RTM Volume"]
    CheckLevel -->|"No"| AppendL2
    
    AppendL1 --> AppendL2["Append BIOS Dir Level 2<br/>bytes to RTM Volume"]
    
    AppendL2 --> Combine["Combined signed data:<br/>RTM + Dir1 + Dir2<br/>(or RTM + Dir2)"]
    
    GetKey --> Validate
    ExtractSig --> Validate["NewSignedBlob<br/>(reverse(signature),<br/>combinedData,<br/>oemKey)"]
    Combine --> Validate
    
    Validate -->|"Success"| Success["Return result with<br/>signingKey = oemKey<br/>err = nil"]
    Validate -->|"Fail"| Fail["Return result with<br/>signingKey = oemKey<br/>err = validation error"]
```

**Key Points:**
- RTM signature signs **multiple concatenated regions**, not just the RTM volume
- Level 2 validation includes Level 1 directory in signed data
- Signature is stored in **reverse** byte order and must be reversed
- Only OEM keys with `PSBSignBIOS` usage flag can sign RTM

Sources: [pkg/amd/psb/biosentries.go:159-228]()

### PSB Enablement Check

Before attempting RTM validation, check if PSB is enabled:

```go
func IsPSBEnabled(amdFw *amd_manifest.AMDFirmware) (bool, error)
```

PSB is enabled if the OEM signing key entry (0x05) exists in either BIOS Directory Level 1 or Level 2.

Sources: [pkg/amd/psb/biosentries.go:264-285]()

## Error Handling

### Error Types

The signature validation system defines specialized error types:

**SignatureCheckError**: Indicates signature validation failed

| Field | Type | Description |
|-------|------|-------------|
| `signingKey` | `*Key` | The key used for validation attempt |
| `signedElement` | `FirmwareItem` | Optional reference to the firmware item |
| `err` | `error` | Underlying validation error |

**UnknownSigningKeyError**: The required signing key was not found in KeySet

| Field | Type | Description |
|-------|------|-------------|
| `keyID` | `KeyID` | The KeyID that was not found |
| `signedElement` | `FirmwareItem` | Optional reference to the firmware item |

**ErrNotFound**: The requested firmware item does not exist

**ErrInvalidFormat**: The firmware item has invalid format or structure

Sources: [pkg/amd/psb/errors.go:14-194]()

### Error Context Propagation

The `addFirmwareItemToError()` function enriches errors with context about which firmware item failed:

```go
func addFirmwareItemToError(err error, item FirmwareItem) error
```

This allows error messages like:
```
signature of element entry '0x12' (SMU_OFF_CHIP_FIRMWARE) of psp directory level 2
does not validate against signing key 0x6e97eee086bd4b41b58201ce9fe30873:
crypto/rsa: verification error
```

Sources: [pkg/amd/psb/errors.go:157-194]()

### Firmware Item Types

Errors can reference different firmware item types:

| Type | Description |
|------|-------------|
| `DirectoryType` | PSP or BIOS directory (Level 1 or 2) |
| `PSPDirectoryEntryItem` | Specific PSP entry (level + entry type) |
| `BIOSDirectoryEntryItem` | Specific BIOS entry (level + entry type + instance) |

Sources: [pkg/amd/psb/errors.go:62-104]()

## Complete Validation Workflow

### End-to-End Validation Example

```mermaid
sequenceDiagram
    participant App as Application
    participant Parse as ParseAMDFirmware
    participant GetKeys as GetKeys()
    participant KeySet as KeySet
    participant Validate as ValidatePSPEntries()
    participant Binary as PSPBinary
    participant Sig as NewSignedBlob()
    
    App->>Parse: firmware bytes
    Parse-->>App: AMDFirmware object
    
    App->>GetKeys: AMDFirmware, level
    GetKeys->>Parse: Extract AMD Root (0x00)
    Parse-->>GetKeys: root key bytes
    GetKeys->>KeySet: AddKey(root, AMDRootKey)
    
    GetKeys->>Parse: Extract Key Database (0x50)
    Parse-->>GetKeys: key DB bytes
    GetKeys->>Binary: Validate DB signature
    Binary->>Sig: NewSignedBlob(sig, data, rootKey)
    Sig-->>Binary: SignedBlob
    Binary-->>GetKeys: Validated DB
    GetKeys->>KeySet: AddKey(dbKey1..7, KeyDatabaseKey)
    
    GetKeys->>Parse: Extract ABL Key (0x0A)
    Parse-->>GetKeys: ABL key bytes
    GetKeys->>Binary: Validate token
    Binary->>Sig: NewSignedBlob(sig, data, rootKey)
    Sig-->>Binary: SignedBlob
    Binary-->>GetKeys: Validated ABL key
    GetKeys->>KeySet: AddKey(ablKey, ABLKey)
    
    GetKeys-->>App: Complete KeySet
    
    App->>Validate: AMDFirmware, KeySet, entries
    loop For each entry
        Validate->>Parse: Extract entry bytes
        Parse-->>Validate: entry data
        Validate->>Binary: newPSPBinary(data)
        Binary-->>Validate: PSPBinary
        Validate->>Binary: getSignedBlob(KeySet)
        Binary->>KeySet: GetKey(keyID from header)
        KeySet-->>Binary: signing key
        Binary->>Sig: NewSignedBlob(sig, data, key)
        Sig-->>Binary: SignedBlob or error
        Binary-->>Validate: SignatureValidationResult
    end
    Validate-->>App: []SignatureValidationResult
```

**Steps:**

1. **Parse Firmware**: Create `AMDFirmware` object from binary
2. **Extract Keys**: Call `GetKeys()` to populate `KeySet`
   - Extract and trust AMD root key
   - Validate and parse key database
   - Validate and add token keys (ABL, OEM)
3. **Validate Entries**: Call `ValidatePSPEntries()` or `ValidateRTM()`
   - For each entry, extract raw bytes
   - Parse PSP binary header to get signing KeyID
   - Look up signing key in KeySet
   - Validate signature using RSA-PSS
   - Return results with success/failure status

Sources: [pkg/amd/psb/keys.go:465-510](), [pkg/amd/psb/pspentries.go:249-271](), [pkg/amd/psb/psbbinary.go:94-160](), [pkg/amd/psb/signature.go:32-67]()

### Testing Validation Failures

The test suite validates proper error handling:

**Corrupting Entry Data** (tests signature mismatch):
```go
// Modify first byte of SMU off-chip firmware
amdFw.Firmware().ImageBytes()[entry.LocationOrValue] = 0x0

results, _ := ValidatePSPEntries(amdFw, keyDB, PSPDirectoryLevel2, []uint32{0x12})
// results[0].err is SignatureCheckError
```

**Corrupting Signing Key ID** (tests unknown key):
```go
// Modify KeyID in PSP header at offset 56
amdFw.Firmware().ImageBytes()[entry.LocationOrValue + 56] = 0x99

results, _ := ValidatePSPEntries(amdFw, keyDB, PSPDirectoryLevel2, []uint32{0x12})
// results[0].err is UnknownSigningKeyError
```

Sources: [pkg/amd/psb/psbbinary_test.go:144-214]()

---

# Page: AMD Firmware Manifests

# AMD Firmware Manifests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/amd/manifest/bios_directory_table.go](pkg/amd/manifest/bios_directory_table.go)
- [pkg/amd/manifest/bios_directory_table_test.go](pkg/amd/manifest/bios_directory_table_test.go)
- [pkg/amd/manifest/checksum.go](pkg/amd/manifest/checksum.go)
- [pkg/amd/manifest/checksum_test.go](pkg/amd/manifest/checksum_test.go)
- [pkg/amd/manifest/embedded_firmware_structure.go](pkg/amd/manifest/embedded_firmware_structure.go)
- [pkg/amd/manifest/embedded_firmware_structure_test.go](pkg/amd/manifest/embedded_firmware_structure_test.go)
- [pkg/amd/manifest/firmware.go](pkg/amd/manifest/firmware.go)
- [pkg/amd/manifest/internal.go](pkg/amd/manifest/internal.go)
- [pkg/amd/manifest/psp_directory_table.go](pkg/amd/manifest/psp_directory_table.go)
- [pkg/amd/manifest/psp_directory_table_test.go](pkg/amd/manifest/psp_directory_table_test.go)
- [pkg/amd/manifest/psp_header.go](pkg/amd/manifest/psp_header.go)
- [pkg/amd/manifest/psp_header_test.go](pkg/amd/manifest/psp_header_test.go)
- [pkg/amd/psb/common.go](pkg/amd/psb/common.go)
- [pkg/amd/psb/entries_test.go](pkg/amd/psb/entries_test.go)

</details>



## Purpose and Scope

This page documents the AMD firmware manifest structures that describe the organization and layout of AMD Platform Security Processor (PSP) and BIOS firmware components. These manifests provide discovery and indexing mechanisms for locating firmware components within the flash image.

For information about cryptographic validation of these manifests, see [Key Management and Signature Validation](#5.2). For information about APCB configuration data referenced by these manifests, see [AMD APCB Configuration](#5.4).

## Manifest Structure Overview

AMD firmware uses a hierarchical manifest system to organize and locate firmware components. The structure begins with an `EmbeddedFirmwareStructure` that serves as the root discovery mechanism, pointing to PSP and BIOS directory tables, which in turn contain entries describing individual firmware components.

```mermaid
graph TB
    subgraph "Flash Image"
        EFS["EmbeddedFirmwareStructure<br/>Signature: 0x55aa55aa<br/>Fixed physical addresses"]
    end
    
    subgraph "PSP Manifests"
        PSP_L1["PSPDirectoryTable Level 1<br/>Cookie: '$PSP' (0x50535024)"]
        PSP_L2["PSPDirectoryTable Level 2<br/>Cookie: '$PL2' (0x324C5024)"]
    end
    
    subgraph "BIOS Manifests"
        BIOS_L1["BIOSDirectoryTable Level 1<br/>Cookie: '$BHD' (0x44484224)"]
        BIOS_L2["BIOSDirectoryTable Level 2<br/>Cookie: '$BL2' (0x324C4224)"]
    end
    
    subgraph "Firmware Components"
        PSP_ENTRIES["PSP Components<br/>Bootloader, Keys, etc."]
        BIOS_ENTRIES["BIOS Components<br/>APCB, Microcode, RTM, etc."]
    end
    
    EFS -->|"PSPDirectoryTablePointer"| PSP_L1
    EFS -->|"BIOSDirectoryTable*Pointer"| BIOS_L1
    
    PSP_L1 -->|"Type 0x40 entry"| PSP_L2
    BIOS_L1 -->|"Type 0x70 entry"| BIOS_L2
    
    PSP_L1 --> PSP_ENTRIES
    PSP_L2 --> PSP_ENTRIES
    BIOS_L1 --> BIOS_ENTRIES
    BIOS_L2 --> BIOS_ENTRIES
```

**Sources:** [pkg/amd/manifest/firmware.go:20-34](), [pkg/amd/manifest/embedded_firmware_structure.go:22-35]()

## EmbeddedFirmwareStructure

The `EmbeddedFirmwareStructure` is the root discovery structure located at fixed physical addresses in the flash image. It contains pointers to PSP and BIOS directory tables and uses signature `0x55aa55aa` for identification.

### Structure Definition

| Field | Type | Description |
|-------|------|-------------|
| `Signature` | `uint32` | Must be `0x55aa55aa` |
| `PSPDirectoryTablePointer` | `uint32` | Offset to PSP Directory Table Level 1 |
| `BIOSDirectoryTableFamily17hModels00h0FhPointer` | `uint32` | BIOS Directory for Family 17h Models 00h-0Fh |
| `BIOSDirectoryTableFamily17hModels10h1FhPointer` | `uint32` | BIOS Directory for Family 17h Models 10h-1Fh |
| `BIOSDirectoryTableFamily17hModels30h3FhPointer` | `uint32` | BIOS Directory for Family 17h Models 30h-3Fh |
| `BIOSDirectoryTableFamily17hModels60h3FhPointer` | `uint32` | BIOS Directory for Family 17h Models 60h-3Fh |

**Sources:** [pkg/amd/manifest/embedded_firmware_structure.go:22-35]()

### Discovery Process

The `FindEmbeddedFirmwareStructure` function searches for the structure at predefined physical addresses:

```mermaid
graph LR
    START["Start Search"] --> ADDR1["0xfffa0000"]
    ADDR1 --> ADDR2["0xfff20000"]
    ADDR2 --> ADDR3["0xffe20000"]
    ADDR3 --> ADDR4["0xffc20000"]
    ADDR4 --> ADDR5["0xff820000"]
    ADDR5 --> ADDR6["0xff020000"]
    
    ADDR1 -.->|"Check signature"| FOUND["Structure Found"]
    ADDR2 -.->|"Check signature"| FOUND
    ADDR3 -.->|"Check signature"| FOUND
    ADDR4 -.->|"Check signature"| FOUND
    ADDR5 -.->|"Check signature"| FOUND
    ADDR6 -.->|"Check signature"| FOUND
    
    ADDR6 --> FAIL["Not Found"]
```

The function `FindEmbeddedFirmwareStructure` at [pkg/amd/manifest/embedded_firmware_structure.go:37-63]() implements this search algorithm. It converts physical addresses to offsets using `Firmware.PhysAddrToOffset` and validates the signature at each location.

**Sources:** [pkg/amd/manifest/embedded_firmware_structure.go:37-63](), [pkg/amd/manifest/firmware.go:176-179]()

## PSP Directory Tables

PSP Directory Tables catalog PSP firmware components including bootloaders, cryptographic keys, and security processor firmware. Tables can have two levels, with Level 1 potentially pointing to Level 2 via entry type `0x40`.

### PSPDirectoryTable Structure

```mermaid
classDiagram
    class PSPDirectoryTableHeader {
        +uint32 PSPCookie
        +uint32 Checksum
        +uint32 TotalEntries
        +uint32 AdditionalInfo
    }
    
    class PSPDirectoryTable {
        +PSPDirectoryTableHeader
        +[]PSPDirectoryTableEntry Entries
    }
    
    class PSPDirectoryTableEntry {
        +uint8 Type
        +uint8 Subprogram
        +uint8 ROMId
        +uint32 Size
        +uint64 LocationOrValue
    }
    
    PSPDirectoryTable *-- PSPDirectoryTableHeader
    PSPDirectoryTable *-- PSPDirectoryTableEntry
```

**Sources:** [pkg/amd/manifest/psp_directory_table.go:49-64]()

### PSP Directory Table Cookies

| Level | Cookie Value | ASCII Representation |
|-------|--------------|----------------------|
| Level 1 | `0x50535024` | "$PSP" |
| Level 2 | `0x324C5024` | "$PL2" |

**Sources:** [pkg/amd/manifest/psp_directory_table.go:20-23]()

### PSP Entry Types

The following table lists common PSP Directory Table entry types defined in [pkg/amd/manifest/psp_directory_table.go:28-35]():

| Type | Constant | Description |
|------|----------|-------------|
| `0x00` | `AMDPublicKeyEntry` | AMD root public key for signature verification |
| `0x01` | `PSPBootloaderFirmwareEntry` | PSP bootloader firmware binary |
| `0x40` | `PSPDirectoryTableLevel2Entry` | Pointer to PSP Directory Table Level 2 |

Additional entry types are defined in the PSB subsystem for validation purposes (see [Key Management and Signature Validation](#5.2)).

### PSP Directory Parsing

The `ParsePSPDirectoryTable` function at [pkg/amd/manifest/psp_directory_table.go:118-154]() implements the parsing logic:

1. Read and validate PSP Cookie (`$PSP` or `$PL2`)
2. Read Checksum, TotalEntries, and AdditionalInfo fields
3. Verify sufficient data for entries (TotalEntries × 16 bytes)
4. Parse each `PSPDirectoryTableEntry` using `ParsePSPDirectoryTableEntry`

Each entry occupies exactly 16 bytes (`PSPDirectoryTableEntrySize`).

**Sources:** [pkg/amd/manifest/psp_directory_table.go:118-154](), [pkg/amd/manifest/psp_directory_table.go:156-181]()

### PSP Directory Discovery

If the pointer from `EmbeddedFirmwareStructure` is invalid, the `FindPSPDirectoryTable` function at [pkg/amd/manifest/psp_directory_table.go:92-116]() scans the entire firmware image for the "$PSP" cookie signature.

**Sources:** [pkg/amd/manifest/psp_directory_table.go:92-116]()

## BIOS Directory Tables

BIOS Directory Tables catalog BIOS firmware components including APCB configuration data, microcode patches, and BIOS RTM volumes. Like PSP directories, BIOS directories support two levels.

### BIOSDirectoryTable Structure

```mermaid
classDiagram
    class BIOSDirectoryTableHeader {
        +uint32 BIOSCookie
        +uint32 Checksum
        +uint32 TotalEntries
        +uint32 Reserved
    }
    
    class BIOSDirectoryTable {
        +BIOSDirectoryTableHeader
        +[]BIOSDirectoryTableEntry Entries
    }
    
    class BIOSDirectoryTableEntry {
        +uint8 Type
        +uint8 RegionType
        +bool ResetImage
        +bool CopyImage
        +bool ReadOnly
        +bool Compressed
        +uint8 Instance
        +uint8 Subprogram
        +uint8 RomID
        +uint32 Size
        +uint64 SourceAddress
        +uint64 DestinationAddress
    }
    
    BIOSDirectoryTable *-- BIOSDirectoryTableHeader
    BIOSDirectoryTable *-- BIOSDirectoryTableEntry
```

**Sources:** [pkg/amd/manifest/bios_directory_table.go:70-85]()

### BIOS Directory Table Cookies

| Level | Cookie Value | ASCII Representation |
|-------|--------------|----------------------|
| Level 1 | `0x44484224` | "$BHD" |
| Level 2 | `0x324C4224` | "$BL2" |

**Sources:** [pkg/amd/manifest/bios_directory_table.go:20-23]()

### BIOS Entry Types

The following table lists BIOS Directory Table entry types defined in [pkg/amd/manifest/bios_directory_table.go:28-47]():

| Type | Constant | Description |
|------|----------|-------------|
| `0x60` | `APCBDataEntry` | APCB (AMD PSP Customization Block) data |
| `0x61` | `APOBBinaryEntry` | APOB (AMD PSP Output Block) binary |
| `0x62` | `BIOSRTMVolumeEntry` | BIOS RTM (Root of Trust Measurement) volume |
| `0x64` | `PMUFirmwareInstructionsEntry` | PMU firmware instructions |
| `0x65` | `PMUFirmwareDataEntry` | PMU firmware data |
| `0x66` | `MicrocodePatchEntry` | CPU microcode patches |
| `0x68` | `APCBDataBackupEntry` | Backup copy of APCB data |
| `0x69` | `VideoInterpreterEntry` | Video interpreter binary |
| `0x70` | `BIOSDirectoryTableLevel2Entry` | Pointer to BIOS Directory Table Level 2 |

**Sources:** [pkg/amd/manifest/bios_directory_table.go:28-47]()

### BIOS Entry Flags

BIOS directory entries contain several flag fields extracted from packed bytes at [pkg/amd/manifest/bios_directory_table.go:204-218]():

| Flag | Description |
|------|-------------|
| `ResetImage` | Image used during reset |
| `CopyImage` | Image should be copied |
| `ReadOnly` | Image is read-only |
| `Compressed` | Image is compressed |
| `Instance` | Instance identifier (4 bits) |
| `Subprogram` | Subprogram identifier (3 bits) |
| `RomID` | ROM identifier (2 bits) |

**Sources:** [pkg/amd/manifest/bios_directory_table.go:52-61](), [pkg/amd/manifest/bios_directory_table.go:204-218]()

### BIOS Directory Parsing

The `ParseBIOSDirectoryTable` function at [pkg/amd/manifest/bios_directory_table.go:152-191]() follows a similar pattern to PSP directory parsing:

1. Read and validate BIOS Cookie (`$BHD` or `$BL2`)
2. Read Checksum, TotalEntries, and Reserved fields
3. Verify sufficient data for entries (TotalEntries × 16 bytes)
4. Parse each `BIOSDirectoryTableEntry` using `ParseBIOSDirectoryTableEntry`

Each entry occupies exactly 16 bytes (`BIOSDirectoryTableEntrySize`).

**Sources:** [pkg/amd/manifest/bios_directory_table.go:152-191](), [pkg/amd/manifest/bios_directory_table.go:193-230]()

## PSP Headers

Individual PSP firmware binaries (referenced by PSP Directory entries) contain a `PSPHeader` structure that provides metadata about the binary.

### PSPHeader Structure

The `PSPHeader` structure at [pkg/amd/manifest/psp_header.go:24-32]() has the following layout:

| Offset | Field | Type | Description |
|--------|-------|------|-------------|
| 0x00 | `Reserved1` | `[16]byte` | Reserved space |
| 0x10 | `Cookie` | `uint32` | Must be `0x31535024` ("$PS1") |
| 0x14 | `Reserved2` | `[76]byte` | Reserved space |
| 0x60 | `Version` | `FirmwareVersion` | Firmware version (4 bytes) |
| 0x64 | `Reserved3` | `[156]byte` | Reserved space |

Total size: 256 bytes (0x100)

**Sources:** [pkg/amd/manifest/psp_header.go:24-32]()

### Firmware Version Format

The `FirmwareVersion` type at [pkg/amd/manifest/psp_header.go:16-22]() is a 4-byte array formatted as `major.minor.revision.build` in the `String()` method:

```
Version bytes: [B0, B1, B2, B3]
String format: "B3.B2.B1.B0"
```

**Sources:** [pkg/amd/manifest/psp_header.go:16-22]()

## Firmware Parsing Workflow

The complete parsing workflow is implemented in [pkg/amd/manifest/firmware.go:59-151]() through the `parsePSPFirmware` function.

```mermaid
graph TB
    START["Start: ParseAMDFirmware"] --> FIND_EFS["FindEmbeddedFirmwareStructure<br/>Search fixed addresses"]
    
    FIND_EFS --> CHECK_PSP_PTR{"PSPDirectoryTablePointer<br/>valid?"}
    CHECK_PSP_PTR -->|"Yes"| PARSE_PSP_L1["ParsePSPDirectoryTable<br/>at pointer offset"]
    CHECK_PSP_PTR -->|"No"| SCAN_PSP["FindPSPDirectoryTable<br/>scan entire image"]
    
    PARSE_PSP_L1 --> CHECK_PSP_L2{"Entry type 0x40<br/>exists?"}
    SCAN_PSP --> CHECK_PSP_L2
    CHECK_PSP_L2 -->|"Yes"| PARSE_PSP_L2["ParsePSPDirectoryTable<br/>Level 2"]
    CHECK_PSP_L2 -->|"No"| CHECK_BIOS_PTR
    PARSE_PSP_L2 --> CHECK_BIOS_PTR
    
    CHECK_BIOS_PTR{"BIOSDirectoryTable*Pointer<br/>valid?"}
    CHECK_BIOS_PTR -->|"Yes"| PARSE_BIOS_L1["ParseBIOSDirectoryTable<br/>at pointer offset"]
    CHECK_BIOS_PTR -->|"No"| SCAN_BIOS["FindBIOSDirectoryTable<br/>scan entire image"]
    
    PARSE_BIOS_L1 --> CHECK_BIOS_L2{"Entry type 0x70<br/>exists?"}
    SCAN_BIOS --> CHECK_BIOS_L2
    CHECK_BIOS_L2 -->|"Yes"| PARSE_BIOS_L2["ParseBIOSDirectoryTable<br/>Level 2"]
    CHECK_BIOS_L2 -->|"No"| BUILD_RESULT
    PARSE_BIOS_L2 --> BUILD_RESULT
    
    BUILD_RESULT["Build PSPFirmware<br/>structure"] --> RETURN["Return PSPFirmware"]
```

**Sources:** [pkg/amd/manifest/firmware.go:59-151]()

### PSPFirmware Structure

The parsing workflow produces a `PSPFirmware` structure containing all discovered manifests and their byte ranges:

```mermaid
classDiagram
    class PSPFirmware {
        +EmbeddedFirmwareStructure EmbeddedFirmware
        +Range EmbeddedFirmwareRange
        +*PSPDirectoryTable PSPDirectoryLevel1
        +Range PSPDirectoryLevel1Range
        +*PSPDirectoryTable PSPDirectoryLevel2
        +Range PSPDirectoryLevel2Range
        +*BIOSDirectoryTable BIOSDirectoryLevel1
        +Range BIOSDirectoryLevel1Range
        +*BIOSDirectoryTable BIOSDirectoryLevel2
        +Range BIOSDirectoryLevel2Range
    }
    
    class AMDFirmware {
        -Firmware firmware
        -*PSPFirmware pspFirmware
        +Firmware() Firmware
        +PSPFirmware() *PSPFirmware
    }
    
    AMDFirmware --> PSPFirmware
```

The `AMDFirmware` wrapper at [pkg/amd/manifest/firmware.go:36-45]() provides the public interface, while `PSPFirmware` at [pkg/amd/manifest/firmware.go:20-34]() contains the parsed manifest structures.

**Sources:** [pkg/amd/manifest/firmware.go:20-45]()

## Checksum Validation

Both PSP and BIOS directory tables include a checksum field for integrity validation. The checksum algorithm is Fletcher CRC32, implemented at [pkg/amd/manifest/checksum.go:22-53]().

### Checksum Functions

| Function | Purpose | Checksum Offset |
|----------|---------|-----------------|
| `CalculateBiosDirectoryCheckSum` | BIOS Directory validation | 8 bytes |
| `CalculatePSPDirectoryCheckSum` | PSP Directory validation | 8 bytes |

The checksum calculation starts at offset 8 (skipping the cookie and checksum fields themselves) and processes the remaining directory data in 16-bit chunks.

**Sources:** [pkg/amd/manifest/checksum.go:1-20](), [pkg/amd/manifest/checksum.go:22-53]()

## Physical Address Translation

AMD firmware manifests use physical addresses that must be translated to image offsets. The `Firmware` interface at [pkg/amd/manifest/firmware.go:14-18]() defines two translation methods:

```mermaid
graph LR
    PHYS["Physical Address<br/>e.g., 0xff820000"] -->|"PhysAddrToOffset"| OFFSET["Image Offset<br/>e.g., 0x20000"]
    OFFSET -->|"OffsetToPhysAddr"| PHYS
    
    BASE["Base: 0x100000000<br/>(4GB boundary)"]
    BASE -.->|"physAddr - (4GB - imageSize)"| OFFSET
```

The `FirmwareImage` implementation at [pkg/amd/manifest/firmware.go:176-185]() assumes firmware is mapped to the top of the 4GB address space (x86 architecture convention).

**Sources:** [pkg/amd/manifest/firmware.go:14-18](), [pkg/amd/manifest/firmware.go:168-185]()

## Entry Point Functions

The primary entry point for parsing AMD firmware is `NewAMDFirmware` at [pkg/amd/manifest/firmware.go:153-161](), which wraps the `parsePSPFirmware` function. This is typically called through the PSB subsystem via `ParseAMDFirmware` at [pkg/amd/psb/common.go:13-20]().

```mermaid
graph TB
    USER["User Code"] --> PARSE_AMD["ParseAMDFirmware<br/>pkg/amd/psb/common.go"]
    PARSE_AMD --> NEW_AMD["NewAMDFirmware<br/>pkg/amd/manifest/firmware.go"]
    NEW_AMD --> PARSE_PSP["parsePSPFirmware<br/>pkg/amd/manifest/firmware.go"]
    PARSE_PSP --> EFS["FindEmbeddedFirmwareStructure"]
    PARSE_PSP --> PSP["Parse PSP Directories"]
    PARSE_PSP --> BIOS["Parse BIOS Directories"]
    
    EFS --> RESULT["AMDFirmware"]
    PSP --> RESULT
    BIOS --> RESULT
    
    RESULT --> USER
```

**Sources:** [pkg/amd/psb/common.go:13-20](), [pkg/amd/manifest/firmware.go:153-161]()

---

# Page: AMD APCB Configuration

# AMD APCB Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [go.mod](go.mod)
- [go.sum](go.sum)
- [pkg/amd/apcb/apcb.go](pkg/amd/apcb/apcb.go)
- [pkg/amd/apcb/apcb_test.go](pkg/amd/apcb/apcb_test.go)
- [pkg/amd/apcb/internal.go](pkg/amd/apcb/internal.go)
- [pkg/amd/apcb/testdata/apcb_binary.xz](pkg/amd/apcb/testdata/apcb_binary.xz)
- [pkg/amd/manifest/firmware.go](pkg/amd/manifest/firmware.go)
- [pkg/amd/psb/common.go](pkg/amd/psb/common.go)
- [pkg/amd/psb/entries_test.go](pkg/amd/psb/entries_test.go)
- [pkg/amd/psb/keys_artifacts_test.go](pkg/amd/psb/keys_artifacts_test.go)

</details>



## Purpose and Scope

This document describes the AMD APCB (AMD Platform Configuration Binary) system implemented in the fiano repository. APCB is a binary configuration format used by AMD platforms to store platform-specific configuration tokens that control various hardware and firmware behaviors. The system provides functionality to parse APCB binaries, read token values, and insert or update tokens.

For information about AMD firmware manifests and directory tables, see [AMD Firmware Manifests](#5.3). For AMD PSP (Platform Security Processor) key management and signature validation, see [AMD Platform Security Processor (PSB)](#5.1).

**Sources:** [pkg/amd/apcb/apcb.go:1-576]()

---

## APCB Binary Format Overview

The APCB binary format is a hierarchical structure consisting of headers, groups, types, and token pairs. The format supports both version 2 and version 3 headers, with version 3 providing extended metadata and integrity signatures.

### Hierarchical Structure

```mermaid
graph TB
    subgraph "APCB Binary Structure"
        HeaderV3["headerV3<br/>(88 bytes)"]
        HeaderV2["headerV2<br/>(embedded, 48 bytes)"]
        
        Group1["groupHeader<br/>(Signature: NKOT)"]
        Type1["typeHeaderV3<br/>(Type-specific)"]
        Type2["typeHeaderV3<br/>(Type-specific)"]
        
        TokenPairs1["tokenPair[]<br/>(ID + Value)"]
        TokenPairs2["tokenPair[]<br/>(ID + Value)"]
    end
    
    HeaderV3 --> HeaderV2
    HeaderV2 --> Group1
    Group1 --> Type1
    Group1 --> Type2
    Type1 --> TokenPairs1
    Type2 --> TokenPairs2
    
    note1["GroupID: 0x3000<br/>for token groups"]
    note2["Tokens sorted by ID<br/>within each type"]
    
    Group1 -.-> note1
    TokenPairs1 -.-> note2
```

**Format Description:**
- **Header**: Contains version information, size, checksums, and integrity signature
- **Groups**: Logical groupings of related types (token groups use `GroupID=0x3000`)
- **Types**: Define token data types (boolean, 1-byte, 2-byte, 4-byte)
- **Token Pairs**: The actual configuration values indexed by unique token IDs

**Sources:** [pkg/amd/apcb/apcb.go:15-33](), [pkg/amd/apcb/internal.go:1-151]()

---

## Header Structures

### APCB Version 3 Header

The `headerV3` structure extends `headerV2` with additional metadata and security features:

| Field | Type | Description |
|-------|------|-------------|
| `V2Header` | `headerV2` | Embedded version 2 header |
| `Signature2` | `0x32424345` ("ECB2") | Secondary signature |
| `StructVersion` | `uint16` | Structure version (e.g., 0x12 = version 18) |
| `DataVersion` | `uint16` | Data version (e.g., 0x100 = version 256) |
| `SizeOfExtendedHeader` | `uint32` | Size of extended header portion |
| `DataOffset` | `uint16` | Starting offset of data (88 bytes) |
| `HeaderCheckSum` | `uint8` | Header checksum |
| `IntegritySignature` | `[32]uint8` | 32-byte integrity signature |
| `SignatureEnding` | `0x41424342` ("BCPA") | Ending signature marker |

### APCB Version 2 Header

| Field | Type | Description |
|-------|------|-------------|
| `Signature` | `0x42435041` ("APCB") | Primary signature |
| `SizeOfHeader` | `uint16` | Header size |
| `Version` | `uint16` | BCD version (e.g., 0x12 = v1.2) |
| `SizeOfAPCB` | `uint32` | Total APCB binary size |
| `UniqueAPCBInstance` | `uint32` | Instance identifier |
| `CheckSumByte` | `uint8` | APCB checksum |

**Sources:** [pkg/amd/apcb/internal.go:11-83]()

---

## Token System

### Token Structure

Each APCB token represents a configuration parameter and consists of the following attributes:

```mermaid
graph LR
    Token["Token"]
    ID["ID<br/>(TokenID/uint32)"]
    Priority["PriorityMask<br/>(uint8)"]
    Board["BoardMask<br/>(uint16)"]
    Value["Value<br/>(interface{})"]
    Type["Type<br/>(tokenType)"]
    
    Token --> ID
    Token --> Priority
    Token --> Board
    Token --> Value
    
    Type -.defines.-> Value
    
    note1["Unique identifier<br/>for token"]
    note2["Priority levels<br/>for override"]
    note3["Hardware<br/>applicability"]
    note4["bool, uint8,<br/>uint16, uint32"]
    
    ID -.-> note1
    Priority -.-> note2
    Board -.-> note3
    Value -.-> note4
```

**Token Attributes:**

- **ID (`TokenID`)**: A unique 32-bit identifier for the token. Multiple tokens with the same ID may exist, differentiated by priority and board mask.
- **Type (`tokenType`)**: Defines the data type - boolean (0), 1-byte (1), 2-byte (2), or 4-byte (4)
- **Priority (`PriorityMask`)**: Bitmask of priority levels determining which token value is active
- **BoardMask (`uint16`)**: Hardware applicability mask indicating which boards the token applies to
- **Value (`interface{}`)**: The actual configuration value (bool, uint8, uint16, or uint32)

**Sources:** [pkg/amd/apcb/apcb.go:132-151](), [pkg/amd/apcb/internal.go:112-119]()

### Known Token IDs

The following PSP-related token IDs are defined in the codebase:

| Constant | Value | Description |
|----------|-------|-------------|
| `TokenIDPSPMeasureConfig` | `0xDD3AD029` | PSP measurement configuration |
| `TokenIDPSPEnableDebugMode` | `0xD1091CD0` | PSP debug mode enablement |
| `TokenIDPSPErrorDisplay` | `0xDC33FF21` | PSP error display control |
| `TokenIDPSPStopOnError` | `0xE7024A21` | PSP stop-on-error behavior |

**Sources:** [pkg/amd/apcb/apcb.go:38-59]()

---

## Priority System

### Priority Levels

APCB uses a hierarchical priority system that allows tokens to be temporarily overridden at higher priority levels without modifying the base configuration:

```mermaid
graph TB
    subgraph "Priority Hierarchy (Highest to Lowest)"
        P1["PriorityLevelHardForce<br/>(Level 1)"]
        P2["PriorityLevelHigh<br/>(Level 2)"]
        P3["PriorityLevelMedium<br/>(Level 3)"]
        P4["PriorityLevelEventLogging<br/>(Level 4)"]
        P5["PriorityLevelLow<br/>(Level 5)"]
        P6["PriorityLevelDefault<br/>(Level 6)"]
        
        P1 -->|overrides| P2
        P2 -->|overrides| P3
        P3 -->|overrides| P4
        P4 -->|overrides| P5
        P5 -->|overrides| P6
    end
    
    Example["Example:<br/>Debug=TRUE @ Medium<br/>Debug=FALSE @ Default<br/>Result: TRUE"]
    
    P3 -.-> Example
```

**Priority Levels (defined in `PriorityLevel`):**

| Level | Value | Use Case |
|-------|-------|----------|
| `PriorityLevelHardForce` | 1 | Critical overrides that cannot be changed |
| `PriorityLevelHigh` | 2 | High-priority administrative settings |
| `PriorityLevelMedium` | 3 | Standard configuration overrides |
| `PriorityLevelEventLogging` | 4 | Event logging specific settings |
| `PriorityLevelLow` | 5 | Low-priority defaults |
| `PriorityLevelDefault` | 6 | Base configuration values |

**Priority Mask (`PriorityMask`)**: A bitmask combining multiple priority levels. Created using `CreatePriorityMask()` function which accepts one or more `PriorityLevel` values and combines them using bitwise OR operations.

**Sources:** [pkg/amd/apcb/apcb.go:61-130]()

---

## Parsing APCB Binaries

### ParseAPCBBinaryTokens Function

The primary parsing function extracts all tokens from an APCB binary:

```mermaid
graph TB
    Input["apcbBinary []byte"]
    ParseHeader["parseAPCBHeader()"]
    IterateGroups["iterateTokenGroups()"]
    IterateTypes["iterateTypes()"]
    IterateTokens["iterateTokens()"]
    ProcessValue["processValue()"]
    Output["[]Token"]
    
    Input --> ParseHeader
    ParseHeader --> IterateGroups
    IterateGroups --> IterateTypes
    IterateTypes --> IterateTokens
    IterateTokens --> ProcessValue
    ProcessValue --> Output
    
    note1["Validates signatures<br/>and structure"]
    note2["Finds groups with<br/>GroupID=0x3000"]
    note3["Extracts type<br/>metadata"]
    note4["Reads token<br/>ID/Value pairs"]
    note5["Converts raw value<br/>to typed value"]
    
    ParseHeader -.-> note1
    IterateGroups -.-> note2
    IterateTypes -.-> note3
    IterateTokens -.-> note4
    ProcessValue -.-> note5
```

**Parsing Workflow:**

1. **Header Validation**: `parseAPCBHeader()` validates signatures and extracts header metadata
2. **Group Iteration**: `iterateTokenGroups()` locates token groups (`tokensGroupID = 0x3000`)
3. **Type Iteration**: `iterateTypes()` processes each type within groups
4. **Token Extraction**: `iterateTokens()` reads token pairs (ID + raw value)
5. **Value Processing**: `processValue()` converts raw uint32 values to typed values based on token type

**Function Signature:**
```go
func ParseAPCBBinaryTokens(apcbBinary []byte) ([]Token, error)
```

**Sources:** [pkg/amd/apcb/apcb.go:153-182](), [pkg/amd/apcb/apcb.go:411-447](), [pkg/amd/apcb/apcb.go:449-521]()

---

## Modifying APCB Binaries

### UpsertToken Function

The `UpsertToken()` function inserts a new token or updates an existing token in the APCB binary:

```mermaid
graph TB
    Start["UpsertToken(tokenID, priorityMask,<br/>boardMask, newValue, apcbBinary)"]
    
    ParseValue["parseValue()<br/>Determine tokenType"]
    FindMatch["Search for matching<br/>token/type/group"]
    
    Decision{Match found?}
    
    Case1["Case 1: Exact Match<br/>Update existing token value"]
    Case2["Case 2: Type Exists<br/>Insert token in sorted order"]
    Case3["Case 3: Group Exists<br/>Create new type + token"]
    Case4["Case 4: No Group<br/>Create group + type + token"]
    
    Shift["Shift remaining bytes<br/>to make space"]
    Write["Write new data"]
    FixSizes["Update header/group/type<br/>size fields"]
    End["Return success"]
    
    Start --> ParseValue
    ParseValue --> FindMatch
    FindMatch --> Decision
    
    Decision -->|Exact match| Case1
    Decision -->|Type match| Case2
    Decision -->|Group match| Case3
    Decision -->|No match| Case4
    
    Case1 --> End
    Case2 --> Shift
    Case3 --> Shift
    Case4 --> Shift
    
    Shift --> Write
    Write --> FixSizes
    FixSizes --> End
```

**Three Upsert Scenarios:**

1. **Update Existing Token**: Token with matching ID, priority mask, and board mask exists. The value is updated in-place without changing binary size.

2. **Insert Token in Existing Type**: A type header with matching token type, board mask, and priority mask exists. The new token is inserted in sorted order by ID, expanding the type's size.

3. **Create New Type**: No matching type exists, but a token group exists. A new `typeHeaderV3` is created with the new token. Function `constructNewTypeForToken()` handles this case.

4. **Create New Group**: No token group exists at all. A new `groupHeader` with signature `tokenGroupSignature` (`0x4E4B4F54` / "NKOT") is created. Function `constructNewGroupForToken()` handles this case.

**Function Signature:**
```go
func UpsertToken(tokenID TokenID, priorityMask PriorityMask, 
                 boardMask uint16, newValue interface{}, 
                 apcbBinary []byte) error
```

**Sources:** [pkg/amd/apcb/apcb.go:184-339](), [pkg/amd/apcb/apcb.go:341-409]()

---

## Data Structures

### Core Type Definitions

```mermaid
graph LR
    subgraph "Header Types"
        HV3["headerV3"]
        HV2["headerV2"]
        HV3 --> HV2
    end
    
    subgraph "Grouping Types"
        GH["groupHeader"]
        TH["typeHeaderV3"]
        GH --> TH
    end
    
    subgraph "Token Types"
        TP["tokenPair"]
        Token["Token"]
        
        TID["TokenID (uint32)"]
        PM["PriorityMask (uint8)"]
        BM["BoardMask (uint16)"]
        Val["Value (interface{})"]
        
        TP --> TID
        TP --> Val
        
        Token --> TID
        Token --> PM
        Token --> BM
        Token --> Val
    end
    
    subgraph "Enums"
        PL["PriorityLevel"]
        TT["tokenType"]
        CT["contextType"]
        CF["contextFormat"]
    end
    
    HV3 -.references.-> GH
    GH -.contains.-> TH
    TH -.contains.-> TP
    
    TH --> TT
    TH --> CT
    TH --> CF
    TH --> PM
```

### groupHeader Structure

Defines a logical grouping of types:

| Field | Type | Value/Description |
|-------|------|-------------------|
| `Signature` | `headerSignature` | ASCII signature (e.g., "NKOT" for token groups) |
| `GroupID` | `groupID` | `0x3000` for token groups |
| `SizeOfHeader` | `uint16` | Size of this header structure |
| `Version` | `uint16` | BCD version number |
| `Reserved` | `uint16` | Reserved field |
| `SizeOfGroup` | `uint32` | Total size of group including all types and tokens |

**Sources:** [pkg/amd/apcb/internal.go:85-94]()

### typeHeaderV3 Structure

Defines a collection of tokens with the same data type, priority, and board applicability:

| Field | Type | Description |
|-------|------|-------------|
| `GroupID` | `groupID` | Parent group ID (0x3000 for tokens) |
| `TypeID` | `tokenType` | Token data type (0=bool, 1=byte, 2=word, 4=dword) |
| `SizeOfType` | `uint16` | Total size including header and all token pairs |
| `InstanceID` | `uint16` | Instance identifier |
| `ContextType` | `contextType` | Context type (2 = `tokenV3ContextType`) |
| `ContextFormat` | `contextFormat` | Sorting format (1 = ascending by unit size) |
| `UnitSize` | `uint8` | Size per token unit (8 bytes for token pairs) |
| `PriorityMask` | `PriorityMask` | Bitmask of applicable priority levels |
| `KeySize` | `uint8` | Size of sorting key (4 bytes for TokenID) |
| `KeyPos` | `uint8` | Position of sorting key in unit (0) |
| `BoardMask` | `uint16` | Board applicability bitmask |

**Sources:** [pkg/amd/apcb/internal.go:127-145]()

### tokenPair Structure

The smallest unit in APCB containing a single token's ID and value:

| Field | Type | Description |
|-------|------|-------------|
| `ID` | `TokenID` (uint32) | Unique token identifier |
| `Value` | `uint32` | Token value (interpreted based on type) |

**Note**: The `Value` field is always stored as uint32 but interpreted according to the parent type's `TypeID`:
- Boolean: 0 = false, 1 = true
- 1-byte: Lower 8 bits used
- 2-byte: Lower 16 bits used
- 4-byte: Full 32 bits used

**Sources:** [pkg/amd/apcb/internal.go:147-150]()

---

## Usage Examples

### Parsing Tokens

```go
// Read APCB binary from firmware image
apcbBinary := []byte{...}

// Parse all tokens
tokens, err := ParseAPCBBinaryTokens(apcbBinary)
if err != nil {
    return err
}

// Iterate through tokens
for _, token := range tokens {
    fmt.Printf("Token ID: 0x%X\n", token.ID)
    fmt.Printf("Priority: %s\n", token.PriorityMask.String())
    fmt.Printf("Board Mask: 0x%X\n", token.BoardMask)
    fmt.Printf("Value: %v\n", token.Value)
    
    // Get numeric value regardless of type
    numValue := token.NumValue()
}
```

**Sources:** [pkg/amd/apcb/apcb_test.go:20-42]()

### Updating a Token

```go
// Update existing token value
tokenID := TokenID(0x3E7D5274)
priorityMask := CreatePriorityMask(PriorityLevelMedium)
boardMask := uint16(0xFFFF)
newValue := uint32(0xFFFFFFFF)

err := UpsertToken(tokenID, priorityMask, boardMask, newValue, apcbBinary)
if err != nil {
    return err
}

// Verify the update
tokens, _ := ParseAPCBBinaryTokens(apcbBinary)
// Find and check token...
```

**Sources:** [pkg/amd/apcb/apcb_test.go:44-59]()

### Inserting a New Token

```go
// Insert new token (will create type/group if needed)
newTokenID := TokenID(0xFFFFAAAA)
priorityMask := uint8(0xFF) // All priority levels
boardMask := uint16(0xFFFF) // All boards
newValue := uint32(0xFFFFFFFF)

err := UpsertToken(newTokenID, PriorityMask(priorityMask), 
                   boardMask, newValue, apcbBinary)
if err != nil {
    return err
}

// Can also insert boolean values
err = UpsertToken(newTokenID2, PriorityMask(0xFF), 
                  0xFFFF, true, apcbBinary)
```

**Sources:** [pkg/amd/apcb/apcb_test.go:61-102]()

---

## Implementation Details

### Binary Layout Constraints

The APCB binary format has several important constraints:

1. **Contiguous Structure**: The binary is a contiguous data structure. Inserting data requires shifting all subsequent bytes.

2. **Sorted Tokens**: Within each type, tokens are sorted in ascending order by `TokenID`. The `UpsertToken()` function maintains this ordering.

3. **Size Tracking**: Multiple size fields must be updated when modifying the binary:
   - `headerV3.V2Header.SizeOfAPCB`: Total APCB size
   - `groupHeader.SizeOfGroup`: Total group size
   - `typeHeaderV3.SizeOfType`: Total type size

4. **Fixed Buffer Requirement**: The APCB binary must have sufficient pre-allocated space to accommodate insertions. The function returns an error if the required size exceeds the buffer length.

**Sources:** [pkg/amd/apcb/apcb.go:195-338]()

### Helper Functions

**Iteration Functions:**

- `iterateTokenGroups()`: Iterates through all groups in the APCB body, invoking a callback for token groups
- `iterateTypes()`: Iterates through all types within a group
- `iterateTokens()`: Iterates through all token pairs within a type

**Value Conversion:**

- `parseValue()`: Converts Go types (bool, uint8, uint16, uint32) to tokenType and uint32 value
- `processValue()`: Converts uint32 value to appropriate Go type based on tokenType

**Buffer Management:**

- `fixedSizeBuffer`: Custom writer that writes to a pre-allocated byte slice
- `writeFixedBuffer()`: Helper to serialize structures to a fixed buffer

**Sources:** [pkg/amd/apcb/apcb.go:449-575]()

---

## Testing Infrastructure

The APCB implementation includes comprehensive test coverage:

| Test Case | Description |
|-----------|-------------|
| `TestParsingTokens` | Validates parsing of all tokens from a test APCB binary |
| `TestUpsertToken` (update) | Tests updating existing token values |
| `TestUpsertToken` (insert) | Tests inserting new tokens into existing types |
| `TestUpsertToken` (no type) | Tests creating new types and groups for tokens |

**Test Data**: A compressed APCB binary is stored in [pkg/amd/apcb/testdata/apcb_binary.xz]() and decompressed during tests.

**Sources:** [pkg/amd/apcb/apcb_test.go:1-131]()

---

# Page: Intel Firmware System

# Intel Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/metadata/fit/calc_offset.go](pkg/intel/metadata/fit/calc_offset.go)
- [pkg/intel/metadata/fit/check/bounds.go](pkg/intel/metadata/fit/check/bounds.go)
- [pkg/intel/metadata/fit/check/errors.go](pkg/intel/metadata/fit/check/errors.go)
- [pkg/intel/metadata/fit/entry.go](pkg/intel/metadata/fit/entry.go)
- [pkg/intel/metadata/fit/entry_headers.go](pkg/intel/metadata/fit/entry_headers.go)
- [pkg/intel/metadata/fit/entry_type.go](pkg/intel/metadata/fit/entry_type.go)
- [pkg/intel/metadata/fit/get_entries.go](pkg/intel/metadata/fit/get_entries.go)
- [pkg/intel/metadata/fit/table.go](pkg/intel/metadata/fit/table.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



## Purpose and Scope

The Intel Firmware System provides parsing, validation, and manipulation capabilities for Intel-specific firmware components. This includes the **Firmware Interface Table (FIT)**, **Intel microcode updates**, and **Boot Guard** security components. These components are embedded within UEFI firmware images and provide CPU initialization, security attestation, and platform boot configuration.

For UEFI firmware structure and parsing, see [UEFI Firmware System](#3). For Coreboot firmware, see [Coreboot Firmware System](#7).

Sources: [pkg/intel/metadata/fit/entry.go:1-305](), [pkg/intel/metadata/fit/table.go:1-273](), [pkg/intel/microcode/microcode.go:1-168]()

---

## Firmware Interface Table (FIT)

### Overview

The Firmware Interface Table (FIT) is Intel's standardized table-based mechanism for discovering and locating firmware components within a flash image. The FIT contains metadata entries (headers) that point to various firmware components such as microcode updates, Authenticated Code Modules (ACMs), policy records, and boot manifests.

The FIT is located via a **FIT pointer** stored at a fixed offset from the end of the firmware image. Each entry in the FIT describes a component's type, location (physical address), size, version, and checksum.

Sources: [pkg/intel/metadata/fit/table.go:19-273](), [pkg/intel/metadata/fit/entry.go:19-304]()

### FIT Location and Pointer Structure

```mermaid
graph TB
    subgraph "Firmware Image Layout"
        START["Image Start<br/>(Offset 0x00)"]
        DATA["Firmware Data<br/>(UEFI/BIOS regions)"]
        FIT_TABLE["FIT Table<br/>(Headers only)"]
        MORE_DATA["More Firmware Data"]
        FIT_PTR["FIT Pointer<br/>(8 bytes at -0x40)"]
        IMAGE_END["Image End"]
    end
    
    START --> DATA
    DATA --> FIT_TABLE
    FIT_TABLE --> MORE_DATA
    MORE_DATA --> FIT_PTR
    FIT_PTR --> IMAGE_END
    
    FIT_PTR -.points to.-> FIT_TABLE
    
    subgraph "FIT Table Structure"
        HDR_ENTRY["EntryHeaders[0]<br/>FIT Header Entry<br/>Magic: '_FIT_   '"]
        ENTRY1["EntryHeaders[1]<br/>Microcode Entry"]
        ENTRY2["EntryHeaders[2]<br/>SACM Entry"]
        ENTRYN["EntryHeaders[n]<br/>..."]
    end
    
    FIT_TABLE -.contains.-> HDR_ENTRY
    HDR_ENTRY --> ENTRY1
    ENTRY1 --> ENTRY2
    ENTRY2 --> ENTRYN
```

**FIT Pointer Location**: The FIT pointer is located at offset `-0x40` (64 bytes) from the end of the firmware image. It is an 8-byte value containing the **physical address** of the FIT table.

**Physical Address Mapping**: Intel firmware uses physical addresses (mapped from SPI flash) rather than file offsets. The base physical address is `0x100000000`. To convert between physical addresses and file offsets:

```
PhysicalAddress = 0x100000000 - ImageSize + FileOffset
FileOffset = PhysicalAddress - (0x100000000 - ImageSize)
```

Sources: [pkg/intel/metadata/fit/table.go:132-247](), [pkg/intel/metadata/fit/calc_offset.go:1-46](), [pkg/intel/metadata/fit/consts/consts.go]() (referenced)

### FIT Entry Structure

```mermaid
graph LR
    subgraph "EntryHeaders (16 bytes)"
        ADDR["Address<br/>(uint64)<br/>Physical address"]
        SIZE["Size<br/>(Uint24)<br/>Size in multiples of 16"]
        RSVD["Reserved<br/>(uint8)"]
        VER["Version<br/>(uint16)<br/>BCD format"]
        TYPE["Type & CV Bit<br/>(uint8)"]
        CHKSUM["Checksum<br/>(uint8)"]
    end
    
    ADDR --> SIZE
    SIZE --> RSVD
    RSVD --> VER
    VER --> TYPE
    TYPE --> CHKSUM
    
    subgraph "Entry (Full)"
        ENTRY_HDR["EntryHeaders"]
        ENTRY_DATA["DataSegmentBytes<br/>([]byte)<br/>Referenced data"]
    end
    
    ENTRY_HDR --> ENTRY_DATA
```

The `EntryHeaders` structure contains the metadata for each FIT entry:

- **Address** (`Address64`): Physical address pointing to the component's data segment
- **Size** (`Uint24`): Size of the data segment in multiples of 16 bytes (must be left-shifted by 4)
- **Version** (`EntryVersion`): BCD-encoded version (major.minor)
- **Type & C_V bit** (`TypeAndIsChecksumValid`): 7-bit entry type + 1-bit checksum valid flag
- **Checksum** (`uint8`): Calculated checksum of the entry headers

Sources: [pkg/intel/metadata/fit/entry_headers.go:17-387]()

### Entry Types and Registry

The FIT supports multiple entry types identified by 7-bit type codes:

| Type Code | Entry Type | Description |
|-----------|------------|-------------|
| `0x00` | FIT Header Entry | First entry describing the table itself |
| `0x01` | Microcode Update Entry | Intel CPU microcode updates |
| `0x02` | Startup AC Module | Startup Authenticated Code Module (ACM) |
| `0x03` | Diagnostic AC Module | Diagnostic ACM for platform validation |
| `0x07` | BIOS Startup Module | Initial BIOS code executed at reset |
| `0x08` | TPM Policy Record | Trusted Platform Module policy |
| `0x09` | BIOS Policy Record | BIOS configuration policy |
| `0x0A` | TXT Policy Record | Intel Trusted Execution Technology policy |
| `0x0B` | Key Manifest Record | Boot Guard key manifest |
| `0x0C` | Boot Policy Manifest | Boot Guard boot policy manifest |
| `0x10` | CSE Secure Boot | Converged Security Engine secure boot |
| `0x2D` | Feature Policy Delivery | Feature configuration policy |
| `0x2F` | JMP Debug Policy | Joint JTAG/Debug policy |
| `0x7F` | Skip | Unused/skip entry |

Entry types are registered using the `RegisterEntryType` function, which maps type codes to Go types implementing the `Entry` interface.

Sources: [pkg/intel/metadata/fit/entry_type.go:1-115]()

### Parsing FIT Tables

```mermaid
graph TB
    FIRMWARE["Firmware Image<br/>([]byte or io.ReadSeeker)"]
    
    GET_TABLE["GetTableFrom()<br/>pkg/intel/metadata/fit/table.go"]
    FIND_PTR["GetHeadersTableRangeFrom()<br/>Find FIT pointer at -0x40"]
    READ_PTR["Read 8-byte pointer value"]
    CALC_OFFSET["CalculateTailOffsetFromPhysAddr()<br/>Convert physaddr to offset"]
    READ_HDR0["Read first EntryHeaders<br/>Validate '_FIT_   ' magic"]
    CALC_SIZE["Get table size from first entry"]
    READ_TABLE["Read all EntryHeaders<br/>(size * 16 bytes)"]
    PARSE["ParseTable()<br/>Create Table"]
    
    GET_ENTRIES["GetEntriesFrom()<br/>pkg/intel/metadata/fit/get_entries.go"]
    NEW_ENTRY["NewEntry()<br/>For each EntryHeaders"]
    READ_DATA["entryInitDataSegmentBytes()<br/>Read data segment"]
    ENTRIES["Entries<br/>([]Entry)"]
    
    FIRMWARE --> GET_TABLE
    GET_TABLE --> FIND_PTR
    FIND_PTR --> READ_PTR
    READ_PTR --> CALC_OFFSET
    CALC_OFFSET --> READ_HDR0
    READ_HDR0 --> CALC_SIZE
    CALC_SIZE --> READ_TABLE
    READ_TABLE --> PARSE
    
    PARSE --> GET_ENTRIES
    GET_ENTRIES --> NEW_ENTRY
    NEW_ENTRY --> READ_DATA
    READ_DATA --> ENTRIES
```

**Key Functions**:

- `GetTableFrom(io.ReadSeeker)` - Returns the FIT headers table ([pkg/intel/metadata/fit/table.go:255-272]())
- `GetHeadersTableRangeFrom(io.ReadSeeker)` - Locates the FIT table boundaries ([pkg/intel/metadata/fit/table.go:141-247]())
- `GetEntriesFrom(io.ReadSeeker)` - Returns fully parsed FIT entries with data ([pkg/intel/metadata/fit/get_entries.go:19-27]())
- `NewEntry(*EntryHeaders, io.ReadSeeker)` - Creates a full Entry from headers ([pkg/intel/metadata/fit/entry.go:290-304]())

The parsing process:
1. Locate FIT pointer at offset `-0x40` from image end
2. Read the 8-byte physical address pointer
3. Convert physical address to file offset using `CalculateTailOffsetFromPhysAddr`
4. Read first `EntryHeaders` and validate `_FIT_   ` magic in the Address field
5. Extract table size (number of entries) from first entry's Size field
6. Read all entry headers (16 bytes each)
7. For each entry, read the associated data segment from the address specified in the headers

Sources: [pkg/intel/metadata/fit/table.go:255-272](), [pkg/intel/metadata/fit/get_entries.go:14-27](), [pkg/intel/metadata/fit/entry.go:269-304]()

### Injecting and Modifying FIT

The `Entries` type provides methods for recalculating metadata and injecting modified FIT tables back into firmware images:

**Workflow**:
```mermaid
graph LR
    ENTRIES["Entries<br/>(modified entries)"]
    RECALC["RecalculateHeaders()<br/>Fix checksums, sizes"]
    INJECT["InjectTo(io.WriteSeeker)<br/>Write to firmware"]
    
    subgraph "Injection Steps"
        PTR["Write FIT pointer<br/>at -0x40 offset"]
        HDRS["Write all EntryHeaders<br/>at specified offset"]
        DATA["Write data segments<br/>at Address locations"]
    end
    
    ENTRIES --> RECALC
    RECALC --> INJECT
    INJECT --> PTR
    PTR --> HDRS
    HDRS --> DATA
```

**Key Functions**:
- `RecalculateHeaders()` - Updates checksums, sizes, and entry counts ([pkg/intel/metadata/fit/entry.go:91-112]())
- `Inject([]byte, uint64)` - Writes FIT to byte slice ([pkg/intel/metadata/fit/entry.go:155-157]())
- `InjectTo(io.WriteSeeker, uint64)` - Writes FIT to WriteSeeker ([pkg/intel/metadata/fit/entry.go:160-202]())

The injection process writes:
1. The FIT pointer at `-consts.FITPointerOffset` from the end
2. The entry headers table at the specified `headersOffset`
3. Each entry's data segment at the offset corresponding to its Address field

Sources: [pkg/intel/metadata/fit/entry.go:91-202]()

---

## Intel Microcode Updates

### Overview

Intel microcode updates are binary patches loaded by the BIOS/firmware to update the CPU's internal microcode. These updates fix CPU errata, add new features, and address security vulnerabilities. Microcode updates are typically stored as FIT entries (type `0x01`) or embedded directly in UEFI firmware volumes.

Sources: [pkg/intel/microcode/microcode.go:1-168]()

### Microcode Structure

```mermaid
graph TB
    subgraph "Microcode Binary Layout"
        HDR["Header<br/>(48 bytes)"]
        DATA["Data<br/>(variable size)"]
        EXT_HDR["ExtendedSigTable<br/>(optional, 20 bytes)"]
        EXT_SIG["ExtendedSignatures[]<br/>(optional, 12 bytes each)"]
    end
    
    HDR --> DATA
    DATA --> EXT_HDR
    EXT_HDR --> EXT_SIG
    
    subgraph "Header Fields"
        VER["Version (0x1)"]
        REV["Revision"]
        DATE["Date (BCD: MMDDYYYY)"]
        PSIG["ProcessorSignature"]
        CHKSUM["Checksum"]
        LREV["LoaderRevision (0x1)"]
        PFLAGS["ProcessorFlags"]
        DSIZE["DataSize (0=2000)"]
        TSIZE["TotalSize (0=2048)"]
    end
    
    subgraph "ExtendedSignature Fields"
        ESIG["Signature"]
        EPFLAGS["ProcessorFlags"]
        ECHKSUM["Checksum"]
    end
```

**Microcode Structure**:
- `Header` (48 bytes): Metadata including version, revision, date, processor signature, and sizes
- `Data` (variable): Actual microcode binary data (default 2000 bytes if DataSize=0)
- `ExtendedSigTable` (20 bytes, optional): Header for extended signatures
- `ExtendedSignatures` (12 bytes each, optional): Additional processor signatures this update applies to

**Header Fields**:
- **HeaderVersion**: Must be `0x1`
- **HeaderRevision**: Microcode revision number
- **HeaderDate**: BCD-encoded date (MMDDYYYY format)
- **HeaderProcessorSignature**: CPUID signature (family/model/stepping)
- **HeaderProcessorFlags**: Platform ID bits
- **HeaderDataSize**: Size of data section (0 means 2000 bytes)
- **HeaderTotalSize**: Total update size (0 means 2048 bytes)

**Extended Signatures**: Allow a single microcode update to apply to multiple processor models with different CPUID signatures but requiring the same patch.

Sources: [pkg/intel/microcode/microcode.go:19-82]()

### Parsing Microcode

```mermaid
graph TB
    READER["io.Reader<br/>(microcode binary)"]
    PARSE["ParseIntelMicrocode()"]
    
    READ_HDR["Read Header<br/>(48 bytes)"]
    VALIDATE["Validate version,<br/>sizes, alignment"]
    READ_DATA["Read Data<br/>(DataSize bytes)"]
    CALC_CHKSUM1["Calculate checksum<br/>(header + data)"]
    CHECK_EXT["Check if<br/>ExtendedSigTable present"]
    READ_EXT_HDR["Read ExtendedSigTable<br/>(20 bytes)"]
    READ_EXT_SIGS["Read ExtendedSignatures[]<br/>(Count * 12 bytes)"]
    CALC_CHKSUM2["Calculate checksum<br/>(ext table + sigs)"]
    RESULT["*Microcode"]
    
    READER --> PARSE
    PARSE --> READ_HDR
    READ_HDR --> VALIDATE
    VALIDATE --> READ_DATA
    READ_DATA --> CALC_CHKSUM1
    CALC_CHKSUM1 --> CHECK_EXT
    CHECK_EXT -->|"TotalSize > DataSize+48"| READ_EXT_HDR
    CHECK_EXT -->|"No ext table"| RESULT
    READ_EXT_HDR --> READ_EXT_SIGS
    READ_EXT_SIGS --> CALC_CHKSUM2
    CALC_CHKSUM2 --> RESULT
```

**Parsing Function**: `ParseIntelMicrocode(io.Reader)` ([pkg/intel/microcode/microcode.go:85-167]())

**Parsing Steps**:
1. Read 48-byte header using `binary.Read`
2. Validate header fields:
   - Version and LoaderRevision must be `0x1`
   - TotalSize >= DataSize + 48
   - DataSize and TotalSize must be 4-byte aligned
3. Read data section (DataSize bytes, default 2000 if 0)
4. Calculate and verify checksum (sum of all uint32 values must be 0)
5. If TotalSize indicates extended signatures exist:
   - Read ExtendedSigTable (20 bytes)
   - Read ExtendedSignatures (Count * 12 bytes)
   - Calculate and verify extended table checksum

**Checksum Calculation**: Sum all uint32 values in little-endian format. Valid microcode has checksum = 0.

Sources: [pkg/intel/microcode/microcode.go:85-167](), [pkg/intel/microcode/microcode_test.go:12-168]()

### Microcode Update Identification

```go
// Example: Identifying applicable microcode
// HeaderProcessorSignature format: 0xFFFFFF
//   Family = (sig >> 8) & 0xF
//   Model = (sig >> 4) & 0xF  (extended model in bits 19:16)
//   Stepping = sig & 0xF
//
// HeaderProcessorFlags: Bitmap of platform IDs (bit 0-7)
```

The microcode update applies to a CPU if:
1. The CPU's CPUID signature matches `HeaderProcessorSignature` OR one of the `ExtendedSignatures[i].Signature` values
2. The platform ID bit is set in the corresponding `ProcessorFlags` field

Sources: [pkg/intel/microcode/microcode.go:26-60]()

---

## Boot Guard

### Overview

Intel Boot Guard is a hardware-based security technology that verifies the integrity of the BIOS/firmware during boot using cryptographic signatures. Boot Guard uses FIT entries to store key manifests and boot policy manifests, which contain public keys and signed measurements of firmware components.

The `KeySignature` structure in the Boot Guard package provides signature generation and verification functionality.

Sources: [pkg/intel/metadata/bg/key_signature.go:1-82]()

### Key Signature Structure

```mermaid
graph LR
    subgraph "KeySignature"
        VER["Version<br/>(0x10)"]
        KEY["Key<br/>(public key)"]
        SIG["Signature<br/>(cryptographic signature)"]
    end
    
    VER --> KEY
    KEY --> SIG
    
    subgraph "Verification Flow"
        SIGNED_DATA["Signed Data<br/>(firmware component)"]
        EXTRACT_SIG["SignatureData()"]
        EXTRACT_KEY["PubKey()"]
        VERIFY["Verify(pubKey, signedData)"]
        RESULT["Success/Error"]
    end
    
    SIG --> EXTRACT_SIG
    KEY --> EXTRACT_KEY
    SIGNED_DATA --> VERIFY
    EXTRACT_SIG --> VERIFY
    EXTRACT_KEY --> VERIFY
    VERIFY --> RESULT
```

**KeySignature Components**:
- **Version**: Always `0x10` for current Boot Guard specification
- **Key**: Public key (RSA or ECDSA) used for verification
- **Signature**: Cryptographic signature over the signed data

**Key Operations**:
- `Verify(signedData []byte)` - Verifies the signature against signed data ([pkg/intel/metadata/bg/key_signature.go:22-36]())
- `SetSignature(signAlgo, privKey, signedData)` - Generates and sets a signature ([pkg/intel/metadata/bg/key_signature.go:43-51]())
- `SetSignatureAuto(privKey, signedData)` - Auto-detects algorithm from key type ([pkg/intel/metadata/bg/key_signature.go:58-66]())

The verification process:
1. Extract signature data using `Signature.SignatureData()`
2. Extract public key using `Key.PubKey()`
3. Call `Verify()` on the signature with the public key and signed data
4. Returns error if verification fails

Sources: [pkg/intel/metadata/bg/key_signature.go:1-82]()

---

## Address Translation and Physical Mapping

### Physical Address Calculation

Intel firmware uses **physical addresses** rather than file offsets. These addresses represent the memory-mapped location of the SPI flash chip in the CPU's address space. The standard base physical address is `0x100000000` (4GB).

```mermaid
graph TB
    subgraph "Address Space Mapping"
        BASE["BasePhysAddr<br/>0x100000000<br/>(4 GB)"]
        START_ADDR["Firmware Start Address<br/>BasePhysAddr - ImageSize"]
        PHYS_ADDR["Component Physical Address<br/>StartAddr + FileOffset"]
    end
    
    BASE --> START_ADDR
    START_ADDR --> PHYS_ADDR
    
    subgraph "Conversion Functions"
        F1["CalculatePhysAddrFromOffset()<br/>offset, imageSize → physAddr"]
        F2["CalculateOffsetFromPhysAddr()<br/>physAddr, imageSize → offset"]
        F3["CalculateTailOffsetFromPhysAddr()<br/>physAddr → offset from end"]
    end
```

**Address Conversion Functions**:

| Function | Input | Output | Formula |
|----------|-------|--------|---------|
| `CalculatePhysAddrFromOffset` | offset, imageSize | physAddr | `(0x100000000 - imageSize) + offset` |
| `CalculateOffsetFromPhysAddr` | physAddr, imageSize | offset | `physAddr - (0x100000000 - imageSize)` |
| `CalculateTailOffsetFromPhysAddr` | physAddr | offset from end | `0x100000000 - physAddr` |

**Example** (2MB image):
```
ImageSize = 0x200000 (2MB)
StartAddr = 0x100000000 - 0x200000 = 0xFFE00000

Component at file offset 0x1BB0000:
PhysAddr = 0xFFE00000 + 0x1BB0000 = 0xFFBB0000

FIT pointer value 0xFFBB0000:
Offset from end = 0x100000000 - 0xFFBB0000 = 0x450000
File offset = 0x200000 - 0x450000 = 0x1BB0000
```

Sources: [pkg/intel/metadata/fit/calc_offset.go:1-46](), [pkg/intel/metadata/fit/entry_headers.go:148-170]()

### Bounds Checking

The `check` package provides boundary validation for address ranges:

**Error Types**:
- `ErrStartLessThanZero` - Start index is negative
- `ErrEndLessThanStart` - End index is less than start index
- `ErrEndGreaterThanLength` - End index exceeds data length

**Function**: `BytesRange(length, startIdx, endIdx)` validates that `0 <= startIdx <= endIdx < length`

Sources: [pkg/intel/metadata/fit/check/bounds.go:1-34](), [pkg/intel/metadata/fit/check/errors.go:1-41]()

---

## Integration with UEFI Firmware

Intel FIT entries and microcode updates can be embedded within UEFI firmware images:

1. **Microcode in Sections**: Intel microcode updates may be stored as RAW sections within UEFI FFS files ([Diagram 1, "UEFI Integration" box]())
2. **FIT Pointer in Flash**: The FIT pointer is written to the flash descriptor region at a fixed offset ([Diagram 1, "Flash Image Integration" box]())
3. **ACM in BIOS Region**: Authenticated Code Modules referenced by FIT are typically stored in the BIOS region

For details on UEFI firmware structure and how Intel components integrate with firmware volumes, see [UEFI Firmware System](#3).

Sources: High-level architecture diagrams (Diagram 4)

---

# Page: Firmware Interface Table (FIT)

# Firmware Interface Table (FIT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/intel/metadata/fit/calc_offset.go](pkg/intel/metadata/fit/calc_offset.go)
- [pkg/intel/metadata/fit/check/bounds.go](pkg/intel/metadata/fit/check/bounds.go)
- [pkg/intel/metadata/fit/check/errors.go](pkg/intel/metadata/fit/check/errors.go)
- [pkg/intel/metadata/fit/entry.go](pkg/intel/metadata/fit/entry.go)
- [pkg/intel/metadata/fit/entry_headers.go](pkg/intel/metadata/fit/entry_headers.go)
- [pkg/intel/metadata/fit/entry_type.go](pkg/intel/metadata/fit/entry_type.go)
- [pkg/intel/metadata/fit/get_entries.go](pkg/intel/metadata/fit/get_entries.go)
- [pkg/intel/metadata/fit/table.go](pkg/intel/metadata/fit/table.go)

</details>



## Purpose and Scope

This document describes the Firmware Interface Table (FIT) parsing and manipulation system in fiano. FIT is an Intel-specific firmware discovery mechanism that provides a standardized table pointing to various firmware components such as microcode updates, Boot Guard manifests, and startup modules. The FIT implementation in fiano enables reading, parsing, modifying, and injecting FIT entries within firmware images.

For information about Intel microcode and Boot Guard components referenced by FIT entries, see [Intel Microcode and Boot Guard](#6.2). For general UEFI firmware parsing that may contain embedded FIT structures, see [UEFI Parsing Architecture](#3.1).

## FIT Structure Overview

The Firmware Interface Table consists of three main components within a firmware image:

1. **FIT Pointer** - A 64-bit physical address located at a fixed offset from the end of the firmware image
2. **FIT Headers Table** - A contiguous array of 16-byte entry headers referenced by the FIT pointer
3. **Data Segments** - Variable-sized data blocks referenced by individual entry headers

```mermaid
graph TB
    subgraph "Firmware Image Layout"
        START["Firmware Start<br/>Offset 0x0"]
        DATA1["Entry Data Segment 1<br/>(Microcode, ACM, etc.)"]
        DATA2["Entry Data Segment 2"]
        FIT_TABLE["FIT Headers Table<br/>(Array of EntryHeaders)<br/>16 bytes per entry"]
        END_REGION["End Region"]
        FIT_PTR["FIT Pointer<br/>(8 bytes)<br/>At offset -0x40 from end"]
        IMG_END["Image End"]
    END
    
    START --> DATA1
    DATA1 --> DATA2
    DATA2 --> FIT_TABLE
    FIT_TABLE --> END_REGION
    END_REGION --> FIT_PTR
    FIT_PTR --> IMG_END
    
    FIT_PTR -.points to.-> FIT_TABLE
    FIT_TABLE -.references.-> DATA1
    FIT_TABLE -.references.-> DATA2
```

**Sources:** [pkg/intel/metadata/fit/table.go:133-179](), [pkg/intel/metadata/fit/consts/consts.go]()

## FIT Table Discovery

The FIT table location is discovered by reading the FIT pointer from a fixed position and translating it to an offset within the firmware image.

### FIT Pointer Location

The FIT pointer is located at offset `-0x40` bytes from the end of the firmware image. This constant is defined as `consts.FITPointerOffset`.

```mermaid
graph LR
    subgraph "FIT Discovery Process"
        STEP1["Read firmware size"]
        STEP2["Calculate pointer position<br/>size - 0x40"]
        STEP3["Read 64-bit pointer value<br/>(physical address)"]
        STEP4["Convert physical address<br/>to image offset"]
        STEP5["Read first entry header<br/>to get table size"]
        STEP6["Parse all entry headers"]
    end
    
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> STEP5
    STEP5 --> STEP6
```

The discovery process is implemented in `GetHeadersTableRangeFrom()`:

**Sources:** [pkg/intel/metadata/fit/table.go:141-247]()

### Address Translation

FIT uses physical addresses (memory-mapped addresses) that must be translated to image offsets. The base physical address is `0x100000000` (4GB).

| Function | Purpose |
|----------|---------|
| `CalculatePhysAddrFromOffset()` | Converts image offset → physical address |
| `CalculateOffsetFromPhysAddr()` | Converts physical address → image offset |
| `CalculateTailOffsetFromPhysAddr()` | Converts physical address → offset from end |

The translation formula:
- Physical Address = `0x100000000 - imageSize + offset`
- Image Offset = `physicalAddress - (0x100000000 - imageSize)`

**Sources:** [pkg/intel/metadata/fit/calc_offset.go:9-45]()

## Entry Headers Format

Each FIT entry header is exactly 16 bytes and follows the structure defined in `EntryHeaders`:

```mermaid
graph TB
    subgraph "EntryHeaders Structure (16 bytes)"
        ADDR["Address (8 bytes)<br/>Address64<br/>Physical address of data"]
        SIZE["Size (3 bytes)<br/>Uint24<br/>Size in multiples of 16"]
        RSVD["Reserved (1 byte)<br/>Must be 0"]
        VER["Version (2 bytes)<br/>EntryVersion<br/>BCD format (major.minor)"]
        TYPE["Type + ChecksumValid (1 byte)<br/>TypeAndIsChecksumValid<br/>7 bits type, 1 bit C_V"]
        CHKSUM["Checksum (1 byte)<br/>8-bit sum"]
    end
    
    ADDR --> SIZE
    SIZE --> RSVD
    RSVD --> VER
    VER --> TYPE
    TYPE --> CHKSUM
```

**Sources:** [pkg/intel/metadata/fit/entry_headers.go:18-43]()

### EntryHeaders Fields

| Field | Type | Description |
|-------|------|-------------|
| `Address` | `Address64` | Physical address of data segment (must be 16-byte aligned) |
| `Size` | `Uint24` | Data size in multiples of 16 bytes (actual size = `Size << 4`) |
| `Reserved` | `uint8` | Reserved field, always 0 |
| `Version` | `EntryVersion` | BCD version (e.g., 0x0100 = v1.0) |
| `TypeAndIsChecksumValid` | `TypeAndIsChecksumValid` | Bits 0-6: entry type, Bit 7: checksum valid flag |
| `Checksum` | `uint8` | 8-bit checksum of header (sum of all header bytes = 0) |

### Special Fields

**Uint24** - A 24-bit little-endian integer used for the Size field. Provides methods:
- `Uint32()` - Returns the value as uint32
- `SetUint32()` - Sets the value from uint32

**TypeAndIsChecksumValid** - Combines two fields in a single byte:
- `Type()` - Returns the 7-bit entry type (bits 0-6)
- `IsChecksumValid()` - Returns the checksum valid flag (bit 7)
- `SetType()` - Sets the entry type
- `SetIsChecksumValid()` - Sets the checksum valid flag

**Sources:** [pkg/intel/metadata/fit/entry_headers.go:102-127](), [pkg/intel/metadata/fit/entry_headers.go:222-269]()

## Entry Types and Registry

FIT defines multiple entry types for different firmware components. Each type is registered in a type registry that maps entry type IDs to Go struct types.

### Registered Entry Types

| Type ID | Constant | Go Type | Description |
|---------|----------|---------|-------------|
| 0x00 | `EntryTypeFITHeaderEntry` | `EntryFITHeaderEntry` | FIT table metadata (always first entry) |
| 0x01 | `EntryTypeMicrocodeUpdateEntry` | `EntryMicrocodeUpdateEntry` | CPU microcode update |
| 0x02 | `EntryTypeStartupACModuleEntry` | `EntrySACM` | Startup Authenticated Code Module |
| 0x03 | `EntryTypeDiagnosticACModuleEntry` | `EntryDiagnosticACM` | Diagnostic ACM |
| 0x07 | `EntryTypeBIOSStartupModuleEntry` | `EntryBIOSStartupModuleEntry` | BIOS startup module |
| 0x08 | `EntryTypeTPMPolicyRecord` | `EntryTPMPolicyRecord` | TPM policy |
| 0x09 | `EntryTypeBIOSPolicyRecord` | `EntryBIOSPolicyRecord` | BIOS policy |
| 0x0A | `EntryTypeTXTPolicyRecord` | `EntryTXTPolicyRecord` | TXT policy |
| 0x0B | `EntryTypeKeyManifestRecord` | `EntryKeyManifestRecord` | Boot Guard key manifest |
| 0x0C | `EntryTypeBootPolicyManifest` | `EntryBootPolicyManifestRecord` | Boot Guard boot policy manifest |
| 0x10 | `EntryTypeCSESecureBoot` | `EntryCSESecureBoot` | CSE secure boot |
| 0x2D | `EntryTypeFeaturePolicyDeliveryRecord` | `EntryFeaturePolicyDeliveryRecord` | Feature policy delivery |
| 0x2F | `EntryTypeJMPDebugPolicy` | `EntryJMPDebugPolicy` | JMP debug policy |
| 0x7F | `EntryTypeSkip` | `EntrySkip` | Skip entry (padding) |

**Sources:** [pkg/intel/metadata/fit/entry_type.go:18-85]()

### Entry Type Registry

```mermaid
graph TB
    subgraph "Entry Type System"
        ETYPE["EntryType (uint8)<br/>7-bit type code"]
        REG_ID_TO_GO["entryTypeIDToGo<br/>map[EntryType]reflect.Type"]
        REG_GO_TO_ID["entryTypeGoToID<br/>map[reflect.Type]EntryType"]
        ENTRY_IFACE["Entry interface<br/>GetEntryBase()"]
    end
    
    subgraph "Registration"
        REG_FUNC["RegisterEntryType()<br/>Adds type mapping"]
        INIT["init()<br/>Registers all built-in types"]
    end
    
    subgraph "Type Operations"
        NEW_ENTRY["newEntry()<br/>Creates entry by type ID"]
        ENTRY_TYPE_OF["entryTypeOf()<br/>Gets type ID from instance"]
    end
    
    ETYPE --> REG_ID_TO_GO
    ETYPE --> REG_GO_TO_ID
    REG_FUNC --> REG_ID_TO_GO
    REG_FUNC --> REG_GO_TO_ID
    INIT --> REG_FUNC
    REG_ID_TO_GO --> NEW_ENTRY
    REG_GO_TO_ID --> ENTRY_TYPE_OF
    ENTRY_IFACE --> ENTRY_TYPE_OF
```

**Sources:** [pkg/intel/metadata/fit/entry_type.go:49-103]()

## Entry Interface and Base Structure

All FIT entries implement the `Entry` interface and embed `EntryBase` for common functionality.

### Entry Interface

```mermaid
graph TB
    subgraph "Entry Interface Hierarchy"
        ENTRY["Entry<br/>GetEntryBase() *EntryBase"]
        CUSTOM_SIZE["EntryCustomGetDataSegmentSizer<br/>CustomGetDataSegmentSize()"]
        CUSTOM_RECALC["EntryCustomRecalculateHeaderser<br/>CustomRecalculateHeaders()"]
    end
    
    subgraph "Base Implementation"
        ENTRY_BASE["EntryBase struct<br/>Headers: EntryHeaders<br/>DataSegmentBytes: []byte<br/>HeadersErrors: []error"]
    end
    
    subgraph "Concrete Types"
        FIT_HDR["EntryFITHeaderEntry"]
        MICROCODE["EntryMicrocodeUpdateEntry"]
        SACM["EntrySACM"]
        UNKNOWN["EntryUnknown"]
        OTHER["... other entry types"]
    end
    
    ENTRY --> ENTRY_BASE
    ENTRY_BASE --> FIT_HDR
    ENTRY_BASE --> MICROCODE
    ENTRY_BASE --> SACM
    ENTRY_BASE --> UNKNOWN
    ENTRY_BASE --> OTHER
    
    ENTRY -.optional.-> CUSTOM_SIZE
    ENTRY -.optional.-> CUSTOM_RECALC
```

**Sources:** [pkg/intel/metadata/fit/entry.go:19-38]()

### EntryBase Structure

Each entry contains:
- `Headers` - The 16-byte `EntryHeaders` structure
- `DataSegmentBytes` - The actual data referenced by the headers
- `HeadersErrors` - Any errors encountered during parsing

The `EntryBase` structure is embedded in all concrete entry types and provides common functionality for header management and data storage.

**Sources:** [pkg/intel/metadata/fit/entry_base.go]()

## Parsing FIT Entries

The parsing process converts raw firmware bytes into structured `Entry` objects.

### High-Level Parsing Flow

```mermaid
graph TB
    FIRMWARE["Firmware Image<br/>([]byte or io.ReadSeeker)"]
    
    subgraph "Table Discovery"
        GET_TABLE["GetTableFrom()<br/>Locate and parse headers table"]
        FIND_PTR["GetHeadersTableRangeFrom()<br/>Find FIT pointer and range"]
        PARSE_TABLE["ParseTable()<br/>Parse headers array"]
    end
    
    subgraph "Entry Creation"
        TABLE_GET_ENTRIES["Table.GetEntriesFrom()<br/>Convert headers to entries"]
        NEW_ENTRY["NewEntry()<br/>Create typed entry"]
        INIT_DATA["entryInitDataSegmentBytes()<br/>Load data segment"]
    end
    
    subgraph "Output"
        ENTRIES["Entries<br/>[]Entry slice"]
    end
    
    FIRMWARE --> GET_TABLE
    GET_TABLE --> FIND_PTR
    FIND_PTR --> PARSE_TABLE
    PARSE_TABLE --> TABLE_GET_ENTRIES
    TABLE_GET_ENTRIES --> NEW_ENTRY
    NEW_ENTRY --> INIT_DATA
    INIT_DATA --> ENTRIES
```

**Sources:** [pkg/intel/metadata/fit/get_entries.go:14-27](), [pkg/intel/metadata/fit/table.go:249-272]()

### Step-by-Step Parsing

1. **Locate FIT Table** - `GetHeadersTableRangeFrom()` finds the table by reading the FIT pointer at offset `-0x40` from the image end

2. **Parse Headers Table** - `ParseTable()` reads the contiguous array of 16-byte headers

3. **Validate First Entry** - Verifies the first entry contains the magic string `"_FIT_   "` in its Address field

4. **Determine Table Size** - The first entry's Size field indicates the total number of entries

5. **Create Typed Entries** - For each header, `NewEntry()` creates the appropriate typed entry based on the entry type

6. **Load Data Segments** - `entryInitDataSegmentBytes()` loads the data referenced by each header using address translation

**Sources:** [pkg/intel/metadata/fit/entry.go:269-304](), [pkg/intel/metadata/fit/table.go:141-247]()

### Entry Data Segment Loading

Data segments are loaded based on the entry's address and size fields:

```mermaid
graph LR
    ENTRY["Entry with Headers"]
    
    subgraph "Coordinate Calculation"
        GET_OFFSET["getDataSegmentOffset()<br/>Translate physical addr to offset"]
        GET_SIZE["EntryDataSegmentSize()<br/>Calculate data size"]
    end
    
    subgraph "Data Loading"
        COPY["sliceOrCopyBytesFrom()<br/>Extract data from firmware"]
        STORE["Store in DataSegmentBytes"]
    end
    
    ENTRY --> GET_OFFSET
    ENTRY --> GET_SIZE
    GET_OFFSET --> COPY
    GET_SIZE --> COPY
    COPY --> STORE
```

**Sources:** [pkg/intel/metadata/fit/entry.go:230-287]()

## Table Operations

The `Table` type represents a slice of `EntryHeaders` and provides operations for reading, writing, and manipulating the FIT table.

### Table Structure

```mermaid
graph TB
    subgraph "Table Type"
        TABLE["Table<br/>type: []EntryHeaders"]
    end
    
    subgraph "Read Operations"
        GET_ENTRIES["GetEntriesFrom()<br/>Parse full entries with data"]
        FIRST["First()<br/>Find first entry of type"]
        STRING["String()<br/>Human-readable table"]
    end
    
    subgraph "Write Operations"
        WRITE["Write()<br/>Serialize to []byte"]
        WRITE_TO["WriteTo()<br/>Serialize to io.Writer"]
        WRITE_FW["WriteToFirmwareImage()<br/>Update existing table in image"]
    end
    
    TABLE --> GET_ENTRIES
    TABLE --> FIRST
    TABLE --> STRING
    TABLE --> WRITE
    TABLE --> WRITE_TO
    TABLE --> WRITE_FW
```

**Sources:** [pkg/intel/metadata/fit/table.go:19-104]()

### Table Display Format

The `String()` method formats the table for human-readable display:

```
#   | Type                           | Address              | Size     | Version | Checksum valid | Checksum
---------------------------------------------------------------------------------------------------------------
0   | FITHeaderEntry (0x00)          | 0x5f4649545f202020   | 27       | 0x0100  | true           | 175
1   | MicrocodeUpdateEntry (0x01)    | 0xffe3d580           | 114688   | 0x0100  | true           | 213
2   | StartupACModuleEntry (0x02)    | 0xffe44d80           | 114688   | 0x0100  | true           | 77
...
```

**Sources:** [pkg/intel/metadata/fit/table.go:36-53]()

## Injecting and Writing FIT

The `Entries` type provides methods to write a complete FIT (headers + data + pointer) back to a firmware image.

### Injection Process

```mermaid
graph TB
    ENTRIES["Entries<br/>Slice of Entry objects"]
    
    subgraph "Preparation"
        RECALC["RecalculateHeaders()<br/>Update checksums, sizes"]
        UPDATE_FIRST["Update first entry<br/>Set table size"]
    end
    
    subgraph "Write Operations"
        WRITE_PTR["Write FIT pointer<br/>At offset -0x40 from end"]
        WRITE_HDR["Write headers table<br/>At specified offset"]
        WRITE_DATA["Write data segments<br/>At addresses from headers"]
    end
    
    subgraph "Functions"
        INJECT["Inject()<br/>Write to []byte"]
        INJECT_TO["InjectTo()<br/>Write to io.WriteSeeker"]
    end
    
    ENTRIES --> RECALC
    RECALC --> UPDATE_FIRST
    UPDATE_FIRST --> INJECT
    UPDATE_FIRST --> INJECT_TO
    INJECT --> WRITE_PTR
    INJECT --> WRITE_HDR
    INJECT --> WRITE_DATA
    INJECT_TO --> WRITE_PTR
    INJECT_TO --> WRITE_HDR
    INJECT_TO --> WRITE_DATA
```

**Sources:** [pkg/intel/metadata/fit/entry.go:147-202]()

### Header Recalculation

Before writing, entry headers must be recalculated to ensure consistency:

1. **Set Version** - Typically set to `0x0100`
2. **Set Type** - Matches the entry's Go type
3. **Set Size** - Calculated as `len(DataSegmentBytes) >> 4` (divided by 16)
4. **Set Checksum Valid** - Set to `true`
5. **Calculate Checksum** - 8-bit sum of all header bytes

The first entry (FIT header entry) is special - its Size field indicates the total number of entries in the table (not the data size).

**Sources:** [pkg/intel/metadata/fit/entry.go:49-112]()

### Writing Sequence

The `InjectTo()` method performs writes in this order:

1. **Detect Image Size** - Seek to end to get total size
2. **Write FIT Pointer** - At position `imageSize - 0x40`, write the physical address of the headers table
3. **Write Headers** - At the specified `headersOffset`, write all entry headers consecutively
4. **Write Data Sections** - For each entry, write its data segment at the offset corresponding to its Address field

**Sources:** [pkg/intel/metadata/fit/entry.go:160-202]()

## Entry-Specific Implementations

Different entry types have specialized parsing and data handling. The most common types include:

### EntryFITHeaderEntry (Type 0x00)

The first entry in every FIT table. Contains metadata about the table itself:
- Address field contains magic string `"_FIT_   "` (8 bytes)
- Size field contains the total number of entries in the table
- No associated data segment

### EntryMicrocodeUpdateEntry (Type 0x01)

Points to Intel CPU microcode updates. The data segment contains the complete microcode binary in Intel's microcode update format.

### EntrySACM (Type 0x02)

References Startup Authenticated Code Module used for Intel Boot Guard. The data segment contains the ACM binary with headers and code.

### EntryKeyManifestRecord (Type 0x0B)

Points to Boot Guard Key Manifest containing public key hashes and signatures.

### EntryBootPolicyManifestRecord (Type 0x0C)

Points to Boot Guard Boot Policy Manifest defining security policies for the boot process.

**Sources:** [pkg/intel/metadata/fit/entry_*.go files]()

## Custom Entry Behaviors

Entry types can override default behaviors through optional interfaces:

### EntryCustomGetDataSegmentSizer

Allows an entry to provide custom logic for determining its data segment size instead of using the default `Size << 4` calculation.

```
type EntryCustomGetDataSegmentSizer interface {
    CustomGetDataSegmentSize(firmwareImage io.ReadSeeker) (uint64, error)
}
```

### EntryCustomRecalculateHeaderser

Allows an entry to provide custom logic for recalculating its headers before writing.

```
type EntryCustomRecalculateHeaderser interface {
    CustomRecalculateHeaders() error
}
```

When these interfaces are not implemented, the default behaviors apply:
- Data size = `Headers.Size.Uint32() << 4`
- Header recalculation follows the most common rules

**Sources:** [pkg/intel/metadata/fit/entry.go:25-80]()

## Error Handling

Errors during parsing are collected in the `HeadersErrors` field of `EntryBase`. Common errors include:

- Invalid FIT pointer location or value
- Missing magic string `"_FIT_   "` in first entry
- Out-of-bounds data segment references
- Address translation failures
- Checksum validation failures (when `IsChecksumValid()` is true)

The parsing process attempts to be tolerant - it will parse as much as possible and collect errors rather than failing immediately.

**Sources:** [pkg/intel/metadata/fit/entry.go:269-304](), [pkg/intel/metadata/fit/errors.go]()

## Usage Examples

### Reading FIT from Firmware

```go
// From byte slice
entries, err := fit.GetEntries(firmwareBytes)

// From io.ReadSeeker
entries, err := fit.GetEntriesFrom(firmwareReader)

// Access entry data
for idx, entry := range entries {
    base := entry.GetEntryBase()
    fmt.Printf("Entry %d: Type=%s, Size=%d\n", 
        idx, base.Headers.Type(), len(base.DataSegmentBytes))
}
```

### Modifying and Writing FIT

```go
// Parse existing FIT
entries, _ := fit.GetEntries(firmware)

// Modify entry data
microcodeEntry := entries[1].(*fit.EntryMicrocodeUpdateEntry)
microcodeEntry.GetEntryBase().DataSegmentBytes = newMicrocodeData

// Recalculate headers
entries.RecalculateHeaders()

// Write back to firmware at offset 0x1000
entries.Inject(firmware, 0x1000)
```

### Creating New FIT

```go
// Create entries
entries := fit.Entries{
    &fit.EntryFITHeaderEntry{},  // Must be first
    &fit.EntryMicrocodeUpdateEntry{},
    &fit.EntrySACM{},
}

// Set data segments
entries[1].GetEntryBase().DataSegmentBytes = microcodeData
entries[2].GetEntryBase().DataSegmentBytes = acmData

// Recalculate and inject
entries.RecalculateHeaders()
entries.InjectTo(firmwareWriter, 0x1000)
```

**Sources:** [pkg/intel/metadata/fit/get_entries.go:14-27](), [pkg/intel/metadata/fit/entry.go:147-202]()

---

# Page: Intel Microcode and Boot Guard

# Intel Microcode and Boot Guard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/metadata/fit/calc_offset.go](pkg/intel/metadata/fit/calc_offset.go)
- [pkg/intel/metadata/fit/check/bounds.go](pkg/intel/metadata/fit/check/bounds.go)
- [pkg/intel/metadata/fit/check/errors.go](pkg/intel/metadata/fit/check/errors.go)
- [pkg/intel/metadata/fit/entry.go](pkg/intel/metadata/fit/entry.go)
- [pkg/intel/metadata/fit/entry_headers.go](pkg/intel/metadata/fit/entry_headers.go)
- [pkg/intel/metadata/fit/entry_type.go](pkg/intel/metadata/fit/entry_type.go)
- [pkg/intel/metadata/fit/get_entries.go](pkg/intel/metadata/fit/get_entries.go)
- [pkg/intel/metadata/fit/table.go](pkg/intel/metadata/fit/table.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



## Overview

This document describes the Intel-specific firmware components for CPU updates and security verification: **Intel Microcode** and **Boot Guard**. These components are referenced through the Firmware Interface Table (FIT) and provide critical functionality for CPU patch delivery and secure boot verification.

For information about the Firmware Interface Table structure and entry management, see [Firmware Interface Table (FIT)](#6.1). For broader Intel firmware components, see [Intel Firmware System](#6).

**Intel Microcode** enables CPU feature updates and bug fixes without hardware replacement by providing processor-specific patches that modify CPU behavior at runtime. **Boot Guard** provides hardware-based root of trust through cryptographic key verification, ensuring firmware integrity before execution.

Sources: [pkg/intel/microcode/microcode.go:1-168](), [pkg/intel/metadata/bg/key_signature.go:1-82](), [pkg/intel/metadata/fit/entry_type.go:1-115]()

## Intel Microcode Updates

### Microcode Structure

Intel microcode updates follow a binary format with a fixed header, variable-length encrypted data payload, and optional extended signature table. The `Microcode` struct represents a complete microcode update:

```go
type Microcode struct {
    Header                 // 48 bytes fixed header
    Data               []byte
    ExtSigTable        ExtendedSigTable
    ExtendedSignatures []ExtendedSignature
}
```

The microcode header contains essential metadata:

| Field | Type | Description |
|-------|------|-------------|
| `HeaderVersion` | uint32 | Must be 0x1 |
| `HeaderRevision` | uint32 | Microcode update revision |
| `HeaderDate` | uint32 | Release date in BCD format (MMDDYYYY) |
| `HeaderProcessorSignature` | uint32 | CPU family/model/stepping identifier |
| `HeaderChecksum` | uint32 | Checksum of entire update |
| `HeaderLoaderRevision` | uint32 | Must be 0x1 |
| `HeaderProcessorFlags` | uint32 | Platform type mask |
| `HeaderDataSize` | uint32 | Encrypted data size (0 = 2000 bytes default) |
| `HeaderTotalSize` | uint32 | Total update size (0 = 2048 bytes default) |

Sources: [pkg/intel/microcode/microcode.go:19-50]()

### Microcode Parsing

The `ParseIntelMicrocode()` function reads and validates a microcode update from binary data:

```mermaid
graph TD
    A["ParseIntelMicrocode(r io.Reader)"] --> B["Read Header (48 bytes)"]
    B --> C["Validate Header Fields"]
    C --> D{"Version == 1 AND<br/>LoaderRev == 1?"}
    D -->|No| E["Return Error:<br/>invalid version"]
    D -->|Yes| F["Calculate Sizes"]
    F --> G["Read Data Payload"]
    G --> H["Calculate Checksum"]
    H --> I{"Checksum == 0?"}
    I -->|No| J["Return Error:<br/>checksum failed"]
    I -->|Yes| K{"Has Extended<br/>Signature Table?"}
    K -->|No| L["Return Microcode"]
    K -->|Yes| M["Read ExtSigTable"]
    M --> N["Read Extended Signatures"]
    N --> O["Validate ExtTable Checksum"]
    O --> L
```

Sources: [pkg/intel/microcode/microcode.go:84-167]()

**Key validation checks performed**:

1. **Size validation**: `TotalSize >= DataSize + sizeof(Header)` [pkg/intel/microcode/microcode.go:93-95]()
2. **Version check**: `HeaderVersion == 1 && HeaderLoaderRevision == 1` [pkg/intel/microcode/microcode.go:96-98]()
3. **Alignment**: Data and total sizes must be 32-bit aligned [pkg/intel/microcode/microcode.go:99-104]()
4. **Primary checksum**: Sum of all 32-bit words in header + data must equal 0 [pkg/intel/microcode/microcode.go:111-127]()
5. **Extended table checksum**: If present, sum of extended signature table entries must equal 0 [pkg/intel/microcode/microcode.go:154-164]()

Sources: [pkg/intel/microcode/microcode.go:84-167]()

### Extended Signatures

Microcode updates can support multiple processor signatures through the extended signature mechanism. This allows a single microcode binary to apply to multiple CPU variants:

```mermaid
graph LR
    subgraph "Microcode Update File"
        H["Header<br/>(Primary Signature)"]
        D["Encrypted Data<br/>(2000+ bytes)"]
        EST["ExtSigTable<br/>(Count, Checksum)"]
        ES1["ExtSig[0]<br/>(CPU Sig #2)"]
        ES2["ExtSig[1]<br/>(CPU Sig #3)"]
        ESN["ExtSig[N]<br/>(CPU Sig #N+1)"]
    end
    
    H --> D
    D --> EST
    EST --> ES1
    ES1 --> ES2
    ES2 --> ESN
```

Each `ExtendedSignature` contains:
- `Signature`: Alternative processor signature (CPUID family/model/stepping)
- `ProcessorFlags`: Platform type mask for this signature
- `Checksum`: Verification value for this entry

Sources: [pkg/intel/microcode/microcode.go:52-66](), [pkg/intel/microcode/microcode.go:133-143]()

## Boot Guard Key Signatures

### Boot Guard Overview

Intel Boot Guard provides hardware-rooted security by verifying firmware authenticity before execution. The verification relies on cryptographic signatures embedded in FIT entries, particularly:

- **Key Manifests** (FIT entry type 0x0B): Contain public keys
- **Boot Policy Manifests** (FIT entry type 0x0C): Define boot policies and firmware component hashes
- **Startup ACM** (FIT entry type 0x02): Authenticated Code Module that performs verification

Sources: [pkg/intel/metadata/fit/entry_type.go:20-34]()

### KeySignature Structure

The `KeySignature` struct encapsulates a public key and its associated signature:

```go
type KeySignature struct {
    Version   uint8     // Must be 0x10
    Key       Key       // Public key (RSA/ECDSA)
    Signature Signature // Cryptographic signature
}
```

This structure enables:
1. **Key distribution**: Public keys embedded in firmware
2. **Signature verification**: Validates signed data against embedded keys
3. **Chain of trust**: Multiple KeySignatures can form verification chains

Sources: [pkg/intel/metadata/bg/key_signature.go:14-19]()

### Signature Verification Flow

The Boot Guard verification process uses `KeySignature.Verify()`:

```mermaid
graph TD
    A["KeySignature.Verify(signedData)"] --> B["Extract Signature Data"]
    B --> C["sig.SignatureData()"]
    C --> D{"Valid Signature<br/>Format?"}
    D -->|No| E["Return Error"]
    D -->|Yes| F["Extract Public Key"]
    F --> G["ks.Key.PubKey()"]
    G --> H{"Valid Public<br/>Key?"}
    H -->|No| E
    H -->|Yes| I["sig.Verify(pubKey, signedData)"]
    I --> J{"Signature<br/>Matches?"}
    J -->|No| K["Return Error:<br/>verification failed"]
    J -->|Yes| L["Return Success"]
```

Sources: [pkg/intel/metadata/bg/key_signature.go:22-36]()

**Algorithm Support**: Boot Guard supports multiple signature algorithms, automatically detected from the key type:
- RSA with various key sizes (2048, 3072, 4096 bits)
- ECDSA with various curves
- SHA-256, SHA-384 hash algorithms

The signature algorithm is detected automatically based on the private/public key type passed to signing or verification functions.

Sources: [pkg/intel/metadata/bg/key_signature.go:43-51]()

### Signature Generation

Creating Boot Guard signatures involves three methods with different use cases:

```mermaid
graph LR
    subgraph "Signature Creation Methods"
        A["SetSignature<br/>(algo, privKey, data)"] -->|"Explicit algorithm"| D["Generate Signature"]
        B["SetSignatureAuto<br/>(privKey, data)"] -->|"Auto-detect algo"| D
        C["FillSignature<br/>(algo, pubKey, data, hash)"] -->|"External signature"| E["Fill Signature"]
    end
    
    D --> F["KeySignature<br/>(Key + Signature)"]
    E --> F
```

**Method comparison**:

| Method | Use Case | Key Input | Algorithm |
|--------|----------|-----------|-----------|
| `SetSignature()` | Sign with specific algorithm | Private key | Specified |
| `SetSignatureAuto()` | Sign with auto-detection | Private key | Auto-detected |
| `FillSignature()` | Import existing signature | Public key | Specified |

Sources: [pkg/intel/metadata/bg/key_signature.go:38-82]()

## FIT Integration

### Microcode FIT Entries

Microcode updates are referenced in the Firmware Interface Table through entry type 0x01 (`EntryTypeMicrocodeUpdateEntry`). The FIT entry header points to the microcode binary location in firmware.

```mermaid
graph TB
    subgraph "Firmware Image"
        FIT["FIT Table<br/>(Near end of image)"]
        MC1["Microcode Update #1<br/>(sig=0x906a3, pf=0x80)"]
        MC2["Microcode Update #2<br/>(sig=0x906a4, pf=0x80)"]
        MC3["Microcode Update #3<br/>(sig=0xa0652, pf=0x20)"]
    end
    
    FIT -->|"EntryHeaders<br/>Type=0x01<br/>Address=PhysAddr"| MC1
    FIT -->|"EntryHeaders<br/>Type=0x01<br/>Address=PhysAddr"| MC2
    FIT -->|"EntryHeaders<br/>Type=0x01<br/>Address=PhysAddr"| MC3
```

Each microcode FIT entry contains:
- **Address**: Physical address of microcode binary in memory-mapped flash
- **Size**: Number of 16-byte blocks (multiply by 16 for actual size)
- **Version**: Microcode revision from header
- **Checksum**: Entry checksum (not microcode checksum)

Sources: [pkg/intel/metadata/fit/entry_type.go:21](), [pkg/intel/metadata/fit/entry_headers.go:22-43]()

### Boot Guard FIT Entries

Boot Guard uses multiple FIT entry types for its security infrastructure:

| Entry Type | ID | Purpose | Data Location |
|------------|-----|---------|---------------|
| Startup ACM | 0x02 | Initial verification code | Physical address in flash |
| Key Manifest | 0x0B | Root public keys | Physical address in flash |
| Boot Policy Manifest | 0x0C | Boot policies + hashes | Physical address in flash |

```mermaid
graph TD
    subgraph "Boot Guard Verification Chain"
        CPU["CPU<br/>(Hardware Root)"] --> SACM["Startup ACM<br/>(FIT Type 0x02)"]
        SACM --> KM["Key Manifest<br/>(FIT Type 0x0B)"]
        KM --> BPM["Boot Policy Manifest<br/>(FIT Type 0x0C)"]
        BPM --> IBB["Initial Boot Block<br/>(Verified Firmware)"]
    end
    
    CPU -.->|"Embedded in CPU"| CPUKEY["CPU Key Hash"]
    CPUKEY -.->|"Verifies"| SACM
    SACM -.->|"Contains"| ACMPUB["ACM Public Key"]
    ACMPUB -.->|"Verifies"| KM
    KM -.->|"Contains KeySignature"| KMPUB["KM Public Key"]
    KMPUB -.->|"Verifies"| BPM
    BPM -.->|"Contains hashes"| IBBHASH["IBB Hash"]
    IBBHASH -.->|"Verifies"| IBB
```

Sources: [pkg/intel/metadata/fit/entry_type.go:22-30](), [pkg/intel/metadata/bg/key_signature.go:14-36]()

### Physical Address Calculation

FIT entries use physical addresses (mapped SPI flash addresses) rather than offsets. The conversion between offset and physical address uses a base address of `0x100000000`:

**Offset → Physical Address**:
```
physAddr = (0x100000000 - imageSize) + offset
```

**Physical Address → Offset**:
```
offset = physAddr - (0x100000000 - imageSize)
```

**Example** (2MB image):
- Offset 0x1BB000 → Physical address 0xFFBB0000
- Physical address 0xFFFFFFFC → Offset 0x1FFFFC

Sources: [pkg/intel/metadata/fit/calc_offset.go:9-45](), [pkg/intel/metadata/fit/entry_headers.go:148-166]()

### Entry Data Segment Retrieval

When parsing FIT entries, the data segment (e.g., microcode binary or Boot Guard manifest) is loaded from the firmware image:

```mermaid
graph LR
    A["FIT Entry Headers"] --> B["Address Field<br/>(Physical)"]
    B --> C["CalculateOffsetFromPhysAddr()"]
    C --> D["Firmware Offset"]
    D --> E["Size Field<br/>(Multiple of 16)"]
    E --> F["Size * 16 = Byte Count"]
    F --> G["Read firmware[offset:offset+size]"]
    G --> H["DataSegmentBytes"]
```

The data extraction process in `entryInitDataSegmentBytes()`:
1. Calculate offset from physical address using firmware size
2. Calculate byte count from entry size field (multiply by 16)
3. Copy or slice data from firmware image
4. Store in `EntryBase.DataSegmentBytes`

Sources: [pkg/intel/metadata/fit/entry.go:269-287](), [pkg/intel/metadata/fit/entry_headers.go:369-386]()

## Implementation Details

### Microcode Entry Type Registration

The FIT system registers microcode as a known entry type during initialization:

```go
RegisterEntryType(EntryTypeMicrocodeUpdateEntry, &EntryMicrocodeUpdateEntry{})
```

This enables automatic parsing when FIT tables are scanned. The `EntryType` value 0x01 maps to the concrete `EntryMicrocodeUpdateEntry` struct.

Sources: [pkg/intel/metadata/fit/entry_type.go:72](), [pkg/intel/metadata/fit/entry_type.go:58-68]()

### Checksum Calculation

**Microcode Checksum**: Sum of all 32-bit little-endian words in (header + data) must equal zero. The checksum field in the header is set such that this sum equals zero.

**FIT Entry Checksum**: Different from microcode checksum. Calculated over the 16-byte entry header using `EntryHeaders.CalculateChecksum()`. The sum of all bytes in the header must equal zero when bit "C_V" (checksum valid) is set.

Sources: [pkg/intel/microcode/microcode.go:111-127](), [pkg/intel/metadata/fit/entry_headers.go:349-366]()

### Size Field Encoding

Both microcode and FIT entries use specific size encodings:

- **FIT Entry Size**: 24-bit field representing multiples of 16 bytes. Actual size = `Size.Uint32() << 4`
- **Microcode DataSize**: 32-bit field in bytes. Value 0 defaults to 2000 bytes
- **Microcode TotalSize**: 32-bit field in bytes. Value 0 defaults to 2048 bytes

Sources: [pkg/intel/metadata/fit/entry_headers.go:102-127](), [pkg/intel/microcode/microcode.go:68-82]()

### Extended Signature Table Format

When `TotalSize > DataSize + sizeof(Header)`, remaining space contains:

```
[ExtSigTable] (20 bytes)
  - Count: uint32        (number of signatures)
  - Checksum: uint32     (verification)
  - Reserved: [3]uint32  (must be zero)

[ExtendedSignature] * Count (12 bytes each)
  - Signature: uint32      (processor signature)
  - ProcessorFlags: uint32 (platform mask)
  - Checksum: uint32       (verification)
```

Sources: [pkg/intel/microcode/microcode.go:52-66](), [pkg/intel/microcode/microcode.go:133-143]()

---

# Page: Coreboot Firmware System

# Coreboot Firmware System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/golangci-lint.yml](.github/workflows/golangci-lint.yml)
- [.golangci.yml](.golangci.yml)
- [cmds/cbfs/cbfs.go](cmds/cbfs/cbfs.go)
- [cmds/cbfs/cbfs_test.go](cmds/cbfs/cbfs_test.go)
- [cmds/cbfs/testdata/coreboot.rom](cmds/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/cbfs.go](pkg/cbfs/cbfs.go)
- [pkg/cbfs/data.go](pkg/cbfs/data.go)
- [pkg/cbfs/empty.go](pkg/cbfs/empty.go)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/fns.go](pkg/cbfs/fns.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/master.go](pkg/cbfs/master.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



The Coreboot Firmware System provides support for parsing, analyzing, and manipulating Coreboot File System (CBFS) images. CBFS is an alternative firmware file system used in open-source coreboot firmware as a replacement for traditional BIOS implementations. This system enables inspection of CBFS images, extraction of firmware components, and modification operations.

For UEFI firmware parsing, see [UEFI Firmware System](#3). For Intel-specific firmware components, see [Intel Firmware System](#6).

## Overview

CBFS organizes firmware components into a file system structure embedded within a flash image. Each CBFS file has a header with metadata (type, size, compression) followed by the actual data. The system relies on Flash Map (FMAP) metadata to locate the COREBOOT region within the overall flash image, then parses individual files within that region.

The fiano implementation provides:
- Image-level parsing and reconstruction via the `Image` structure
- Type-specific file readers registered in a `SegReader` registry
- Compression support (LZMA, LZ4) for file data
- Command-line tools for inspection and extraction
- Modification operations (file removal)

Sources: [pkg/cbfs/types.go:1-332](), [pkg/cbfs/image.go:1-206]()

## CBFS Architecture

```mermaid
graph TB
    subgraph "Flash Image Structure"
        FlashImg["Flash Image<br/>(ROM file)"]
        FMAP["FMAP Metadata<br/>Flash Map Areas"]
        CorebootArea["COREBOOT Area<br/>fmap.Area"]
    end
    
    subgraph "CBFS Image - pkg/cbfs/types.go:323"
        Image["Image struct"]
        ImageFMAP["FMAP *fmap.FMap"]
        ImageArea["Area *fmap.Area"]
        ImageSegs["Segs []ReadWriter"]
        ImageData["Data []byte"]
    end
    
    subgraph "CBFS Files"
        MasterFile["Master Header<br/>TypeMaster (0x2)"]
        StageFile["Stage Files<br/>TypeStage (0x11)"]
        PayloadFile["Payload Files<br/>TypeSELF (0x20)"]
        RawFile["Raw Files<br/>TypeRaw (0x50)"]
        EmptyFile["Empty Space<br/>TypeDeleted (0x0/0xFFFFFFFF)"]
    end
    
    FlashImg --> FMAP
    FMAP --> CorebootArea
    CorebootArea --> Image
    
    Image --> ImageFMAP
    Image --> ImageArea
    Image --> ImageSegs
    Image --> ImageData
    
    ImageSegs --> MasterFile
    ImageSegs --> StageFile
    ImageSegs --> PayloadFile
    ImageSegs --> RawFile
    ImageSegs --> EmptyFile
```

Sources: [pkg/cbfs/types.go:323-331](), [pkg/cbfs/image.go:34-104]()

## Core Data Structures

### Image Structure

The `Image` struct represents a complete CBFS image and serves as the primary interface for all operations.

| Field | Type | Description |
|-------|------|-------------|
| `Segs` | `[]ReadWriter` | Ordered list of CBFS files in the image |
| `FMAP` | `*fmap.FMap` | Flash map structure containing area definitions |
| `FMAPMetadata` | `*fmap.Metadata` | Flash map metadata |
| `Area` | `*fmap.Area` | Pointer to the COREBOOT area within FMAP |
| `Data` | `[]byte` | Complete flash image binary data |

Sources: [pkg/cbfs/types.go:323-331]()

### File Structure

Each CBFS file consists of a header, optional attributes, and data.

```mermaid
graph LR
    subgraph "File Structure - pkg/cbfs/types.go:98"
        FileHdr["FileHeader<br/>24 bytes fixed"]
        FileName["Name<br/>variable length"]
        FileAttr["Attr []byte<br/>optional attributes"]
        FileData["FData []byte<br/>file contents"]
    end
    
    FileHdr --> FileName
    FileName --> FileAttr
    FileAttr --> FileData
    
    subgraph "FileHeader Fields - :90-96"
        Magic["Magic [8]byte<br/>'LARCHIVE'"]
        Size["Size uint32"]
        Type["Type FileType"]
        AttrOff["AttrOffset uint32"]
        SubHdrOff["SubHeaderOffset uint32"]
    end
    
    FileHdr --> Magic
    FileHdr --> Size
    FileHdr --> Type
    FileHdr --> AttrOff
    FileHdr --> SubHdrOff
```

Sources: [pkg/cbfs/types.go:90-104](), [pkg/cbfs/file.go:33-67]()

## File Type System

CBFS supports multiple file types, each with specific semantics and data formats. The system uses a registry pattern to associate types with readers.

### File Type Constants

| Constant | Value | Description |
|----------|-------|-------------|
| `TypeMaster` | 0x2 | CBFS master header with configuration |
| `TypeStage` | 0x11 | Executable stage (compressed code) |
| `TypeLegacyStage` | 0x10 | Legacy stage format |
| `TypeSELF` | 0x20 | Simple Executable and Linkable Format (payload) |
| `TypeRaw` | 0x50 | Raw binary data |
| `TypeBootBlock` | 0x1 | Boot block code |
| `TypeMicroCode` | 0x53 | CPU microcode updates |
| `TypeOptionRom` | 0x30 | Option ROM images |
| `TypeDeleted` | 0x0 | Deleted/empty space marker |
| `TypeDeleted2` | 0xFFFFFFFF | Alternative empty space marker |

Sources: [pkg/cbfs/types.go:36-61]()

### ReadWriter Interface and Registry

```mermaid
graph TB
    subgraph "Type Registry System"
        RWInterface["ReadWriter interface<br/>pkg/cbfs/types.go:316-321"]
        GetFile["GetFile() *File"]
        ReadMethod["Read(io.ReadSeeker) error"]
        WriteMethod["Write(io.Writer) error"]
        StringMethod["String() string"]
        
        RWInterface --> GetFile
        RWInterface --> ReadMethod
        RWInterface --> WriteMethod
        RWInterface --> StringMethod
    end
    
    subgraph "SegReader Registry - :17-32"
        SegReader["SegReader struct"]
        SegType["Type FileType"]
        SegNew["New func(*File) (ReadWriter, error)"]
        SegName["Name string"]
        
        SegReader --> SegType
        SegReader --> SegNew
        SegReader --> SegName
        
        Registry["SegReaders map[FileType]*SegReader"]
        RegisterFunc["RegisterFileReader()"]
    end
    
    subgraph "Concrete Implementations"
        MasterRec["MasterRecord<br/>pkg/cbfs/master.go:19-23"]
        StageRec["StageRecord<br/>pkg/cbfs/stage.go:67-70"]
        PayloadRec["PayloadRecord<br/>pkg/cbfs/payload.go:20-23"]
        EmptyRec["EmptyRecord<br/>pkg/cbfs/empty.go:21-28"]
    end
    
    RWInterface -.implements.-> MasterRec
    RWInterface -.implements.-> StageRec
    RWInterface -.implements.-> PayloadRec
    RWInterface -.implements.-> EmptyRec
    
    RegisterFunc --> Registry
    Registry --> SegReader
    SegNew --> RWInterface
```

Sources: [pkg/cbfs/types.go:17-32,316-321](), [pkg/cbfs/master.go:13-23](), [pkg/cbfs/stage.go:13-19,67-70](), [pkg/cbfs/payload.go:14-23](), [pkg/cbfs/empty.go:12-28]()

## Image Parsing Flow

The `NewImage` function orchestrates the parsing of a CBFS image by locating the COREBOOT region and iterating through files.

```mermaid
graph TD
    Start["NewImage(rs io.ReadSeeker)"]
    ReadAll["Read entire image<br/>io.ReadAll()"]
    ParseFMAP["fmap.Read()<br/>Parse FMAP structure"]
    FindArea["Find 'COREBOOT' area<br/>iterate f.Areas"]
    
    LoopStart["offset = 0"]
    SeekFile["Seek to offset"]
    ParseFile["NewFile(r)<br/>Parse file header"]
    CheckMagic{"Magic found?"}
    Advance16["offset += 16<br/>(align search)"]
    
    LookupType["Lookup SegReaders[f.Type]"]
    CreateReader["sr.New(f)<br/>Create ReadWriter"]
    ReadData["s.Read()<br/>Parse type-specific data"]
    AppendSeg["i.Segs = append(i.Segs, s)"]
    AlignOffset["offset = (offset + 15) & ^15<br/>(16-byte align)"]
    CheckEnd{"offset < Area.Size?"}
    
    ReturnImage["return *Image"]
    
    Start --> ReadAll
    ReadAll --> ParseFMAP
    ParseFMAP --> FindArea
    FindArea --> LoopStart
    
    LoopStart --> SeekFile
    SeekFile --> ParseFile
    ParseFile --> CheckMagic
    CheckMagic -->|No| Advance16
    Advance16 --> CheckEnd
    CheckMagic -->|Yes| LookupType
    
    LookupType --> CreateReader
    CreateReader --> ReadData
    ReadData --> AppendSeg
    AppendSeg --> AlignOffset
    AlignOffset --> CheckEnd
    
    CheckEnd -->|Yes| SeekFile
    CheckEnd -->|No| ReturnImage
```

Sources: [pkg/cbfs/image.go:34-104]()

## Compression Support

CBFS files can be compressed to reduce storage space. Compression is indicated through file attributes.

| Compression Type | Value | Implementation |
|------------------|-------|----------------|
| `None` | 0 | No compression |
| `LZMA` | 1 | LZMA compression via `pkg/compression` |
| `LZ4` | 2 | LZ4 compression via `pkg/compression` |

The `File.Compression()` method inspects file attributes to determine the compression type, and `File.Decompress()` handles decompression transparently.

Sources: [pkg/cbfs/types.go:19-25](), [pkg/cbfs/file.go:166-197]()

## File Attributes

Files can have variable-length attribute lists that provide additional metadata. Attributes are identified by tags.

```mermaid
graph LR
    AttrList["Attribute List<br/>File.Attr []byte"]
    
    subgraph "Attribute Types - pkg/cbfs/types.go:122-132"
        Compressed["Compressed (0x42435a4c)<br/>FileAttrCompression"]
        Hash["Hash (0x68736148)<br/>FileAttrHash"]
        Position["PSCB (0x42435350)<br/>FileAttrPos"]
        Alignment["ALCB (0x42434c41)<br/>FileAttrAlign"]
        StageHdr["SHCB (0x53746748)<br/>FileAttrStageHeader"]
    end
    
    AttrList --> Compressed
    AttrList --> Hash
    AttrList --> Position
    AttrList --> Alignment
    AttrList --> StageHdr
```

Sources: [pkg/cbfs/types.go:114-166](), [pkg/cbfs/file.go:131-164]()

## Command-Line Tool

The `cbfs` command provides inspection and extraction capabilities for CBFS images.

```mermaid
graph TD
    CLI["cbfs command<br/>cmds/cbfs/cbfs.go"]
    
    Open["cbfs.Open(filename)<br/>Open and parse image"]
    
    ListCmd["list command<br/>Display all files"]
    JSONCmd["json command<br/>JSON output"]
    ExtractCmd["extract command<br/>Extract to directory"]
    
    ListOut["i.String()<br/>Formatted table output"]
    JSONOut["json.MarshalIndent(i)<br/>Structured output"]
    ExtractLoop["Iterate i.Segs<br/>Write decompressed files"]
    
    CLI --> Open
    Open --> ListCmd
    Open --> JSONCmd
    Open --> ExtractCmd
    
    ListCmd --> ListOut
    JSONCmd --> JSONOut
    ExtractCmd --> ExtractLoop
```

**Usage Examples:**

```bash
# List all files in CBFS image
cbfs firmware.rom list

# Export to JSON for processing
cbfs firmware.rom json > cbfs.json

# Extract all files to directory
cbfs firmware.rom extract output_dir/
```

Sources: [cmds/cbfs/cbfs.go:26-86]()

## Image Modification

The `Image` structure supports modification operations, primarily file removal.

### Remove Operation

The `Image.Remove(name)` method removes a file by name and consolidates adjacent empty space. The removal process:

1. Locates the file by name in `Segs`
2. Cannot remove the master header (index 0) or final bootblock
3. Merges with adjacent deleted entries to create a single empty record
4. Updates the segment list with the consolidated empty space

After modification, `Image.Update()` writes changes back to the `Data` field, and `Image.WriteFile()` persists to disk.

Sources: [pkg/cbfs/image.go:164-205](), [pkg/cbfs/image.go:113-138](), [pkg/cbfs/image.go:106-111]()

## Key Functions and Entry Points

| Function | File | Purpose |
|----------|------|---------|
| `NewImage(rs io.ReadSeeker)` | pkg/cbfs/image.go:34 | Parse CBFS image from reader |
| `Open(name string)` | pkg/cbfs/cbfs.go:9 | Open and parse CBFS file |
| `NewFile(r io.ReadSeeker)` | pkg/cbfs/file.go:33 | Parse single CBFS file header |
| `RegisterFileReader(f *SegReader)` | pkg/cbfs/image.go:25 | Register type-specific reader |
| `Image.Remove(name string)` | pkg/cbfs/image.go:164 | Remove file from image |
| `Image.Update()` | pkg/cbfs/image.go:115 | Write modifications to Data |
| `Image.WriteFile(name, perm)` | pkg/cbfs/image.go:106 | Save image to file |
| `File.Compression()` | pkg/cbfs/file.go:168 | Get compression type |
| `File.Decompress()` | pkg/cbfs/file.go:185 | Decompress file data |

Sources: [pkg/cbfs/image.go:1-206](), [pkg/cbfs/cbfs.go:9-16](), [pkg/cbfs/file.go:33-197]()

## Integration with FMAP

CBFS relies on the Flash Map (FMAP) system to locate the COREBOOT region within a flash image. The parsing flow:

1. `fmap.Read()` locates and parses the FMAP structure
2. `NewImage()` searches for an area named "COREBOOT"
3. All CBFS parsing occurs within this area's offset and size boundaries
4. The `Image.Area` field maintains a reference to the COREBOOT area

This integration allows CBFS to coexist with other firmware regions (ME, BIOS, etc.) in a single flash image.

Sources: [pkg/cbfs/image.go:42-57]()

## Related Pages

For detailed information on specific topics, see:
- [CBFS Image Format](#7.1) - In-depth explanation of image structure and master records
- [CBFS File Types and Operations](#7.2) - Detailed guide to file types, compression, and operations
- [Command-Line Tools](#2) - Overview of all fiano command-line utilities
- [fmap - Flash Map Parser](#2.2) - Details on FMAP parsing and structure

---

# Page: CBFS Image Format

# CBFS Image Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.golangci.yml](.golangci.yml)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



## Purpose and Scope

This page describes the CBFS (Coreboot File System) image format as implemented in the fiano codebase. It covers the overall image structure, master header format, file layout rules, and the data structures used to represent CBFS images in memory. For details about specific CBFS file types (Payload, Stage, Raw, etc.) and operations on CBFS images, see [CBFS File Types and Operations](#7.2).

## CBFS Image Overview

CBFS is a simple, flat file system designed for firmware storage. A CBFS image consists of a master header followed by a sequence of file records, aligned on 16-byte boundaries. Unlike hierarchical file systems, CBFS files are stored sequentially in a flat namespace.

**Key Characteristics:**
- **Flat structure**: No directory hierarchy, files are stored sequentially
- **FMAP integration**: CBFS regions are identified using Flash Map (FMAP) metadata
- **Fixed alignment**: All file records are aligned to 16-byte boundaries (defined by `Alignment` constant at 64 bytes)
- **Big-endian encoding**: Most structures use big-endian byte order (except stage headers which use little-endian)
- **Master header**: First file in the image is always the master header describing the CBFS properties

Sources: [pkg/cbfs/types.go:1-332](), [pkg/cbfs/image.go:1-206]()

## Image Container Structure

CBFS images are stored within flash regions identified by FMAP (Flash Map) metadata. The image parsing process first locates the FMAP structure, then finds the "COREBOOT" area within it.

```mermaid
graph TB
    subgraph FlashImage["Flash Image (Binary File)"]
        FMAP["FMAP Header<br/>Flash Map Metadata"]
        OtherRegions["Other Flash Regions<br/>(ME, BIOS, etc.)"]
        CBFSRegion["COREBOOT Region<br/>(CBFS Area)"]
    end
    
    subgraph CBFSArea["COREBOOT Area Detail"]
        Master["Master Header File<br/>Type: TypeMaster (0x2)"]
        File1["File Record 1<br/>Type: TypeStage/TypeSELF/etc."]
        File2["File Record 2"]
        FileN["File Record N"]
        Align1["16-byte alignment padding"]
        Align2["16-byte alignment padding"]
        BootBlock["Boot Block<br/>Type: TypeBootBlock (0x1)<br/>(x86 only, at end)"]
    end
    
    FMAP --> CBFSRegion
    CBFSRegion --> Master
    Master --> Align1
    Align1 --> File1
    File1 --> Align2
    Align2 --> File2
    File2 --> FileN
    FileN --> BootBlock
```

**Image struct in code** ([pkg/cbfs/types.go:323-331]()):
```go
type Image struct {
    Segs []ReadWriter       // Parsed file records
    FMAP *fmap.FMap         // Flash map structure
    FMAPMetadata *fmap.Metadata
    Area *fmap.Area         // Pointer to COREBOOT area
    Data []byte             // Raw image bytes
}
```

The `NewImage()` function ([pkg/cbfs/image.go:34-104]()) performs these steps:
1. Read entire image into memory
2. Parse FMAP structure using `fmap.Read()`
3. Locate "COREBOOT" area within FMAP
4. Scan the area for file records at 16-byte intervals
5. Parse each file using registered `SegReader` handlers

Sources: [pkg/cbfs/image.go:34-104](), [pkg/cbfs/types.go:323-331]()

## Master Header Structure

The master header is always the first file in a CBFS image (Type `TypeMaster` = 0x2). It contains metadata describing the entire CBFS filesystem properties.

```mermaid
graph TB
    subgraph MasterFile["Master Header File"]
        FileHdr["FileHeader<br/>Magic: 'LARCHIVE'<br/>Type: TypeMaster (0x2)<br/>Size: 32 bytes"]
        Name["Name field<br/>(variable length, null-terminated)"]
        Attrs["Attributes<br/>(if AttrOffset != 0)"]
        MasterData["MasterHeader Data<br/>(32 bytes)"]
    end
    
    subgraph MasterHeaderFields["MasterHeader Fields (32 bytes)"]
        Magic["Magic: HeaderMagic (0x4F524243)"]
        Version["Version: HeaderV2 (0x31313132)"]
        RomSize["RomSize: Total ROM size"]
        BootBlockSize["BootBlockSize: Size of boot block"]
        Align["Align: File alignment (64 bytes)"]
        Offset["Offset: Offset to first file"]
        Arch["Architecture: X86 (1) or ARM (0x10)"]
    end
    
    FileHdr --> Name
    Name --> Attrs
    Attrs --> MasterData
    MasterData -.contains.-> Magic
    MasterData -.contains.-> Version
    MasterData -.contains.-> RomSize
    MasterData -.contains.-> BootBlockSize
    MasterData -.contains.-> Align
    MasterData -.contains.-> Offset
    MasterData -.contains.-> Arch
```

**Key constants** ([pkg/cbfs/types.go:63-69]()):
- `HeaderMagic = 0x4F524243` - Master header magic value
- `HeaderV1 = 0x31313131` - Version 1 identifier
- `HeaderV2 = 0x31313132` - Version 2 identifier (current)
- `HeaderVersion = HeaderV2` - Current version
- `Alignment = 64` - File alignment in bytes
- `MasterHeaderLen = 32` - Size of master header data

**MasterHeader struct** ([pkg/cbfs/types.go:178-192]()):
```go
type MasterHeader struct {
    Magic         uint32        // HeaderMagic
    Version       uint32        // HeaderV2
    RomSize       uint32        // Total ROM size
    BootBlockSize uint32        // Size of bootblock
    Align         uint32        // Always 64 bytes
    Offset        uint32        // Offset to first file
    Architecture  Architecture  // X86 or ARM
    _             uint32        // Reserved
}
```

**Architecture constants** ([pkg/cbfs/types.go:196-199]()):
- `X86 Architecture = 1`
- `ARM Architecture = 0x10`

Sources: [pkg/cbfs/types.go:63-69](), [pkg/cbfs/types.go:176-199]()

## File Layout and Alignment

Each CBFS file follows a standard layout with the file header, variable-length name, optional attributes, and file data. All structures are aligned to 16-byte boundaries, and the parser searches for files by scanning at 16-byte intervals.

```mermaid
graph TB
    subgraph FileStructure["Complete CBFS File Record"]
        Start["RecordStart offset"]
        FileHdr["FileHeader (24 bytes)<br/>Magic: 'LARCHIVE'<br/>Size, Type, AttrOffset, SubHeaderOffset"]
        NameSection["Name (variable)<br/>Null-terminated string<br/>Padded to alignment"]
        AttrSection["Attributes (optional)<br/>Tag-length-value entries<br/>Compression, Hash, Position, etc."]
        SubHeader["File-specific subheader<br/>(varies by Type)"]
        DataSection["File Data (FData)<br/>Size bytes<br/>May be compressed"]
        NextAlign["Padding to 16-byte boundary"]
    end
    
    Start --> FileHdr
    FileHdr --> NameSection
    NameSection --> AttrSection
    AttrSection --> SubHeader
    SubHeader --> DataSection
    DataSection --> NextAlign
```

**FileHeader struct** ([pkg/cbfs/types.go:90-96]()):
```go
type FileHeader struct {
    Magic           [8]byte  // FileMagic = "LARCHIVE"
    Size            uint32   // Size of file data
    Type            FileType // File type constant
    AttrOffset      uint32   // Offset to attributes (0 if none)
    SubHeaderOffset uint32   // Offset to data/subheader
}
```

**File struct** ([pkg/cbfs/types.go:98-104]()):
```go
type File struct {
    FileHeader
    RecordStart uint32  // Absolute offset in CBFS area
    Name        string  // File name (parsed)
    Attr        []byte  // Raw attribute data
    FData       []byte  // File data (size = Size field)
}
```

**File Magic Constant** ([pkg/cbfs/types.go:86-88]()):
- `FileMagic = "LARCHIVE"` - 8-byte magic identifying file headers
- `FileSize = 24` - Size of FileHeader structure

### Alignment Rules

The parsing algorithm enforces 16-byte alignment ([pkg/cbfs/image.go:100-101]()):
```go
// Force alignment.
off = (off + 15) & (^15)
```

When the parser encounters an invalid magic, it advances by 16 bytes and continues searching ([pkg/cbfs/image.go:67-69]()):
```go
if err == ErrCBFSHeaderMagicNotFound {
    off = off + 16
    continue
}
```

Sources: [pkg/cbfs/types.go:86-104](), [pkg/cbfs/image.go:60-102]()

## File Type Constants

CBFS supports various file types to represent different firmware components. Each type may have a specific subheader structure and associated data format.

| Constant | Value | Description |
|----------|-------|-------------|
| `TypeDeleted` | 0x0 | Deleted/free space marker |
| `TypeDeleted2` | 0xFFFFFFFF | Alternative deleted marker |
| `TypeBootBlock` | 0x1 | Boot block code |
| `TypeMaster` | 0x2 | Master header record |
| `TypeLegacyStage` | 0x10 | Legacy stage format |
| `TypeStage` | 0x11 | Stage executable |
| `TypeSELF` | 0x20 | Self-loading payload |
| `TypeFIT` | 0x21 | Firmware Interface Table |
| `TypeOptionRom` | 0x30 | Option ROM |
| `TypeBootSplash` | 0x40 | Boot splash image |
| `TypeRaw` | 0x50 | Raw binary data |
| `TypeMicroCode` | 0x53 | CPU microcode |
| `TypeFSP` | 0x60 | Intel FSP binary |
| `TypeMRC` | 0x61 | Memory Reference Code |
| `TypeEFI` | 0x63 | UEFI firmware volume |
| `TypeStruct` | 0x70 | Structured data |
| `TypeCMOS` | 0xAA | CMOS defaults |
| `TypeSPD` | 0xAB | SPD data |
| `TypeMRCCache` | 0xAC | MRC cache |
| `TypeCMOSLayout` | 0x1AA | CMOS layout table |

Sources: [pkg/cbfs/types.go:36-61]()

## File Attributes

CBFS files may have optional attributes encoded as tag-length-value (TLV) structures. Attributes are stored between the name and the file data if `AttrOffset` is non-zero.

**Attribute Tags** ([pkg/cbfs/types.go:124-132]()):
- `Unused Tag = 0` - End of attributes marker
- `Unused2 Tag = 0xFFFFFFFF` - Alternative end marker
- `Compressed Tag = 0x42435a4c` - Compression attribute
- `Hash Tag = 0x68736148` - Hash/checksum attribute
- `PSCB Tag = 0x42435350` - Position attribute
- `ALCB Tag = 0x42434c41` - Alignment attribute
- `SHCB Tag = 0x53746748` - Stage header attribute

**Common Attribute Structures:**

`FileAttrCompression` ([pkg/cbfs/types.go:134-139]()):
```go
type FileAttrCompression struct {
    Tag              Tag
    Size             uint32
    Compression      Compression  // None, LZMA, LZ4
    DecompressedSize uint32
}
```

`FileAttrHash` ([pkg/cbfs/types.go:141-146]()):
```go
type FileAttrHash struct {
    Tag      Tag
    Size     uint32
    HashType uint32
    Data     []byte
}
```

The `FindAttribute()` method ([pkg/cbfs/file.go:134-164]()) searches the attribute list for a specific tag and returns its data.

Sources: [pkg/cbfs/types.go:117-166](), [pkg/cbfs/file.go:134-164]()

## Image Parsing Process

The `NewImage()` function orchestrates the complete parsing of a CBFS image from binary data.

```mermaid
graph TB
    Start["NewImage(rs io.ReadSeeker)"]
    ReadAll["Read entire binary into memory"]
    ParseFMAP["fmap.Read() - Parse flash map"]
    FindArea["Locate 'COREBOOT' area in FMAP"]
    InitImage["Create Image struct with FMAP data"]
    ScanLoop["Scan loop: off = 0 to Area.Size"]
    
    SeekOffset["Seek to current offset"]
    ParseFile["NewFile(r) - Parse file header"]
    CheckMagic{"Magic == 'LARCHIVE'?"}
    Skip16["Advance 16 bytes, continue"]
    
    LookupReader["Lookup SegReader by file Type"]
    CreateSegment["sr.New(f) - Create typed segment"]
    ReadSubheader["segment.Read(FData) - Parse subheader"]
    AppendSeg["Append segment to Image.Segs"]
    
    Align["Align offset: (off+15) & ^15"]
    CheckDone{"off < Area.Size?"}
    
    ReturnImage["Return Image"]
    
    Start --> ReadAll
    ReadAll --> ParseFMAP
    ParseFMAP --> FindArea
    FindArea --> InitImage
    InitImage --> ScanLoop
    
    ScanLoop --> SeekOffset
    SeekOffset --> ParseFile
    ParseFile --> CheckMagic
    
    CheckMagic -->|No| Skip16
    Skip16 --> Align
    
    CheckMagic -->|Yes| LookupReader
    LookupReader --> CreateSegment
    CreateSegment --> ReadSubheader
    ReadSubheader --> AppendSeg
    AppendSeg --> Align
    
    Align --> CheckDone
    CheckDone -->|Yes| ScanLoop
    CheckDone -->|No| ReturnImage
```

**Key parsing functions:**

1. **NewImage()** ([pkg/cbfs/image.go:34-104]()) - Main entry point
   - Reads entire binary into memory
   - Parses FMAP to locate CBFS region
   - Scans for file records at 16-byte intervals
   - Returns populated `Image` struct

2. **NewFile()** ([pkg/cbfs/file.go:33-67]()) - Parse single file
   - Reads `FileHeader` structure
   - Validates magic bytes against `FileMagic`
   - Reads variable-length name
   - Reads optional attributes
   - Reads file data

3. **SegReader Registry** ([pkg/cbfs/image.go:23-32]())
   - Maps `FileType` constants to specific parsers
   - Each file type registers a `SegReader` with a `New` function
   - Allows extensible parsing of different file formats

Sources: [pkg/cbfs/image.go:34-104](), [pkg/cbfs/file.go:33-67](), [pkg/cbfs/image.go:17-32]()

## Image Modification and Serialization

The `Image` type provides methods for modifying CBFS images and writing them back to disk.

### Update Process

The `Update()` method ([pkg/cbfs/image.go:115-138]()) rebuilds the raw image data after modifications:

```mermaid
graph LR
    Start["Update() called"]
    IterSegs["Iterate Image.Segs"]
    
    WriteHeader["Write FileHeader to buffer"]
    WriteAttr["Write Attr bytes"]
    WriteSubheader["s.Write(buf) - segment data"]
    ValidateSize["Validate end < Area.Size"]
    CopyToImage["Copy buffer to Image.Data at offset"]
    
    NextSeg["Next segment"]
    Done["Return nil"]
    
    Start --> IterSegs
    IterSegs --> WriteHeader
    WriteHeader --> WriteAttr
    WriteAttr --> WriteSubheader
    WriteSubheader --> ValidateSize
    ValidateSize --> CopyToImage
    CopyToImage --> NextSeg
    NextSeg -->|More segments| IterSegs
    NextSeg -->|Done| Done
```

**Key update operations:**

1. **Update()** ([pkg/cbfs/image.go:115-138]())
   - Serializes each segment back to binary format
   - Writes header, attributes, and data to buffer
   - Copies buffer into `Image.Data` at original offset
   - Validates that segments fit within CBFS area

2. **WriteFile()** ([pkg/cbfs/image.go:106-111]())
   - Simple wrapper that writes `Image.Data` to file
   - Used after `Update()` to persist changes

3. **Remove()** ([pkg/cbfs/image.go:164-205]())
   - Marks a file as deleted by changing its type
   - Merges adjacent deleted entries
   - Cannot remove master header or bootblock
   - Updates segment list in memory

### Deleted File Handling

When a file is removed, it's marked with `TypeDeleted` but space is not reclaimed. Adjacent deleted regions are merged into a single empty record ([pkg/cbfs/image.go:183-203]()).

Sources: [pkg/cbfs/image.go:106-205]()

## Code Structure Summary

```mermaid
graph TB
    subgraph CoreTypes["Core Data Types (types.go)"]
        Image["Image<br/>- Segs []ReadWriter<br/>- FMAP *fmap.FMap<br/>- Area *fmap.Area<br/>- Data []byte"]
        File["File<br/>- FileHeader<br/>- RecordStart uint32<br/>- Name string<br/>- Attr []byte<br/>- FData []byte"]
        FileHeader["FileHeader<br/>- Magic [8]byte<br/>- Size uint32<br/>- Type FileType<br/>- AttrOffset uint32<br/>- SubHeaderOffset uint32"]
        MasterHeader["MasterHeader<br/>- Magic uint32<br/>- Version uint32<br/>- RomSize uint32<br/>- BootBlockSize uint32<br/>- Align uint32<br/>- Offset uint32<br/>- Architecture"]
    end
    
    subgraph Parsing["Parsing Functions (image.go, file.go)"]
        NewImage["NewImage(rs io.ReadSeeker)<br/>Returns *Image"]
        NewFile["NewFile(r io.ReadSeeker)<br/>Returns *File"]
        ReadName["ReadName(r, f, size)<br/>Reads variable-length name"]
        ReadAttributes["ReadAttributes(r, f)<br/>Reads TLV attributes"]
        ReadData["ReadData(r, f)<br/>Reads file data"]
    end
    
    subgraph Registry["File Type Registry (image.go)"]
        SegReader["SegReader<br/>- Type FileType<br/>- New func(*File) ReadWriter<br/>- Name string"]
        SegReaders["SegReaders map[FileType]*SegReader"]
        RegisterFileReader["RegisterFileReader(f *SegReader)"]
    end
    
    subgraph Modification["Modification (image.go)"]
        Update["Update()<br/>Rebuild image data"]
        Remove["Remove(name string)<br/>Delete file"]
        WriteFile["WriteFile(name, perm)<br/>Write to disk"]
    end
    
    subgraph Interface["ReadWriter Interface"]
        RWInterface["ReadWriter<br/>- GetFile() *File<br/>- String() string<br/>- Read(r io.ReadSeeker)<br/>- Write(f io.Writer)"]
    end
    
    Image -->|contains| File
    File -->|contains| FileHeader
    Image -.uses.-> NewImage
    NewImage --> NewFile
    NewFile --> ReadName
    NewFile --> ReadAttributes
    NewFile --> ReadData
    
    SegReaders -->|maps to| SegReader
    RegisterFileReader -->|populates| SegReaders
    NewImage -.queries.-> SegReaders
    
    Image -.modified by.-> Update
    Image -.modified by.-> Remove
    Image -.written by.-> WriteFile
    
    SegReader -.creates.-> RWInterface
    Image -->|contains []| RWInterface
```

**Primary types and functions:**

| Symbol | Location | Purpose |
|--------|----------|---------|
| `Image` | [pkg/cbfs/types.go:323-331]() | Container for entire CBFS image |
| `File` | [pkg/cbfs/types.go:98-104]() | Single CBFS file record |
| `FileHeader` | [pkg/cbfs/types.go:90-96]() | Fixed-size file header |
| `MasterHeader` | [pkg/cbfs/types.go:178-187]() | Master CBFS metadata |
| `NewImage()` | [pkg/cbfs/image.go:34-104]() | Parse binary to Image |
| `NewFile()` | [pkg/cbfs/file.go:33-67]() | Parse single file record |
| `Update()` | [pkg/cbfs/image.go:115-138]() | Serialize Image to binary |
| `Remove()` | [pkg/cbfs/image.go:164-205]() | Delete file from Image |
| `SegReader` | [pkg/cbfs/image.go:17-21]() | File type parser registration |
| `ReadWriter` | [pkg/cbfs/types.go:316-321]() | Interface for typed segments |

Sources: [pkg/cbfs/types.go:1-332](), [pkg/cbfs/image.go:1-206](), [pkg/cbfs/file.go:1-198]()

---

# Page: CBFS File Types and Operations

# CBFS File Types and Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/golangci-lint.yml](.github/workflows/golangci-lint.yml)
- [.golangci.yml](.golangci.yml)
- [cmds/cbfs/cbfs.go](cmds/cbfs/cbfs.go)
- [cmds/cbfs/cbfs_test.go](cmds/cbfs/cbfs_test.go)
- [cmds/cbfs/testdata/coreboot.rom](cmds/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/cbfs.go](pkg/cbfs/cbfs.go)
- [pkg/cbfs/data.go](pkg/cbfs/data.go)
- [pkg/cbfs/empty.go](pkg/cbfs/empty.go)
- [pkg/cbfs/file.go](pkg/cbfs/file.go)
- [pkg/cbfs/fns.go](pkg/cbfs/fns.go)
- [pkg/cbfs/image.go](pkg/cbfs/image.go)
- [pkg/cbfs/image_test.go](pkg/cbfs/image_test.go)
- [pkg/cbfs/master.go](pkg/cbfs/master.go)
- [pkg/cbfs/payload.go](pkg/cbfs/payload.go)
- [pkg/cbfs/stage.go](pkg/cbfs/stage.go)
- [pkg/cbfs/testdata/coreboot.rom](pkg/cbfs/testdata/coreboot.rom)
- [pkg/cbfs/types.go](pkg/cbfs/types.go)
- [pkg/intel/metadata/bg/key_signature.go](pkg/intel/metadata/bg/key_signature.go)
- [pkg/intel/microcode/microcode.go](pkg/intel/microcode/microcode.go)
- [pkg/intel/microcode/microcode_test.go](pkg/intel/microcode/microcode_test.go)

</details>



This page documents the Coreboot File System (CBFS) file type definitions and the operations for reading, parsing, decompressing, and modifying CBFS files. For information about the overall CBFS image structure and parsing, see [CBFS Image Format](#7.1).

## Overview

The CBFS subsystem provides type-safe handling of different firmware component types within a Coreboot image. Each file type (stage, payload, microcode, etc.) has a specific record structure and parsing implementation registered through a dispatcher pattern. The system supports optional compression (LZMA, LZ4) and file attributes for metadata storage.

Sources: [pkg/cbfs/types.go:1-332](), [pkg/cbfs/file.go:1-198]()

## CBFS File Types

### File Type Enumeration

CBFS defines a comprehensive set of file types for firmware components:

```mermaid
graph TB
    subgraph "Core System Types"
        TypeMaster["TypeMaster (0x2)<br/>Master Header"]
        TypeBootBlock["TypeBootBlock (0x1)<br/>Boot Block"]
        TypeDeleted["TypeDeleted (0x0)<br/>Empty Space"]
        TypeDeleted2["TypeDeleted2 (0xffffffff)<br/>Empty Space"]
    end
    
    subgraph "Executable Types"
        TypeLegacyStage["TypeLegacyStage (0x10)<br/>Old Stage Format"]
        TypeStage["TypeStage (0x11)<br/>Coreboot Stage"]
        TypeSELF["TypeSELF (0x20)<br/>Simple ELF Payload"]
        TypeFIT["TypeFIT (0x21)<br/>FIT Payload"]
    end
    
    subgraph "Firmware Components"
        TypeMicroCode["TypeMicroCode (0x53)<br/>CPU Microcode"]
        TypeFSP["TypeFSP (0x60)<br/>Intel FSP"]
        TypeMRC["TypeMRC (0x61)<br/>Memory Reference Code"]
        TypeEFI["TypeEFI (0x63)<br/>EFI Module"]
    end
    
    subgraph "Data Types"
        TypeRaw["TypeRaw (0x50)<br/>Raw Data"]
        TypeOptionRom["TypeOptionRom (0x30)<br/>Option ROM"]
        TypeBootSplash["TypeBootSplash (0x40)<br/>Splash Image"]
        TypeCMOS["TypeCMOS (0xaa)<br/>CMOS Defaults"]
        TypeSPD["TypeSPD (0xab)<br/>SPD Data"]
    end
```

Sources: [pkg/cbfs/types.go:34-61]()

### File Type Definitions

| Type Constant | Value | Description | Use Case |
|--------------|-------|-------------|----------|
| `TypeDeleted` | 0x0 | Deleted/empty space | Space reclamation |
| `TypeBootBlock` | 0x1 | Boot block code | Initial boot code |
| `TypeMaster` | 0x2 | CBFS master header | CBFS metadata |
| `TypeLegacyStage` | 0x10 | Legacy stage format | Romstage/ramstage (old) |
| `TypeStage` | 0x11 | Modern stage format | Romstage/ramstage |
| `TypeSELF` | 0x20 | Simple ELF payload | Linux kernel, GRUB |
| `TypeFIT` | 0x21 | FIT payload | Intel FIT table |
| `TypeOptionRom` | 0x30 | PCI option ROM | Graphics, network cards |
| `TypeBootSplash` | 0x40 | Boot splash image | Logo display |
| `TypeRaw` | 0x50 | Raw data | Configuration files |
| `TypeMicroCode` | 0x53 | CPU microcode updates | Intel/AMD microcode |
| `TypeFSP` | 0x60 | Intel FSP binary | Memory initialization |
| `TypeMRC` | 0x61 | Memory Reference Code | Memory training |
| `TypeEFI` | 0x63 | UEFI/EFI module | EFI drivers |
| `TypeCMOS` | 0xaa | CMOS default data | NVRAM defaults |
| `TypeSPD` | 0xab | SPD data | Memory SPD info |

Sources: [pkg/cbfs/types.go:36-61](), [pkg/cbfs/fns.go:65-115]()

## File Structure

### File Header and Components

```mermaid
graph LR
    File["File Structure"]
    File --> FileHeader["FileHeader<br/>Magic, Size, Type"]
    File --> Name["Name<br/>Variable length string"]
    File --> Attr["Attr[]<br/>Optional attributes"]
    File --> FData["FData[]<br/>File content data"]
    
    FileHeader --> Magic["Magic: 'LARCHIVE'"]
    FileHeader --> Size["Size: uint32"]
    FileHeader --> Type["Type: FileType"]
    FileHeader --> AttrOffset["AttrOffset: uint32"]
    FileHeader --> SubHeaderOffset["SubHeaderOffset: uint32"]
    
    Attr --> FileAttrCompression["FileAttrCompression<br/>Compression metadata"]
    Attr --> FileAttrHash["FileAttrHash<br/>Hash metadata"]
    Attr --> FileAttrStageHeader["FileAttrStageHeader<br/>Stage load info"]
```

Sources: [pkg/cbfs/types.go:86-104]()

### FileHeader Structure

The `FileHeader` is the core structure identifying each CBFS file:

```go
type FileHeader struct {
    Magic           [8]byte  // "LARCHIVE"
    Size            uint32   // Size of file data
    Type            FileType // File type enumeration
    AttrOffset      uint32   // Offset to attributes (0 if none)
    SubHeaderOffset uint32   // Offset to file data
}
```

**Constants:**
- `FileMagic = "LARCHIVE"` - Magic signature
- `FileSize = 24` - Header size in bytes

Sources: [pkg/cbfs/types.go:86-96]()

### File Attributes

CBFS supports extensible attributes through a tag-length-value structure:

```mermaid
graph TB
    subgraph "Attribute Types"
        Compressed["Compressed (0x42435a4c)<br/>Compression info"]
        Hash["Hash (0x68736148)<br/>Hash/checksum"]
        PSCB["PSCB (0x42435350)<br/>Position"]
        ALCB["ALCB (0x42434c41)<br/>Alignment"]
        SHCB["SHCB (0x53746748)<br/>Stage header"]
    end
    
    FileAttrCompression["FileAttrCompression"]
    FileAttrCompression --> Tag1["Tag: Compressed"]
    FileAttrCompression --> Size1["Size: uint32"]
    FileAttrCompression --> Compression1["Compression: enum"]
    FileAttrCompression --> DecompressedSize["DecompressedSize: uint32"]
    
    FileAttrStageHeader["FileAttrStageHeader"]
    FileAttrStageHeader --> Tag2["Tag: SHCB"]
    FileAttrStageHeader --> LoadAddress["LoadAddress: uint64"]
    FileAttrStageHeader --> EntryOffset["EntryOffset: uint32"]
    FileAttrStageHeader --> MemSize["MemSize: uint32"]
```

Sources: [pkg/cbfs/types.go:117-166]()

## File Reading and Parsing

### File Parsing Flow

```mermaid
graph TB
    NewFile["NewFile(r io.ReadSeeker)"]
    NewFile --> ReadHeader["Read FileHeader<br/>24 bytes"]
    ReadHeader --> ValidateMagic["Validate Magic<br/>'LARCHIVE'"]
    ValidateMagic --> |"Not Found"| ErrorMagic["Return ErrCBFSHeaderMagicNotFound"]
    ValidateMagic --> |"Valid"| CalcNameSize["Calculate name size<br/>nameSize = SubHeaderOffset - FileHeader size"]
    
    CalcNameSize --> ReadName["ReadName()<br/>Read variable-length name"]
    ReadName --> ReadAttributes["ReadAttributes()<br/>Read attribute list"]
    ReadAttributes --> ReadData["ReadData()<br/>Read file content"]
    ReadData --> ReturnFile["Return *File"]
    
    ReadName --> CleanString["cleanString()<br/>Strip non-printable chars"]
    ReadAttributes --> ParseAttrList["Parse attribute TLV list"]
    ReadData --> SeekToData["Seek to RecordStart + SubHeaderOffset"]
    ReadData --> ReadBytes["Read Size bytes into FData"]
```

Sources: [pkg/cbfs/file.go:30-67]()

### NewFile Implementation

The `NewFile` function parses a CBFS file from the current stream position:

**Key Steps:**
1. Store current offset as `RecordStart`
2. Read 24-byte `FileHeader` structure
3. Validate magic bytes equal "LARCHIVE"
4. Calculate name size from offsets
5. Read and clean the file name
6. Read optional attributes
7. Seek and read file data

Sources: [pkg/cbfs/file.go:33-67]()

### Attribute Discovery

The `FindAttribute` method searches the attribute list for a specific tag:

```go
func (f *File) FindAttribute(t Tag) ([]byte, error)
```

**Algorithm:**
1. Parse attribute list as TLV (Tag-Length-Value) structures
2. For each attribute:
   - Read 8-byte header (tag + size)
   - Check if tag matches or is terminator (Unused, Unused2)
   - If match, return full attribute bytes
   - Otherwise, skip to next attribute
3. Return error if not found

Sources: [pkg/cbfs/file.go:131-164]()

## Compression and Decompression

### Compression Types

```mermaid
graph LR
    Compression["Compression enum"]
    Compression --> None["None (0)<br/>No compression"]
    Compression --> LZMA["LZMA (1)<br/>LZMA algorithm"]
    Compression --> LZ4["LZ4 (2)<br/>LZ4 algorithm"]
    
    File["File"] --> CompressionMethod["Compression() method"]
    CompressionMethod --> FindAttr["FindAttribute(Compressed)"]
    FindAttr --> |"Found"| ParseAttr["Parse FileAttrCompression"]
    FindAttr --> |"Not found"| ReturnNone["Return None"]
    ParseAttr --> ReturnAlgo["Return compression algorithm"]
```

Sources: [pkg/cbfs/types.go:19-25](), [pkg/cbfs/file.go:166-181]()

### Decompression Process

```mermaid
graph TB
    Decompress["Decompress() method"]
    Decompress --> GetCompression["c = Compression()"]
    GetCompression --> CheckType["Check compression type"]
    
    CheckType --> |"None"| ReturnRaw["Return FData as-is"]
    CheckType --> |"LZMA"| UseLZMA["compression.LZMA{}.Decode(FData)"]
    CheckType --> |"LZ4"| UseLZ4["compression.LZ4{}.Decode(FData)"]
    CheckType --> |"Unknown"| Error["Return error"]
    
    UseLZMA --> DecompressedData["Return decompressed []byte"]
    UseLZ4 --> DecompressedData
```

**Implementation:**

```go
func (f *File) Decompress() ([]byte, error) {
    c := f.Compression()
    if c == None {
        return f.FData, nil
    } else if c == LZMA {
        compressor := compression.LZMA{}
        return compressor.Decode(f.FData)
    } else if c == LZ4 {
        compressor := compression.LZ4{}
        return compressor.Decode(f.FData)
    }
    return nil, fmt.Errorf("unknown compression")
}
```

Sources: [pkg/cbfs/file.go:183-197]()

## File Type Implementations

### ReadWriter Interface

All file type implementations must satisfy the `ReadWriter` interface:

```go
type ReadWriter interface {
    GetFile() *File
    String() string
    Read(r io.ReadSeeker) error
    Write(f io.Writer) error
}
```

This interface enables polymorphic handling of different file types.

Sources: [pkg/cbfs/types.go:316-321]()

### Record Type Hierarchy

```mermaid
graph TB
    ReadWriter["ReadWriter Interface"]
    
    ReadWriter --> MasterRecord["MasterRecord<br/>TypeMaster (0x2)"]
    ReadWriter --> EmptyRecord["EmptyRecord<br/>TypeDeleted (0x0, 0xffffffff)"]
    ReadWriter --> LegacyStageRecord["LegacyStageRecord<br/>TypeLegacyStage (0x10)"]
    ReadWriter --> StageRecord["StageRecord<br/>TypeStage (0x11)"]
    ReadWriter --> PayloadRecord["PayloadRecord<br/>TypeSELF (0x20)"]
    ReadWriter --> UnknownRecord["UnknownRecord<br/>Other types"]
    
    MasterRecord --> MasterHeader["MasterHeader<br/>CBFS metadata"]
    LegacyStageRecord --> StageHeader["StageHeader<br/>Load/entry info"]
    StageRecord --> FileAttrStageHeader2["FileAttrStageHeader<br/>Modern stage info"]
    PayloadRecord --> PayloadHeader["PayloadHeader[]<br/>Segment headers"]
    PayloadRecord --> PayloadData["Data[]<br/>Segment data"]
```

Sources: [pkg/cbfs/types.go:189-279]()

### PayloadRecord Structure

The `PayloadRecord` represents a SELF (Simple ELF) payload with multiple segments:

```mermaid
graph LR
    PayloadRecord["PayloadRecord"]
    PayloadRecord --> FileBase["File<br/>Base file structure"]
    PayloadRecord --> Segs["Segs[]<br/>PayloadHeader array"]
    PayloadRecord --> Data["Data[]<br/>Combined segment data"]
    
    PayloadHeader["PayloadHeader"]
    PayloadHeader --> Type["Type: SegmentType<br/>CODE/DATA/BSS/PARAMS/ENTRY"]
    PayloadHeader --> Compression2["Compression: enum"]
    PayloadHeader --> Offset["Offset: uint32"]
    PayloadHeader --> LoadAddress2["LoadAddress: uint64"]
    PayloadHeader --> Size2["Size: uint32"]
    PayloadHeader --> MemSize2["MemSize: uint32"]
```

**Segment Types:**
- `SegCode (0x434F4445)` - Code segment
- `SegData (0x44415441)` - Data segment
- `SegBSS (0x42535320)` - BSS segment
- `SegParams (0x50415241)` - Parameters
- `SegEntry (0x454E5452)` - Entry point

**Reading Algorithm:**
1. Read `PayloadHeader` structures until `SegEntry` type found
2. Calculate body size = `File.Size` - current offset
3. Read remaining data into `Data` field

Sources: [pkg/cbfs/types.go:265-291](), [pkg/cbfs/payload.go:25-61]()

### StageRecord vs LegacyStageRecord

**LegacyStageRecord (TypeLegacyStage):**
- Older format with inline `StageHeader`
- Header stored in little-endian format
- Contains: Compression, Entry, LoadAddress, Size, MemSize

**StageRecord (TypeStage):**
- Modern format using file attributes
- Stage information in `FileAttrStageHeader` attribute
- More flexible and extensible

Sources: [pkg/cbfs/types.go:201-219](), [pkg/cbfs/stage.go:1-95]()

### MasterRecord

The `MasterRecord` contains the CBFS master header with filesystem metadata:

```go
type MasterHeader struct {
    Magic         uint32        // HeaderMagic (0x4F524243)
    Version       uint32        // HeaderV2 (0x31313132)
    RomSize       uint32        // Total ROM size
    BootBlockSize uint32        // Boot block size
    Align         uint32        // Always 64 bytes
    Offset        uint32        // CBFS start offset
    Architecture  Architecture  // CPU architecture (X86=1, ARM=0x10)
    _             uint32        // Reserved
}
```

Sources: [pkg/cbfs/types.go:178-187](), [pkg/cbfs/master.go:1-54]()

## Registration and Dispatch System

### SegReader Registration

```mermaid
graph TB
    SegReader["SegReader Structure"]
    SegReader --> Type["Type: FileType"]
    SegReader --> Name["Name: string"]
    SegReader --> New["New: func(*File) (ReadWriter, error)"]
    
    RegisterFileReader["RegisterFileReader(f *SegReader)"]
    RegisterFileReader --> CheckConflict["Check if SegReaders[f.Type] exists"]
    CheckConflict --> |"Exists"| ErrorConflict["Return conflict error"]
    CheckConflict --> |"Available"| StoreReader["SegReaders[f.Type] = f"]
    
    Init["init() functions"]
    Init --> RegMaster["Register TypeMaster → NewMaster"]
    Init --> RegStage["Register TypeStage → NewStageRecord"]
    Init --> RegPayload["Register TypeSELF → NewPayloadRecord"]
    Init --> RegEmpty["Register TypeDeleted → NewEmptyRecord"]
```

**Registration Pattern:**

Each file type implementation registers itself during package initialization:

```go
func init() {
    if err := RegisterFileReader(&SegReader{
        Type: TypeSELF,
        Name: "Payload",
        New:  NewPayloadRecord,
    }); err != nil {
        log.Fatal(err)
    }
}
```

Sources: [pkg/cbfs/image.go:17-32](), [pkg/cbfs/payload.go:14-18](), [pkg/cbfs/stage.go:13-19](), [pkg/cbfs/master.go:13-17]()

### File Dispatch in NewImage

```mermaid
graph TB
    NewImage["NewImage(rs io.ReadSeeker)"]
    NewImage --> ReadFMAP["Read FMAP structure"]
    ReadFMAP --> FindCOREBOOT["Find 'COREBOOT' area"]
    FindCOREBOOT --> LoopStart["Loop through CBFS area"]
    
    LoopStart --> NewFile2["NewFile(r)"]
    NewFile2 --> CheckError["Check error"]
    CheckError --> |"ErrCBFSHeaderMagicNotFound"| Skip16["Skip 16 bytes, continue"]
    CheckError --> |"io.EOF"| ReturnImage["Return Image"]
    CheckError --> |"Other error"| ReturnError["Return error"]
    CheckError --> |"Success"| LookupType["sr = SegReaders[f.Type]"]
    
    LookupType --> |"Not found"| UseUnknown["sr = NewUnknownRecord"]
    LookupType --> |"Found"| CallNew["s = sr.New(f)"]
    CallNew --> CallRead["s.Read(bytes.NewReader(f.FData))"]
    CallRead --> AppendSeg["i.Segs = append(i.Segs, s)"]
    AppendSeg --> Align["Align offset to 16 bytes"]
    Align --> LoopStart
```

Sources: [pkg/cbfs/image.go:34-104]()

## Image-Level Operations

### Remove Operation

The `Remove` method deletes a file and merges adjacent empty space:

```mermaid
graph TB
    Remove["Remove(name string)"]
    Remove --> FindFile["Find file by name"]
    FindFile --> |"Not found"| ReturnNotExist["Return os.ErrExist"]
    FindFile --> |"Found"| CheckMaster["Check if master header"]
    CheckMaster --> |"index == 0"| ReturnPerm1["Return os.ErrPermission"]
    CheckMaster --> |"OK"| CheckBootblock["Check if bootblock at end"]
    CheckBootblock --> |"Last && TypeBootBlock"| ReturnPerm2["Return os.ErrPermission"]
    CheckBootblock --> |"OK"| FindRange["Find merge range [start:end]"]
    
    FindRange --> CheckPrev["If Segs[found-1].Deleted()"]
    CheckPrev --> |"Yes"| ExtendStart["start = found - 1"]
    CheckPrev --> |"No"| SetStart["start = found"]
    
    ExtendStart --> CheckNext["If Segs[end].Deleted()"]
    SetStart --> CheckNext
    CheckNext --> |"Yes"| ExtendEnd["end = end + 1"]
    CheckNext --> |"No"| SetEnd["end = found + 1"]
    
    ExtendEnd --> CalcSize["size = Segs[end].RecordStart - Segs[start].RecordStart - 0x28"]
    SetEnd --> CalcSize
    CalcSize --> CreateEmpty["Create EmptyRecord with size"]
    CreateEmpty --> ReplaceSlice["Replace Segs[start:end] with EmptyRecord"]
```

**Key Details:**
- Cannot remove master header (index 0)
- Cannot remove bootblock at end of x86 CBFS
- Merges with adjacent deleted records
- Header overhead: 0x28 bytes (header + 16-byte aligned name)

Sources: [pkg/cbfs/image.go:164-205]()

### Update Operation

The `Update` method writes all segments back to the image data:

```mermaid
graph TB
    Update["Update()"]
    Update --> LoopSegs["For each segment s in i.Segs"]
    LoopSegs --> WriteHeader["Write s.FileHeader to buffer"]
    WriteHeader --> WriteAttr["Write s.Attr to buffer"]
    WriteAttr --> CallWrite["Call s.Write(&buffer)"]
    CallWrite --> CheckBounds["Verify end <= i.Area.Size"]
    CheckBounds --> |"Out of bounds"| ReturnError2["Return error"]
    CheckBounds --> |"OK"| CopyToImage["Copy buffer to i.Data[offset:offset+len]"]
    CopyToImage --> NextSeg["Next segment"]
    NextSeg --> LoopSegs
    NextSeg --> |"Done"| ReturnSuccess["Return nil"]
```

**Important Notes:**
- All segments must fit within CBFS area
- `RecordStart` determines write offset
- Data is written to `i.Data` slice, not file
- Call `WriteFile` to persist changes

Sources: [pkg/cbfs/image.go:115-138]()

## Command-Line Operations

The `cbfs` command provides three operations on CBFS images:

### Operations Table

| Command | Description | Output |
|---------|-------------|--------|
| `list` | Display file listing | Human-readable table |
| `json` | Export structure | JSON representation |
| `extract <dir>` | Extract all files | Files written to directory |

### Extract Operation Flow

```mermaid
graph TB
    Extract["extract command"]
    Extract --> MkdirAll["Create output directory"]
    MkdirAll --> LoopFiles["For each segment s in i.Segs"]
    LoopFiles --> GetFile["f = s.GetFile()"]
    GetFile --> CheckDeleted["Check if deleted type"]
    CheckDeleted --> |"Deleted"| Skip["Log skip, continue"]
    CheckDeleted --> |"Active"| Decompress2["d = f.Decompress()"]
    Decompress2 --> CleanName["Replace '/' with '_' in name"]
    CleanName --> WriteFile["os.WriteFile(filepath, d, 0644)"]
    WriteFile --> NextFile["Next file"]
    NextFile --> LoopFiles
    NextFile --> |"Done"| ReturnSuccess2["Return"]
```

**Key Behaviors:**
- Skips deleted/empty files
- Automatically decompresses files
- Replaces '/' with '_' in filenames
- Preserves original file names

Sources: [cmds/cbfs/cbfs.go:26-86]()

---

This page covered the CBFS file type system, parsing operations, compression handling, and image modification operations. For information about the CBFS image container and FMAP integration, see [CBFS Image Format](#7.1). For the command-line tool documentation, see [cbfs - Coreboot Tool](#2.3).

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)

</details>



This page covers advanced implementation details and techniques used throughout the fiano codebase. It provides an overview of four key areas: cryptographic verification for firmware authentication, binary parsing patterns for handling diverse firmware formats, testing and validation infrastructure, and development practices. For introductory material, see [Overview](#1).

The fiano project handles complex firmware formats from multiple vendors (AMD, Intel, UEFI) and must ensure correctness through cryptographic validation, robust parsing, and comprehensive testing. These advanced topics are essential for contributors who need to understand the internal architecture or extend fiano to support new firmware types.

**Sub-topics:**
- [Cryptographic Verification](#8.1) - RSA-PSS signature validation, key management, and certificate chains
- [Binary Parsing Techniques](#8.2) - Low-level parsing patterns, address translation, and error handling
- [Testing and Validation](#8.3) - Test infrastructure, fuzzing, and validation patterns
- [Contributing and Development](#8.4) - Code style, CI/CD, and development workflow

## Cryptographic Architecture Overview

The cryptographic subsystem is primarily implemented for AMD Platform Security Processor (PSP) firmware validation, representing the most complex signature verification in the codebase. The system validates firmware authenticity through a hierarchical key structure and RSA-PSS signature verification.

### Key Management System

```mermaid
graph TB
    subgraph "Key Hierarchy"
        AMDRoot["AMD Root Key<br/>(NewRootKey)"]
        KeyDB["Key Database<br/>(KeyDatabaseEntry 0x50)"]
        TokenKeys["Token Keys<br/>(NewTokenKey)"]
        OEMKey["OEM Signing Key<br/>(OEMSigningKeyEntry 0x05)"]
    end
    
    subgraph "Key Storage"
        KeySet["KeySet<br/>(keys.go:31-37)"]
        KeyData["KeyData<br/>(keys.go:81-91)"]
        KeyID["KeyID (Buf16B)<br/>(keys.go:26)"]
    end
    
    subgraph "Signature Validation"
        SignedBlob["SignedBlob<br/>(signature.go:17-30)"]
        RSAVerify["rsa.VerifyPSS<br/>(signature.go:60)"]
        HashCalc["SHA256/SHA384<br/>(signature.go:43-55)"]
    end
    
    AMDRoot -->|"self-signed"| KeySet
    KeyDB -->|"parseKeyDatabase"| KeySet
    TokenKeys -->|"validated by"| AMDRoot
    OEMKey -->|"validated by"| AMDRoot
    
    KeySet -->|"GetKey(KeyID)"| SignedBlob
    SignedBlob -->|"uses"| KeyData
    SignedBlob -->|"calls"| RSAVerify
    SignedBlob -->|"computes"| HashCalc
    
    KeyData -->|"identified by"| KeyID
```

**Key Types and Validation Flow**

Sources: [pkg/amd/psb/keys.go:1-511](), [pkg/amd/psb/keyset.go:1-215](), [pkg/amd/psb/signature.go:1-148]()

The key management system supports three key creation paths:

1. **Root Keys** - Self-signed AMD root keys loaded via `NewRootKey` [pkg/amd/psb/keys.go:267-278](). These keys have `KeyID == CertifyingKeyID` and are trusted by external validation (e.g., hash comparison with hardware-burned values).

2. **Token Keys** - Signed by another key (typically the root key), validated via `NewTokenKey` [pkg/amd/psb/keys.go:281-325](). The signature is checked during parsing.

3. **Database Keys** - Stored in the Key Database (PSP entry 0x50), parsed via `NewKeyFromDatabase` [pkg/amd/psb/keys.go:328-397](). The entire database is signed by the AMD root key.

The `KeySet` structure [pkg/amd/psb/keyset.go:32-37]() manages all keys using a map indexed by `KeyID`, enabling efficient lookup during signature validation.

### Signature Verification Process

```mermaid
graph LR
    subgraph "PSP Binary Structure"
        PSPHdr["PSPHeader<br/>(psbbinary.go:20-50)"]
        SignedData["Signed Data<br/>(header + payload)"]
        Signature["RSA Signature<br/>(at end of binary)"]
    end
    
    subgraph "Validation Process"
        ExtractSig["Extract Signature<br/>(psbbinary.go:153)"]
        ExtractData["Extract Signed Data<br/>(psbbinary.go:155)"]
        LookupKey["Lookup Signing Key<br/>(SignatureParameters)"]
        ComputeHash["Compute Hash<br/>(SHA256/SHA384)"]
        VerifyRSA["rsa.VerifyPSS<br/>(signature.go:60)"]
    end
    
    subgraph "Result"
        ValidBlob["SignedBlob<br/>(validated)"]
        SigError["SignatureCheckError<br/>(errors.go:15-36)"]
    end
    
    PSPHdr -->|"SignatureParameters"| LookupKey
    PSPHdr -->|"SizeSigned"| ExtractData
    PSPHdr -->|"SizeImage"| ExtractSig
    
    Signature --> ExtractSig
    SignedData --> ExtractData
    
    ExtractSig --> VerifyRSA
    ExtractData --> ComputeHash
    LookupKey --> VerifyRSA
    ComputeHash --> VerifyRSA
    
    VerifyRSA -->|"success"| ValidBlob
    VerifyRSA -->|"failure"| SigError
```

**Signature Validation Implementation**

Sources: [pkg/amd/psb/signature.go:1-148](), [pkg/amd/psb/psbbinary.go:1-180](), [pkg/amd/psb/errors.go:1-195]()

The signature validation process follows these steps:

1. **PSP Binary Parsing** - `newPSPBinary` [pkg/amd/psb/psbbinary.go:163-179]() parses the PSP header to extract metadata including signature location and size.

2. **Key Lookup** - The `SignatureParameters` field (offset 56 in header) contains the `KeyID` [pkg/amd/psb/psbbinary.go:105-109](). The signing key is retrieved from the `KeySet`.

3. **Data Extraction** - Based on `SizeSigned` and `SizeImage` fields, the signed data and signature are extracted [pkg/amd/psb/psbbinary.go:122-159]().

4. **Hash Computation** - Hash algorithm is selected based on key size: SHA384 for 4096-bit keys, SHA256 for 2048-bit keys [pkg/amd/psb/signature.go:45-55]().

5. **RSA-PSS Verification** - `rsa.VerifyPSS` validates the signature using the public key and computed hash [pkg/amd/psb/signature.go:60]().

If validation fails, a `SignatureCheckError` [pkg/amd/psb/errors.go:15-36]() is returned, preserving both the signing key and error context for debugging.

## Binary Parsing Architecture

Fiano implements multiple binary parsers for different firmware formats (UEFI, AMD PSP, Intel FIT, Coreboot). These parsers share common patterns for handling variable-length structures, alignment requirements, and nested hierarchies.

### Hierarchical Parsing Pattern

```mermaid
graph TB
    subgraph "UEFI Firmware Hierarchy"
        FlashImage["FlashImage<br/>(flashimage.go)"]
        BIOSRegion["BIOSRegion<br/>(biosregion.go)"]
        FirmwareVolume["FirmwareVolume<br/>(firmwarevolume.go:88-105)"]
        File["File<br/>(file.go:268-280)"]
        Section["Section<br/>(section.go:188-214)"]
    end
    
    subgraph "Parsing Functions"
        NewFV["NewFirmwareVolume<br/>(firmwarevolume.go:196-296)"]
        NewFile["NewFile<br/>(file.go:431-509)"]
        NewSection["NewSection<br/>(section.go:358-482)"]
    end
    
    subgraph "Common Patterns"
        BufRead["bytes.NewReader<br/>(binary reading)"]
        HeaderParse["binary.Read<br/>(fixed header)"]
        SizeCalc["Read3Size/ExtendedSize<br/>(size handling)"]
        BoundCheck["Boundary Validation<br/>(buffer checks)"]
        Recursion["Recursive Parsing<br/>(encapsulated)"]
    end
    
    FlashImage --> BIOSRegion
    BIOSRegion --> FirmwareVolume
    FirmwareVolume --> File
    File --> Section
    Section -->|"encapsulated"| Section
    
    NewFV --> BufRead
    NewFile --> BufRead
    NewSection --> BufRead
    
    NewFV --> HeaderParse
    NewFile --> HeaderParse
    NewSection --> HeaderParse
    
    NewFV --> SizeCalc
    NewFile --> SizeCalc
    NewSection --> SizeCalc
    
    NewFV --> BoundCheck
    NewFile --> BoundCheck
    NewSection --> BoundCheck
    
    NewSection --> Recursion
```

**Common Parsing Patterns**

Sources: [pkg/uefi/firmwarevolume.go:1-297](), [pkg/uefi/file.go:1-510](), [pkg/uefi/section.go:1-510]()

All UEFI parsers follow a consistent pattern:

1. **Fixed Header Parsing** - Use `binary.Read` to parse fixed-size headers [pkg/uefi/firmwarevolume.go:206-208](), [pkg/uefi/file.go:436-438](), [pkg/uefi/section.go:362-364]().

2. **Size Calculation** - Handle 3-byte size fields with `Read3Size` or extended 8-byte sizes [pkg/uefi/file.go:459](), [pkg/uefi/section.go:387]().

3. **Boundary Validation** - Verify buffer lengths before accessing data [pkg/uefi/firmwarevolume.go:230-233](), [pkg/uefi/file.go:462-465]().

4. **Buffer Management** - Copy buffers (unless `ReadOnly` mode) to avoid aliasing [pkg/uefi/firmwarevolume.go:256-263](), [pkg/uefi/file.go:467-474]().

5. **Recursive Parsing** - Parse child elements in loops with alignment [pkg/uefi/firmwarevolume.go:275-294](), [pkg/uefi/section.go:436-446]().

### Address Translation and Alignment

```mermaid
graph LR
    subgraph "Alignment Functions"
        Align4["Align4(offset)<br/>(uint64 → uint64)"]
        Align8["Align8(offset)<br/>(uint64 → uint64)"]
        AlignBase["Align(offset, base)<br/>(general alignment)"]
    end
    
    subgraph "Size Handling"
        Read3["Read3Size([3]uint8)<br/>(ThreeUint8 → uint64)"]
        Write3["Write3Size(uint64)<br/>(uint64 → [3]uint8)"]
        ExtSize["ExtendedSize<br/>(when size >= 0xFFFFFF)"]
    end
    
    subgraph "Address Types"
        PhysAddr["Physical Address<br/>(from firmware tables)"]
        Offset["Buffer Offset<br/>(zero-based index)"]
        Range["bytes.Range<br/>(Offset + Length)"]
    end
    
    subgraph "Boundary Checking"
        CheckBound["checkBoundaries<br/>(util.go:25-36)"]
        GetRange["GetRangeBytes<br/>(entries.go:273-279)"]
    end
    
    Align4 -.->|"section alignment"| Offset
    Align8 -.->|"file alignment"| Offset
    AlignBase -.->|"custom alignment"| Offset
    
    Read3 --> ExtSize
    Write3 --> ExtSize
    
    PhysAddr -->|"AMD PSP tables"| Range
    Range --> GetRange
    GetRange --> CheckBound
    CheckBound --> Offset
```

**Alignment and Address Translation**

Sources: [pkg/amd/psb/util.go:1-37](), [pkg/amd/psb/entries.go:273-279]()

Firmware formats require careful handling of alignment and addresses:

- **Alignment Requirements** - UEFI files use 8-byte alignment [pkg/visitors/assemble.go:88](), while sections use 4-byte alignment [pkg/visitors/assemble.go:211](). The `file.Header.Attributes.GetAlignment()` method [pkg/uefi/file.go:208-212]() returns custom alignment requirements.

- **Size Field Encoding** - Many UEFI structures use 3-byte size fields (max 16MB). When size exceeds this, extended 8-byte fields are used [pkg/uefi/file.go:445-460](), [pkg/uefi/section.go:375-388]().

- **Boundary Validation** - The `checkBoundaries` function [pkg/amd/psb/util.go:25-36]() ensures all data access is within valid ranges, preventing panics from malformed firmware.

## Error Handling Patterns

Fiano uses typed errors to provide rich context about parsing and validation failures, enabling callers to make informed decisions about error recovery.

### Structured Error Types

```mermaid
graph TB
    subgraph "Base Error Interface"
        GoError["error<br/>(Go standard)"]
    end
    
    subgraph "PSB Error Types"
        SigCheckErr["SignatureCheckError<br/>(errors.go:15-36)"]
        UnknownKeyErr["UnknownSigningKeyError<br/>(errors.go:44-60)"]
        NotFoundErr["ErrNotFound<br/>(errors.go:107-128)"]
        InvalidFmtErr["ErrInvalidFormat<br/>(errors.go:131-155)"]
    end
    
    subgraph "Error Context"
        FirmwareItem["FirmwareItem<br/>(interface{})"]
        SigningKey["signingKey *Key"]
        KeyID["keyID KeyID"]
        WrappedErr["err error<br/>(wrapped)"]
    end
    
    subgraph "Error Enhancement"
        AddItem["addFirmwareItemToError<br/>(errors.go:157-194)"]
        Unwrap["Unwrap() error<br/>(error chain)"]
    end
    
    GoError --> SigCheckErr
    GoError --> UnknownKeyErr
    GoError --> NotFoundErr
    GoError --> InvalidFmtErr
    
    SigCheckErr --> SigningKey
    SigCheckErr --> FirmwareItem
    SigCheckErr --> WrappedErr
    
    UnknownKeyErr --> KeyID
    UnknownKeyErr --> FirmwareItem
    
    NotFoundErr --> FirmwareItem
    
    InvalidFmtErr --> FirmwareItem
    InvalidFmtErr --> WrappedErr
    
    AddItem -->|"enriches"| SigCheckErr
    AddItem -->|"enriches"| UnknownKeyErr
    WrappedErr --> Unwrap
```

**Error Type Design**

Sources: [pkg/amd/psb/errors.go:1-195]()

Fiano's error types follow a consistent pattern:

1. **Context Preservation** - Each error type carries context about what failed:
   - `SignatureCheckError` includes the signing key and signed element [pkg/amd/psb/errors.go:15-36]()
   - `UnknownSigningKeyError` includes the unknown key ID [pkg/amd/psb/errors.go:44-60]()
   - `ErrNotFound` includes the missing firmware item [pkg/amd/psb/errors.go:107-128]()
   - `ErrInvalidFormat` includes the malformed item and underlying error [pkg/amd/psb/errors.go:131-155]()

2. **Error Wrapping** - Errors implement `Unwrap()` for error chain inspection [pkg/amd/psb/errors.go:29-31](), [pkg/amd/psb/errors.go:145-147]().

3. **Context Enhancement** - `addFirmwareItemToError` [pkg/amd/psb/errors.go:157-194]() enriches errors with firmware location context as they propagate up the call stack.

4. **Type Assertions** - Callers use `errors.As()` to check error types and extract context [pkg/amd/psb/psbbinary_test.go:171-172]().

**Firmware Item Tracking**

The `FirmwareItem` interface represents a location within firmware:
- `DirectoryType` - References PSP/BIOS directory tables [pkg/amd/psb/entries.go:18-75]()
- `PSPDirectoryEntryItem` - Specific PSP directory entry [pkg/amd/psb/errors.go:90-104]()
- `BIOSDirectoryEntryItem` - Specific BIOS directory entry with instance [pkg/amd/psb/errors.go:71-87]()

This enables error messages like "entry '0x12' (SMU_OFF_CHIP_FIRMWARE) of psp directory level 2" [pkg/amd/psb/errors.go:96]().

## Assembly and Reconstruction

The assembly system reconstructs firmware images from in-memory structures, handling alignment, padding, checksumming, and size calculations.

### Assembly Visitor Pattern

```mermaid
graph TB
    subgraph "Assembly Process"
        AssembleV["Assemble Visitor<br/>(assemble.go:21-29)"]
        ApplyChild["ApplyChildren<br/>(recursive assembly)"]
        VisitNode["Visit(firmware)<br/>(type switch)"]
    end
    
    subgraph "FirmwareVolume Assembly"
        FVAssemble["FV Assembly<br/>(assemble.go:56-179)"]
        FileLoop["Iterate Files"]
        CalcAlign["Calculate Alignment<br/>(file.go:208-212)"]
        InsertPad["Insert Pad Files<br/>(file.go:380-426)"]
        UpdateHdr["Update FV Header<br/>(length, checksum)"]
    end
    
    subgraph "File Assembly"
        FileAssemble["File Assembly<br/>(assemble.go:180-236)"]
        SectionLoop["Iterate Sections"]
        CalcSize["Calculate Size<br/>(SetSize)"]
        ChecksumFile["Checksum File<br/>(file.go:338-377)"]
    end
    
    subgraph "Section Assembly"
        SectAssemble["Section Assembly<br/>(assemble.go:238-332)"]
        GenHeader["Generate Header<br/>(section.go:305-344)"]
        Compress["Compress Data<br/>(if GUID-defined)"]
    end
    
    AssembleV --> ApplyChild
    ApplyChild --> VisitNode
    
    VisitNode -->|"FirmwareVolume"| FVAssemble
    VisitNode -->|"File"| FileAssemble
    VisitNode -->|"Section"| SectAssemble
    
    FVAssemble --> FileLoop
    FileLoop --> CalcAlign
    CalcAlign --> InsertPad
    InsertPad --> UpdateHdr
    
    FileAssemble --> SectionLoop
    SectionLoop --> CalcSize
    CalcSize --> ChecksumFile
    
    SectAssemble --> GenHeader
    SectAssemble --> Compress
```

**Assembly Implementation Details**

Sources: [pkg/visitors/assemble.go:1-502]()

The `Assemble` visitor reconstructs firmware through bottom-up traversal:

1. **Recursive Assembly** - Children are assembled first [pkg/visitors/assemble.go:50-52](). Sections are assembled before files, files before volumes.

2. **Size Calculation** - Each node computes its size including headers:
   - Sections use `GenSecHeader` [pkg/uefi/section.go:305-344]()
   - Files use `SetSize` [pkg/uefi/file.go:318-335]()
   - Firmware volumes update the `Length` field [pkg/visitors/assemble.go:151]()

3. **Alignment and Padding** - Files are aligned based on `Attributes.GetAlignment()` [pkg/visitors/assemble.go:90-113](). Gap padding uses `CreatePadFile` [pkg/uefi/file.go:380-426]().

4. **Checksum Updates** - File checksums are recalculated [pkg/uefi/file.go:338-377](), and firmware volume checksums are updated [pkg/visitors/assemble.go:166-175]().

5. **FFS Version Selection** - If any file or section exceeds 16MB, the firmware volume switches to FFS3 format [pkg/visitors/assemble.go:156-162]().

## Testing Infrastructure Overview

Fiano's test suite validates parsing, signature verification, and assembly through unit tests, integration tests, and example firmware samples.

### Test Structure

```mermaid
graph LR
    subgraph "Test Types"
        UnitTests["Unit Tests<br/>(*_test.go)"]
        Integration["Integration Tests<br/>(full firmware)"]
        Examples["Example Data<br/>(embedded samples)"]
    end
    
    subgraph "PSB Test Suite"
        KeyTests["Key Tests<br/>(keys_test.go)"]
        BinaryTests["Binary Tests<br/>(psbbinary_test.go)"]
        SigTests["Signature Tests<br/>(validation)"]
    end
    
    subgraph "Test Data"
        CompressedFW["Compressed Firmware<br/>(zstd compressed)"]
        SampleKeys["Sample Keys<br/>(root, OEM, DB)"]
        Signatures["Sample Signatures"]
    end
    
    subgraph "Validation Patterns"
        ValidatePos["Positive Validation<br/>(correct signatures)"]
        ValidateNeg["Negative Validation<br/>(corrupted data)"]
        ErrorCheck["Error Type Checks<br/>(errors.As)"]
    end
    
    UnitTests --> KeyTests
    UnitTests --> BinaryTests
    
    Integration --> BinaryTests
    
    KeyTests --> SampleKeys
    BinaryTests --> CompressedFW
    SigTests --> Signatures
    
    BinaryTests --> ValidatePos
    BinaryTests --> ValidateNeg
    ValidateNeg --> ErrorCheck
```

**Testing Patterns**

Sources: [pkg/amd/psb/keys_test.go:1-150](), [pkg/amd/psb/psbbinary_test.go:1-299]()

Key testing patterns include:

1. **Embedded Test Data** - Sample firmware is compressed with zstd and embedded in test files [pkg/amd/psb/psbbinary_test.go:42-52](). This enables reproducible tests without external dependencies.

2. **Signature Validation Tests**:
   - **Positive Tests** - Validate correct signatures [pkg/amd/psb/psbbinary_test.go:122-142]()
   - **Negative Tests** - Corrupt data and verify error detection [pkg/amd/psb/psbbinary_test.go:144-177]()
   - **Unknown Key Tests** - Modify key IDs to test error handling [pkg/amd/psb/psbbinary_test.go:179-214]()

3. **Error Type Assertions** - Tests use `errors.As()` to verify correct error types are returned [pkg/amd/psb/psbbinary_test.go:171-172]().

4. **Hash Verification** - Expected SHA256 hashes validate extracted data [pkg/amd/psb/psbbinary_test.go:25-32](), [pkg/amd/psb/psbbinary_test.go:111-112]().

## Development Patterns Summary

Key development patterns used throughout fiano:

1. **Visitor Pattern** - All firmware manipulation uses the visitor pattern [pkg/visitors/assemble.go:21-34](). This enables modular operations without modifying firmware structures.

2. **Buffer Management** - Each firmware node maintains its own buffer via `Buf()` and `SetBuf()` methods [pkg/uefi/firmwarevolume.go:107-117](). This supports both read-only and mutable modes.

3. **Type-Safe Enums** - Firmware types use typed constants with string mappings [pkg/uefi/section.go:28-75](). This provides type safety and human-readable output.

4. **Progressive Parsing** - Parsers validate data incrementally, stopping at the first error. This prevents cascading failures from malformed firmware.

5. **Context-Rich Errors** - All errors include context about what failed and where [pkg/amd/psb/errors.go:1-195](). This supports debugging without reproducing failures.

For implementation details of each area, see the sub-pages:
- [Cryptographic Verification](#8.1) - Complete signature validation implementation
- [Binary Parsing Techniques](#8.2) - Detailed parsing patterns and utilities
- [Testing and Validation](#8.3) - Comprehensive test infrastructure
- [Contributing and Development](#8.4) - Development workflow and guidelines

---

# Page: Cryptographic Verification

# Cryptographic Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/amd/manifest/bios_directory_table.go](pkg/amd/manifest/bios_directory_table.go)
- [pkg/amd/manifest/bios_directory_table_test.go](pkg/amd/manifest/bios_directory_table_test.go)
- [pkg/amd/manifest/checksum.go](pkg/amd/manifest/checksum.go)
- [pkg/amd/manifest/checksum_test.go](pkg/amd/manifest/checksum_test.go)
- [pkg/amd/manifest/embedded_firmware_structure.go](pkg/amd/manifest/embedded_firmware_structure.go)
- [pkg/amd/manifest/embedded_firmware_structure_test.go](pkg/amd/manifest/embedded_firmware_structure_test.go)
- [pkg/amd/manifest/internal.go](pkg/amd/manifest/internal.go)
- [pkg/amd/manifest/psp_directory_table.go](pkg/amd/manifest/psp_directory_table.go)
- [pkg/amd/manifest/psp_directory_table_test.go](pkg/amd/manifest/psp_directory_table_test.go)
- [pkg/amd/manifest/psp_header.go](pkg/amd/manifest/psp_header.go)
- [pkg/amd/manifest/psp_header_test.go](pkg/amd/manifest/psp_header_test.go)
- [pkg/amd/psb/biosentries.go](pkg/amd/psb/biosentries.go)
- [pkg/amd/psb/entries.go](pkg/amd/psb/entries.go)
- [pkg/amd/psb/errors.go](pkg/amd/psb/errors.go)
- [pkg/amd/psb/keys.go](pkg/amd/psb/keys.go)
- [pkg/amd/psb/keys_test.go](pkg/amd/psb/keys_test.go)
- [pkg/amd/psb/keyset.go](pkg/amd/psb/keyset.go)
- [pkg/amd/psb/psbbinary.go](pkg/amd/psb/psbbinary.go)
- [pkg/amd/psb/psbbinary_test.go](pkg/amd/psb/psbbinary_test.go)
- [pkg/amd/psb/pspbinary_artifacts_test.go](pkg/amd/psb/pspbinary_artifacts_test.go)
- [pkg/amd/psb/pspentries.go](pkg/amd/psb/pspentries.go)
- [pkg/amd/psb/signature.go](pkg/amd/psb/signature.go)
- [pkg/amd/psb/util.go](pkg/amd/psb/util.go)

</details>



## Purpose and Scope

This document covers the cryptographic verification mechanisms implemented in fiano for validating firmware integrity and authenticity. The primary focus is on AMD Platform Security Processor (PSP) firmware signature verification using RSA-PSS, key management, and checksum validation. This system ensures that firmware components are properly signed by trusted keys before execution.

For information about AMD firmware structure and directory tables, see [AMD Firmware Manifests](#5.3). For key extraction and management workflows, see [Key Management and Signature Validation](#5.2).

## Signature Algorithms

### RSA-PSS Signature Verification

The codebase implements RSA Probabilistic Signature Scheme (PSS) for verifying firmware component signatures. The verification process supports both 2048-bit and 4096-bit RSA keys.

**Supported Configurations:**
- **RSA-2048**: SHA-256 hash, 256-byte signatures
- **RSA-4096**: SHA-384 hash, 512-byte signatures

The `NewSignedBlob` function in [pkg/amd/psb/signature.go:33-67]() implements the core verification logic:

```mermaid
graph TB
    Input["Input: signature[]byte + signedData[]byte + signingKey*Key"]
    GetKey["signingKey.Get()"]
    RSAKey["rsa.PublicKey"]
    DetermineHash["Determine Hash Algorithm<br/>based on key size"]
    Hash256["SHA-256<br/>(2048-bit keys)"]
    Hash384["SHA-384<br/>(4096-bit keys)"]
    ComputeDigest["Compute digest<br/>hash.Write(signedData)"]
    VerifyPSS["rsa.VerifyPSS()<br/>with computed digest"]
    Success["Return *SignedBlob"]
    Error["Return SignatureCheckError"]
    
    Input --> GetKey
    GetKey --> RSAKey
    RSAKey --> DetermineHash
    DetermineHash --> Hash256
    DetermineHash --> Hash384
    Hash256 --> ComputeDigest
    Hash384 --> ComputeDigest
    ComputeDigest --> VerifyPSS
    VerifyPSS -->|Valid| Success
    VerifyPSS -->|Invalid| Error
```

**Sources:** [pkg/amd/psb/signature.go:33-67]()

### Fletcher CRC32 Checksum

Directory tables (PSP and BIOS) use Fletcher's checksum algorithm for integrity validation. This is a simpler checksum (not cryptographically secure) used for detecting corruption in directory headers.

The implementation in [pkg/amd/manifest/checksum.go:22-53]() processes data in 360-word blocks:

| Function | Purpose | Data Range |
|----------|---------|------------|
| `fletcherCRC32` | Core Fletcher algorithm | Full data buffer |
| `CalculateBiosDirectoryCheckSum` | BIOS directory checksum | Offset 8 onwards |
| `CalculatePSPDirectoryCheckSum` | PSP directory checksum | Offset 8 onwards |

**Sources:** [pkg/amd/manifest/checksum.go:1-54]()

## Key Management

### Key Types and Hierarchy

The AMD PSP firmware uses a hierarchical key system with three main key types:

```mermaid
graph TB
    AMD_Root["AMD Root Key<br/>KeyID == CertifyingKeyID<br/>Self-signed, trusted anchor"]
    Token_Keys["Token Keys<br/>Signed by AMD Root or other keys<br/>Examples: OEM Key, ABL Key"]
    DB_Keys["Key Database Keys<br/>Stored in KeyDatabaseEntry (0x50)<br/>Used to sign firmware components"]
    
    AMD_Root -->|"Signs<br/>(RSA-PSS)"| Token_Keys
    AMD_Root -->|"Signs entire database"| DB_Keys
    
    OEM["OEM Signing Key<br/>KeyUsageFlag=PSBSignBIOS(8)<br/>Signs BIOS RTM"]
    ABL["ABL Public Key<br/>Entry 0x0A in PSP Dir<br/>Signs ABL firmware"]
    SMU["SMU Signing Key<br/>Signs SMU off-chip FW<br/>Entry 0x08, 0x12"]
    
    Token_Keys --> OEM
    Token_Keys --> ABL
    DB_Keys --> SMU
    
    style AMD_Root fill:#f9f9f9
    style Token_Keys fill:#f9f9f9
    style DB_Keys fill:#f9f9f9
```

**Sources:** [pkg/amd/psb/keys.go:25-78](), [pkg/amd/psb/keyset.go:17-29]()

### KeyData Structure

Each key contains the following fields as defined in [pkg/amd/psb/keys.go:81-91]():

| Field | Type | Description |
|-------|------|-------------|
| `VersionID` | uint32 | Key format version (typically 0x01) |
| `KeyID` | KeyID (Buf16B) | 16-byte unique key identifier |
| `CertifyingKeyID` | Buf16B | ID of key that signed this key |
| `KeyUsageFlag` | KeyUsageFlag | Purpose: SignBIOS, SignAMDBootloader, etc. |
| `Reserved` | Buf16B | Platform binding info for PSB keys |
| `ExponentSize` | uint32 | RSA exponent size in bits (0x1000=4096) |
| `ModulusSize` | uint32 | RSA modulus size in bits (0x1000=4096) |
| `Exponent` | []byte | RSA public exponent (little-endian) |
| `Modulus` | []byte | RSA modulus (little-endian) |

**Key Creation Functions:**

```mermaid
graph LR
    Buffer["bytes.Buffer<br/>(raw key data)"]
    
    NewRootKey["NewRootKey()<br/>Self-signed, no validation"]
    NewTokenKey["NewTokenKey()<br/>Validates signature with KeySet"]
    NewKeyFromDatabase["NewKeyFromDatabase()<br/>Different binary format"]
    
    RootKey["*Key<br/>KeyID==CertifyingKeyID"]
    TokenKey["*Key<br/>Signature validated"]
    DBKey["*Key<br/>CertifyingKeyID=zero"]
    
    Buffer --> NewRootKey
    Buffer --> NewTokenKey
    Buffer --> NewKeyFromDatabase
    
    NewRootKey --> RootKey
    NewTokenKey --> TokenKey
    NewKeyFromDatabase --> DBKey
```

**Sources:** [pkg/amd/psb/keys.go:160-397]()

### KeySet Management

The `KeySet` type in [pkg/amd/psb/keyset.go:31-37]() provides a container for managing multiple keys:

```go
type KeySet struct {
    db      map[KeyID]*Key        // Lookup by KeyID
    keyType map[KeyType][]KeyID   // Group keys by type
}
```

**Key Operations:**

| Function | Purpose | Returns |
|----------|---------|---------|
| `NewKeySet()` | Create empty KeySet | KeySet |
| `AddKey(k *Key, keyType KeyType)` | Add key with type label | error |
| `GetKey(id KeyID)` | Retrieve key by ID | *Key |
| `AllKeyIDs()` | Get all key IDs | KeyIDs |
| `KeysetFromType(keyType KeyType)` | Filter keys by type | KeySet |

**Sources:** [pkg/amd/psb/keyset.go:31-105]()

## PSP Binary Format and Signature Extraction

### PSPBinary Structure

PSP firmware components use a standardized binary format with a 256-byte (0x100) header followed by signed data and an appended signature:

```mermaid
graph TB
    subgraph PSPBinary["PSP Binary Structure (pkg/amd/psb/psbbinary.go)"]
        Header["PSPHeader (0x100 bytes)<br/>Contains metadata"]
        SignedData["Signed Data<br/>Actual firmware payload"]
        Signature["RSA Signature<br/>Size = ModulusSize/8 bytes"]
    end
    
    Header -->|"SizeSigned field"| SignedData
    Header -->|"SizeImage field"| Signature
    Header -->|"SignatureParameters=KeyID"| Signature
    
    subgraph HeaderFields["Key PSPHeaderData Fields"]
        HeaderVer["HeaderVersion: 0x31535024"]
        SizeSigned["SizeSigned: Length of signed region"]
        SizeImage["SizeImage: Total size including sig"]
        SigParams["SignatureParameters: Signing KeyID"]
        CompOpts["CompressionOptions: 0x0=uncompressed"]
    end
    
    Header -.contains.- HeaderFields
```

**Sources:** [pkg/amd/psb/psbbinary.go:14-180]()

### Signature Extraction Logic

The `getSignedBlob` method in [pkg/amd/psb/psbbinary.go:95-159]() extracts and validates signatures:

```mermaid
sequenceDiagram
    participant Caller
    participant PSPBinary
    participant KeySet
    participant Signature
    
    Caller->>PSPBinary: getSignedBlob(keySet)
    PSPBinary->>PSPBinary: Extract SignatureParameters<br/>(16-byte KeyID from header)
    PSPBinary->>KeySet: GetKey(signingKeyID)
    KeySet-->>PSPBinary: *Key (or nil)
    
    alt Key not found
        PSPBinary-->>Caller: UnknownSigningKeyError
    else Key found
        PSPBinary->>PSPBinary: Calculate signature size<br/>(ModulusSize/8)
        PSPBinary->>PSPBinary: Calculate offsets<br/>signatureStart = SizeImage - sigSize<br/>signedDataEnd = SizeSigned + 0x100
        PSPBinary->>PSPBinary: Extract signature bytes<br/>raw[signatureStart:signatureEnd]
        PSPBinary->>PSPBinary: Extract signed data<br/>raw[0:signedDataEnd]
        PSPBinary->>Signature: NewSignedBlob(signature, signedData, key)
        Signature->>Signature: rsa.VerifyPSS()
        alt Signature valid
            Signature-->>PSPBinary: *SignedBlob
            PSPBinary-->>Caller: *SignedBlob
        else Signature invalid
            Signature-->>PSPBinary: SignatureCheckError
            PSPBinary-->>Caller: SignatureCheckError
        end
    end
```

**Compressed vs Uncompressed Handling:**

The signature extraction logic differs based on `CompressionOptions` [pkg/amd/psb/psbbinary.go:122-136]():

| Compression | Signed Data Length | Image Size |
|-------------|-------------------|------------|
| 0x0 (None) | `SizeSigned + 0x100` | `SizeImage` |
| Non-zero | `(CompressedImageSize + 0x0F) & ~0x0F + 0x100` | `sizeSignedImage + signatureSize` |

**Sources:** [pkg/amd/psb/psbbinary.go:95-159]()

## Firmware Entry Validation

### PSP Directory Entry Validation

The `ValidatePSPEntry` function in [pkg/amd/psb/pspentries.go:273-299]() validates individual PSP directory entries:

```mermaid
graph TB
    AMDFirmware["AMDFirmware object"]
    Entry["PSP Directory Entry<br/>offset + length"]
    
    ExtractBytes["GetRangeBytes()<br/>Extract raw entry data"]
    CreateBinary["newPSPBinary(data)<br/>Parse PSP header"]
    GetBlob["binary.getSignedBlob(keySet)<br/>Verify signature"]
    
    Result["SignatureValidationResult<br/>contains: signedElement, signingKey, err"]
    
    AMDFirmware --> ExtractBytes
    Entry --> ExtractBytes
    ExtractBytes --> CreateBinary
    CreateBinary --> GetBlob
    GetBlob --> Result
    
    Result -->|"If err is SignatureCheckError"| SigError["Invalid signature<br/>but key is known"]
    Result -->|"If err is nil"| Success["Valid signature"]
    Result -->|"If err is other"| OtherError["Parsing/format error"]
```

**Batch Validation:**

`ValidatePSPEntries` in [pkg/amd/psb/pspentries.go:249-271]() validates multiple entries by type:

```go
func ValidatePSPEntries(
    amdFw *AMDFirmware,
    keyDB KeySet,
    directory DirectoryType,  // PSPDirectoryLevel1 or Level2
    entries []uint32,         // Entry types (e.g., 0x12, 0x50)
) ([]SignatureValidationResult, error)
```

**Common Entry Types Validated:**

| Entry Type | Name | Typical Signing Key |
|------------|------|---------------------|
| 0x08, 0x12 | SMU Off-chip Firmware | Key from database |
| 0x13 | Unlock Debug Image | Early secure PSP key |
| 0x24 | Security Policy Binary | Security policy key |
| 0x2A | MP5 Firmware | MP5 signing key |
| 0x30-0x37 | AGESA Binary 0-7 | AGESA key |
| 0x39 | SEV Code | SEV code key |
| 0x42 | DXIO PHY SRAM Firmware | DXIO key |
| 0x47 | DRTM TA | DRTM TA key |

**Sources:** [pkg/amd/psb/pspentries.go:249-299](), [pkg/amd/psb/pspentries.go:18-66]()

### BIOS RTM Volume Validation

The RTM (Root of Trust for Measurement) volume has special validation logic in [pkg/amd/psb/biosentries.go:159-228]():

```mermaid
graph TB
    Input["Inputs:<br/>AMDFirmware, biosLevel"]
    
    ExtractRTM["ExtractBIOSEntry()<br/>BIOSRTMVolumeEntry (0x62)"]
    ExtractSig["ExtractBIOSEntry()<br/>BIOSRTMSignatureEntry (0x07)"]
    ExtractDir["Extract BIOS Directory bytes<br/>from firmware image"]
    
    OEMKey["GetPSBSignBIOSKey()<br/>Get OEM key with KeyUsageFlag=PSBSignBIOS"]
    
    Concatenate["Concatenate:<br/>RTM Volume + BIOS Dir bytes"]
    
    Verify["NewSignedBlob()<br/>Verify with OEM key"]
    
    Result["SignatureValidationResult"]
    
    Input --> ExtractRTM
    Input --> ExtractSig
    Input --> ExtractDir
    Input --> OEMKey
    
    ExtractRTM --> Concatenate
    ExtractDir --> Concatenate
    
    Concatenate --> Verify
    ExtractSig --> Verify
    OEMKey --> Verify
    
    Verify --> Result
    
    Note1["Note: For BIOS Level 2,<br/>concatenation includes<br/>Level 1 + Level 2 directories"]
    Concatenate -.-> Note1
```

**Special Case for Level 2:**

When validating BIOS Directory Level 2, the signed data includes [pkg/amd/psb/biosentries.go:210-221]():
1. RTM Volume
2. BIOS Directory Level 1 bytes
3. BIOS Directory Level 2 bytes

This ensures the entire directory hierarchy is covered by the signature.

**Sources:** [pkg/amd/psb/biosentries.go:159-228](), [pkg/amd/psb/biosentries.go:230-262]()

## Complete Validation Pipeline

### Key Extraction and Firmware Validation Flow

```mermaid
graph TB
    Firmware["AMDFirmware Image<br/>(binary firmware file)"]
    
    subgraph KeyExtraction["GetKeys() - pkg/amd/psb/keys.go:469-510"]
        ExtractAMDRoot["Extract AMD Root Key<br/>PSP Dir Level 1, Entry 0x00"]
        ExtractKeyDB["Extract Key Database<br/>PSP Dir, Entry 0x50"]
        ParseKeyDB["parseKeyDatabase()<br/>Parse all keys in DB"]
        ExtractABL["Extract ABL Public Key<br/>PSP Dir, Entry 0x0A"]
        ExtractOEM["Extract OEM Signing Key<br/>BIOS Dir, Entry 0x05<br/>(if PSB enabled)"]
        
        ValidateKeyDB["Validate Key DB signature<br/>with AMD Root Key"]
        ValidateABL["Validate ABL Key signature<br/>with AMD Root Key"]
        ValidateOEM["Validate OEM Key signature<br/>with AMD Root Key"]
    end
    
    KeySet["KeySet<br/>(all trusted keys)"]
    
    subgraph Validation["Signature Validation"]
        ValidatePSP["ValidatePSPEntries()<br/>Validate PSP directory entries"]
        ValidateRTM["ValidateRTM()<br/>Validate BIOS RTM Volume"]
    end
    
    Results["[]SignatureValidationResult"]
    
    Firmware --> ExtractAMDRoot
    Firmware --> ExtractKeyDB
    Firmware --> ExtractABL
    Firmware --> ExtractOEM
    
    ExtractAMDRoot --> KeySet
    ExtractKeyDB --> ValidateKeyDB
    ValidateKeyDB --> ParseKeyDB
    ParseKeyDB --> KeySet
    ExtractABL --> ValidateABL
    ValidateABL --> KeySet
    ExtractOEM --> ValidateOEM
    ValidateOEM --> KeySet
    
    KeySet --> ValidatePSP
    KeySet --> ValidateRTM
    
    ValidatePSP --> Results
    ValidateRTM --> Results
```

**Sources:** [pkg/amd/psb/keys.go:469-510](), [pkg/amd/psb/keyset.go:164-214]()

## Error Handling

### Signature Verification Error Types

The codebase defines specific error types for different verification failures:

```mermaid
graph TB
    Error["Verification Errors"]
    
    SigCheckErr["SignatureCheckError<br/>pkg/amd/psb/errors.go:14-41"]
    UnknownKeyErr["UnknownSigningKeyError<br/>pkg/amd/psb/errors.go:43-60"]
    NotFoundErr["ErrNotFound<br/>pkg/amd/psb/errors.go:106-128"]
    InvalidFmtErr["ErrInvalidFormat<br/>pkg/amd/psb/errors.go:130-155"]
    
    Error --> SigCheckErr
    Error --> UnknownKeyErr
    Error --> NotFoundErr
    Error --> InvalidFmtErr
    
    SigCheckErr -->|Contains| SigKey["*Key signingKey<br/>The key that failed"]
    SigCheckErr -->|Contains| SigElem["FirmwareItem signedElement<br/>What was being verified"]
    SigCheckErr -->|Contains| SigErr["error err<br/>Underlying error from rsa.VerifyPSS()"]
    
    UnknownKeyErr -->|Contains| UnkKeyID["KeyID keyID<br/>The unknown key identifier"]
    UnknownKeyErr -->|Contains| UnkElem["FirmwareItem signedElement<br/>What needed the key"]
```

**Error Context Enrichment:**

The `addFirmwareItemToError` function in [pkg/amd/psb/errors.go:157-194]() adds context about which firmware item failed:

| Error Type | Item Added | Example |
|------------|------------|---------|
| `SignatureCheckError` | PSP/BIOS directory entry | "entry '0x12' of psp directory level 2" |
| `UnknownSigningKeyError` | Directory or entry | "entry '0x50' (SPI_ROM_PUBLIC_KEYS) of psp directory level 2" |
| `ErrNotFound` | Missing entry/directory | "entry '0x05' (BIOS_PUBLIC_KEY) instance 0 of bios directory level 2" |

**Sources:** [pkg/amd/psb/errors.go:1-194]()

### SignatureValidationResult

The `SignatureValidationResult` type in [pkg/amd/psb/signature.go:113-147]() encapsulates validation outcomes:

```go
type SignatureValidationResult struct {
    signingKey    *Key      // Key used to verify (may be nil)
    signedElement string    // Description of what was validated
    err           error     // nil if valid, error otherwise
}
```

**Result Interpretation:**

| Condition | Meaning |
|-----------|---------|
| `err == nil` | Signature is valid |
| `err is SignatureCheckError` | Signature invalid but key is known |
| `err is UnknownSigningKeyError` | Signing key not in KeySet |
| `err is other` | Parsing or format error |
| `signingKey != nil` | The key that was used for verification |

**Sources:** [pkg/amd/psb/signature.go:113-147]()

## Testing and Validation Examples

### Test Coverage

The test suite validates the complete signature verification pipeline:

**Key Parsing Tests** [pkg/amd/psb/keys_test.go:61-122]():
- Root key field validation
- OEM key signature validation
- Key database parsing (7 keys expected)
- Platform binding info extraction
- Security feature vector parsing

**PSP Binary Tests** [pkg/amd/psb/psbbinary_test.go:54-177]():
- PSP header parsing (version 0x31535024)
- Signed data extraction
- Signature validation against key database
- Corruption detection (wrong signature, wrong key)
- Entry extraction and patching

**Validation Test Flow:**

```mermaid
sequenceDiagram
    participant Test
    participant Firmware
    participant KeySet
    participant Validator
    
    Test->>Firmware: ParseAMDFirmware(image)
    Test->>KeySet: GetKeys(amdFw, level=2)
    KeySet->>KeySet: Extract AMD Root Key
    KeySet->>KeySet: Parse Key Database (0x50)
    KeySet->>KeySet: Extract ABL Key (0x0A)
    KeySet-->>Test: KeySet with 7+ keys
    
    Test->>Validator: ValidatePSPEntries(amdFw, keySet, PSPLevel2, [0x12])
    Validator->>Validator: Extract SMU off-chip FW (0x12)
    Validator->>Validator: Create PSPBinary
    Validator->>Validator: getSignedBlob(keySet)
    Validator->>Validator: Verify RSA-PSS signature
    Validator-->>Test: []SignatureValidationResult
    
    Test->>Test: Assert err == nil
    Test->>Test: Assert signingKey.KeyID matches expected
```

**Sources:** [pkg/amd/psb/keys_test.go:1-150](), [pkg/amd/psb/psbbinary_test.go:1-299]()

---

# Page: Binary Parsing Techniques

# Binary Parsing Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/intel/metadata/fit/calc_offset.go](pkg/intel/metadata/fit/calc_offset.go)
- [pkg/intel/metadata/fit/check/bounds.go](pkg/intel/metadata/fit/check/bounds.go)
- [pkg/intel/metadata/fit/check/errors.go](pkg/intel/metadata/fit/check/errors.go)
- [pkg/intel/metadata/fit/entry.go](pkg/intel/metadata/fit/entry.go)
- [pkg/intel/metadata/fit/entry_headers.go](pkg/intel/metadata/fit/entry_headers.go)
- [pkg/intel/metadata/fit/entry_type.go](pkg/intel/metadata/fit/entry_type.go)
- [pkg/intel/metadata/fit/get_entries.go](pkg/intel/metadata/fit/get_entries.go)
- [pkg/intel/metadata/fit/table.go](pkg/intel/metadata/fit/table.go)
- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/file.go](pkg/uefi/file.go)
- [pkg/uefi/firmwarevolume.go](pkg/uefi/firmwarevolume.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/section.go](pkg/uefi/section.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/visitors/assemble.go](pkg/visitors/assemble.go)

</details>



## Purpose and Scope

This page documents the low-level binary parsing techniques used throughout the fiano codebase to parse firmware images. It covers the fundamental patterns for reading binary data, searching for signatures, calculating offsets, validating boundaries, and handling errors. These techniques are applied across all firmware types—UEFI, Intel FIT, AMD, and Coreboot.

For information about the high-level parsing architecture and firmware structure hierarchies, see [UEFI Parsing Architecture](#3.1). For cryptographic verification techniques, see [Cryptographic Verification](#8.1).

---

## Overview of Parsing Patterns

The fiano codebase employs several core techniques when parsing binary firmware:

1. **Signature searching** - Locating known byte patterns to find structure boundaries
2. **Binary structure reading** - Using `encoding/binary` to deserialize packed data
3. **Size field interpretation** - Handling variable-width size fields (3-byte, 64-bit extended)
4. **Address translation** - Converting between physical addresses and file offsets
5. **Bounds checking** - Validating buffer access before operations
6. **Progressive parsing** - Iteratively parsing sequences with alignment
7. **Error handling** - Providing detailed error context with offsets

```mermaid
graph TB
    Input["Binary Firmware Image<br/>([]byte)"]
    
    SigSearch["Signature Search<br/>FindSignature()"]
    BoundsCheck["Bounds Checking<br/>check.BytesRange()"]
    BinaryRead["Binary Read<br/>binary.Read()"]
    SizeCalc["Size Calculation<br/>Read3Size(), etc."]
    AddrTrans["Address Translation<br/>CalculateOffsetFromPhysAddr()"]
    Validate["Validation<br/>Size checks, Type checks"]
    
    Parsed["Parsed Structure<br/>(FirmwareVolume, File, etc.)"]
    
    Input --> SigSearch
    SigSearch --> BoundsCheck
    BoundsCheck --> BinaryRead
    BinaryRead --> SizeCalc
    BinaryRead --> AddrTrans
    SizeCalc --> Validate
    AddrTrans --> Validate
    Validate --> Parsed
    
    Error["Error with Context<br/>(offset, expected vs actual)"]
    BoundsCheck -.invalid.-> Error
    BinaryRead -.EOF/error.-> Error
    Validate -.invalid.-> Error
```

**Diagram: Binary Parsing Flow**

Sources: [pkg/uefi/section.go:356-482](), [pkg/uefi/file.go:428-509](), [pkg/uefi/firmwarevolume.go:194-296]()

---

## Signature and Magic Byte Searching

Firmware images contain various structures that begin with known "magic" byte sequences (signatures). Parsers search for these signatures to locate structure boundaries.

### UEFI Flash Signature

The Intel Flash Descriptor begins with the signature `0x5A 0xA5 0xF0 0x0F`. The `FindSignature` function searches for this at expected offsets:

| Offset | Type | Description |
|--------|------|-------------|
| 0x00 | ICH8/9/10 | Signature at start of image |
| 0x10 | PCH | Signature after 16-byte reserved area |

The signature search validates both locations:

```mermaid
graph LR
    Buffer["buf []byte"]
    
    Check1["Check buf[16:20]<br/>== FlashSignature"]
    Check2["Check buf[0:4]<br/>== FlashSignature"]
    
    PCH["Return offset 20<br/>(PCH format)"]
    ICH["Return offset 4<br/>(ICH format)"]
    NotFound["Return -1<br/>os.ErrNotExist"]
    
    Buffer --> Check1
    Check1 -.match.-> PCH
    Check1 -.no match.-> Check2
    Check2 -.match.-> ICH
    Check2 -.no match.-> NotFound
```

**Diagram: Flash Signature Detection Logic**

Sources: [pkg/uefi/flash.go:44-63]()

### Firmware Volume Signature

Firmware volumes use the signature `_FVH` (0x5F 0x46 0x56 0x48) located 40 bytes before the volume header start. The `FindFirmwareVolumeOffset` function performs an 8-byte aligned search:

- Starts at offset 32 (to account for the -40 byte adjustment)
- Searches every 8 bytes
- Returns offset adjusted to volume start (signature offset - 40)
- Returns -1 if not found

Sources: [pkg/uefi/firmwarevolume.go:175-192]()

### NVAR Entry Signature

NVAR entries use the signature `NVAR` (0x4E 0x56 0x41 0x52 or `NVarEntrySignature = 0x5241564E` in little-endian):

```go
// From nvram.go
const NVarEntrySignature uint32 = 0x5241564E
```

The parser checks this signature when parsing individual entries and determines whether to continue parsing or treat the remaining space as erased.

Sources: [pkg/uefi/nvram.go:45](), [pkg/uefi/nvram.go:222-236](), [pkg/uefi/nvram.go:443-445]()

### FIT Table Magic

The Intel Firmware Interface Table uses `_FIT_   ` (8 ASCII characters) as the address field in the first entry to identify the table:

Sources: [pkg/intel/metadata/fit/table.go:223-235]()

---

## Binary Structure Reading

All firmware structures are serialized in **little-endian** byte order. Parsing uses Go's `encoding/binary` package with `bytes.NewReader` for sequential reading.

### Basic Reading Pattern

```mermaid
graph TB
    Buffer["buf []byte"]
    Reader["bytes.NewReader(buf)"]
    Struct["struct { ... }"]
    BinaryRead["binary.Read(reader,<br/>binary.LittleEndian,<br/>&struct)"]
    Check["err != nil?"]
    Error["Return error"]
    Success["Use struct"]
    
    Buffer --> Reader
    Reader --> BinaryRead
    Struct --> BinaryRead
    BinaryRead --> Check
    Check -.yes.-> Error
    Check -.no.-> Success
```

**Diagram: Binary Structure Reading Pattern**

Example from section parsing:

```go
// Read standard section header
r := bytes.NewReader(buf)
if err := binary.Read(r, binary.LittleEndian, &s.Header.SectionHeader); err != nil {
    return nil, err
}
```

Sources: [pkg/uefi/section.go:361-364]()

### Progressive Field Reading

For structures with variable-length components, parsers read fields progressively:

**Example: NVAR Entry Parsing**

```mermaid
graph TB
    Start["Start: buf []byte, offset"]
    
    ReadHeader["binary.Read()<br/>NVarHeader<br/>(10 bytes)"]
    ValidateSig["Validate Signature<br/>== NVarEntrySignature"]
    CheckValid["Check Attributes<br/>& NVarEntryValid"]
    
    ReadGUID["Read GUID or Index<br/>(16 or 1 byte)"]
    ReadName["Read Name<br/>(null-terminated)"]
    
    ParsedEntry["NVar entry"]
    
    Start --> ReadHeader
    ReadHeader --> ValidateSig
    ValidateSig --> CheckValid
    CheckValid --> ReadGUID
    ReadGUID --> ReadName
    ReadName --> ParsedEntry
    
    Err1["Error:<br/>Invalid signature"]
    Err2["Error:<br/>Invalid entry"]
    
    ValidateSig -.fail.-> Err1
    CheckValid -.fail.-> Err2
```

**Diagram: Progressive NVAR Entry Parsing**

The parser maintains a `DataOffset` field that tracks the current read position for variable-length data:

Sources: [pkg/uefi/nvram.go:222-492]()

### Reader Position Management

Some parsers use `io.Seeker` operations to jump to specific offsets:

```go
// Jump to extended header offset
r := bytes.NewReader(data[fv.ExtHeaderOffset:])
if err := binary.Read(r, binary.LittleEndian, &fv.FirmwareVolumeExtHeader); err != nil {
    return nil, fmt.Errorf("unable to parse FV extended header, got: %v", err)
}
```

Sources: [pkg/uefi/firmwarevolume.go:242-245]()

---

## Size Field Handling

Firmware structures use various size encoding schemes that require special handling.

### Three-Byte Size Fields

UEFI files and sections use 3-byte size fields to save space. Helper functions convert between 3-byte arrays and uint64:

| Function | Purpose |
|----------|---------|
| `Read3Size([3]uint8) uint64` | Convert 3-byte array to uint64 |
| `Write3Size(uint64) [3]uint8` | Convert uint64 to 3-byte array (or 0xFFFFFF if too large) |

The special value `0xFFFFFF` indicates an extended size field follows:

```mermaid
graph TB
    Size3["Size [3]uint8"]
    
    CheckFF["Size == 0xFFFFFF?"]
    
    ReadExt["Read ExtendedSize<br/>(uint32 or uint64)"]
    UseSmall["Use Read3Size()<br/>result"]
    
    Result["Final size value"]
    
    Size3 --> CheckFF
    CheckFF -.yes.-> ReadExt
    CheckFF -.no.-> UseSmall
    ReadExt --> Result
    UseSmall --> Result
```

**Diagram: Three-Byte Size Field Handling**

**Section Example:**

```go
if s.Header.Size == [3]uint8{0xFF, 0xFF, 0xFF} {
    // Extended Header
    if err := binary.Read(r, binary.LittleEndian, &s.Header.ExtendedSize); err != nil {
        return nil, err
    }
    headerSize = unsafe.Sizeof(SectionExtHeader{})
} else {
    s.Header.ExtendedSize = uint32(Read3Size(s.Header.Size))
}
```

Sources: [pkg/uefi/section.go:375-388](), [pkg/uefi/file.go:445-460]()

### FIT Entry Size Field

Intel FIT entries use a `Uint24` field that stores size as a **multiple of 16 bytes**:

```go
// Size returns the size in bytes
func (size SizeM16) Size() uint { return uint(size) << 4 }
```

To get the actual data size, shift left by 4 bits (multiply by 16):

```go
dataSize := uint64(hdr.Size.Uint32()) << 4
```

Sources: [pkg/intel/metadata/fit/entry_headers.go:102-127](), [pkg/intel/metadata/fit/entry_headers.go:384-386]()

### Size Validation

After reading sizes, parsers validate them against buffer lengths:

```go
if buflen := len(buf); int(s.Header.ExtendedSize) > buflen {
    return nil, fmt.Errorf("section size mismatch! Section has size %v, but buffer is %v bytes big",
        s.Header.ExtendedSize, buflen)
}
```

Sources: [pkg/uefi/section.go:396-399](), [pkg/uefi/file.go:462-465]()

---

## Address Translation

Intel firmware uses physical memory addresses (in the 4GB address space) to reference data locations. These must be translated to file offsets for parsing.

### Physical Address Calculation

Intel x86 systems map the SPI flash to a fixed location at the top of the 4GB address space. The base address is:

```go
const BasePhysAddr uint64 = 0x100000000  // 4GB
```

**Address Translation Functions:**

| Function | Formula | Purpose |
|----------|---------|---------|
| `CalculatePhysAddrFromOffset(offset, size)` | `(BasePhysAddr - size) + offset` | Offset → Physical Address |
| `CalculateOffsetFromPhysAddr(physAddr, size)` | `physAddr - (BasePhysAddr - size)` | Physical Address → Offset |
| `CalculateTailOffsetFromPhysAddr(physAddr)` | `BasePhysAddr - physAddr` | Offset from end of 4GB |

```mermaid
graph TB
    subgraph "Physical Address Space"
        PhysStart["0x00000000<br/>(Start of 4GB)"]
        FirmStart["BasePhysAddr - imageSize<br/>(Firmware Start Addr)"]
        Target["physAddr<br/>(Target Address)"]
        PhysEnd["0x100000000<br/>(BasePhysAddr)"]
        
        PhysStart -.unused.-> FirmStart
        FirmStart --> Target
        Target --> PhysEnd
    end
    
    subgraph "File Offset Space"
        FileStart["Offset 0<br/>(Start of File)"]
        TargetOff["offset<br/>(Target Offset)"]
        FileEnd["imageSize<br/>(End of File)"]
        
        FileStart --> TargetOff
        TargetOff --> FileEnd
    end
    
    Calc["offset =<br/>physAddr - (BasePhysAddr - imageSize)"]
    Target --> Calc
    Calc --> TargetOff
```

**Diagram: Physical Address to Offset Translation**

**Example: FIT Pointer Lookup**

The FIT pointer is stored 64 bytes from the end of the image and contains a physical address:

```go
// Calculate pointer location
fitPointerStartIdx := firmwareSize - 0x40  // consts.FITPointerOffset = 64

// Read pointer value (physical address)
fitPointerValue := binary.LittleEndian.Uint64(fitPointerBytes)

// Convert to offset
fitPointerOffset := CalculateTailOffsetFromPhysAddr(fitPointerValue)
startIdx := uint64(firmwareSize) - fitPointerOffset
```

Sources: [pkg/intel/metadata/fit/calc_offset.go:9-45](), [pkg/intel/metadata/fit/table.go:131-198]()

### Address Usage in FIT Entries

FIT entry headers contain a 64-bit `Address` field that can be interpreted as either:
- A physical address (most common)
- A 64-bit magic value (`_FIT_   ` for the first entry)

The `Address64` type provides helper methods:

```go
// Convert to offset for a given firmware size
offset := addr.Offset(firmwareSize)

// Set from offset
addr.SetOffset(offset, firmwareSize)
```

Sources: [pkg/intel/metadata/fit/entry_headers.go:148-166]()

---

## Bounds Checking and Validation

Robust parsing requires validating all buffer accesses before reading to prevent panics.

### Boundary Check Patterns

**Pre-read Size Check:**

```go
if len(buf) < FirmwareVolumeMinSize {
    return nil, fmt.Errorf("Firmware Volume size too small: expected %v bytes, got %v",
        FirmwareVolumeMinSize, len(buf))
}
```

Sources: [pkg/uefi/firmwarevolume.go:199-204]()

**Post-parse Size Check:**

```go
if fv.Length > uint64(len(data)) {
    return nil, fmt.Errorf("invalid FV length (is greater than the data length): %d > %d",
        fv.Length, len(data))
}
```

Sources: [pkg/uefi/firmwarevolume.go:230-233]()

### FIT Bounds Checking

The FIT parsing code uses a dedicated `check` package for boundary validation:

```go
if err := check.BytesRange(uint(firmwareSize), int(startIdx), int(endIdx)); err != nil {
    return 0, 0, fmt.Errorf("invalid fit pointer bytes range: %w", err)
}
```

The `BytesRange` function validates:
- `startIdx >= 0`
- `startIdx <= endIdx`
- `endIdx < bufferLength`

```mermaid
graph TB
    Input["BytesRange(length, startIdx, endIdx)"]
    
    Check1["startIdx < 0?"]
    Check2["endIdx < startIdx?"]
    Check3["endIdx >= length?"]
    
    Err1["ErrStartLessThanZero"]
    Err2["ErrEndLessThanStart"]
    Err3["ErrEndGreaterThanLength"]
    
    OK["Return nil<br/>(valid range)"]
    
    Input --> Check1
    Check1 -.yes.-> Err1
    Check1 -.no.-> Check2
    Check2 -.yes.-> Err2
    Check2 -.no.-> Check3
    Check3 -.yes.-> Err3
    Check3 -.no.-> OK
```

**Diagram: FIT Bounds Checking Logic**

Sources: [pkg/intel/metadata/fit/check/bounds.go:11-33](), [pkg/intel/metadata/fit/check/errors.go](), [pkg/intel/metadata/fit/table.go:188-190]()

### Header Oversize Detection

Parsers detect when headers claim to be larger than available data:

```go
if len(s.buf) <= int(headerSize) {
    return nil, &ErrOversizeHdr{hdrsiz: headerSize, bufsiz: len(s.buf)}
}
```

This custom error type provides clear diagnostics:

```go
type ErrOversizeHdr struct {
    hdrsiz uintptr
    bufsiz int
}

func (e *ErrOversizeHdr) Error() string {
    return fmt.Sprintf("Header size %#x larger than available data %#x", e.hdrsiz, e.bufsiz)
}
```

Sources: [pkg/uefi/section.go:346-354](), [pkg/uefi/section.go:449-452]()

---

## Progressive Parsing with Alignment

Many firmware structures contain sequences of variable-length items. Parsers use loop-based progressive parsing with offset tracking and alignment.

### General Progressive Parsing Pattern

```mermaid
graph TB
    Start["offset = startOffset"]
    
    Loop["Loop while<br/>offset < endOffset"]
    
    Parse["Parse item at offset"]
    GetSize["itemSize = item.Size()"]
    Align["offset = Align(offset + itemSize)"]
    
    Done["All items parsed"]
    
    Start --> Loop
    Loop -.continue.-> Parse
    Parse --> GetSize
    GetSize --> Align
    Align --> Loop
    Loop -.end.-> Done
```

**Diagram: Progressive Parsing Loop**

### Firmware Volume File Parsing

Firmware volumes contain a sequence of files that must be aligned:

```go
lh := fv.Length - FileHeaderMinLength
var prevLen uint64
for offset := fv.DataOffset; offset < lh; offset += prevLen {
    offset = Align8(offset)  // Align to 8-byte boundary
    
    if uint64(len(data)) <= offset {
        return nil, fmt.Errorf("offset %#x is beyond end of FV data (%#x)", offset, len(data))
    }
    
    file, err := NewFile(data[offset:])
    if err != nil {
        return nil, fmt.Errorf("unable to construct firmware file at offset %#x into FV: %v", offset, err)
    }
    
    if file == nil {
        // Reached free space
        fv.FreeSpace = fv.Length - offset
        break
    }
    
    fv.Files = append(fv.Files, file)
    prevLen = file.Header.ExtendedSize
    
    if prevLen == 0 {
        return nil, fmt.Errorf("invalid length of file at offset %#x", offset)
    }
}
```

Sources: [pkg/uefi/firmwarevolume.go:273-294]()

### Section Parsing Within Files

Files contain sections aligned to 4-byte boundaries:

```go
for i, offset := 0, f.DataOffset; offset < f.Header.ExtendedSize; i++ {
    s, err := NewSection(f.buf[offset:], i)
    if err != nil {
        return nil, fmt.Errorf("error parsing sections of file %v: %v", f.Header.GUID, err)
    }
    
    if s.Header.ExtendedSize == 0 {
        return nil, fmt.Errorf("invalid length of section of file %v", f.Header.GUID)
    }
    
    offset += uint64(s.Header.ExtendedSize)
    offset = Align4(offset)  // Align to 4-byte boundary
    
    f.Sections = append(f.Sections, s)
}
```

Sources: [pkg/uefi/file.go:494-507]()

### NVAR Store Parsing

NVAR stores contain entries until erased space is reached:

```go
for s.FreeSpaceOffset = uint64(0); s.FreeSpaceOffset < s.GUIDStoreOffset; {
    v, err := newNVar(s.buf[s.FreeSpaceOffset:s.GUIDStoreOffset], s.FreeSpaceOffset, &s)
    if err != nil {
        return nil, fmt.Errorf("error parsing NVAR entry at offset %#x: %v", s.FreeSpaceOffset, err)
    }
    
    if v == nil {
        break  // Reached erased space
    }
    
    s.Entries = append(s.Entries, v)
    s.FreeSpaceOffset += uint64(v.Header.Size)
    s.GUIDStoreOffset = s.Length - uint64(binary.Size(guid.GUID{}))*uint64(len(s.GUIDStore))
}
```

Sources: [pkg/uefi/nvram.go:581-592]()

---

## Alignment Handling

Firmware data structures require specific byte alignments. The codebase provides alignment helper functions:

| Function | Alignment | Formula |
|----------|-----------|---------|
| `Align4(offset)` | 4 bytes | `(offset + 3) & ^uint64(3)` |
| `Align8(offset)` | 8 bytes | `(offset + 7) & ^uint64(7)` |
| `Align(offset, base)` | `base` bytes | Custom algorithm |

**Align4 and Align8 Implementation Pattern:**

```go
// Align to 4 bytes
func Align4(offset uint64) uint64 {
    return (offset + 3) & ^uint64(3)
}

// Align to 8 bytes  
func Align8(offset uint64) uint64 {
    return (offset + 7) & ^uint64(7)
}
```

**Generic Alignment:**

```go
func Align(offset uint64, base uint64) uint64 {
    if offset%base == 0 {
        return offset
    }
    return ((offset / base) + 1) * base
}
```

### Alignment Usage Examples

**Between sections (4-byte):**

```go
offset = Align4(offset)  // Align before parsing next section
```

**Between files (8-byte):**

```go
alignedOffset := Align8(fileOffset)  // Align before placing file
```

**File data alignment (variable):**

```go
alignBase := file.Header.Attributes.GetAlignment()  // Get required alignment
fileDataOffset := Align(alignedOffset + headerLen, alignBase)
```

Sources: [pkg/visitors/assemble.go:88-112]()

### File Attribute Alignment

UEFI file headers specify alignment requirements via attributes. The `fileAttr` type provides `GetAlignment()`:

```go
func (a fileAttr) GetAlignment() uint64 {
    alignVal := (a & 0x38) >> 3
    alignVal |= (a & 0x02) << 2
    return fileAlignments[alignVal]
}
```

The `fileAlignments` table maps encoded values to actual byte alignments:

```go
var fileAlignments = []uint64{
    1, 16, 128, 512, 1024, 4*1024, 32*1024, 64*1024,
    128*1024, 256*1024, 512*1024, 1024*1024,
    2*1024*1024, 4*1024*1024, 8*1024*1024, 16*1024*1024,
}
```

Sources: [pkg/uefi/file.go:126-144](), [pkg/uefi/file.go:208-212]()

---

## Buffer Management

Parsers must decide whether to reference the input buffer directly or copy data. This affects memory usage and safety.

### ReadOnly Mode

The global `ReadOnly` flag controls buffer handling:

```go
if ReadOnly {
    s.buf = buf[:s.Header.ExtendedSize]  // Direct slice
} else {
    // Copy out the buffer
    newBuf := buf[:s.Header.ExtendedSize]
    s.buf = make([]byte, s.Header.ExtendedSize)
    copy(s.buf, newBuf)
}
```

**ReadOnly Mode Implications:**

| Mode | Memory | Safety | Use Case |
|------|--------|--------|----------|
| `ReadOnly = true` | Lower (slices only) | Requires immutable input | Fast inspection |
| `ReadOnly = false` | Higher (copies data) | Input can be modified | Modification/reassembly |

Sources: [pkg/uefi/section.go:401-408](), [pkg/uefi/file.go:467-474](), [pkg/uefi/firmwarevolume.go:256-263]()

### Slice vs Copy Helper

FIT parsing uses a helper that chooses the appropriate strategy:

```go
func sliceOrCopyBytesFrom(r io.ReadSeeker, startIdx, endIdx uint64) ([]byte, error) {
    switch r := r.(type) {
    case *bytesextra.ReadWriteSeeker:
        if err := check.BytesRange(uint(len(r.Storage)), int(startIdx), int(endIdx)); err != nil {
            return nil, err
        }
        return r.Storage[startIdx:endIdx], nil  // Direct slice
    default:
        return copyBytesFrom(r, startIdx, endIdx)  // Copy
    }
}
```

Sources: [pkg/intel/metadata/fit/entry.go:257-267]()

---

## Error Handling Patterns

Parsers provide detailed error context to aid debugging.

### Error Context Information

**Offset Information:**

```go
return nil, fmt.Errorf("error parsing sections of file %v: %v", f.Header.GUID, err)
```

```go
return nil, fmt.Errorf("unable to construct firmware file at offset %#x into FV: %v", offset, err)
```

**Size Mismatches:**

```go
return nil, fmt.Errorf("section size mismatch! Section has size %v, but buffer is %v bytes big",
    s.Header.ExtendedSize, buflen)
```

**Structured Error Types:**

Custom error types provide rich context:

```go
type ErrOversizeHdr struct {
    hdrsiz uintptr
    bufsiz int
}

func (e *ErrOversizeHdr) Error() string {
    return fmt.Sprintf("Header size %#x larger than available data %#x", e.hdrsiz, e.bufsiz)
}
```

Sources: [pkg/uefi/section.go:346-354](), [pkg/uefi/file.go:497]()

### Progressive Error Accumulation

FIT parsing accumulates errors in entry headers:

```go
err := entryInitDataSegmentBytes(entry, firmware)
if err != nil {
    base.HeadersErrors = append(base.HeadersErrors, err)
}
```

This allows parsing to continue and report all issues rather than failing on the first error.

Sources: [pkg/intel/metadata/fit/entry.go:298-301]()

### Early Return on Critical Errors

Non-recoverable errors cause immediate return:

```go
if v.Header.Signature != NVarEntrySignature {
    return fmt.Errorf("NVAR Signature not found")
}
```

```go
if prevLen == 0 {
    return nil, fmt.Errorf("invalid length of file at offset %#x", offset)
}
```

Sources: [pkg/uefi/nvram.go:228-230](), [pkg/uefi/firmwarevolume.go:291-293]()

---

## Concrete Parsing Example

This section walks through parsing a UEFI section to illustrate the techniques in practice.

```mermaid
sequenceDiagram
    participant C as Caller
    participant NS as NewSection()
    participant BR as bytes.Reader
    participant V as Validator
    participant P as Type Parser
    
    C->>NS: NewSection(buf, fileOrder)
    NS->>BR: bytes.NewReader(buf)
    NS->>BR: binary.Read(SectionHeader)
    BR-->>NS: Header data
    
    NS->>NS: Map type to string
    
    NS->>V: Check Size == 0xFFFFFF?
    alt Extended Size
        NS->>BR: binary.Read(ExtendedSize)
        BR-->>NS: 32-bit size
    else Normal Size
        NS->>NS: ExtendedSize = Read3Size(Size)
    end
    
    NS->>V: Validate size <= len(buf)
    
    alt ReadOnly mode
        NS->>NS: buf = buf[:ExtendedSize] (slice)
    else Copy mode
        NS->>NS: buf = make() + copy()
    end
    
    NS->>NS: Switch on Header.Type
    
    alt SectionTypeGUIDDefined
        NS->>BR: binary.Read(GUIDDefinedHeader)
        BR-->>NS: GUID, DataOffset, Attributes
        NS->>P: Decompress if needed
        P->>P: Loop parse encapsulated sections
        P->>P: Align4() between sections
        P-->>NS: Encapsulated sections
    else SectionTypeUserInterface
        NS->>P: UCS2ToUTF8(buf[headerSize:])
        P-->>NS: Name string
    else SectionTypeVersion
        NS->>BR: Read BuildNumber (uint16)
        NS->>P: UCS2ToUTF8(remainder)
        P-->>NS: Version string
    else SectionTypeFirmwareVolumeImage
        NS->>P: NewFirmwareVolume(buf[headerSize:])
        P-->>NS: Nested FV
    end
    
    NS-->>C: Section object
```

**Diagram: UEFI Section Parsing Sequence**

**Step-by-step breakdown:**

1. **Initialize and read header** [section.go:359-367]():
   - Create `Section` struct with `FileOrder`
   - Create `bytes.NewReader` from input buffer
   - `binary.Read` the `SectionHeader` (4 bytes: 3-byte size + 1-byte type)
   - Map type byte to human-readable string

2. **Handle extended size** [section.go:375-388]():
   - Check if `Size == [3]uint8{0xFF, 0xFF, 0xFF}`
   - If true, read next 4 bytes as `ExtendedSize` (uint32)
   - Otherwise, convert 3-byte size using `Read3Size()`

3. **Validate size** [section.go:396-399]():
   - Ensure `ExtendedSize <= len(buf)`
   - Return error with details if invalid

4. **Buffer management** [section.go:401-408]():
   - If `ReadOnly`: slice original buffer
   - Otherwise: allocate new buffer and copy

5. **Type-specific parsing** [section.go:411-479]():
   - Switch on `Header.Type`
   - For GUID-defined sections:
     - Read `SectionGUIDDefinedHeader` (GUID + DataOffset + Attributes)
     - Check if decompression needed (`GUIDEDSectionProcessingRequired`)
     - Decompress using compressor identified by GUID
     - Loop parse encapsulated sections with 4-byte alignment
   - For UI sections: decode UCS-2 name
   - For version sections: read build number + UCS-2 version string
   - For FV image sections: recursively parse nested firmware volume

6. **Return parsed section**

Sources: [pkg/uefi/section.go:356-482]()

---

## Summary

Binary parsing in fiano follows consistent patterns:

1. **Signature search** locates structure boundaries using known byte patterns
2. **Binary reading** uses `encoding/binary` with little-endian byte order
3. **Size handling** interprets 3-byte fields, extended sizes, and multiples of 16
4. **Address translation** converts physical addresses to file offsets for Intel firmware
5. **Bounds checking** validates all buffer accesses before reading
6. **Progressive parsing** loops through sequences with proper alignment
7. **Buffer management** chooses between slicing and copying based on use case
8. **Error handling** provides rich context with offsets and structure details

These techniques enable robust parsing of complex, nested firmware structures while maintaining safety and providing clear diagnostics when parsing fails.

Sources: [pkg/uefi/section.go](), [pkg/uefi/file.go](), [pkg/uefi/firmwarevolume.go](), [pkg/uefi/flash.go](), [pkg/uefi/nvram.go](), [pkg/intel/metadata/fit/entry.go](), [pkg/intel/metadata/fit/entry_headers.go](), [pkg/intel/metadata/fit/table.go](), [pkg/intel/metadata/fit/calc_offset.go](), [pkg/intel/metadata/fit/check/bounds.go](), [pkg/visitors/assemble.go]()

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/biosregion.go](pkg/uefi/biosregion.go)
- [pkg/uefi/flash.go](pkg/uefi/flash.go)
- [pkg/uefi/flash_test.go](pkg/uefi/flash_test.go)
- [pkg/uefi/fuzz.go](pkg/uefi/fuzz.go)
- [pkg/uefi/fuzz_test.go](pkg/uefi/fuzz_test.go)
- [pkg/uefi/meregion.go](pkg/uefi/meregion.go)
- [pkg/uefi/meregion_test.go](pkg/uefi/meregion_test.go)
- [pkg/uefi/nvram.go](pkg/uefi/nvram.go)
- [pkg/uefi/nvram_test.go](pkg/uefi/nvram_test.go)
- [pkg/uefi/rawregion.go](pkg/uefi/rawregion.go)
- [pkg/uefi/testdata/fuzz_in.txz](pkg/uefi/testdata/fuzz_in.txz)
- [pkg/uefi/uefi.go](pkg/uefi/uefi.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [pkg/visitors/extract.go](pkg/visitors/extract.go)
- [pkg/visitors/parsedir.go](pkg/visitors/parsedir.go)
- [pkg/visitors/table.go](pkg/visitors/table.go)
- [pkg/visitors/validate.go](pkg/visitors/validate.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)

</details>



This document describes the testing infrastructure and validation mechanisms used in the fiano firmware analysis toolkit. It covers unit testing patterns, integration testing with firmware images, fuzzing infrastructure, and runtime validation capabilities.

For information about the visitor pattern framework that enables validation, see [Visitor Pattern Framework](#4). For cryptographic verification details, see [Cryptographic Verification](#8.1).

## Overview of Testing Infrastructure

Fiano employs multiple layers of testing and validation to ensure correctness and robustness when parsing and manipulating firmware images:

1. **Unit Tests**: Component-specific tests for individual parsers and data structures
2. **Integration Tests**: End-to-end tests using real firmware ROM images
3. **Fuzzing**: Automated testing with randomized inputs to detect crashes and edge cases
4. **Runtime Validation**: The `Validate` visitor for checking parsed structures

```mermaid
graph TB
    subgraph "Testing Layers"
        UNIT["Unit Tests<br/>Component-specific"]
        INTEG["Integration Tests<br/>utk_test.go"]
        FUZZ["Fuzzing<br/>fuzz.go + fuzz_test.go"]
        RUNTIME["Runtime Validation<br/>Validate visitor"]
    end
    
    subgraph "Test Targets"
        PARSE["Parsers<br/>flash, ME, NVRAM"]
        VISITOR["Visitors<br/>Extract, Assemble"]
        UTK["CLI Tools<br/>utk commands"]
    end
    
    UNIT --> PARSE
    INTEG --> VISITOR
    INTEG --> UTK
    FUZZ --> PARSE
    RUNTIME --> PARSE
    RUNTIME --> VISITOR
    
    subgraph "Test Data"
        FIXTURES["Test Fixtures<br/>testdata/"]
        ROMS["Integration ROMs<br/>integration/roms/"]
        CORPUS["Fuzz Corpus<br/>fuzz_in.txz"]
    end
    
    UNIT -.uses.-> FIXTURES
    INTEG -.uses.-> ROMS
    FUZZ -.uses.-> CORPUS
```

**Sources:** [integration/utk_test.go:1-185](), [pkg/uefi/fuzz_test.go:1-90](), [pkg/visitors/validate.go:1-260]()

## Unit Testing Framework

### Test Organization

Unit tests are co-located with their implementation files using Go's standard `_test.go` naming convention. Each parser component has dedicated test coverage.

```mermaid
graph LR
    subgraph "Unit Test Structure"
        ME_TEST["meregion_test.go"]
        FLASH_TEST["flash_test.go"]
        NVRAM_TEST["nvram_test.go"]
    end
    
    subgraph "Tested Components"
        ME_PARSER["MERegion<br/>MEFPT parsing"]
        FLASH_PARSER["FlashImage<br/>IFD parsing"]
        NVRAM_PARSER["NVarStore<br/>NVAR parsing"]
    end
    
    ME_TEST --> ME_PARSER
    FLASH_TEST --> FLASH_PARSER
    NVRAM_TEST --> NVRAM_PARSER
    
    subgraph "Test Patterns"
        TABLE["Table-Driven Tests"]
        FIXTURE["Fixture Data"]
        ERROR["Error Cases"]
    end
    
    ME_TEST -.uses.-> TABLE
    FLASH_TEST -.uses.-> FIXTURE
    NVRAM_TEST -.uses.-> ERROR
```

**Sources:** [pkg/uefi/meregion_test.go:1-118](), [pkg/uefi/flash_test.go:1-136](), [pkg/uefi/nvram_test.go:1-310]()

### Flash Image Tests

The flash image tests validate Intel Flash Descriptor parsing and region gap handling:

| Test Function | Purpose | Key Assertions |
|---------------|---------|----------------|
| `TestFindSignature` | Validate signature detection | Offset correctness, error types |
| `TestIsPCH` | Distinguish ICH vs PCH formats | Boolean result based on signature location |
| `TestFillRegionGaps` | Ensure continuous region coverage | No gaps or overlaps in region map |

Example test pattern from [pkg/uefi/flash_test.go:45-69]():

```go
func TestFindSignature(t *testing.T) {
    var tests = []struct {
        name   string
        buf    []byte
        offset int
        err    error
    }{
        {"empty buffer", nil, -1, ErrTooShort},
        {"ichSign", ichSig, 4, nil},
        {"pchSig", pchSig, 20, nil},
    }
    // Test execution follows table-driven pattern
}
```

**Sources:** [pkg/uefi/flash_test.go:14-136]()

### ME Region Tests

ME (Management Engine) region tests verify Flash Partition Table (FPT) parsing:

```mermaid
graph TB
    TEST_FPT["TestParseFPT"]
    TEST_NAME["TestMEName_Marshal/Unmarshal"]
    TEST_SIG["TestFindFPTSignature"]
    
    FPT_PARSER["NewMEFPT()"]
    NAME_TYPE["MEName type"]
    FIND_DESC["FindMEDescriptor()"]
    
    TEST_FPT --> FPT_PARSER
    TEST_NAME --> NAME_TYPE
    TEST_SIG --> FIND_DESC
    
    FIXTURE["MeRegion.bin fixture"]
    
    TEST_FPT -.reads.-> FIXTURE
```

The FPT parsing test at [pkg/uefi/meregion_test.go:96-117]() validates:
- Correct entry count (10 expected entries)
- Entry offset validity checking
- Partition metadata extraction

**Sources:** [pkg/uefi/meregion_test.go:1-118](), [pkg/uefi/meregion.go:136-167]()

### NVRAM Tests

NVRAM tests cover the complex NVAR entry parsing logic, including:

| Test Category | Functions | Coverage |
|---------------|-----------|----------|
| Header Parsing | `TestNVar_parseHeader` | Signature validation, size checks |
| Entry Creation | `TestNewNVar_noStore`, `TestNewNVar_Store` | Valid/invalid entries, linking |
| Store Creation | `TestNVar_NewNVarStore` | Multiple entries, erased regions |
| Assembly | `TestNVar_Assemble` | Binary reconstruction, checksums |

The NVRAM tests extensively use table-driven patterns with structured test cases at [pkg/uefi/nvram_test.go:58-135]().

**Sources:** [pkg/uefi/nvram_test.go:1-310]()

## Integration Testing

### Test Workflow

Integration tests validate end-to-end operations using real firmware images stored in the `integration/roms/` directory.

```mermaid
graph TB
    ROM["ROM Files<br/>roms/*.rom"]
    
    subgraph "TestExtractAssembleExtract"
        EXTRACT1["utk extract<br/>rom → dir1"]
        ASSEMBLE["utk save<br/>dir1 → tmp.rom"]
        EXTRACT2["utk extract<br/>tmp.rom → dir2"]
        COMPARE["Compare<br/>dir1 vs dir2"]
    end
    
    subgraph "TestRegressionJson"
        PARSE["uefi.Parse()"]
        JSON_GEN["JSON visitor<br/>Generate JSON"]
        JSON_CMP["diff against<br/>golden JSON"]
    end
    
    ROM --> EXTRACT1
    EXTRACT1 --> ASSEMBLE
    ASSEMBLE --> EXTRACT2
    EXTRACT2 --> COMPARE
    
    ROM --> PARSE
    PARSE --> JSON_GEN
    JSON_GEN --> JSON_CMP
    
    GOLDEN["OVMF.json<br/>Golden files"]
    JSON_CMP -.references.-> GOLDEN
```

**Sources:** [integration/utk_test.go:1-185]()

### Extract-Assemble-Extract Test

The primary integration test at [integration/utk_test.go:47-133]() validates that firmware can be:
1. Extracted to a directory structure
2. Reassembled into a binary image
3. Re-extracted to produce identical results

Key implementation details:

```go
// Test sequence from integration/utk_test.go:70-81
if err := utk.Run(tt, "extract", dir1); err != nil {
    t.Fatal(err)
}
if err := utk.Run(dir1, "save", tmpRom); err != nil {
    t.Fatal(err)
}
if err := utk.Run(tmpRom, "extract", dir2); err != nil {
    t.Fatal(err)
}
```

The test then recursively compares all files in `dir1` and `dir2`, filtering out size metadata that may differ due to compression variations at [integration/utk_test.go:94-130]().

**Sources:** [integration/utk_test.go:47-133](), [pkg/utk/utk.go:16-59]()

### JSON Regression Testing

The `TestRegressionJson` function at [integration/utk_test.go:143-184]() prevents unintended changes to the parsed firmware tree structure:

1. Parse ROM images using `uefi.Parse()`
2. Generate JSON representation via `visitors.JSON`
3. Compare against golden files (e.g., `OVMF.json`)

This catches structural changes that might break compatibility:

| File | Size | Purpose |
|------|------|---------|
| `integration/roms/OVMF.rom` | Binary | Test input |
| `integration/roms/OVMF.json` | ~200KB | Golden reference structure |

**Sources:** [integration/utk_test.go:143-184](), [integration/roms/OVMF.json:1-10]()

## Fuzzing Infrastructure

### Fuzz Configuration

Fiano supports fuzzing using `go-fuzz` to discover parsing bugs and edge cases. The fuzzing infrastructure consists of two components:

```mermaid
graph LR
    subgraph "Fuzzing Components"
        FUZZ_GO["fuzz.go<br/>Fuzz() function"]
        FUZZ_TEST["fuzz_test.go<br/>TestFuzzInputs"]
    end
    
    subgraph "Fuzzing Process"
        CORPUS["fuzz_in.txz<br/>Test corpus"]
        PARSE["uefi.Parse()"]
        DETECT["Crash detection"]
    end
    
    FUZZ_GO --> PARSE
    PARSE --> DETECT
    
    CORPUS --> FUZZ_TEST
    FUZZ_TEST --> PARSE
    
    subgraph "Build Tags"
        GOFUZZ["//go:build gofuzz"]
    end
    
    GOFUZZ -.controls.-> FUZZ_GO
```

**Sources:** [pkg/uefi/fuzz.go:1-46](), [pkg/uefi/fuzz_test.go:1-90]()

### Fuzz Entry Point

The `Fuzz()` function at [pkg/uefi/fuzz.go:37-45]() serves as the go-fuzz entry point:

```go
func Fuzz(b []byte) int {
    // Reset polarity before each run
    Attributes = ROMAttributes{ErasePolarity: poisonedPolarity}
    _, err := Parse(b)
    if err == nil {
        return MEH  // Parsed successfully
    }
    return WOW  // Interesting failure
}
```

Return values guide the fuzzer:
- `WOW (1)`: Interesting input that caused a unique error path
- `MEH (0)`: Input that parsed successfully or caused known errors
- `ICK (-1)`: Input that should be avoided

**Sources:** [pkg/uefi/fuzz.go:30-45]()

### Corpus Testing

The `TestFuzzInputs` function at [pkg/uefi/fuzz_test.go:36-89]() runs the fuzzing corpus as regular unit tests:

1. Extracts corpus from `testdata/fuzz_in.txz`
2. Runs each input through `uefi.Parse()`
3. Verifies no crashes occur (ignores errors)
4. Logging is disabled via `nopWriter` for performance

This allows CI systems to verify that previous fuzzing discoveries don't regress.

**Sources:** [pkg/uefi/fuzz_test.go:36-89](), [pkg/uefi/testdata/fuzz_in.txz:1-10]()

### Running the Fuzzer

To execute fuzzing (from comments in [pkg/uefi/fuzz.go:13-18]()):

```bash
go get github.com/dvyukov/go-fuzz/go-fuzz
go get github.com/dvyukov/go-fuzz/go-fuzz-build

mkdir fuzz
go-fuzz-build
go-fuzz -bin uefi-fuzz.zip -workdir fuzz
```

**Sources:** [pkg/uefi/fuzz.go:13-18]()

## Runtime Validation

### Validate Visitor

The `Validate` visitor at [pkg/visitors/validate.go:18-26]() performs runtime integrity checks on parsed firmware structures:

```mermaid
graph TB
    subgraph "Validate Visitor"
        RUN["Validate.Run()"]
        VISIT["Validate.Visit()"]
        ERRORS["Validate.Errors[]"]
    end
    
    subgraph "Validation Checks"
        FLASH["FlashImage<br/>Signature verification"]
        IFD["FlashDescriptor<br/>Base offsets"]
        FV["FirmwareVolume<br/>Header checksums"]
        FILE["File<br/>Size + checksums"]
        SECTION["Section<br/>Size validation"]
        REGION["Regions<br/>Bounds checking"]
    end
    
    RUN --> VISIT
    VISIT --> FLASH
    VISIT --> IFD
    VISIT --> FV
    VISIT --> FILE
    VISIT --> SECTION
    VISIT --> REGION
    
    FLASH -.appends.-> ERRORS
    IFD -.appends.-> ERRORS
    FV -.appends.-> ERRORS
    FILE -.appends.-> ERRORS
    SECTION -.appends.-> ERRORS
    REGION -.appends.-> ERRORS
```

**Sources:** [pkg/visitors/validate.go:1-260]()

### Validation Categories

The `Validate.Visit()` function at [pkg/visitors/validate.go:44-253]() implements firmware-type-specific checks:

| Firmware Type | Validations Performed |
|---------------|----------------------|
| `FlashImage` | Flash signature presence |
| `FlashDescriptor` | Base offset bounds, uniqueness |
| `FirmwareVolume` | Signature (`_FVH`), revision (2), header checksum, length |
| `File` | Size consistency, header checksum, body checksum (if enabled) |
| `Section` | Size field vs buffer length |
| `BIOSRegion` | Region validity, first FV presence, erase polarity consistency |
| `MERegion` | Region validity, bounds checking |

### FirmwareVolume Validation

The most comprehensive validation occurs for `FirmwareVolume` at [pkg/visitors/validate.go:89-132]():

```go
case *uefi.FirmwareVolume:
    // Minimum size check
    if fvlen < uefi.FirmwareVolumeMinSize {
        v.Errors = append(v.Errors, fmt.Errorf("length too small..."))
    }
    
    // Signature verification
    fvSigInt := binary.LittleEndian.Uint32([]byte("_FVH"))
    if f.Signature != fvSigInt {
        v.Errors = append(v.Errors, fmt.Errorf("signature was not _FVH..."))
    }
    
    // Header checksum
    sum, err := uefi.Checksum16(f.Buf()[:f.HeaderLen])
    if sum != 0 {
        v.Errors = append(v.Errors, fmt.Errorf("header did not sum to 0..."))
    }
```

**Sources:** [pkg/visitors/validate.go:89-132]()

### File Checksum Validation

File validation at [pkg/visitors/validate.go:133-185]() verifies both header and body checksums:

1. **Size Validation**: Extended size vs buffer length
2. **Header Checksum**: Via `File.ChecksumHeader()` 
3. **Body Checksum**: Only if `FVFileAttributes.HasChecksum()` is set

The body checksum calculation excludes the header at [pkg/visitors/validate.go:176-183]():

```go
if fh.Attributes.HasChecksum() {
    headerSize := uefi.FileHeaderMinLength
    if fh.Attributes.IsLarge() {
        headerSize = uefi.FileHeaderExtMinLength
    }
    if sum := uefi.Checksum8(f.Buf()[headerSize:]); sum != 0 {
        v.Errors = append(v.Errors, fmt.Errorf("body checksum failure..."))
    }
}
```

**Sources:** [pkg/visitors/validate.go:133-185]()

### CLI Integration

The Validate visitor is registered as a CLI command at [pkg/visitors/validate.go:256-259]():

```go
func init() {
    RegisterCLI("validate", "perform extra validation checks", 0, 
        func(args []string) (uefi.Visitor, error) {
            return &Validate{}, nil
        })
}
```

Usage:
```bash
utk firmware.rom validate
```

**Sources:** [pkg/visitors/validate.go:256-259](), [pkg/visitors/cli.go:29-42]()

## Test Data Management

### Test Fixtures

Test fixtures are organized by component:

```mermaid
graph TB
    subgraph "Test Data Locations"
        TESTDATA["pkg/uefi/testdata/<br/>fuzz_in.txz"]
        ROMS["integration/roms/<br/>*.rom, *.json"]
        DATA["data/<br/>Component fixtures"]
    end
    
    subgraph "Usage"
        UNIT["Unit Tests"]
        INTEG["Integration Tests"]
        FUZZ["Fuzz Tests"]
    end
    
    DATA --> UNIT
    ROMS --> INTEG
    TESTDATA --> FUZZ
    
    subgraph "Example Fixtures"
        ME_FIX["MeFirmware/<br/>MeRegion.bin"]
        GOLDEN["OVMF.json<br/>Golden output"]
    end
    
    DATA -.contains.-> ME_FIX
    ROMS -.contains.-> GOLDEN
```

**Sources:** [pkg/uefi/meregion_test.go:98-102](), [integration/utk_test.go:23-32]()

### Golden File Updates

When making intentional changes to the firmware tree structure, golden JSON files must be updated:

```bash
utk integration/roms/OVMF.rom json > integration/roms/OVMF.json
```

The test at [integration/utk_test.go:143-184]() will fail if the generated JSON doesn't match the golden file, prompting developers to review changes.

**Sources:** [integration/utk_test.go:136-142]()

## Testing Best Practices

### Erase Polarity Management

Many tests must reset the global erase polarity state before execution to avoid cross-test contamination:

```go
// From fuzz_test.go:84
Attributes = ROMAttributes{ErasePolarity: poisonedPolarity}

// From nvram_test.go:105
Attributes.ErasePolarity = 0xFF
```

The `poisonedPolarity` constant (`0xF0`) at [pkg/uefi/uefi.go:40]() is used to detect uninitialized polarity.

**Sources:** [pkg/uefi/fuzz_test.go:84](), [pkg/uefi/nvram_test.go:105](), [pkg/uefi/uefi.go:40-43]()

### Table-Driven Test Pattern

Most unit tests follow Go's table-driven pattern for comprehensive coverage:

```go
var tests = []struct {
    name   string    // Test case name
    input  []byte    // Input data
    want   result    // Expected result
    err    string    // Expected error message
}{
    {"case1", data1, result1, ""},
    {"case2", data2, result2, "error message"},
}

for _, test := range tests {
    t.Run(test.name, func(t *testing.T) {
        // Test execution
    })
}
```

Examples: [pkg/uefi/flash_test.go:46-68](), [pkg/uefi/nvram_test.go:15-32]()

**Sources:** [pkg/uefi/flash_test.go:46-68](), [pkg/uefi/nvram_test.go:15-32]()

### License Header Validation

The `scripts/checklicenses/checklicenses.go` tool at [scripts/checklicenses/checklicenses.go:1-117]() ensures all Go files include the proper BSD license header:

```go
var license = regexp.MustCompile(
    `^// Copyright [\d\-, ]+ the LinuxBoot Authors\. All rights reserved
// Use of this source code is governed by a BSD-style
// license that can be found in the LICENSE file\.`)
```

This runs as part of CI to maintain license compliance.

**Sources:** [scripts/checklicenses/checklicenses.go:26-30](), [scripts/checklicenses/checklicenses.go:57-116]()

## Test Execution

### Running Tests

```bash
# Run all tests
go test ./...

# Run specific package tests
go test ./pkg/uefi
go test ./integration

# Run with coverage
go test -cover ./...

# Run only integration tests
go test ./integration -v

# Run fuzzing
cd pkg/uefi
go-fuzz -bin uefi-fuzz.zip -workdir fuzz
```

### CI Integration

The test suite is designed for continuous integration:

- **Unit tests**: Execute quickly for rapid feedback
- **Integration tests**: Use temporary directories via `t.TempDir()` at [integration/utk_test.go:48]()
- **Fuzz corpus**: Runs in standard test mode for CI validation
- **License checks**: Automated via git ls-files at [scripts/checklicenses/checklicenses.go:63-67]()

**Sources:** [integration/utk_test.go:48](), [scripts/checklicenses/checklicenses.go:63-67]()

---

# Page: Contributing and Development

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [cmds/fmap/fmap.go](cmds/fmap/fmap.go)
- [cmds/glzma/glzma.go](cmds/glzma/glzma.go)
- [cmds/utk/utk.go](cmds/utk/utk.go)
- [fiano-logo.svg](fiano-logo.svg)
- [integration/roms/OVMF.json](integration/roms/OVMF.json)
- [integration/utk_test.go](integration/utk_test.go)
- [pkg/intel/metadata/cbnt/key.go](pkg/intel/metadata/cbnt/key.go)
- [pkg/uefi/visitor.go](pkg/uefi/visitor.go)
- [pkg/utk/utk.go](pkg/utk/utk.go)
- [pkg/visitors/cli.go](pkg/visitors/cli.go)
- [scripts/checklicenses/checklicenses.go](scripts/checklicenses/checklicenses.go)
- [scripts/pre-commit](scripts/pre-commit)

</details>



This page describes the development workflow, coding standards, testing infrastructure, and contribution process for the fiano project. For general architectural information, see [Architecture Overview](#1.2). For information about the testing patterns used in the codebase, see [Testing and Validation](#8.3).

## Development Environment Setup

### Prerequisites

Fiano requires **Go version 1.13 or later**. The CI/CD pipeline currently uses Go 1.22.

```bash
# Verify Go installation
go version

# Install fiano tools
go install github.com/linuxboot/fiano/cmds/utk@latest
go install github.com/linuxboot/fiano/cmds/fmap@latest
```

The executables are installed in `$HOME/go/bin`, which should be added to your `PATH`.

### Dependency Management

Fiano uses **Go modules** for dependency management:

```bash
# Download dependencies
go mod download
go mod verify

# Update a specific dependency
go get path/to/dependency/module@tag
```

Sources: [README.md:86-110]()

---

## Repository Structure

The repository is organized into command-line tools, core packages, testing infrastructure, and automation scripts:

```mermaid
graph TB
    ROOT["fiano repository"]
    
    subgraph "Command-Line Tools"
        UTK["cmds/utk/<br/>UEFI manipulation"]
        FMAP["cmds/fmap/<br/>Flash map parser"]
        CBFS["cmds/cbfs/<br/>Coreboot tool"]
        GLZMA["cmds/glzma/<br/>Compression utility"]
    end
    
    subgraph "Core Packages"
        PKG_UEFI["pkg/uefi/<br/>UEFI parsing"]
        PKG_VISITORS["pkg/visitors/<br/>Visitor implementations"]
        PKG_UTK["pkg/utk/<br/>UTK library"]
        PKG_FMAP["pkg/fmap/<br/>Flash map parsing"]
        PKG_AMD["pkg/amd/<br/>AMD firmware"]
        PKG_INTEL["pkg/intel/<br/>Intel firmware"]
        PKG_COMPRESSION["pkg/compression/<br/>Compression algorithms"]
    end
    
    subgraph "Testing & Automation"
        INTEGRATION["integration/<br/>Integration tests"]
        SCRIPTS["scripts/<br/>Helper scripts"]
        CIRCLECI[".circleci/<br/>CI/CD configuration"]
    end
    
    ROOT --> UTK
    ROOT --> FMAP
    ROOT --> CBFS
    ROOT --> GLZMA
    
    ROOT --> PKG_UEFI
    ROOT --> PKG_VISITORS
    ROOT --> PKG_UTK
    ROOT --> PKG_FMAP
    ROOT --> PKG_AMD
    ROOT --> PKG_INTEL
    ROOT --> PKG_COMPRESSION
    
    ROOT --> INTEGRATION
    ROOT --> SCRIPTS
    ROOT --> CIRCLECI
    
    UTK --> PKG_UTK
    PKG_UTK --> PKG_UEFI
    PKG_UTK --> PKG_VISITORS
    PKG_VISITORS --> PKG_UEFI
```

**Directory Layout:**

| Directory | Purpose |
|-----------|---------|
| `cmds/` | Command-line tool entry points (main packages) |
| `pkg/` | Reusable library packages organized by firmware type and functionality |
| `integration/` | Integration tests with test ROM files |
| `scripts/` | Development automation scripts (license checker, pre-commit hooks) |
| `.circleci/` | Continuous integration configuration |

Sources: [cmds/utk/utk.go:1-115](), [pkg/utk/utk.go:1-60](), [scripts/pre-commit:1-33]()

---

## Contributing Workflow

### Developer Sign-Off

All commits must include a sign-off line attesting to the [Developer Certificate of Origin](https://developercertificate.org/):

```
Signed-off-by: Your Name <username@youremail.com>
```

This can be added automatically with `git commit -s`.

### Contribution Process

```mermaid
flowchart LR
    FORK["Fork repository<br/>on GitHub"]
    BRANCH["Create feature<br/>branch"]
    DEVELOP["Make changes<br/>and commit"]
    PRECOMMIT["Run pre-commit<br/>checks"]
    PUSH["Push to fork"]
    PR["Create Pull<br/>Request"]
    REVIEW["Code review"]
    CI["CI/CD passes"]
    MERGE["Merge"]
    
    FORK --> BRANCH
    BRANCH --> DEVELOP
    DEVELOP --> PRECOMMIT
    PRECOMMIT --> PUSH
    PUSH --> PR
    PR --> REVIEW
    PR --> CI
    REVIEW --> MERGE
    CI --> MERGE
```

**Step-by-step:**

1. **Fork** the repository at https://github.com/linuxboot/fiano
2. **Clone** your fork and create a feature branch
3. **Make changes** following the code style guidelines
4. **Commit** with descriptive messages and sign-off
5. **Run** pre-commit checks (see below)
6. **Push** to your fork
7. **Create** a pull request against the main repository
8. **Respond** to code review feedback
9. **Wait** for CI/CD to pass

Every commit in your pull request must build successfully and pass all tests.

Sources: [CONTRIBUTING.md:1-101]()

---

## Code Style and Quality

### Formatting Standards

Fiano follows standard Go conventions from [Effective Go](https://golang.org/doc/effective_go.html):

- **Format with `gofmt -s`** (enforced in CI)
- **Standard imports separated** from third-party imports:
  ```go
  import (
      "regexp"
      "time"

      "github.com/linuxboot/fiano/pkg/uefi"
  )
  ```
- **No ineffectual assignments** (checked with `ineffassign`)

### Commit Message Format

```
<component>: Change summary

More detailed explanation of your changes: Why and how.
Wrap it to 72 characters.

Signed-off-by: <contributor@foo.com>
```

**Example:**
```
tcz: quiet it down

It had a spurious print that was both annoying and making
boot just a tad slower.

Signed-off-by: Ronald G. Minnich <rminnich@gmail.com>
```

### License Headers

All Go files must include the BSD 3-clause license header:

```go
// Copyright 2018 the LinuxBoot Authors. All rights reserved
// Use of this source code is governed by a BSD-style
// license that can be found in the LICENSE file.
```

The `scripts/checklicenses/checklicenses.go` tool verifies this in CI.

Sources: [CONTRIBUTING.md:29-72](), [.circleci/config.yml:36-38](), [scripts/checklicenses/checklicenses.go:26-30]()

---

## Testing Infrastructure

### Test Types and Commands

```mermaid
graph TB
    subgraph "Test Commands"
        TEST["go test ./..."]
        COVER["go test -cover ./..."]
        RACE["go test -race ./..."]
        INTEGRATION["integration/utk_test.go"]
    end
    
    subgraph "Test Categories"
        UNIT["Unit Tests<br/>Individual package tests"]
        INTEGRATION_TESTS["Integration Tests<br/>End-to-end workflows"]
        RACE_DETECT["Race Detection<br/>Concurrency issues"]
        COVERAGE["Coverage Analysis<br/>Code coverage metrics"]
    end
    
    TEST --> UNIT
    COVER --> COVERAGE
    RACE --> RACE_DETECT
    INTEGRATION --> INTEGRATION_TESTS
    
    UNIT --> CODE["Package code"]
    INTEGRATION_TESTS --> ROMS["integration/roms/<br/>Test ROM files"]
    RACE_DETECT --> CODE
    COVERAGE --> CODE
```

### Running Tests Locally

```bash
# Run all tests
go test ./...

# Run tests with coverage
go test -cover ./...

# Run race detector (slower but finds concurrency bugs)
go test -race ./...

# Run specific integration test
go test ./integration -run TestExtractAssembleExtract
```

### Integration Tests

The `integration/utk_test.go` file contains end-to-end tests:

- **`TestExtractAssembleExtract`**: Verifies roundtrip extract→assemble→extract produces identical results. This tests that the assembly process preserves logical structure even if binary representation differs (due to compression).
  
- **`TestRegressionJson`**: Compares JSON output against golden files to detect unintended tree structure changes.

Test ROMs are stored in `integration/roms/*.rom` with corresponding `.json` golden files.

Sources: [integration/utk_test.go:1-185](), [.circleci/config.yml:39-60]()

---

## CI/CD Pipeline

The project uses **CircleCI** for continuous integration. The pipeline is defined in `.circleci/config.yml` and runs on every pull request.

### Pipeline Jobs

```mermaid
graph LR
    TRIGGER["Pull Request<br/>or Commit"]
    
    subgraph "CircleCI Pipeline"
        CLEAN["clean-code<br/>job"]
        TEST["test job"]
        RACE["race job"]
        COVERAGE["coverage job"]
        LICENSE["check_licenses<br/>job"]
    end
    
    REPORT["Coverage Report<br/>to codecov.io"]
    SUCCESS["Merge Approval"]
    
    TRIGGER --> CLEAN
    CLEAN --> TEST
    CLEAN --> RACE
    CLEAN --> COVERAGE
    CLEAN --> LICENSE
    
    TEST --> SUCCESS
    RACE --> SUCCESS
    COVERAGE --> REPORT
    LICENSE --> SUCCESS
    REPORT --> SUCCESS
```

### Job Details

| Job | Purpose | Commands |
|-----|---------|----------|
| **clean-code** | Code quality checks | `ineffassign ./...`<br/>`go mod download`<br/>`go mod verify`<br/>`gofmt -s -l cmds pkg` |
| **test** | Run all tests | `go test -a -ldflags '-s' ./...`<br/>`go test -cover ./...` |
| **race** | Detect race conditions | `go test -race ./...` |
| **coverage** | Generate coverage report | `go test -coverprofile=profile.out -covermode=atomic`<br/>Upload to codecov.io |
| **check_licenses** | Verify license headers | `go run scripts/checklicenses/checklicenses.go` |

All jobs run on `cimg/go:1.22` Docker image and must pass before a PR can be merged.

Sources: [.circleci/config.yml:1-89](), [README.md:5-10]()

---

## Pre-Commit Hooks

The `scripts/pre-commit` hook can be installed to run checks before each commit:

```bash
# Install pre-commit hook
cp scripts/pre-commit .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

### Pre-Commit Checks

The hook performs the following checks on staged `.go` files:

1. **Format** with `gofmt -w -s`
2. **Lint** with `golint -set_exit_status`
3. **Vet** with `go vet ./...`
4. **Build** all command-line tools in `cmds/*/`
5. **Test** with `go test ./...`

If any check fails, the commit is aborted. This ensures code quality before pushing to remote.

Sources: [scripts/pre-commit:1-33]()

---

## Adding New Features

### Adding a New Visitor

Visitors are the primary extension mechanism for firmware manipulation. To add a new visitor:

```mermaid
flowchart TB
    CREATE["Create visitor struct<br/>in pkg/visitors/"]
    IMPLEMENT["Implement Visitor interface:<br/>Run() and Visit()"]
    REGISTER["Register with RegisterCLI()<br/>in init() function"]
    TEST["Add unit tests"]
    DOCUMENT["Update documentation"]
    
    CREATE --> IMPLEMENT
    IMPLEMENT --> REGISTER
    REGISTER --> TEST
    TEST --> DOCUMENT
    
    IMPLEMENT --> VISIT_METHOD["Visit(f Firmware)<br/>Type switch on firmware types<br/>Call f.ApplyChildren(v) to recurse"]
    IMPLEMENT --> RUN_METHOD["Run(f Firmware)<br/>Setup, call Visit(), Teardown"]
```

**Implementation Steps:**

1. **Create visitor struct** in `pkg/visitors/`:
   ```go
   // MyVisitor does something useful
   type MyVisitor struct {
       // Configuration fields
   }
   ```

2. **Implement the `Visitor` interface**:
   ```go
   func (v *MyVisitor) Run(f uefi.Firmware) error {
       // Setup code
       return v.Visit(f)
   }

   func (v *MyVisitor) Visit(f uefi.Firmware) error {
       switch f := f.(type) {
       case *uefi.File:
           // Handle files
           return f.ApplyChildren(v)
       case *uefi.Section:
           // Handle sections
           return nil
       default:
           return f.ApplyChildren(v)
       }
   }
   ```

3. **Register for CLI** (if exposing as command):
   ```go
   func init() {
       visitors.RegisterCLI("mycommand", 
           "Description of what it does",
           1, // Number of arguments
           func(args []string) (uefi.Visitor, error) {
               return &MyVisitor{/* parse args */}, nil
           })
   }
   ```

4. **Add tests** verifying the visitor behavior on sample firmware structures

The visitor will automatically be available in `utk` command-line tool after registration.

Sources: [pkg/uefi/visitor.go:1-37](), [pkg/visitors/cli.go:29-43]()

### Adding a New Command-Line Tool

To create a new command-line tool like `utk` or `fmap`:

1. **Create directory** `cmds/newtool/`
2. **Create `main.go`** with package `main` and `main()` function
3. **Add to `.gitignore`**: Add `cmds/newtool/newtool` to ignore the binary
4. **Import core packages** from `pkg/` as needed
5. **Update README.md** with usage examples
6. **Add tests** in `integration/` if appropriate

Sources: [cmds/utk/utk.go:1-115](), [cmds/fmap/fmap.go:1-373](), [cmds/glzma/glzma.go:1-73]()

---

## Communication and Support

### Channels

- **Slack**: [u-root.slack.com](https://u-root.slack.com) ([sign up](http://slack.u-root.com/))
- **Mailing List**: [u-root Google Group](https://groups.google.com/forum/#!forum/u-root)
- **Issues**: https://github.com/linuxboot/fiano/issues

### Code of Conduct

Follow the u-root [Code of Conduct](https://github.com/u-root/u-root/wiki/Code-of-Conduct) in all interactions.

### Getting Help

- **For bugs**: Submit an issue with reproduction steps and relevant ROM files (if possible)
- **For questions**: Ask on Slack in #fiano channel
- **For feature requests**: Open an issue describing the use case

Sources: [CONTRIBUTING.md:19-28](), [README.md:14-17]()

---

## Quality Controls and Badges

The project maintains several quality metrics displayed in the README:

- **CircleCI**: Build and test status
- **Go Report Card**: Code quality score
- **GoDoc**: API documentation coverage
- **CodeCov**: Test coverage percentage
- **License**: BSD 3-Clause

These badges provide quick visibility into project health and are updated automatically by the respective services.

Sources: [README.md:5-10](), [CONTRIBUTING.md:96-101]()