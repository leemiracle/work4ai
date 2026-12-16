<!-- source: DeepWiki mcp.deepwiki.com · repo corna/me_cleaner · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [me_cleaner.py](me_cleaner.py)

</details>



## Purpose and Scope

me_cleaner is a Python script that modifies Intel Management Engine (ME) and Trusted Execution Engine (TXE) firmware images with the goal of reducing their ability to interact with the system. While Intel ME/TXE cannot be completely disabled on modern platforms, me_cleaner aims to make it active only during the boot process, effectively minimizing its presence during normal system operation.

This page provides a high-level overview of me_cleaner, its purpose, and its overall architecture. For detailed installation instructions, see [Installation](#2), and for usage instructions, see [Usage Guide](#3).

Sources: [me_cleaner.py:1-3](), [README.md:1-5]()

## What is Intel ME/TXE?

Intel Management Engine (ME) is a co-processor integrated in all post-2006 Intel boards. It serves as the hardware foundation for various Intel features including:

- Intel Active Management Technology (AMT)
- Intel Boot Guard
- Intel Protected Audio Video Path (PAVP)
- Various other platform services

To provide these features, Intel ME requires full system access, including:
- Direct Memory Access (DMA)
- Network access (transparent to the operating system)
- Runs at the highest privilege level (Ring -3)

Unlike many other firmware components, Intel ME cannot be disabled or replaced with open-source alternatives, as it is essential to the boot process and is cryptographically signed.

Sources: [README.md:6-21]()

## Architecture Overview

me_cleaner operates on a firmware image, identifying the ME/TXE structures and selectively removing non-essential components while preserving the minimal functionality required for system boot.

```mermaid
flowchart TD
    subgraph "me_cleaner Workflow"
        User["User"] -->|"1. Extract Firmware"| SPI["SPI Programmer"]
        SPI -->|"2. Provide Image"| User
        User -->|"3. Process with"| ME["me_cleaner.py"]
        ME -->|"4. Return Modified Image"| User
        User -->|"5. Flash Back"| SPI
    end

    subgraph "me_cleaner Processing"
        ME --> A["Detect ME/TXE Version"]
        A --> B["Identify Modules/Partitions"]
        B --> C["Remove Non-Essential Components"]
        C --> D["Set Disable Bits (if requested)"]
        D --> E["Relocate/Truncate (if requested)"]
    end

    style User stroke-width:1px
    style SPI stroke-width:1px
    style ME stroke-width:2px
```

Sources: [me_cleaner.py:475-961]()

## Core Components

The main script (`me_cleaner.py`) contains several key components that work together to analyze and modify ME/TXE firmware:

```mermaid
classDiagram
    class "me_cleaner.py" {
        +main()
        +process_firmware()
        +identify_version()
        +modify_firmware()
    }
    
    class "RegionFile" {
        +read()
        +write_to()
        +fill_range()
        +move_range()
        +save()
    }
    
    class "Functions" {
        +check_and_remove_modules()
        +check_and_remove_modules_gen3()
        +relocate_partition()
        +check_partition_signature()
    }
    
    "me_cleaner.py" --> "RegionFile" : uses
    "me_cleaner.py" --> "Functions" : implements
```

The `RegionFile` class provides safe access to specific regions within the firmware image, preventing operations from affecting data outside their intended boundaries.

Sources: [me_cleaner.py:61-127](), [me_cleaner.py:156-245](), [me_cleaner.py:276-345](), [me_cleaner.py:348-455]()

## ME/TXE Firmware Structure

Intel ME/TXE firmware has a complex structure with regions, partitions, and modules that me_cleaner must navigate to perform its modifications.

```mermaid
graph TD
    subgraph "Full Firmware Image"
        FD["Flash Descriptor"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region"]
    end
    
    subgraph "ME/TXE Region Structure"
        FPT["FPT Header"]
        FPT --> PART["Partitions"]
        PART --> FTPR["FTPR Partition<br>(Essential)"]
        PART --> OTHER["Other Partitions<br>(Non-essential)"]
        
        FTPR --> MOD["Modules"]
        MOD --> ESS["Essential Modules<br>(ROMP, BUP, etc.)"]
        MOD --> NONESS["Non-essential Modules"]
    end
    
    FD --> ME
    FD --> BIOS
    FD --> GBE
```

me_cleaner identifies the essential components that must be preserved for system functionality, while removing everything else to minimize the ME/TXE footprint.

Sources: [me_cleaner.py:30-32](), [me_cleaner.py:597-645]()

## Generation-Specific Handling

me_cleaner supports multiple generations of Intel ME/TXE firmware, each requiring different handling approaches:

| Generation | ME Version | Platforms | me_cleaner Action | Result Size |
|------------|------------|-----------|-------------------|-------------|
| Gen 1 | ≤ 5 | Pre-Nehalem | Complete removal | 0 bytes |
| Gen 2 | 6-10 | Nehalem to Broadwell | Keep only ROMP and BUP modules | ~90 KB |
| Gen 3 | ≥ 11 | Skylake onwards | Keep rbe, kernel, syslib, and bup modules | ~300 KB |

```mermaid
graph TD
    subgraph "ME/TXE Generation Detection"
        IMG["Input Firmware Image"] --> DET["Version Detection"]
        DET --> G1["Generation 1<br>(ME ≤ 5)"]
        DET --> G2["Generation 2<br>(ME 6-10)"]
        DET --> G3["Generation 3<br>(ME ≥ 11)"]
        DET --> TXE["TXE Variants"]
        
        G1 --> A1["Complete Removal"]
        G2 --> A2["Keep ROMP, BUP"]
        G3 --> A3["Keep rbe, kernel,<br>syslib, bup"]
        TXE --> A4["Generation-specific<br>handling"]
    end
```

Sources: [me_cleaner.py:30-32](), [README.md:58-71]()

## Command-Line Interface

me_cleaner offers a flexible command-line interface with multiple options to control its behavior:

```mermaid
graph LR
    ME["me_cleaner.py"] --> FILE["file: Input Firmware"]
    
    ME --> OPT["Options"]
    OPT --> O["-O: Output to file"]
    OPT --> S["-S: Soft-disable"]
    OPT --> r["-r: Relocate FTPR"]
    OPT --> t["-t: Truncate"]
    OPT --> k["-k: Keep modules"]
    OPT --> w["-w: Whitelist partitions"]
    OPT --> b["-b: Blacklist partitions"]
    OPT --> d["-d: Modify descriptor"]
```

For a complete list of command-line options and their detailed descriptions, see [Command-Line Options](#3.1).

Sources: [me_cleaner.py:476-531]()

## Results and Effectiveness

The effectiveness of me_cleaner varies based on the ME/TXE generation and the specific motherboard implementation. In general:

1. For Generation 1 (ME ≤ 5): Complete removal is possible
2. For Generation 2 (ME 6-10): Reduction from 1.5-5 MB to ~90 KB
3. For Generation 3 (ME ≥ 11): Reduction from 2-7 MB to ~300 KB

After modification, Intel ME/TXE features will no longer be functional, but the system should operate normally in most cases, possibly with minor side effects like longer boot times or warning messages.

Sources: [README.md:58-78]()

## Key Implementation Details

me_cleaner employs several key techniques to modify ME/TXE firmware:

1. **Module/Partition Identification**: The tool analyzes the firmware structure to identify all components
2. **Selective Removal**: Non-essential modules and partitions are overwritten with `0xFF` bytes
3. **Flash Descriptor Modification**: Permissions can be adjusted to prevent ME/TXE from accessing other regions
4. **Partition Relocation**: The FTPR partition can be relocated to optimize space usage
5. **Firmware Truncation**: Empty space can be truncated to reduce the overall firmware size

Sources: [me_cleaner.py:156-245](), [me_cleaner.py:276-345](), [me_cleaner.py:393-455]()

## Summary

me_cleaner is a powerful tool for minimizing the presence of Intel ME/TXE on systems while maintaining basic functionality. It provides a balance between privacy/security concerns and system operability by allowing the ME/TXE to function during boot but reducing its footprint and capabilities during normal operation.

For more information on how to install and use me_cleaner, refer to the [Installation](#2) and [Usage Guide](#3) pages.

Sources: [README.md:1-89](), [me_cleaner.py:1-961]()

---

