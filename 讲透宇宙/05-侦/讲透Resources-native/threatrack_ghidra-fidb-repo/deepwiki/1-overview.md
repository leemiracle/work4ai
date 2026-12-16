<!-- source: DeepWiki mcp.deepwiki.com · repo threatrack/ghidra-fidb-repo · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The ghidra-fidb-repo is a centralized repository of pre-generated Ghidra Function ID (FID) databases designed to accelerate reverse engineering workflows. This repository contains function signature databases for popular libraries across multiple architectures, enabling automated function identification and labeling in Ghidra's analysis engine.

The repository provides ready-to-use `.fidb` files that can be integrated with Ghidra installations through multiple methods. For specific integration procedures, see [Getting Started](#2). For detailed coverage of available databases, see [Function ID Databases](#3).

## System Architecture

The ghidra-fidb-repo operates as a distribution hub for function identification databases generated from curated library collections. The system bridges the gap between raw library binaries and Ghidra's automated analysis capabilities.

### Repository Structure

```mermaid
graph TB
    subgraph "ghidra-fidb-repo"
        README["README.md"]
        READMESRC["README.src"] 
        READMESH["README.sh"]
        GITIGNORE[".gitignore"]
        LICENSE["LICENSE"]
        FIDBFILES["*.fidb files"]
    end
    
    subgraph "External Generation"
        FIDGEN["ghidra-fid-generator"]
        LIBSOURCES["Library Sources"]
    end
    
    subgraph "Integration Targets"
        GHIDRASOURCE["Ghidra Source Tree"]
        GHIDRAINSTALL["Ghidra Installation"]
        GHIDRATOOLS["Ghidra Tools Menu"]
    end
    
    LIBSOURCES --> FIDGEN
    FIDGEN --> FIDBFILES
    READMESRC --> READMESH
    READMESH --> README
    
    FIDBFILES --> GHIDRASOURCE
    FIDBFILES --> GHIDRAINSTALL
    FIDBFILES --> GHIDRATOOLS
    
    README -.-> FIDBFILES
```

**Sources:** [README.md:1-10]()

### Database Generation Pipeline

The Function ID databases are generated through an external process using the `ghidra-fid-generator` tool, which extracts function signatures from manually curated library collections.

```mermaid
flowchart LR
    subgraph "Input Sources"
        CENTOS["CentOS el6/el7 packages"]
        UBUNTU["Ubuntu package archives"]
        TESKALABS["Teskalabs OpenSSL binaries"]
        SIGMOID["Sigmoid OpenSSL collection"]
        LIBSODIUM["libsodium releases"]
    end
    
    subgraph "Processing"
        MANUAL["Manual library selection"]
        FIDGEN["ghidra-fid-generator"]
        EXTRACTION["Function signature extraction"]
    end
    
    subgraph "Output"
        FIDBFILES["*.fidb database files"]
        LOGFILES["*.log processing logs"]
    end
    
    CENTOS --> MANUAL
    UBUNTU --> MANUAL
    TESKALABS --> MANUAL
    SIGMOID --> MANUAL
    LIBSODIUM --> MANUAL
    
    MANUAL --> FIDGEN
    FIDGEN --> EXTRACTION
    EXTRACTION --> FIDBFILES
    EXTRACTION --> LOGFILES
```

**Sources:** [README.md:3-6](), [README.md:23-30]()

## Database Organization

The repository contains Function ID databases organized by architecture and library type, with each `.fidb` file containing function signatures for specific library-architecture combinations.

### Architecture Coverage

```mermaid
graph TD
    subgraph "x86 Family"
        X86_32["x86.LE.32.default"]
        X86_64["x86.LE.64.default"]
    end
    
    subgraph "ARM Family"
        ARM32["ARM.LE.32.v8"]
        ARM64["AARCH64.LE.64.v8A"]
    end
    
    subgraph "MIPS Family"
        MIPS32BE["MIPS.BE.32.default"]
        MIPS32LE["MIPS.LE.32.default"]
        MIPS64LE["MIPS.LE.64.R6"]
    end
    
    subgraph "PowerPC Family"
        PPC32["PowerPC.BE.32.default"]
        PPC64BE["PowerPC.BE.64.A2ALT"]
        PPC64LE["PowerPC.LE.64.A2ALT"]
    end
    
    subgraph "Specialized"
        AVR["avr8.LE.16.extended"]
        COLDFIRE["68000.BE.32.Coldfire"]
        SPARC["sparc.BE.64.default"]
        SUPERH["SuperH4.BE.32.default"]
        PARISC["pa-risc.BE.32.default"]
    end
```

**Sources:** [README.md:101-250]()

### Library Type Distribution

| Library Category | Primary Files | Architecture Coverage |
|------------------|---------------|----------------------|
| System Libraries (libc) | `libc-*.fidb` | All major architectures |
| GCC Runtime | `gcc-*.fidb` | Cross-compilation targets |
| Enterprise Linux | `el6.*.fidb`, `el7.*.fidb` | x86/x86_64 |
| Cryptographic | `sigmoid-openssl-*.fidb`, `teskalabs-*.fidb` | Multi-platform |
| Application Frameworks | `qt5-*.fidb`, `SDL-*.fidb` | Linux x86/x86_64 |
| Specialized | `libsodium-*.fidb` | Windows/MinGW |

**Sources:** [README.md:40-524]()

## Integration Methods

The repository supports multiple integration pathways with Ghidra installations, each targeting different use cases and deployment scenarios.

### Integration Workflow

```mermaid
flowchart TD
    subgraph "Repository Content"
        FIDBPACKED["*.fidb files (packed)"]
        FIDBUNPACKED["*.fidbf files (unpacked)"]
    end
    
    subgraph "Integration Methods"
        TOOLSMENU["Tools → FunctionID → Attach existing FidDB"]
        SOURCECOPY["Copy to ghidra source tree"]
        INSTALLCOPY["Copy to $GHIDRA_HOME"]
        BUGGYMETHOD["Direct .fidb copy (problematic)"]
    end
    
    subgraph "Ghidra Integration Points"
        GHIDRASRC["~/git/ghidra.bin/Ghidra/Features/FunctionID/src/main/fidb"]
        GHIDRAHOME["$GHIDRA_HOME/Ghidra/Features/FunctionID/data/"]
        GHIDRATOOLS["Ghidra Tools Menu"]
    end
    
    FIDBPACKED --> TOOLSMENU
    FIDBPACKED --> SOURCECOPY
    FIDBUNPACKED --> INSTALLCOPY
    FIDBPACKED --> BUGGYMETHOD
    
    TOOLSMENU --> GHIDRATOOLS
    SOURCECOPY --> GHIDRASRC
    INSTALLCOPY --> GHIDRAHOME
    BUGGYMETHOD -.-> GHIDRAHOME
```

**Sources:** [README.md:11-19]()

## Key Components

### Documentation Generation System

The repository uses an automated documentation generation system that maintains the comprehensive library listings in `README.md`.

```mermaid
graph LR
    subgraph "Documentation Pipeline"
        READMESRC["README.src (template)"]
        READMESH["README.sh (generator)"]
        LOGFILES["*.log files"]
        README["README.md (output)"]
    end
    
    READMESRC --> READMESH
    LOGFILES --> READMESH
    READMESH --> README
```

**Sources:** [README.md:1](), Repository file structure

### Entry Point Statistics

The repository contains databases with varying entry counts, indicating the comprehensiveness of function coverage:

| Database Type | Entry Range | Examples |
|---------------|-------------|----------|
| Enterprise Linux | 16,912 - 57,966 | `el6.x86_64.fidb`, `el7.x86_64.fidb` |
| Cryptographic | 5,882 - 74,814 | `sigmoid-openssl-*.fidb` |
| System Libraries | 3,398 - 44,776 | `libc-*.fidb` |
| GCC Runtime | 116 - 43,016 | `gcc-*.fidb` |

**Sources:** [README.md:49-524]()

### Architecture-Specific Targeting

Each `.fidb` file targets specific processor architectures and compilation configurations, enabling precise function identification for cross-platform reverse engineering scenarios.

**Sources:** [README.md:101-524]()

---

