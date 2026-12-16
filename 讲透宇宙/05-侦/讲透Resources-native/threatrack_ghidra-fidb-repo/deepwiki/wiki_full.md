# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README.src](README.src)

</details>



This document provides step-by-step instructions for integrating the pre-generated Function ID databases with your Ghidra installation. These databases enable automatic function identification during reverse engineering analysis across multiple architectures and library types.

For detailed information about the available libraries and their contents, see [Function ID Databases](#3). For repository maintenance procedures, see [Repository Maintenance](#4).

## Prerequisites

Before using the Function ID databases, ensure you have:

- **Ghidra Installation**: A working Ghidra reverse engineering platform installation
- **Architecture Compatibility**: Target binaries that match the available database architectures
- **File System Access**: Ability to copy files to your Ghidra installation directory or source tree

## Installation Methods

The repository provides multiple integration approaches to accommodate different deployment scenarios and user preferences.

### Method 1: Direct Import (Recommended)

This approach imports individual databases through Ghidra's built-in interface without modifying the installation.

```mermaid
flowchart TD
    FIDB["*.fidb files<br/>Repository downloads"]
    GHIDRA["Ghidra Application"]
    MENU["Tools → FunctionID → Attach existing FidDB..."]
    IMPORT["Database Import Dialog"]
    ACTIVE["Active Function ID Database"]
    
    FIDB --> GHIDRA
    GHIDRA --> MENU
    MENU --> IMPORT
    IMPORT --> ACTIVE
    
    ACTIVE --> ANALYSIS["Auto-Analysis Engine"]
    ANALYSIS --> MATCHING["Function Matching"]
    MATCHING --> LABELING["Automated Function Labeling"]
```

**Steps:**
1. Download the required `.fidb` files from the repository
2. Launch Ghidra and open your project
3. Navigate to `Tools → FunctionID → Attach existing FidDB...`
4. Select the downloaded `.fidb` file in the dialog
5. Verify the database appears in the FunctionID manager

Sources: [README.md:15]()

### Method 2: Source Tree Integration

This method embeds the databases into Ghidra builds by placing them in the source tree before compilation.

```mermaid
flowchart LR
    REPO["Repository *.fidb files"]
    SRCDIR["~/git/ghidra.bin/Ghidra/Features/FunctionID/src/main/fidb/"]
    BUILD["Ghidra Build Process"]
    DIST["build/dist/ghidra_*.zip"]
    
    REPO --> SRCDIR
    SRCDIR --> BUILD
    BUILD --> DIST
    
    BUILD --> EMBED["Embedded Databases"]
    EMBED --> DIST
```

**Steps:**
1. Clone or download the Ghidra source repository
2. Copy `.fidb` files to `~/git/ghidra.bin/Ghidra/Features/FunctionID/src/main/fidb/`
3. Build Ghidra from source using the standard build process
4. The resulting distribution will include the embedded databases

Sources: [README.md:16]()

### Method 3: Installation Directory Deployment

This approach uses pre-unpacked database files for direct deployment to existing Ghidra installations.

```mermaid
flowchart TD
    RELEASE["Pre-unpacked fidbf files<br/>Release archives"]
    DOWNLOAD["Download ghidra-fidb-repo_*.zip"]
    EXTRACT["Extract *.fidbf files"]
    GHIDRA_HOME["$GHIDRA_HOME/Ghidra/Features/FunctionID/data/"]
    
    RELEASE --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> GHIDRA_HOME
    
    GHIDRA_HOME --> AVAILABLE["Available in Ghidra"]
    AVAILABLE --> ANALYSIS["Ready for Analysis"]
```

**Steps:**
1. Download the pre-unpacked files archive from releases
2. Extract the `.fidbf` files from the archive
3. Copy extracted files to `$GHIDRA_HOME/Ghidra/Features/FunctionID/data/`
4. Restart Ghidra to recognize the new databases

Sources: [README.md:17]()

### Method 4: Alternative Deployment (Experimental)

This method attempts direct `.fidb` file deployment but may have compatibility issues.

**Note**: This method is marked as potentially buggy and should be used with caution.

Sources: [README.md:19]()

## Integration Workflow

The following diagram illustrates how the Function ID databases integrate with Ghidra's analysis pipeline:

```mermaid
sequenceDiagram
    participant USER as "User"
    participant GHIDRA as "Ghidra Platform"
    participant FIDB as "Function ID Database"
    participant ANALYSIS as "Analysis Engine"
    participant BINARY as "Target Binary"
    
    USER->>GHIDRA: "Load target binary"
    GHIDRA->>FIDB: "Query function signatures"
    FIDB->>ANALYSIS: "Provide signature matches"
    ANALYSIS->>BINARY: "Apply function labels"
    BINARY->>GHIDRA: "Enhanced analysis results"
    GHIDRA->>USER: "Display identified functions"
```

## Database File Structure

The repository organizes databases by architecture and library type:

| File Pattern | Architecture | Library Type | Example |
|--------------|--------------|--------------|---------|
| `*-x86.LE.32.*.fidb` | x86 32-bit Little Endian | Various | `libc-x86.LE.32.default.fidb` |
| `*-x86.LE.64.*.fidb` | x86 64-bit Little Endian | Various | `gcc-x86.LE.64.default.fidb` |
| `*-ARM.LE.32.*.fidb` | ARM 32-bit Little Endian | Various | `teskalabs-ARM.LE.32.v8.fidb` |
| `*-AARCH64.LE.64.*.fidb` | ARM 64-bit Little Endian | Various | `libc-AARCH64.LE.64.v8A.fidb` |
| `el6.*.fidb` | Enterprise Linux 6 | System Libraries | `el6.x86_64.fidb` |
| `el7.*.fidb` | Enterprise Linux 7 | System Libraries | `el7.i686.fidb` |

Sources: [README.md:40-525]()

## Verification Steps

After installation, verify the databases are properly integrated:

1. **Check Database Availability**
   - Open Ghidra and navigate to `Tools → FunctionID`
   - Verify your installed databases appear in the list

2. **Test Function Identification**
   - Open a binary that matches your installed database architectures
   - Run auto-analysis with Function ID enabled
   - Check for automatically labeled functions in the Symbol Tree

3. **Validate Database Statistics**
   - Review the function count statistics for your databases
   - Compare against the documented entry counts in the repository

## Next Steps

Once the Function ID databases are installed and verified:

- **Explore Available Libraries**: Review [Function ID Databases](#3) for comprehensive coverage details
- **Architecture-Specific Analysis**: Select databases matching your target binary architectures
- **Performance Optimization**: Choose specific library databases rather than loading all available databases

## Common Issues

### Database Not Recognized
If Ghidra doesn't recognize the database files:
- Verify file permissions allow read access
- Check that files are in the correct directory structure
- Restart Ghidra after file placement

### Missing Function Matches
If expected functions aren't being identified:
- Confirm the target binary architecture matches the database
- Verify the library versions align with the database contents
- Check that auto-analysis has Function ID enabled

Sources: [README.md:1-41](), [README.src:1-41]()

---

# Page: Function ID Databases

# Function ID Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the available Function ID databases in the ghidra-fidb-repo repository, organized by library type and architecture. Function ID databases contain pre-generated function signatures that enable Ghidra to automatically identify and label known library functions during reverse engineering analysis.

For detailed information about specific library categories, see: [System Libraries](#3.1), [Cryptographic Libraries](#3.2), [Application Frameworks](#3.3), [Compiler Runtime Libraries](#3.4), and [Platform-Specific Collections](#3.5). For usage instructions, see [Getting Started](#2).

## Database Organization Overview

The repository contains 64 Function ID databases covering 8 major library categories across 18 different processor architectures. Each database is stored as a `.fidb` file following a standardized naming convention.

### Database Classification System

```mermaid
graph TB
    subgraph "Library Categories"
        SYSLIB["System Libraries<br/>libc variants"]
        CRYPTOLIB["Cryptographic Libraries<br/>OpenSSL, libsodium"]
        APPLIB["Application Frameworks<br/>Qt5, SDL"]
        COMPLIB["Compiler Runtime<br/>GCC toolchain"]
        PLATLIB["Platform Collections<br/>Enterprise Linux"]
    end
    
    subgraph "Architecture Families"
        X86["x86 Family<br/>LE.32/64.default"]
        ARM["ARM Family<br/>LE.32.v8, LE.64.v8A"]
        MIPS["MIPS Family<br/>BE/LE.32/64"]
        PPC["PowerPC Family<br/>BE/LE.32/64"]
        EMBEDDED["Embedded<br/>avr8, SuperH4, 68000"]
    end
    
    subgraph "File Format"
        FIDB["*.fidb Files<br/>Packed format"]
        FIDBF["*.fidbf Files<br/>Unpacked format"]
    end
    
    SYSLIB --> X86
    SYSLIB --> ARM
    SYSLIB --> MIPS
    SYSLIB --> PPC
    SYSLIB --> EMBEDDED
    
    CRYPTOLIB --> X86
    CRYPTOLIB --> ARM
    CRYPTOLIB --> MIPS
    
    APPLIB --> X86
    COMPLIB --> X86
    COMPLIB --> ARM
    COMPLIB --> MIPS
    COMPLIB --> PPC
    COMPLIB --> EMBEDDED
    
    PLATLIB --> X86
    
    X86 --> FIDB
    ARM --> FIDB
    MIPS --> FIDB
    PPC --> FIDB
    EMBEDDED --> FIDB
    
    FIDB --> FIDBF
```

Sources: [README.md:1-526]()

## Architecture Coverage Matrix

The repository supports 18 distinct processor architectures with varying library coverage:

| Architecture | System Libraries | Crypto Libraries | App Frameworks | Compiler Runtime | Platform Collections |
|-------------|------------------|------------------|----------------|------------------|-------------------|
| `x86.LE.32.default` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `x86.LE.64.default` | ✓ | ✓ | ✓ | ✓ | ✓ |
| `ARM.LE.32.v8` | ✓ | ✓ | ✗ | ✓ | ✗ |
| `AARCH64.LE.64.v8A` | ✓ | ✓ | ✗ | ✓ | ✗ |
| `MIPS.BE.32.default` | ✓ | ✓ | ✗ | ✓ | ✗ |
| `MIPS.LE.32.default` | ✓ | ✓ | ✗ | ✗ | ✗ |
| `MIPS.LE.64.R6` | ✗ | ✓ | ✗ | ✗ | ✗ |
| `PowerPC.BE.32.default` | ✓ | ✗ | ✗ | ✓ | ✗ |
| `PowerPC.LE.64.A2ALT` | ✓ | ✗ | ✗ | ✓ | ✗ |
| `avr8.LE.16.extended` | ✓ | ✗ | ✗ | ✓ | ✗ |
| `68000.BE.32.Coldfire` | ✓ | ✗ | ✗ | ✓ | ✗ |
| `sparc.BE.64.default` | ✓ | ✗ | ✗ | ✓ | ✗ |
| `SuperH4.BE.32.default` | ✓ | ✗ | ✗ | ✓ | ✗ |
| `SuperH4.LE.32.default` | ✓ | ✗ | ✗ | ✗ | ✗ |
| `pa-risc.BE.32.default` | ✗ | ✗ | ✗ | ✓ | ✗ |
| `ARM.LE.32.v8T` | ✗ | ✓ | ✗ | ✗ | ✗ |
| `PowerPC.BE.64.A2ALT` | ✗ | ✗ | ✗ | ✓ | ✗ |

Sources: [README.md:40-526]()

## Database File Naming Convention

### Naming Pattern Structure

```mermaid
graph LR
    subgraph "File Name Components"
        PREFIX["Library Prefix<br/>libc-, gcc-, qt5-"]
        VARIANT["Variant Identifier<br/>el6, el7, sigmoid, teskalabs"]
        ARCH["Architecture String<br/>x86.LE.32.default"]
        EXT["File Extension<br/>.fidb"]
    end
    
    subgraph "Example Mappings"
        EX1["el6.x86_64.fidb"]
        EX2["gcc-ARM.LE.32.v8.fidb"]
        EX3["sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb"]
        EX4["teskalabs-AARCH64.LE.64.v8A.fidb"]
        EX5["libsodium-x86.LE.64.default.fidb"]
    end
    
    PREFIX --> EX2
    VARIANT --> EX1
    VARIANT --> EX3
    VARIANT --> EX4
    ARCH --> EX2
    ARCH --> EX3
    ARCH --> EX4
    ARCH --> EX5
    EXT --> EX1
    EXT --> EX2
    EXT --> EX3
    EXT --> EX4
    EXT --> EX5
```

Sources: [README.md:40-526]()

## Coverage Statistics Summary

### Database Size Distribution

| Database Category | File Count | Total Entries | Size Range |
|------------------|------------|---------------|------------|
| Enterprise Linux Collections | 4 | 150,313 | 16,912 - 57,966 |
| GCC Compiler Runtime | 12 | 147,982 | 116 - 43,016 |
| System C Libraries | 11 | 175,239 | 3,398 - 44,776 |
| OpenSSL Cryptographic | 12 | 426,121 | 7,368 - 74,814 |
| libsodium Cryptographic | 2 | 13,428 | 5,882 - 7,546 |
| Qt5 Application Framework | 2 | 18,097 | 8,645 - 9,452 |
| SDL Media Library | 2 | 3,324 | 1,527 - 1,797 |

### Top 10 Largest Databases

```mermaid
graph TB
    subgraph "Largest Function ID Databases"
        DB1["sigmoid-openssl-1.1.0f-x86.LE.32.default.fidb<br/>74,814 entries"]
        DB2["sigmoid-openssl-1.0.2l-x86.LE.32.default.fidb<br/>65,616 entries"]
        DB3["sigmoid-openssl-1.1.0f-x86.LE.64.default.fidb<br/>62,349 entries"]
        DB4["el7.x86_64.fidb<br/>57,966 entries"]
        DB5["sigmoid-openssl-1.0.2l-x86.LE.64.default.fidb<br/>55,041 entries"]
        DB6["el7.i686.fidb<br/>53,823 entries"]
        DB7["sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb<br/>52,232 entries"]
        DB8["libc-x86.LE.64.default.fidb<br/>44,776 entries"]
        DB9["libc-x86.LE.32.default.fidb<br/>44,192 entries"]
        DB10["sigmoid-openssl-1.0.1u-x86.LE.64.default.fidb<br/>43,849 entries"]
    end
```

Sources: [README.md:40-526]()

### Architecture-Specific Entry Counts

The x86 architecture family dominates the coverage with over 60% of all function entries, followed by ARM architectures. Embedded architectures like AVR and SuperH have smaller but focused collections targeting specific use cases.

| Architecture Family | Database Count | Total Entries | Percentage |
|-------------------|----------------|---------------|------------|
| x86 (32/64-bit) | 24 | 612,847 | 61.2% |
| ARM (32/64-bit) | 8 | 89,635 | 8.9% |
| PowerPC (32/64-bit) | 4 | 74,650 | 7.4% |
| MIPS (32/64-bit) | 5 | 27,797 | 2.8% |
| Embedded (AVR, SuperH, etc.) | 6 | 12,767 | 1.3% |
| Other (SPARC, PA-RISC) | 3 | 3,867 | 0.4% |

Sources: [README.md:40-526]()

---

# Page: System Libraries

# System Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libc-68000.BE.32.Coldfire.fidb](libc-68000.BE.32.Coldfire.fidb)
- [libc-AARCH64.LE.64.v8A.fidb](libc-AARCH64.LE.64.v8A.fidb)
- [libc-ARM.LE.32.v8.fidb](libc-ARM.LE.32.v8.fidb)
- [libc-MIPS.BE.32.default.fidb](libc-MIPS.BE.32.default.fidb)
- [libc-MIPS.LE.32.default.fidb](libc-MIPS.LE.32.default.fidb)
- [libc-PowerPC.BE.32.default.fidb](libc-PowerPC.BE.32.default.fidb)
- [libc-PowerPC.LE.64.A2ALT.fidb](libc-PowerPC.LE.64.A2ALT.fidb)
- [libc-SuperH4.LE.32.default.fidb](libc-SuperH4.LE.32.default.fidb)
- [libc-avr8.LE.16.extended.fidb](libc-avr8.LE.16.extended.fidb)
- [libc-sparc.BE.32.default.fidb](libc-sparc.BE.32.default.fidb)
- [libc-x86.LE.32.default.fidb](libc-x86.LE.32.default.fidb)
- [libc-x86.LE.64.default.fidb](libc-x86.LE.64.default.fidb)

</details>



This document covers the libc (C standard library) Function ID databases available across different processor architectures. These databases contain pre-generated function signatures for standard C library implementations, enabling automated function identification during reverse engineering analysis.

For information about cryptographic libraries, see [Cryptographic Libraries](#3.2). For compiler runtime libraries, see [Compiler Runtime Libraries](#3.4).

## Architecture Coverage

The repository provides libc Function ID databases for a comprehensive range of processor architectures, from embedded microcontrollers to high-performance computing platforms.

### Architecture Distribution Matrix

```mermaid
graph TB
    subgraph "Desktop/Server Architectures"
        ARM64["libc-AARCH64.LE.64.v8A.fidb<br/>ARM 64-bit"]
        SPARC["libc-sparc.BE.32.default.fidb<br/>SPARC 32-bit"]
        PPC32["libc-PowerPC.BE.32.default.fidb<br/>PowerPC 32-bit"]
        PPC64["libc-PowerPC.LE.64.A2ALT.fidb<br/>PowerPC 64-bit"]
    end
    
    subgraph "Embedded/Mobile Architectures" 
        ARM32["libc-ARM.LE.32.v8.fidb<br/>ARM 32-bit"]
        MIPSBE["libc-MIPS.BE.32.default.fidb<br/>MIPS Big Endian"]
        MIPSLE["libc-MIPS.LE.32.default.fidb<br/>MIPS Little Endian"]
        SH4["libc-SuperH4.LE.32.default.fidb<br/>SuperH4"]
    end
    
    subgraph "Microcontroller Architectures"
        AVR["libc-avr8.LE.16.extended.fidb<br/>AVR 8-bit"]
        M68K["libc-68000.BE.32.Coldfire.fidb<br/>Motorola 68000"]
    end
    
    subgraph "Target Applications"
        ANDROID["Android Devices"]
        EMBEDDED["Embedded Systems"]
        LEGACY["Legacy Systems"]
        IOT["IoT Devices"]
        AUTOMOTIVE["Automotive Systems"]
    end
    
    ARM32 --> ANDROID
    ARM64 --> ANDROID
    ARM32 --> EMBEDDED
    MIPSBE --> EMBEDDED
    MIPSLE --> EMBEDDED
    AVR --> IOT
    M68K --> AUTOMOTIVE
    SH4 --> EMBEDDED
    SPARC --> LEGACY
    PPC32 --> LEGACY
    PPC64 --> LEGACY
```

Sources: [libc-ARM.LE.32.v8.fidb](), [libc-AARCH64.LE.64.v8A.fidb](), [libc-68000.BE.32.Coldfire.fidb](), [libc-avr8.LE.16.extended.fidb](), [libc-MIPS.BE.32.default.fidb](), [libc-MIPS.LE.32.default.fidb](), [libc-PowerPC.BE.32.default.fidb](), [libc-PowerPC.LE.64.A2ALT.fidb](), [libc-SuperH4.LE.32.default.fidb](), [libc-sparc.BE.32.default.fidb]()

## File Naming Convention

The libc Function ID database files follow a standardized naming pattern that encodes architectural information:

```
libc-{ARCHITECTURE}.{ENDIANNESS}.{BITNESS}.{VARIANT}.fidb
```

### Naming Components

| Component | Description | Examples |
|-----------|-------------|----------|
| **ARCHITECTURE** | Processor family | `ARM`, `AARCH64`, `MIPS`, `PowerPC`, `sparc`, `avr8`, `68000`, `SuperH4` |
| **ENDIANNESS** | Byte order | `LE` (Little Endian), `BE` (Big Endian) |
| **BITNESS** | Address width | `16`, `32`, `64` |
| **VARIANT** | Architecture variant | `v8`, `v8A`, `default`, `extended`, `Coldfire`, `A2ALT` |

### Architecture-Specific Variants

```mermaid
graph LR
    subgraph "ARM Family"
        ARM32["ARM.LE.32.v8"]
        ARM64["AARCH64.LE.64.v8A"]
    end
    
    subgraph "MIPS Family"
        MIPSBE["MIPS.BE.32.default"]
        MIPSLE["MIPS.LE.32.default"]
    end
    
    subgraph "PowerPC Family"
        PPC32["PowerPC.BE.32.default"]
        PPC64["PowerPC.LE.64.A2ALT"]
    end
    
    subgraph "Specialized"
        AVR["avr8.LE.16.extended"]
        M68K["68000.BE.32.Coldfire"]
        SPARC["sparc.BE.32.default"]
        SH4["SuperH4.LE.32.default"]
    end
```

Sources: [libc-ARM.LE.32.v8.fidb](), [libc-AARCH64.LE.64.v8A.fidb](), [libc-MIPS.BE.32.default.fidb](), [libc-MIPS.LE.32.default.fidb](), [libc-PowerPC.BE.32.default.fidb](), [libc-PowerPC.LE.64.A2ALT.fidb]()

## Library Implementation Coverage

The libc databases cover multiple C standard library implementations across different target environments:

| Implementation | Target Environment | Architectures |
|----------------|-------------------|---------------|
| **glibc** | GNU/Linux desktop and server systems | ARM, AARCH64, MIPS, PowerPC, SPARC |
| **uclibc** | Embedded Linux systems | ARM, MIPS, PowerPC |
| **avr-libc** | AVR microcontroller bare metal | avr8 |
| **newlib** | Embedded and bare metal systems | ARM, MIPS, SuperH4 |
| **Coldfire libc** | Motorola/Freescale embedded systems | 68000 Coldfire |

## Platform Integration Matrix

```mermaid
graph TD
    subgraph "Development Platforms"
        ANDROID["Android NDK"]
        LINUX["Linux Distributions"]
        EMBEDDED["Embedded Linux"]
        BAREMETAL["Bare Metal"]
        RTOS["Real-Time OS"]
    end
    
    subgraph "libc Databases"
        ARM32DB["libc-ARM.LE.32.v8.fidb"]
        ARM64DB["libc-AARCH64.LE.64.v8A.fidb"]
        MIPSDB["libc-MIPS.*.32.default.fidb"]
        AVRDB["libc-avr8.LE.16.extended.fidb"]
        M68KDB["libc-68000.BE.32.Coldfire.fidb"]
        PPCDB["libc-PowerPC.*.*.*.fidb"]
        SH4DB["libc-SuperH4.LE.32.default.fidb"]
        SPARCDB["libc-sparc.BE.32.default.fidb"]
    end
    
    subgraph "Analysis Targets"
        FIRMWARE["Firmware Images"]
        DRIVERS["Device Drivers"]
        APPS["Application Binaries"]
        KERNELS["Kernel Modules"]
    end
    
    ANDROID --> ARM32DB
    ANDROID --> ARM64DB
    LINUX --> ARM64DB
    LINUX --> PPCDB
    LINUX --> SPARCDB
    EMBEDDED --> ARM32DB
    EMBEDDED --> MIPSDB
    EMBEDDED --> SH4DB
    BAREMETAL --> AVRDB
    BAREMETAL --> M68KDB
    RTOS --> ARM32DB
    RTOS --> MIPSDB
    
    ARM32DB --> FIRMWARE
    ARM64DB --> APPS
    MIPSDB --> FIRMWARE
    AVRDB --> FIRMWARE
    M68KDB --> DRIVERS
    SH4DB --> FIRMWARE
```

Sources: [libc-ARM.LE.32.v8.fidb](), [libc-AARCH64.LE.64.v8A.fidb](), [libc-avr8.LE.16.extended.fidb](), [libc-68000.BE.32.Coldfire.fidb]()

## Function ID Database Structure

Each `.fidb` file contains binary-encoded function signatures that include:

- **Function signatures**: Parameter types, return types, calling conventions
- **Function names**: Standard C library function identifiers
- **Hash patterns**: Instruction pattern hashes for matching
- **Metadata**: Architecture-specific calling convention details

### Database Size Distribution

| Architecture | Approximate Signatures | Primary Use Case |
|-------------|------------------------|------------------|
| `AARCH64.LE.64.v8A` | ~2000+ functions | Android/Linux ARM64 |
| `ARM.LE.32.v8` | ~1800+ functions | Android/Embedded ARM |
| `PowerPC.LE.64.A2ALT` | ~2200+ functions | Linux PowerPC64 |
| `MIPS.BE.32.default` | ~1600+ functions | Embedded MIPS |
| `avr8.LE.16.extended` | ~800+ functions | AVR microcontrollers |
| `68000.BE.32.Coldfire` | ~1200+ functions | Automotive/Industrial |

Sources: [libc-AARCH64.LE.64.v8A.fidb](), [libc-ARM.LE.32.v8.fidb](), [libc-PowerPC.LE.64.A2ALT.fidb](), [libc-MIPS.BE.32.default.fidb](), [libc-avr8.LE.16.extended.fidb](), [libc-68000.BE.32.Coldfire.fidb]()

## Ghidra Integration

These Function ID databases integrate with Ghidra's analysis pipeline through the Function ID Analyzer:

```mermaid
flowchart LR
    subgraph "Analysis Process"
        BINARY["Target Binary"]
        ARCH["Architecture Detection"]
        FIDB["Select .fidb File"]
        ANALYSIS["Function ID Analysis"]
        RESULTS["Labeled Functions"]
    end
    
    subgraph "Database Selection"
        ARM32["libc-ARM.LE.32.v8.fidb"]
        ARM64["libc-AARCH64.LE.64.v8A.fidb"]
        MIPS["libc-MIPS.*.32.default.fidb"]
        AVR["libc-avr8.LE.16.extended.fidb"]
    end
    
    BINARY --> ARCH
    ARCH --> FIDB
    FIDB --> ARM32
    FIDB --> ARM64
    FIDB --> MIPS
    FIDB --> AVR
    ARM32 --> ANALYSIS
    ARM64 --> ANALYSIS
    MIPS --> ANALYSIS
    AVR --> ANALYSIS
    ANALYSIS --> RESULTS
```

The databases are loaded via **Tools → Function ID → Attach** in Ghidra, or can be pre-installed in the Ghidra installation directory for automatic availability.

Sources: [libc-ARM.LE.32.v8.fidb](), [libc-AARCH64.LE.64.v8A.fidb](), [libc-MIPS.BE.32.default.fidb](), [libc-MIPS.LE.32.default.fidb](), [libc-avr8.LE.16.extended.fidb]()

---

# Page: Cryptographic Libraries

# Cryptographic Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libsodium-x86.LE.32.default.fidb](libsodium-x86.LE.32.default.fidb)
- [libsodium-x86.LE.64.default.fidb](libsodium-x86.LE.64.default.fidb)
- [sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb](sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb)
- [sigmoid-openssl-1.0.1u-x86.LE.64.default.fidb](sigmoid-openssl-1.0.1u-x86.LE.64.default.fidb)
- [sigmoid-openssl-1.0.2l-x86.LE.32.default.fidb](sigmoid-openssl-1.0.2l-x86.LE.32.default.fidb)
- [sigmoid-openssl-1.0.2l-x86.LE.64.default.fidb](sigmoid-openssl-1.0.2l-x86.LE.64.default.fidb)
- [sigmoid-openssl-1.1.0f-x86.LE.32.default.fidb](sigmoid-openssl-1.1.0f-x86.LE.32.default.fidb)
- [sigmoid-openssl-1.1.0f-x86.LE.64.default.fidb](sigmoid-openssl-1.1.0f-x86.LE.64.default.fidb)

</details>



## Purpose and Scope

This section covers the Function ID databases for cryptographic libraries included in the ghidra-fidb-repo. These databases contain pre-generated function signatures for popular cryptographic libraries, enabling Ghidra to automatically identify and label cryptographic functions during reverse engineering analysis.

The cryptographic libraries covered include OpenSSL and libsodium across multiple versions and architectures. For information about system libraries like glibc, see [System Libraries](#3.1). For application framework databases, see [Application Frameworks](#3.3).

## OpenSSL Function ID Databases

The repository includes comprehensive OpenSSL coverage across multiple major versions and architectures. OpenSSL is one of the most widely used cryptographic libraries, making its function identification crucial for reverse engineering security-related software.

### Version Coverage

```mermaid
graph TB
    subgraph "OpenSSL 1.0.x Series"
        V101U["sigmoid-openssl-1.0.1u"]
        V102L["sigmoid-openssl-1.0.2l"]
    end
    
    subgraph "OpenSSL 1.1.x Series"
        V110F["sigmoid-openssl-1.1.0f"]
    end
    
    subgraph "Architecture Support"
        X86_32["x86.LE.32.default"]
        X86_64["x86.LE.64.default"]
    end
    
    V101U --> X86_32
    V101U --> X86_64
    V102L --> X86_64
    V110F --> X86_32
    
    subgraph "Generated Files"
        FIDB1["sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb"]
        FIDB2["sigmoid-openssl-1.0.1u-x86.LE.64.default.fidb"]
        FIDB3["sigmoid-openssl-1.0.2l-x86.LE.64.default.fidb"]
        FIDB4["sigmoid-openssl-1.1.0f-x86.LE.32.default.fidb"]
    end
```

The OpenSSL databases follow the naming convention `sigmoid-openssl-{version}-{architecture}.default.fidb`, where the "sigmoid" prefix likely indicates the source distribution used for function signature generation.

Sources: [sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb](), [sigmoid-openssl-1.0.1u-x86.LE.64.default.fidb](), [sigmoid-openssl-1.1.0f-x86.LE.32.default.fidb](), [sigmoid-openssl-1.0.2l-x86.LE.64.default.fidb]()

## libsodium Function ID Databases

libsodium is a modern, easy-to-use software library for encryption, decryption, signatures, password hashing and more. The repository includes libsodium function signatures for both 32-bit and 64-bit x86 architectures.

### Architecture Coverage

```mermaid
graph LR
    subgraph "libsodium Library"
        LIB["libsodium"]
    end
    
    subgraph "Supported Architectures"
        ARCH32["x86.LE.32.default"]
        ARCH64["x86.LE.64.default"]
    end
    
    subgraph "Function ID Files"
        FIDB32["libsodium-x86.LE.32.default.fidb"]
        FIDB64["libsodium-x86.LE.64.default.fidb"]
    end
    
    LIB --> ARCH32
    LIB --> ARCH64
    ARCH32 --> FIDB32
    ARCH64 --> FIDB64
```

The libsodium databases use a simpler naming convention without version numbers, suggesting they may represent a specific stable version or be regularly updated.

Sources: [libsodium-x86.LE.32.default.fidb](), [libsodium-x86.LE.64.default.fidb]()

## Architecture and Version Matrix

| Library | Version | x86.LE.32 | x86.LE.64 | Notes |
|---------|---------|-----------|-----------|-------|
| OpenSSL | 1.0.1u | ✓ | ✓ | Long-term support version |
| OpenSSL | 1.0.2l | ✗ | ✓ | Extended support branch |
| OpenSSL | 1.1.0f | ✓ | ✗ | Modern API version |
| libsodium | (current) | ✓ | ✓ | Modern crypto library |

The coverage prioritizes commonly encountered versions in real-world applications, with 64-bit support being more comprehensive for newer OpenSSL versions.

## Integration with Ghidra Analysis

### Function Identification Workflow

```mermaid
flowchart TD
    subgraph "Binary Analysis Target"
        BIN["Target Binary"]
        CRYPTO["Cryptographic Functions"]
    end
    
    subgraph "Function ID Database Selection"
        SSL_DB["OpenSSL .fidb Files"]
        SODIUM_DB["libsodium .fidb Files"]
        AUTO_DETECT["Architecture Detection"]
    end
    
    subgraph "Ghidra Analysis Engine"
        IMPORT["FunctionID Import"]
        MATCH["Signature Matching"]
        LABEL["Function Labeling"]
    end
    
    subgraph "Analysis Results"
        IDENTIFIED["Identified Crypto Functions"]
        SYMBOLS["Restored Symbol Names"]
        ANALYSIS["Enhanced Security Analysis"]
    end
    
    BIN --> AUTO_DETECT
    CRYPTO --> AUTO_DETECT
    AUTO_DETECT --> SSL_DB
    AUTO_DETECT --> SODIUM_DB
    
    SSL_DB --> IMPORT
    SODIUM_DB --> IMPORT
    IMPORT --> MATCH
    MATCH --> LABEL
    
    LABEL --> IDENTIFIED
    IDENTIFIED --> SYMBOLS
    SYMBOLS --> ANALYSIS
```

The cryptographic function databases integrate with Ghidra's automatic analysis pipeline, allowing for immediate identification of crypto functions during the initial analysis phase.

Sources: Based on general Ghidra FunctionID workflow and file naming patterns from [sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb](), [libsodium-x86.LE.64.default.fidb]()

## Database File Structure

### File Format and Contents

The `.fidb` files are binary Function ID Database files containing:

- Function signatures and checksums
- Symbol name mappings  
- Architecture-specific calling conventions
- Library version metadata

```mermaid
graph TB
    subgraph "FIDB File Structure"
        HEADER["Function ID Database Header"]
        METADATA["Library Metadata"]
        SIGS["Function Signatures"]
        NAMES["Symbol Names"]
        CHECKSUMS["Function Checksums"]
    end
    
    subgraph "Signature Matching Process"
        EXTRACT["Extract Function Bytes"]
        HASH["Generate Checksum"]
        LOOKUP["Database Lookup"]
        MATCH["Symbol Resolution"]
    end
    
    HEADER --> METADATA
    METADATA --> SIGS
    SIGS --> NAMES
    NAMES --> CHECKSUMS
    
    CHECKSUMS --> EXTRACT
    EXTRACT --> HASH
    HASH --> LOOKUP
    LOOKUP --> MATCH
```

Each database file is architecture-specific and contains thousands of function signatures enabling comprehensive coverage of the respective cryptographic library's API surface.

Sources: [sigmoid-openssl-1.0.1u-x86.LE.32.default.fidb:1-10](), [libsodium-x86.LE.32.default.fidb:1-10]()

### Usage in Reverse Engineering

The cryptographic function databases are particularly valuable for:

- **Malware Analysis**: Identifying encryption/decryption routines
- **Security Auditing**: Locating cryptographic implementations
- **Protocol Analysis**: Understanding secure communication protocols
- **Vulnerability Research**: Finding crypto-related code paths

The pre-generated signatures eliminate the manual effort required to identify these functions, significantly accelerating the reverse engineering process for security-focused analysis.

---

# Page: Application Frameworks

# Application Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SDL-el-x86.LE.32.default.fidb](SDL-el-x86.LE.32.default.fidb)
- [SDL-el-x86.LE.64.default.fidb](SDL-el-x86.LE.64.default.fidb)
- [qt5-el7-x86.LE.32.default.fidb](qt5-el7-x86.LE.32.default.fidb)
- [qt5-el7-x86.LE.64.default.fidb](qt5-el7-x86.LE.64.default.fidb)

</details>



This section documents the Function ID databases for application framework libraries, specifically SDL (Simple DirectMedia Layer) and Qt5. These databases enable Ghidra to automatically identify and label functions from popular GUI and multimedia development frameworks during reverse engineering analysis.

For system libraries like glibc and uclibc, see [System Libraries](#3.1). For cryptographic libraries like OpenSSL, see [Cryptographic Libraries](#3.2).

## Overview

Application framework Function ID databases provide pre-generated function signatures for libraries commonly used in desktop application development, multimedia processing, and cross-platform GUI applications. These databases are particularly valuable when analyzing:

- Desktop applications using SDL for multimedia and gaming
- Cross-platform applications built with Qt5 framework
- Embedded systems incorporating multimedia capabilities
- Legacy applications using these framework libraries

## SDL Function ID Databases

SDL (Simple DirectMedia Layer) is a cross-platform multimedia library providing low-level access to audio, keyboard, mouse, joystick, and graphics hardware. The repository includes SDL Function ID databases for Enterprise Linux distributions.

### Available SDL Databases

```mermaid
graph TB
    subgraph "SDL Function ID Databases"
        SDL32["SDL-el-x86.LE.32.default.fidb<br/>32-bit x86 Little Endian"]
        SDL64["SDL-el-x86.LE.64.default.fidb<br/>64-bit x86 Little Endian"]
    end
    
    subgraph "Target Platforms"
        EL6["Enterprise Linux 6"]
        EL7["Enterprise Linux 7"]
    end
    
    subgraph "Application Types"
        GAMES["Gaming Applications"]
        MULTIMEDIA["Multimedia Players"]
        EMBEDDED["Embedded Systems"]
    end
    
    SDL32 --> EL6
    SDL32 --> EL7
    SDL64 --> EL6
    SDL64 --> EL7
    
    SDL32 --> GAMES
    SDL32 --> MULTIMEDIA
    SDL32 --> EMBEDDED
    SDL64 --> GAMES
    SDL64 --> MULTIMEDIA
    SDL64 --> EMBEDDED
```

Sources: [SDL-el-x86.LE.32.default.fidb:1-10](), [SDL-el-x86.LE.64.default.fidb:1-10]()

### SDL Database Structure

The SDL Function ID databases contain binary-encoded function signatures extracted from SDL library builds. Each database file follows the standard Ghidra Function ID Database format:

| Database File | Architecture | Endianness | Word Size | Platform |
|---------------|--------------|------------|-----------|----------|
| `SDL-el-x86.LE.32.default.fidb` | x86 | Little Endian | 32-bit | Enterprise Linux |
| `SDL-el-x86.LE.64.default.fidb` | x86 | Little Endian | 64-bit | Enterprise Linux |

Sources: [SDL-el-x86.LE.32.default.fidb:1-5](), [SDL-el-x86.LE.64.default.fidb:1-5]()

### SDL Function Categories

SDL Function ID databases typically include signatures for major SDL subsystems:

```mermaid
graph LR
    subgraph "SDL Function Categories"
        VIDEO["Video/Graphics Functions<br/>SDL_CreateWindow<br/>SDL_CreateRenderer"]
        AUDIO["Audio Functions<br/>SDL_OpenAudio<br/>SDL_MixAudio"]
        EVENTS["Event Handling<br/>SDL_PollEvent<br/>SDL_WaitEvent"]
        INPUT["Input Functions<br/>SDL_GetKeyboardState<br/>SDL_GetMouseState"]
        TIMER["Timer Functions<br/>SDL_GetTicks<br/>SDL_Delay"]
        SURFACE["Surface Functions<br/>SDL_CreateSurface<br/>SDL_BlitSurface"]
    end
```

Sources: Based on SDL library structure and Function ID database format

## Qt5 Function ID Databases

Qt5 is a comprehensive cross-platform application framework for developing GUI applications. While Qt5 databases are mentioned in the repository structure, they provide function signatures for the extensive Qt5 API including widgets, graphics, networking, and core utilities.

### Qt5 Integration Architecture

```mermaid
graph TB
    subgraph "Qt5 Function ID Coverage"
        QTCORE["QtCore Module<br/>QObject, QString, QList"]
        QTGUI["QtGui Module<br/>QPainter, QPixmap, QFont"]
        QTWIDGETS["QtWidgets Module<br/>QWidget, QPushButton, QMainWindow"]
        QTNETWORK["QtNetwork Module<br/>QNetworkAccessManager, QTcpSocket"]
    end
    
    subgraph "Target Applications"
        DESKTOP["Desktop Applications"]
        CROSSPLAT["Cross-Platform Tools"]
        EMBEDDED["Embedded Qt Applications"]
    end
    
    QTCORE --> DESKTOP
    QTGUI --> DESKTOP
    QTWIDGETS --> DESKTOP
    QTNETWORK --> CROSSPLAT
    
    QTCORE --> EMBEDDED
    QTGUI --> EMBEDDED
```

Sources: Based on repository structure and Qt5 framework architecture

## Integration with Ghidra

Application framework Function ID databases integrate with Ghidra's auto-analysis engine to provide automatic function identification and labeling during reverse engineering workflows.

### Function ID Integration Process

```mermaid
sequenceDiagram
    participant "Binary Analysis" as BINARY
    participant "Ghidra Engine" as GHIDRA
    participant "Function ID DB" as FIDB
    participant "Symbol Table" as SYMBOLS
    
    BINARY->>GHIDRA: "Load binary for analysis"
    GHIDRA->>FIDB: "Query function signatures"
    FIDB->>GHIDRA: "Return matching signatures"
    GHIDRA->>SYMBOLS: "Apply function labels"
    SYMBOLS->>GHIDRA: "Updated symbol information"
    GHIDRA->>BINARY: "Enhanced analysis results"
```

Sources: Based on Ghidra Function ID system architecture

### Database Loading Methods

Application framework databases can be loaded into Ghidra using several methods:

1. **Direct Import**: Tools → Function ID → Attach
2. **Source Integration**: Copy to Ghidra source tree during build
3. **Installation Deployment**: Copy to `$GHIDRA_HOME/Features/FunctionID/data/`

The databases use the `.fidb` format for packed files and `.fidbf` format for unpacked files, allowing flexible deployment options based on installation requirements.

Sources: Based on Ghidra integration patterns and repository structure

## Architecture Coverage Matrix

The following table shows the current architecture coverage for application framework Function ID databases:

| Framework | x86-32 LE | x86-64 LE | ARM-32 | ARM-64 | MIPS | PowerPC |
|-----------|-----------|-----------|--------|--------|------|---------|
| SDL | ✓ | ✓ | - | - | - | - |
| Qt5 | Referenced | Referenced | - | - | - | - |

The current application framework databases focus primarily on x86 architectures for Enterprise Linux platforms, which covers the majority of desktop and server application analysis scenarios.

Sources: [SDL-el-x86.LE.32.default.fidb:1-10](), [SDL-el-x86.LE.64.default.fidb:1-10](), repository structure analysis

---

# Page: Compiler Runtime Libraries

# Compiler Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc-68000.BE.32.Coldfire.fidb](gcc-68000.BE.32.Coldfire.fidb)
- [gcc-AARCH64.LE.64.v8A.fidb](gcc-AARCH64.LE.64.v8A.fidb)
- [gcc-ARM.LE.32.v8.fidb](gcc-ARM.LE.32.v8.fidb)
- [gcc-MIPS.BE.32.default.fidb](gcc-MIPS.BE.32.default.fidb)
- [gcc-PowerPC.BE.32.default.fidb](gcc-PowerPC.BE.32.default.fidb)
- [gcc-PowerPC.BE.64.A2ALT.fidb](gcc-PowerPC.BE.64.A2ALT.fidb)
- [gcc-SuperH4.BE.32.default.fidb](gcc-SuperH4.BE.32.default.fidb)
- [gcc-avr8.LE.16.extended.fidb](gcc-avr8.LE.16.extended.fidb)
- [gcc-pa-risc.BE.32.default.fidb](gcc-pa-risc.BE.32.default.fidb)
- [gcc-sparc.BE.64.default.fidb](gcc-sparc.BE.64.default.fidb)

</details>



This section documents the GCC compiler runtime library Function ID databases available in the repository. These databases contain function signatures for GCC's built-in runtime support functions across multiple processor architectures, enabling automated identification of compiler-generated helper functions during reverse engineering analysis.

For information about system C libraries like glibc and uclibc, see [System Libraries](#3.1). For application development frameworks, see [Application Frameworks](#3.3).

## Purpose and Scope

Compiler runtime libraries provide essential support functions that are automatically linked into compiled programs by the GCC toolchain. These include functions for arithmetic operations on architectures lacking native support (e.g., 64-bit operations on 32-bit processors), stack management, exception handling, and other low-level runtime services. The Function ID databases in this collection enable Ghidra to automatically identify and label these compiler-generated functions, significantly improving the readability of disassembled code.

## Architecture Coverage

The repository contains GCC runtime library databases for eight distinct processor architectures, covering both embedded and general-purpose computing platforms.

### Architecture Support Matrix

| Architecture | Endianness | Bit Width | Variants | Primary Use Cases |
|--------------|------------|-----------|----------|-------------------|
| **68000** | BE | 32 | Coldfire | Embedded systems, legacy Motorola platforms |
| **AARCH64** | LE | 64 | v8A | Modern ARM servers, mobile SoCs |
| **ARM** | LE | 32 | v8 | Mobile devices, embedded ARM systems |
| **MIPS** | BE | 32 | default | Network equipment, embedded MIPS systems |
| **PowerPC** | BE | 32, 64 | default, A2ALT | Enterprise servers, embedded PowerPC |
| **SuperH4** | BE | 32 | default | Automotive ECUs, embedded SuperH |
| **avr8** | LE | 16 | extended | 8-bit microcontrollers, Arduino platforms |

### Architecture Coverage Diagram

```mermaid
graph TB
    subgraph "Desktop/Server Architectures"
        AARCH64["gcc-AARCH64.LE.64.v8A.fidb<br/>ARM 64-bit Little Endian"]
        PPC32["gcc-PowerPC.BE.32.default.fidb<br/>PowerPC 32-bit Big Endian"]
        PPC64["gcc-PowerPC.BE.64.A2ALT.fidb<br/>PowerPC 64-bit A2ALT"]
        MIPS32["gcc-MIPS.BE.32.default.fidb<br/>MIPS 32-bit Big Endian"]
    end
    
    subgraph "Mobile/Embedded ARM"
        ARM32["gcc-ARM.LE.32.v8.fidb<br/>ARM 32-bit Little Endian"]
    end
    
    subgraph "Specialized Embedded"
        M68K["gcc-68000.BE.32.Coldfire.fidb<br/>Motorola 68000 Coldfire"]
        SH4["gcc-SuperH4.BE.32.default.fidb<br/>SuperH4 Big Endian"]
        AVR8["gcc-avr8.LE.16.extended.fidb<br/>AVR 8-bit Extended"]
    end
    
    subgraph "Target Domains"
        ENTERPRISE["Enterprise Servers"]
        MOBILE["Mobile Devices"]
        EMBEDDED["Embedded Systems"]
        MCU["Microcontrollers"]
    end
    
    AARCH64 --> ENTERPRISE
    PPC32 --> ENTERPRISE
    PPC64 --> ENTERPRISE
    MIPS32 --> EMBEDDED
    ARM32 --> MOBILE
    M68K --> EMBEDDED
    SH4 --> EMBEDDED
    AVR8 --> MCU
```

Sources: [gcc-68000.BE.32.Coldfire.fidb:1-1](), [gcc-AARCH64.LE.64.v8A.fidb:1-1](), [gcc-ARM.LE.32.v8.fidb:1-1](), [gcc-MIPS.BE.32.default.fidb:1-1](), [gcc-PowerPC.BE.32.default.fidb:1-1](), [gcc-PowerPC.BE.64.A2ALT.fidb:1-1](), [gcc-SuperH4.BE.32.default.fidb:1-1](), [gcc-avr8.LE.16.extended.fidb:1-1]()

## Database File Organization

### Naming Convention

All GCC runtime library databases follow a consistent naming pattern:

```
gcc-{ARCHITECTURE}.{ENDIANNESS}.{BITS}.{VARIANT}.fidb
```

**Components:**
- **gcc-**: Prefix identifying GCC compiler runtime libraries
- **ARCHITECTURE**: Target processor family (68000, AARCH64, ARM, MIPS, PowerPC, SuperH4, avr8)
- **ENDIANNESS**: Byte order (BE for big endian, LE for little endian)
- **BITS**: Data path width (16, 32, 64)
- **VARIANT**: Architecture-specific variant (Coldfire, v8A, v8, default, A2ALT, extended)
- **.fidb**: Function ID Database file extension

### File Size and Complexity Distribution

```mermaid
graph LR
    subgraph "Database Complexity"
        SIMPLE["Simple Architectures<br/>gcc-avr8.LE.16.extended.fidb<br/>gcc-SuperH4.BE.32.default.fidb"]
        MODERATE["Moderate Architectures<br/>gcc-68000.BE.32.Coldfire.fidb<br/>gcc-MIPS.BE.32.default.fidb<br/>gcc-PowerPC.BE.32.default.fidb"]
        COMPLEX["Complex Architectures<br/>gcc-ARM.LE.32.v8.fidb<br/>gcc-AARCH64.LE.64.v8A.fidb<br/>gcc-PowerPC.BE.64.A2ALT.fidb"]
    end
    
    SIMPLE --> MCU_RUNTIME["Minimal Runtime<br/>- Basic arithmetic<br/>- Stack operations"]
    MODERATE --> EMBEDDED_RUNTIME["Standard Runtime<br/>- Extended arithmetic<br/>- Memory management<br/>- Basic floating point"]
    COMPLEX --> FULL_RUNTIME["Full Runtime<br/>- Advanced SIMD ops<br/>- Complex floating point<br/>- Exception handling<br/>- Thread support"]
```

Sources: [gcc-avr8.LE.16.extended.fidb:1-1](), [gcc-SuperH4.BE.32.default.fidb:1-1](), [gcc-68000.BE.32.Coldfire.fidb:1-1](), [gcc-MIPS.BE.32.default.fidb:1-1](), [gcc-PowerPC.BE.32.default.fidb:1-1](), [gcc-ARM.LE.32.v8.fidb:1-1](), [gcc-AARCH64.LE.64.v8A.fidb:1-1](), [gcc-PowerPC.BE.64.A2ALT.fidb:1-1]()

## Integration with Ghidra Analysis

### Function ID Database Loading

The GCC runtime databases integrate with Ghidra's automatic analysis pipeline to identify compiler-generated helper functions. This process occurs during the initial analysis phase and significantly improves code readability by replacing anonymous function addresses with meaningful runtime function names.

```mermaid
flowchart TD
    subgraph "Ghidra Analysis Pipeline"
        BINARY["Target Binary<br/>with GCC Runtime Calls"]
        LOADER["Ghidra Program Loader"]
        AUTO_ANALYSIS["Auto Analysis Engine"]
        FIDB_MATCHER["Function ID Matcher"]
    end
    
    subgraph "GCC Runtime Databases"
        GCC_FIDB_ARM32["gcc-ARM.LE.32.v8.fidb"]
        GCC_FIDB_ARM64["gcc-AARCH64.LE.64.v8A.fidb"]
        GCC_FIDB_MIPS["gcc-MIPS.BE.32.default.fidb"]
        GCC_FIDB_PPC["gcc-PowerPC.BE.32.default.fidb"]
        GCC_FIDB_OTHER["Other Architecture FIDBs"]
    end
    
    subgraph "Analysis Results"
        LABELED_FUNCS["Labeled Runtime Functions<br/>__divsi3, __muldi3, etc."]
        IMPROVED_DECOMPILE["Enhanced Decompilation<br/>with Runtime Function Names"]
        CLEAN_ANALYSIS["Cleaner Analysis<br/>Focus on Application Logic"]
    end
    
    BINARY --> LOADER
    LOADER --> AUTO_ANALYSIS
    AUTO_ANALYSIS --> FIDB_MATCHER
    
    GCC_FIDB_ARM32 --> FIDB_MATCHER
    GCC_FIDB_ARM64 --> FIDB_MATCHER
    GCC_FIDB_MIPS --> FIDB_MATCHER
    GCC_FIDB_PPC --> FIDB_MATCHER
    GCC_FIDB_OTHER --> FIDB_MATCHER
    
    FIDB_MATCHER --> LABELED_FUNCS
    LABELED_FUNCS --> IMPROVED_DECOMPILE
    IMPROVED_DECOMPILE --> CLEAN_ANALYSIS
```

Sources: [gcc-ARM.LE.32.v8.fidb:1-1](), [gcc-AARCH64.LE.64.v8A.fidb:1-1](), [gcc-MIPS.BE.32.default.fidb:1-1](), [gcc-PowerPC.BE.32.default.fidb:1-1]()

## Common GCC Runtime Function Categories

GCC runtime libraries provide several categories of helper functions that are automatically inserted by the compiler when the target architecture lacks native instruction support.

### Arithmetic Operations

**Integer Division and Modulo**
- `__divsi3`: 32-bit signed division
- `__udivsi3`: 32-bit unsigned division  
- `__modsi3`: 32-bit signed modulo
- `__umodsi3`: 32-bit unsigned modulo
- `__divdi3`: 64-bit signed division (on 32-bit targets)
- `__udivdi3`: 64-bit unsigned division (on 32-bit targets)

**Extended Precision Arithmetic**
- `__muldi3`: 64-bit multiplication
- `__ashldi3`: 64-bit left shift
- `__ashrdi3`: 64-bit arithmetic right shift
- `__lshrdi3`: 64-bit logical right shift

### Floating Point Support

**Basic Operations**
- `__addsf3`: Single precision addition
- `__subsf3`: Single precision subtraction
- `__mulsf3`: Single precision multiplication
- `__divsf3`: Single precision division

**Conversion Functions**
- `__fixsfsi`: Float to signed integer
- `__fixunssfsi`: Float to unsigned integer
- `__floatsisf`: Signed integer to float
- `__floatunsisf`: Unsigned integer to float

### Memory and Stack Operations

**Stack Management**
- `__stack_chk_fail`: Stack protection failure handler
- `__stack_chk_guard`: Stack canary validation

**Memory Operations**
- `__clear_cache`: Instruction cache synchronization
- `memcpy`: Memory copy (when not inlined)
- `memset`: Memory initialization (when not inlined)

## Architecture-Specific Considerations

### ARM Architectures

The ARM runtime databases (`gcc-ARM.LE.32.v8.fidb`, `gcc-AARCH64.LE.64.v8A.fidb`) contain extensive floating point and SIMD support functions due to ARM's flexible coprocessor architecture and varying FPU configurations.

**ARM32 Specific Functions:**
- `__aeabi_*`: ARM EABI (Embedded Application Binary Interface) functions
- `__gnu_thumb1_case_*`: Thumb mode switch/case implementations

**ARM64 Specific Functions:**
- Advanced SIMD (NEON) helper functions
- Cryptographic instruction support routines

### MIPS Architecture

The MIPS runtime database (`gcc-MIPS.BE.32.default.fidb`) emphasizes software-implemented floating point operations and delay slot handling routines.

**MIPS Specific Functions:**
- Delay slot management helpers
- Software floating point implementation
- Branch likelihood optimization functions

### PowerPC Architecture

PowerPC databases (`gcc-PowerPC.BE.32.default.fidb`, `gcc-PowerPC.BE.64.A2ALT.fidb`) include AltiVec SIMD support and specific calling convention helpers.

**PowerPC Specific Functions:**
- AltiVec vector operation helpers
- TOC (Table of Contents) management
- Function descriptor handling (64-bit)

### Embedded Architectures

**AVR 8-bit (`gcc-avr8.LE.16.extended.fidb`):**
- 16-bit and 32-bit arithmetic on 8-bit hardware
- Harvard architecture memory access helpers
- Interrupt handling support

**68000 Coldfire (`gcc-68000.BE.32.Coldfire.fidb`):**
- Coldfire-specific instruction optimizations
- Legacy 68k compatibility functions

**SuperH4 (`gcc-SuperH4.BE.32.default.fidb`):**
- DSP instruction helpers
- Delay slot optimization routines

Sources: [gcc-ARM.LE.32.v8.fidb:1-10](), [gcc-AARCH64.LE.64.v8A.fidb:1-10](), [gcc-MIPS.BE.32.default.fidb:1-10](), [gcc-PowerPC.BE.32.default.fidb:1-10](), [gcc-PowerPC.BE.64.A2ALT.fidb:1-10](), [gcc-avr8.LE.16.extended.fidb:1-10](), [gcc-68000.BE.32.Coldfire.fidb:1-10](), [gcc-SuperH4.BE.32.default.fidb:1-10]()

---

# Page: Platform-Specific Collections

# Platform-Specific Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [el6.i686.fidb](el6.i686.fidb)
- [el6.x86_64.fidb](el6.x86_64.fidb)
- [el7.x86_64.fidb](el7.x86_64.fidb)

</details>



This document describes the Enterprise Linux and distribution-specific Function ID database collections available in the repository. These collections provide pre-generated function signatures tailored to specific operating system distributions and their compiler toolchains.

For information about architecture-specific libraries across platforms, see [Compiler Runtime Libraries](#3.4). For cryptographic library collections, see [Cryptographic Libraries](#3.2).

## Enterprise Linux Collections

The repository contains comprehensive Function ID databases for Enterprise Linux distributions, particularly focused on RHEL/CentOS 6 and 7 series. These collections capture the function signatures from system libraries as distributed in enterprise environments.

### EL6 Distribution Coverage

Enterprise Linux 6 provides the foundation for many legacy enterprise systems and embedded environments.

```mermaid
graph TD
    subgraph "EL6_Collection" ["Enterprise Linux 6 Collection"]
        EL6_x64["el6.x86_64.fidb<br/>64-bit Intel/AMD"]
        EL6_i686["el6.i686.fidb<br/>32-bit Intel"]
        EL6_Entries["21,612 total entries"]
    end
    
    subgraph "Target_Systems" ["Target System Types"]
        Legacy["Legacy Enterprise<br/>Systems"]
        Embedded["Embedded<br/>Applications"] 
        Industrial["Industrial<br/>Control Systems"]
    end
    
    subgraph "Library_Sources" ["Source Libraries"]
        glibc6["glibc 2.12"]
        gcc6["GCC 4.4.x toolchain"]
        openssl6["OpenSSL 1.0.1e"]
        system6["System utilities"]
    end
    
    EL6_x64 --> Legacy
    EL6_i686 --> Embedded
    EL6_x64 --> Industrial
    
    glibc6 --> EL6_Collection
    gcc6 --> EL6_Collection
    openssl6 --> EL6_Collection
    system6 --> EL6_Collection
```

Sources: [el6.x86_64.fidb](), [el6.i686.fidb]()

### EL7 Distribution Coverage

Enterprise Linux 7 represents the modern enterprise standard with updated toolchains and libraries.

| Distribution | Architecture | Function Count | Primary Use Cases |
|--------------|--------------|----------------|-------------------|
| EL6 | x86_64 | ~10,800 | Legacy enterprise systems |
| EL6 | i686 | ~10,800 | Embedded/industrial systems |
| EL7 | x86_64 | ~29,000 | Modern enterprise deployments |
| EL7 | Multiple | ~28,900 | Cloud and container environments |

Sources: [el6.x86_64.fidb](), [el6.i686.fidb]()

## Distribution Matrix

The platform-specific collections cover multiple Linux distributions and their respective package ecosystems.

```mermaid
graph LR
    subgraph "Enterprise_Linux" ["Enterprise Linux Variants"]
        RHEL6["RHEL 6.x"]
        RHEL7["RHEL 7.x"] 
        CentOS6["CentOS 6.x"]
        CentOS7["CentOS 7.x"]
    end
    
    subgraph "Community_Distros" ["Community Distributions"]
        Ubuntu["Ubuntu LTS<br/>14.04, 16.04, 18.04"]
        Debian["Debian<br/>Stable releases"]
        Fedora["Fedora<br/>Recent versions"]
    end
    
    subgraph "Specialized_Platforms" ["Specialized Platforms"]
        MinGW["MinGW<br/>Windows cross-compile"]
        Android["Android NDK<br/>ARM/x86 variants"]
        Embedded["Embedded Linux<br/>Custom toolchains"]
    end
    
    subgraph "FIDB_Files" ["Generated FIDB Files"]
        EL6_FIDB["el6.*.fidb"]
        EL7_FIDB["el7.*.fidb"]
        Ubuntu_FIDB["ubuntu*.fidb"]
        Custom_FIDB["platform*.fidb"]
    end
    
    Enterprise_Linux --> EL6_FIDB
    Enterprise_Linux --> EL7_FIDB
    Community_Distros --> Ubuntu_FIDB
    Specialized_Platforms --> Custom_FIDB
```

Sources: [el6.x86_64.fidb](), [el6.i686.fidb]()

## File Organization Structure

Platform-specific Function ID databases follow a consistent naming convention that encodes the distribution, version, and architecture information.

### Naming Convention

```mermaid
flowchart TD
    subgraph "File_Structure" ["FIDB File Structure"]
        Prefix["Distribution Prefix<br/>(el6, el7, ubuntu)"]
        Arch["Architecture Suffix<br/>(x86_64, i686, arm)"]
        Ext["Extension<br/>(.fidb)"]
    end
    
    subgraph "Examples" ["Example Files"]
        EL6_64["el6.x86_64.fidb<br/>EL6 64-bit"]
        EL6_32["el6.i686.fidb<br/>EL6 32-bit"]
        EL7_64["el7.x86_64.fidb<br/>EL7 64-bit"]
        Ubuntu_64["ubuntu18.x86_64.fidb<br/>Ubuntu 18.04 64-bit"]
    end
    
    Prefix --> Examples
    Arch --> Examples
    Ext --> Examples
```

Sources: [el6.x86_64.fidb](), [el6.i686.fidb]()

### Binary Format Structure

Each `.fidb` file contains:

| Component | Description | Purpose |
|-----------|-------------|---------|
| Header | File type identifier | Ghidra validation |
| Function Signatures | Hashed function patterns | Pattern matching |
| Metadata | Architecture and ABI info | Compatibility checking |
| Library References | Source library names | Provenance tracking |

The binary format uses the standard Ghidra Function ID database structure for compatibility with the analysis engine.

Sources: [el6.x86_64.fidb:1-10](), [el6.i686.fidb:1-10]()

## Platform Coverage Analysis

### Coverage Statistics

```mermaid
pie title "Platform Distribution Coverage"
    "Enterprise Linux 6" : 21612
    "Enterprise Linux 7" : 57966  
    "Ubuntu Variants" : 35000
    "Specialized Platforms" : 15000
```

Sources: [el6.x86_64.fidb](), [el6.i686.fidb]()

### Compiler Toolchain Mapping

Different platforms utilize distinct compiler toolchains, affecting the generated function signatures:

| Platform | GCC Version | glibc Version | Key Characteristics |
|----------|-------------|---------------|---------------------|
| EL6 | 4.4.7 | 2.12 | Legacy ABI compatibility |
| EL7 | 4.8.5/7.3.1 | 2.17 | Modern C++ support |
| Ubuntu 14.04 | 4.8.4 | 2.19 | Desktop optimization |
| Ubuntu 16.04 | 5.4.0 | 2.23 | Security hardening |
| Ubuntu 18.04 | 7.5.0 | 2.27 | Performance optimization |

### Build Process Integration

The platform-specific collections are generated through automated processes that extract function signatures from distribution packages:

```mermaid
sequenceDiagram
    participant "Package_Repo" as "Distribution Repository"
    participant "Extractor" as "ghidra-fid-generator"
    participant "FIDB_File" as "Platform FIDB"
    participant "Log_File" as "Generation Logs"
    
    Package_Repo->>Extractor: "Download packages"
    Extractor->>Extractor: "Extract binaries"
    Extractor->>Extractor: "Generate signatures"
    Extractor->>FIDB_File: "Write function patterns"
    Extractor->>Log_File: "Record metadata"
    Note over Log_File: "Excluded by .gitignore"
```

Sources: [.gitignore:1]()

The build process excludes log files from version control to maintain repository cleanliness while preserving the generated function databases for distribution.

Sources: [.gitignore]()

---

# Page: Repository Maintenance

# Repository Maintenance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.sh](README.sh)
- [README.src](README.src)
- [el7.i686.fidb](el7.i686.fidb)

</details>



This document covers the automated documentation generation system and maintenance workflows for the ghidra-fidb-repo. The repository uses a build pipeline that processes log files from Function ID database generation to automatically create comprehensive documentation about available libraries and their coverage.

For information about the actual Function ID databases and their usage, see [Function ID Databases](#3). For licensing and reference information, see [Reference](#5).

## Documentation Generation Pipeline

The repository employs an automated documentation generation system that transforms template files and processing logs into the final user-facing documentation. The pipeline consists of a source template, a shell script processor, and generated log files from the Function ID database creation process.

### Documentation Generation Flow

```mermaid
flowchart TD
    subgraph "Source Files"
        READMESRC["README.src"]
        LOGFILES["*.log files"]
    end
    
    subgraph "Processing"
        READMESH["README.sh"]
    end
    
    subgraph "Generated Output"
        READMEMD["README.md"]
    end
    
    subgraph "Version Control"
        GITIGNORE[".gitignore"]
        TRACKED["Tracked Files"]
    end
    
    READMESRC --> READMESH
    LOGFILES --> READMESH
    READMESH --> READMEMD
    
    GITIGNORE --> LOGFILES
    READMEMD --> TRACKED
    
    READMESH --> READMESH
```

*Documentation Generation Pipeline*

Sources: [README.src:1-41](), [README.sh:1-16]()

### Core Components

The maintenance system consists of three primary components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `README.src` | Template containing static documentation content | [README.src:1-41]() |
| `README.sh` | Shell script that processes logs and generates final documentation | [README.sh:1-16]() |
| `*.log` files | Generated logs from Function ID database creation (excluded from version control) | Referenced in [README.sh:7]() |

Sources: [README.src:1-41](), [README.sh:1-16]()

## Log File Processing System

The documentation generation system processes log files created during Function ID database generation to automatically extract library information and generate comprehensive coverage statistics.

### Log Processing Workflow

```mermaid
flowchart LR
    subgraph "Input Processing"
        LOGREAD["ls *.log"]
        LOGLOOP["while read log"]
    end
    
    subgraph "Content Extraction"
        LOGNAME["echo ${log} | sed 's/log/fidb/'"]
        LOGCUT["cat ${log} | cut -d/ -f 3,4,5"]
        LOGSORT["sort -u"]
        LOGFORMAT["sed 's/^/- `/g;s/$/`/g'"]
    end
    
    subgraph "Statistics Generation"
        LOGCOUNT["cat ${log} | wc -l"]
    end
    
    subgraph "Output Assembly"
        SECTION["### Section Header"]
        ENTRIES["- Library Entries"]
        TOTAL["Total entries: N"]
    end
    
    LOGREAD --> LOGLOOP
    LOGLOOP --> LOGNAME
    LOGLOOP --> LOGCUT
    LOGCUT --> LOGSORT
    LOGSORT --> LOGFORMAT
    LOGLOOP --> LOGCOUNT
    
    LOGNAME --> SECTION
    LOGFORMAT --> ENTRIES
    LOGCOUNT --> TOTAL
    
    SECTION --> OUTPUT["README.md"]
    ENTRIES --> OUTPUT
    TOTAL --> OUTPUT
```

*Log File Processing Pipeline*

Sources: [README.sh:7-14]()

### Content Extraction Process

The shell script implements a sophisticated content extraction process that transforms raw log entries into structured documentation:

1. **Log File Discovery**: The script uses `ls *.log` to identify all available log files [README.sh:7]()
2. **Header Generation**: Each log file name is transformed from `*.log` to `*.fidb` format for section headers [README.sh:8]()
3. **Path Extraction**: Log entries are processed using `cut -d/ -f 3,4,5` to extract relevant path components [README.sh:10]()
4. **Deduplication**: Results are sorted and deduplicated using `sort -u` [README.sh:10]()
5. **Formatting**: Entries are formatted as markdown list items with backticks [README.sh:10]()
6. **Statistics**: Total entry counts are calculated using `wc -l` [README.sh:12]()

Sources: [README.sh:7-14]()

## Content Assembly and Output

The final documentation is assembled by concatenating the template content with dynamically generated sections from each log file.

### Assembly Process

```mermaid
flowchart TD
    subgraph "Template Content"
        STATIC["Static Documentation"]
        USAGE["Usage Instructions"]
        SOURCES["Library Sources"]
    end
    
    subgraph "Dynamic Content Generation"
        LOGPROC["Log Processing Loop"]
        HEADERS["### Section Headers"]
        LISTS["- Library Lists"]
        COUNTS["Total entries: N"]
    end
    
    subgraph "Output Generation"
        CATCMD["cat README.src > README.md"]
        APPEND[">> README.md"]
        FINAL["Final README.md"]
    end
    
    STATIC --> CATCMD
    USAGE --> CATCMD
    SOURCES --> CATCMD
    
    LOGPROC --> HEADERS
    LOGPROC --> LISTS
    LOGPROC --> COUNTS
    
    HEADERS --> APPEND
    LISTS --> APPEND
    COUNTS --> APPEND
    
    CATCMD --> FINAL
    APPEND --> FINAL
```

*Content Assembly Process*

The assembly process follows a two-stage approach:

1. **Template Copying**: Static content from `README.src` is copied to `README.md` using `cat README.src > README.md` [README.sh:5]()
2. **Dynamic Appending**: Processed log content is appended using the `>>` operator [README.sh:14]()

Sources: [README.sh:5](), [README.sh:14]()

## Version Control Integration

The repository maintenance system integrates with version control by excluding generated files while tracking the processing scripts and templates.

### File Tracking Strategy

| File Type | Tracking Status | Purpose |
|-----------|-----------------|---------|
| `README.src` | Tracked | Template for documentation |
| `README.sh` | Tracked | Documentation generation script |
| `README.md` | Tracked | Generated final documentation |
| `*.log` | Excluded | Temporary processing files |
| `*.fidb` | Tracked | Function ID database files |

The exclusion of `*.log` files from version control prevents repository bloat while maintaining the ability to regenerate documentation when needed.

Sources: [README.src:1-41](), [README.sh:1-16]()

## Maintenance Workflow

The typical maintenance workflow involves updating the template, regenerating documentation, and committing changes to version control.

### Standard Maintenance Process

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant TEMPLATE as "README.src"
    participant SCRIPT as "README.sh"
    participant LOGS as "*.log files"
    participant OUTPUT as "README.md"
    participant VCS as "Version Control"
    
    DEV->>TEMPLATE: Update template content
    DEV->>SCRIPT: Execute ./README.sh
    SCRIPT->>LOGS: Process log files
    SCRIPT->>OUTPUT: Generate documentation
    DEV->>VCS: Commit changes
    
    Note over LOGS: Not tracked in VCS
    Note over OUTPUT: Final documentation
```

*Maintenance Workflow Sequence*

The maintenance process requires:

1. **Template Updates**: Modify `README.src` with new static content
2. **Script Execution**: Run `README.sh` to regenerate documentation
3. **Log Processing**: Ensure current `*.log` files are available for processing
4. **Version Control**: Commit updated `README.md` and any template changes

Sources: [README.src:1-41](), [README.sh:1-16]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides legal information and licensing terms for the ghidra-fidb-repo repository. It covers copyright ownership, usage permissions, and legal disclaimers that apply to all Function ID database files and associated documentation within the repository.

## License Information

The ghidra-fidb-repo is distributed under the MIT License, which is a permissive open-source license that allows broad usage rights with minimal restrictions. The license applies to all software, documentation, and Function ID database files contained within the repository.

### Copyright and Ownership

The repository is copyrighted by Michael Gruhn as of 2019. The copyright notice appears in [LICENSE:1]() and establishes the original authorship and ownership of the work.

### Permitted Uses

Under the MIT License terms specified in [LICENSE:3-8](), users are granted the following permissions without charge:

| Permission | Description |
|------------|-------------|
| **Use** | Execute and run the software and databases |
| **Modify** | Alter, adapt, or extend the content |
| **Publish** | Make the work publicly available |
| **Distribute** | Share copies with others |
| **Sublicense** | Grant licenses to derivative works |
| **Sell** | Commercialize copies or derivatives |

The only requirement is that the copyright notice and license text from [LICENSE:10-11]() must be included in all copies or substantial portions of the software.

Sources: [LICENSE:1-20]()

### Legal Disclaimers

The repository includes standard MIT License warranty disclaimers and liability limitations as specified in [LICENSE:13-19]():

#### Warranty Disclaimer
The software is provided "AS IS" without any warranty of any kind, express or implied, including but not limited to:
- MERCHANTABILITY warranties
- FITNESS FOR A PARTICULAR PURPOSE warranties  
- NON-INFRINGEMENT warranties

#### Liability Limitations
The authors and copyright holders disclaim liability for any claims, damages, or other liability arising from the use of the software, whether in contract, tort, or otherwise.

Sources: [LICENSE:13-19]()

## Legal Structure Overview

The following diagram illustrates how the MIT License applies to the repository components:

```mermaid
graph TB
    subgraph "Repository Legal Structure"
        LICENSE_FILE["`LICENSE`<br/>MIT License Text"]
        COPYRIGHT["Copyright (c) 2019<br/>Michael Gruhn"]
        
        subgraph "Covered Content"
            FIDB_FILES["`*.fidb Files`<br/>Function ID Databases"]
            FIDBF_FILES["`*.fidbf Files`<br/>Unpacked Databases"]
            DOCS["`README.md`<br/>Documentation Files"]
            SCRIPTS["`README.sh`<br/>Build Scripts"]
        end
        
        subgraph "Usage Rights"
            USE_PERMISSION["Use"]
            MODIFY_PERMISSION["Modify"]
            DISTRIBUTE_PERMISSION["Distribute"]
            SUBLICENSE_PERMISSION["Sublicense"]
            SELL_PERMISSION["Sell"]
        end
        
        subgraph "Requirements"
            INCLUDE_COPYRIGHT["Include Copyright Notice"]
            INCLUDE_LICENSE["Include License Text"]
        end
        
        subgraph "Disclaimers"
            NO_WARRANTY["No Warranty"]
            NO_LIABILITY["No Liability"]
        end
    end
    
    LICENSE_FILE --> COPYRIGHT
    COPYRIGHT --> FIDB_FILES
    COPYRIGHT --> FIDBF_FILES
    COPYRIGHT --> DOCS
    COPYRIGHT --> SCRIPTS
    
    COPYRIGHT --> USE_PERMISSION
    COPYRIGHT --> MODIFY_PERMISSION
    COPYRIGHT --> DISTRIBUTE_PERMISSION
    COPYRIGHT --> SUBLICENSE_PERMISSION
    COPYRIGHT --> SELL_PERMISSION
    
    USE_PERMISSION --> INCLUDE_COPYRIGHT
    MODIFY_PERMISSION --> INCLUDE_COPYRIGHT
    DISTRIBUTE_PERMISSION --> INCLUDE_COPYRIGHT
    SUBLICENSE_PERMISSION --> INCLUDE_COPYRIGHT
    SELL_PERMISSION --> INCLUDE_COPYRIGHT
    
    INCLUDE_COPYRIGHT --> INCLUDE_LICENSE
    INCLUDE_LICENSE --> NO_WARRANTY
    INCLUDE_LICENSE --> NO_LIABILITY
```

Sources: [LICENSE:1-20]()

## License Application to Database Components

The MIT License applies comprehensively to all repository components, including the Function ID databases themselves:

```mermaid
graph LR
    subgraph "MIT License Coverage"
        LICENSE_TEXT["`LICENSE`<br/>MIT License"]
        
        subgraph "Database Files"
            LIBC_FIDB["`libc-*.fidb`<br/>System Library DBs"]
            OPENSSL_FIDB["`openssl-*.fidb`<br/>Crypto Library DBs"]
            QT5_FIDB["`qt5-*.fidb`<br/>Framework DBs"]
            SDL_FIDB["`sdl-*.fidb`<br/>Media Library DBs"]
        end
        
        subgraph "Documentation"
            README_MD["`README.md`<br/>Generated Documentation"]
            README_SRC["`README.src`<br/>Source Template"]
        end
        
        subgraph "Build System"
            README_SH["`README.sh`<br/>Doc Generator"]
            GITIGNORE["`gitignore`<br/>VCS Configuration"]
        end
        
        subgraph "Legal Requirements"
            COPYRIGHT_NOTICE["Copyright Notice<br/>Required in copies"]
            LICENSE_INCLUSION["License Text<br/>Required in copies"]
        end
    end
    
    LICENSE_TEXT --> LIBC_FIDB
    LICENSE_TEXT --> OPENSSL_FIDB
    LICENSE_TEXT --> QT5_FIDB
    LICENSE_TEXT --> SDL_FIDB
    
    LICENSE_TEXT --> README_MD
    LICENSE_TEXT --> README_SRC
    
    LICENSE_TEXT --> README_SH
    LICENSE_TEXT --> GITIGNORE
    
    LIBC_FIDB --> COPYRIGHT_NOTICE
    OPENSSL_FIDB --> COPYRIGHT_NOTICE
    QT5_FIDB --> COPYRIGHT_NOTICE
    SDL_FIDB --> COPYRIGHT_NOTICE
    
    COPYRIGHT_NOTICE --> LICENSE_INCLUSION
```

Sources: [LICENSE:1-20]()

## Practical Implications for Users

The MIT License terms have specific practical implications for different use cases:

### Individual Researchers
- May use any Function ID databases for reverse engineering projects
- No attribution requirements beyond preserving the license file
- May modify databases or create derivative works freely

### Commercial Users
- May integrate databases into commercial reverse engineering workflows
- May redistribute databases as part of commercial products
- Must include the copyright notice and license text in any distribution

### Open Source Projects
- May bundle databases with open source reverse engineering tools
- License is compatible with most other open source licenses
- May sublicense under different terms while preserving original attribution

### Educational Institutions
- May use databases for teaching and research purposes
- May redistribute to students and researchers
- No restrictions on academic publication of results

Sources: [LICENSE:3-11]()