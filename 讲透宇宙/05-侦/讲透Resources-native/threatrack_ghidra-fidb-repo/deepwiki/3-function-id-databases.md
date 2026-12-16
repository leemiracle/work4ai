<!-- source: DeepWiki mcp.deepwiki.com · repo threatrack/ghidra-fidb-repo · page 3 Function ID Databases · fetched 2026-11-16 -->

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

