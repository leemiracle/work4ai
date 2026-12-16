# Page: Overview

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

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This page details how to install and set up me_cleaner, a Python tool for modifying Intel ME/TXE firmware images. For information about using me_cleaner after installation, see the [Usage Guide](#3).

## System Requirements

me_cleaner is a Python script with minimal system requirements:

- Python (compatible with both Python 2 and Python 3)
- No additional Python libraries required
- Works on any operating system with Python support (Windows, macOS, Linux)

```mermaid
flowchart LR
    subgraph "System Requirements"
        direction TB
        Python["Python 2.x or 3.x"] --> me_cleaner["me_cleaner.py"]
        OS["Operating System (Any)"] --> Python
    end
    
    subgraph "Operation Types"
        direction TB
        me_cleaner --> SPI["SPI Firmware Operations"]
        me_cleaner --> ME["ME/TXE Modifications"]
    end
```

Sources: [README.md:1-10](), [setup.py:11-21]()

## Installation Methods

There are two primary methods to install me_cleaner:

### Method 1: Direct Download (Recommended for Single Use)

If you need to use me_cleaner only occasionally or want to quickly try it, you can simply download the script directly:

1. Visit the GitHub repository: https://github.com/corna/me_cleaner
2. Download `me_cleaner.py` directly
3. Make the script executable (on Unix-based systems):
   ```bash
   chmod +x me_cleaner.py
   ```

### Method 2: Installation as a Python Package

For regular usage or system-wide installation, you can install me_cleaner as a Python package:

```mermaid
flowchart TB
    subgraph "Package Installation"
        A["Clone Repository"] --> B["Run setup.py"]
        C["Use pip"] --> D["Install from PyPI"]
    end
    
    subgraph "Result"
        B --> E["me_cleaner installed"]
        D --> E
        E --> F["System-wide command: me_cleaner.py"]
    end
```

#### Option A: Using setup.py

1. Clone the repository:
   ```bash
   git clone https://github.com/corna/me_cleaner.git
   cd me_cleaner
   ```
   
2. Install using setup.py:
   ```bash
   sudo python setup.py install
   ```

#### Option B: Using pip

```bash
pip install me_cleaner
```

Sources: [setup.py:1-22]()

## Verifying Installation

After installation, you can verify that me_cleaner is correctly installed by checking its help output:

```bash
me_cleaner.py -h
```

If installed correctly, you should see the help message listing all available command-line options.

## Integration with SPI Programming Tools

While not a direct installation step, me_cleaner typically works in conjunction with SPI programming tools to read and write firmware. The workflow typically involves:

```mermaid
flowchart LR
    A["SPI Programmer"] -->|"Read Firmware"| B["Original Firmware File"]
    B --> C["me_cleaner.py"]
    C -->|"Process"| D["Modified Firmware File"]
    D --> A
    A -->|"Write Firmware"| E["System Motherboard"]
    
    subgraph "Installation Scope"
        style C fill:#f9f9f9,stroke:#666,stroke-width:2px
        C
    end
```

Common SPI programming tools include:

| Tool | Platform | Notes |
|------|----------|-------|
| Flashrom | Cross-platform | Open-source, widely used |
| CH341A programmer | Hardware + software | Low-cost USB programmer |
| Dediprog | Hardware + software | Professional SPI programmer |

Note that using these tools to modify firmware requires physical access to the system and carries some risk. For detailed usage instructions, see the [Usage Guide](#3).

Sources: [README.md:45-55]()

## Version Information

me_cleaner's current version is 1.2 as indicated in the setup script.

Sources: [setup.py:7]()

## Next Steps

After installing me_cleaner, refer to:

- [Usage Guide](#3) for instructions on how to use me_cleaner
- [Command-Line Options](#3.1) for details on all available options
- [Usage Examples](#3.2) for practical examples

Remember that modifying firmware always carries risk, so ensure you have a backup of your original firmware and, if possible, a way to recover your system if something goes wrong.

Sources: [README.md:45-89]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [man/me_cleaner.1](man/me_cleaner.1)
- [man/me_cleaner.md](man/me_cleaner.md)

</details>



This guide provides comprehensive instructions on how to use me_cleaner to modify Intel ME/TXE firmware. We'll cover the basic workflow, requirements, and important considerations when using the tool to reduce the capabilities of Intel ME/TXE. 

For detailed information about specific command-line options, see [Command-Line Options](#3.1). For practical examples of common operations, see [Usage Examples](#3.2).

## Basic Workflow

The typical workflow for using me_cleaner involves extracting firmware, modifying it, and then flashing it back to the system:

**Diagram: me_cleaner Workflow**
```mermaid
flowchart TD
    SPI["SPI Programmer"] -->|"1. Read firmware"| DUMP["Full Firmware Dump"]
    DUMP -->|"2. Create"| BACKUP["Original Firmware Backup"]
    DUMP -->|"3. Process with"| ME["me_cleaner.py"]
    ME -->|"4. Generates"| MOD_FW["Modified Firmware"]
    MOD_FW -->|"5. Verify with --check"| VERIFY["Verification"]
    VERIFY -->|"6. Flash"| SPI
```

Sources: [README.md:45-55](), [man/me_cleaner.md:20-35]()

## Requirements

To use me_cleaner effectively, you need:

1. **Firmware Image**: Either a full firmware dump or an isolated ME/TXE region image.
   - A full dump is preferred as it allows for more cleaning options (like setting the disable bit)
   - Most operations work on either image type, but some require a full dump

2. **External SPI Programmer**: In most cases, you'll need an external SPI programmer to read and write the firmware, as the Intel ME firmware region is often non-writable from the operating system.

3. **Python**: me_cleaner is a Python script that requires Python to run.

Sources: [README.md:52-56](), [man/me_cleaner.md:32-35]()

## Standard Usage

The most common and recommended way to use me_cleaner is:

```
python me_cleaner.py -S -O modified_image.bin original_dump.bin
```

This command:
- Removes non-essential modules based on ME/TXE version
- Sets the HAP/AltMeDisable bit to disable ME/TXE after hardware initialization
- Saves the modified image to a separate file

Sources: [README.md:47-50]()

## ME/TXE Processing

me_cleaner processes firmware differently based on the ME/TXE generation:

**Diagram: Generation-Specific Processing**
```mermaid
flowchart TD
    INPUT["Input Firmware"] --> DETECT["detect_ME_type()"]
    DETECT --> VERSION{"ME/TXE Version"}
    VERSION -->|"Gen 1 (≤5.x)"| GEN1["Complete Removal"]
    VERSION -->|"Gen 2 (6.x-10.x)"| GEN2["Keep ROMP + BUP\n~90kB final size"]
    VERSION -->|"Gen 3 (≥11.x)"| GEN3["Keep rbe + kernel + syslib + bup\n~300kB final size"]
    
    GEN1 --> OUTPUT["Modified Firmware"]
    GEN2 --> OUTPUT
    GEN3 --> OUTPUT
    
    subgraph "Operations"
        OPS["Additional Operations"]
        OPS -->|"--soft-disable (-S)"| HAP["set_HAP_bit() / store_AltMeDisable()"]
        OPS -->|"--relocate (-r)"| REL["relocate_partition()"]
        OPS -->|"--truncate (-t)"| TRU["truncate_region()"]
        OPS -->|"--descriptor (-d)"| DES["modify_flashes_permission()"]
    end
    
    OUTPUT --> OPS
```

Sources: [README.md:58-78](), [man/me_cleaner.md:20-28]()

## Firmware Structure

Understanding the firmware structure helps in using me_cleaner effectively:

**Diagram: Firmware Structure and me_cleaner Operations**
```mermaid
graph TD
    subgraph "Full Firmware Image"
        FD["Flash Descriptor"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region"]
    end
    
    subgraph "ME/TXE Region"
        FPT["FPT Header (parsed by parse_firmware())"]
        PARTS["Partitions"]
        FTPR["FTPR Partition (find_ftpr())"]
        MODS["Modules (check_and_remove_modules())"]
        
        FPT --> PARTS
        PARTS --> FTPR
        PARTS --> OTHER_P["Other Partitions"]
        FTPR --> MODS
        MODS --> ESS["Essential Modules (kept)"]
        MODS --> NESS["Non-essential Modules (removed)"]
    end
    
    FD -->|"RegionFile access"| ME
    
    ME -->|"Before cleaning"| BEFORE["Large ME/TXE with many modules\n(1.5-7MB)"]
    ME -->|"After cleaning"| AFTER["Minimal ME/TXE with essential modules\n(90-300KB)"]
```

Sources: [README.md:62-71]()

## Command Options and Corresponding Functions

Each command-line option triggers specific functions in the me_cleaner code:

**Diagram: Command Options and Functions**
```mermaid
flowchart LR
    subgraph "Command Options"
        OP_S["-S --soft-disable"] 
        OP_r["-r --relocate"] 
        OP_t["-t --truncate"] 
        OP_d["-d --descriptor"] 
        OP_k["-k --keep-modules"] 
        OP_w["-w --whitelist"] 
        OP_b["-b --blacklist"] 
        OP_c["-c --check"] 
    end
    
    subgraph "me_cleaner Functions"
        FN_HAP["set_HAP_bit() / store_AltMeDisable()"]
        FN_REL["relocate_partition()"]
        FN_TRU["truncate_region()"]
        FN_DES["modify_flashes_permission()"]
        FN_MOD["check_and_remove_modules()"]
        FN_WL["remove_partition() with whitelist"]
        FN_BL["remove_partition() with blacklist"]
        FN_CHK["check_partition_signature()"]
    end
    
    OP_S --> FN_HAP
    OP_r --> FN_REL
    OP_t --> FN_TRU
    OP_d --> FN_DES
    OP_k --> FN_MOD
    OP_w --> FN_WL
    OP_b --> FN_BL
    OP_c --> FN_CHK
```

Sources: [man/me_cleaner.1:44-98](), [man/me_cleaner.md:53-109]()

## Important Considerations

### Safety Warnings

- **RISK OF BRICKING**: Modifying the Intel ME/TXE firmware is **extremely dangerous** and can potentially render your system unusable.
- Always backup your original firmware before making any modifications.
- Have a recovery plan in case the modified firmware doesn't work.

### Hardware Compatibility

| Consideration | Details |
|---------------|---------|
| Boot issues | Some motherboards may not boot without a valid ME firmware |
| Platform-specific behavior | Different platforms may behave differently with a modified ME/TXE firmware |
| ME/TXE features | All ME/TXE features become non-functional after cleaning |
| Flash protection | Many systems have write protection mechanisms requiring external hardware programmers |

Sources: [README.md:73-78](), [man/me_cleaner.md:41-45]()

## Verification

Always verify your modified firmware with the check option before flashing:

```
python me_cleaner.py -c modified_image.bin
```

This ensures that the essential parts of the firmware are still intact and valid.

Sources: [man/me_cleaner.md:139-140]()

## Supported Platforms

me_cleaner works on most Intel platforms from pre-Nehalem through Coffee Lake, including:

| PCH | CPU | ME Version | Status |
|-----|-----|------------|--------|
| Pre-Nehalem | Various | 1.x-5.x | Complete removal |
| Ibex Peak | Nehalem/Westmere | 6.x | Module removal |
| Cougar Point | Sandy Bridge | 7.x | Module removal |
| Panther Point | Ivy Bridge | 8.x | Module removal |
| Lynx/Wildcat Point | Haswell/Broadwell | 9.x | Module removal |
| Sunrise Point | Skylake/Kabylake | 11.x | Module removal |
| Union Point | Kabylake | 11.x | Module removal |
| Braswell/Cherry Trail | Various | TXE 2.x | Module removal |

Sources: [man/me_cleaner.1:100-133](), [man/me_cleaner.md:114-130]()

## Next Steps

For detailed information about all available command-line options, see [Command-Line Options](#3.1).

For practical examples of common operations and specific use cases, see [Usage Examples](#3.2).

For technical details about the ME/TXE firmware structure and how me_cleaner modifies it, see [Technical Documentation](#4).

Sources: [README.md:80-88]()

---

# Page: Command-Line Options

# Command-Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [man/me_cleaner.1](man/me_cleaner.1)
- [man/me_cleaner.md](man/me_cleaner.md)
- [me_cleaner.py](me_cleaner.py)

</details>



This document provides a detailed reference for all command-line options available in me_cleaner. The tool offers various options to customize how Intel ME/TXE firmware is deblobbed and modified. For a general overview of how me_cleaner works, see [Overview](#1). For usage examples, see [Usage Examples](#3.2).

## Command Overview

me_cleaner accepts a firmware image as input and provides multiple options to control how the image is modified. The basic syntax is:

```
me_cleaner.py [OPTIONS] file
```

Where `file` is the path to the ME/TXE image or full firmware dump, and `[OPTIONS]` are the command-line flags described in this document.

```mermaid
flowchart TD
    subgraph "me_cleaner Command Options"
        Input["Input/Output Options"]
        Disable["Disabling Options"]
        Modify["Firmware Modification Options"]
        Extract["Extraction Options"]
        Utility["Utility Options"]
        
        Input --> |"file (required)"| InputFile["ME/TXE image or full dump"]
        Input --> |"-O, --output"| OutputFile["Save to separate output file"]
        
        Disable --> |"-S, --soft-disable"| SoftDisable["Set disable bit + remove code"]
        Disable --> |"-s, --soft-disable-only"| SoftDisableOnly["Only set disable bit"]
        
        Modify --> |"-r, --relocate"| Relocate["Relocate FTPR partition"]
        Modify --> |"-t, --truncate"| Truncate["Truncate empty space"]
        Modify --> |"-k, --keep-modules"| KeepModules["Keep FTPR modules"]
        Modify --> |"-w, --whitelist"| Whitelist["Keep specified partitions"]
        Modify --> |"-b, --blacklist"| Blacklist["Remove specified partitions"]
        Modify --> |"-d, --descriptor"| Descriptor["Modify flash descriptor"]
        
        Extract --> |"-D, --extract-descriptor"| ExtractDesc["Extract flash descriptor"]
        Extract --> |"-M, --extract-me"| ExtractME["Extract ME/TXE region"]
        
        Utility --> |"-c, --check"| Check["Verify firmware integrity"]
        Utility --> |"-h, --help"| Help["Show help message"]
        Utility --> |"-v, --version"| Version["Show version"]
    end
```

Sources: [me_cleaner.py:476-532](), [man/me_cleaner.1:40-109]()

## Input/Output Options

### Required Input: `file`

The only required argument is the path to an Intel ME/TXE firmware image or a full system firmware dump containing the ME/TXE region. me_cleaner automatically detects whether the input is a standalone ME/TXE image or a full firmware dump.

Sources: [me_cleaner.py:485](), [man/me_cleaner.1:41-42]()

### `-O, --output output_file`

By default, me_cleaner modifies the input file in-place. Use this option to save the modified image to a separate file, leaving the original file unchanged.

Example:
```
me_cleaner.py -O modified_firmware.bin original_firmware.bin
```

Sources: [me_cleaner.py:486-488](), [me_cleaner.py:699-702](), [man/me_cleaner.1:51-53]()

## Disabling Options

me_cleaner provides two approaches to disable Intel ME/TXE: removing most code from the firmware and setting special hardware disable bits. For maximum effectiveness, both approaches can be used together.

### `-S, --soft-disable`

Sets the MeAltDisable bit (for ME 6-10) or the HAP bit (for ME 11+) in addition to performing the standard code removal operations. This instructs the Intel ME/TXE to disable itself after hardware initialization. Requires a full firmware dump with the flash descriptor.

Sources: [me_cleaner.py:489-493](), [me_cleaner.py:877-886](), [man/me_cleaner.1:55-58]()

### `-s, --soft-disable-only`

Sets only the MeAltDisable bit or HAP bit without removing any code. This is a less invasive approach but may not be as effective as combined methods. Requires a full firmware dump with the flash descriptor. Cannot be used with `-r` or `-t` options.

Sources: [me_cleaner.py:494-499](), [me_cleaner.py:539-540](), [me_cleaner.py:877-886](), [man/me_cleaner.1:60-63]()

```mermaid
flowchart LR
    subgraph "ME/TXE Disabling Methods"
        CodeRemoval["Code Removal\n(Default)"]
        SoftDisable["Hardware Disable Bit\n(HAP/MeAltDisable)"]
        
        Input["Input Firmware"] --> Detect["Detect ME version"]
        Detect --> |"ME v1-5"| Legacy["Remove entire region"]
        Detect --> |"ME v6+"| Modern["Selective code removal"]
        
        Modern --> |"-S"| Combined["Combined approach:\nCode removal + Disable bit\n(Most effective)"]
        Modern --> |"-s"| SoftOnly["Disable bit only\n(Less effective)"]
        Legacy --> Complete["Complete removal\n(Most effective for old ME)"]
        
        SoftDisable -->|"ME v6-10"| MeAltDisable["MeAltDisable bit\nin PCHSTRP10"]
        SoftDisable -->|"ME v11+"| HAP["HAP bit\nin PCHSTRP0"]
    end
```

Sources: [me_cleaner.py:711-742](), [me_cleaner.py:877-886](), [man/me_cleaner.1:55-63]()

## Firmware Modification Options

These options control how the ME/TXE firmware is modified.

### `-r, --relocate`

Relocates the FTPR (Firmware Trusted Platform Root) partition to the top of the ME region, saving additional space. This is particularly useful when combined with `-t` to create a smaller firmware image.

Sources: [me_cleaner.py:500-502](), [me_cleaner.py:276-345](), [man/me_cleaner.1:65-68]()

### `-t, --truncate`

Truncates the empty part of the firmware after removal operations are complete. This reduces the overall size of the ME/TXE firmware. Requires either a standalone ME/TXE image or must be used with `--extract-me`.

Sources: [me_cleaner.py:503-505](), [me_cleaner.py:873-876](), [man/me_cleaner.1:69-71]()

### `-k, --keep-modules`

By default, me_cleaner removes most modules from the FTPR partition except those essential for system boot. This option preserves all modules in the FTPR partition, resulting in less space saved but potentially greater compatibility.

Sources: [me_cleaner.py:506-507](), [me_cleaner.py:370-373](), [me_cleaner.py:399-400](), [man/me_cleaner.1:73-74]()

### `-w, --whitelist whitelist`

Specifies additional partitions to keep in the final image, as a comma-separated list. By default, only the FTPR partition is preserved. This can be used to keep the MFS (Manufacturing File System) partition, which stores PCIe and clock settings. Cannot be used with `-b` or `-r` options.

Example:
```
me_cleaner.py -w FTPR,MFS input_firmware.bin
```

Sources: [me_cleaner.py:508-512](), [me_cleaner.py:766-770](), [me_cleaner.py:804-809](), [man/me_cleaner.1:76-79]()

### `-b, --blacklist blacklist`

Specifies partitions to remove from the image, as a comma-separated list. This overrides the default removal behavior. Cannot be used with `-w` or `-r` options.

Sources: [me_cleaner.py:513-516](), [me_cleaner.py:766-768](), [me_cleaner.py:804-812](), [man/me_cleaner.1:81-83]()

### `-d, --descriptor`

Removes ME/TXE Read/Write permissions to other regions on the flash from the Intel Flash Descriptor. This increases security by preventing ME from accessing other parts of the firmware. Requires a full firmware dump with the flash descriptor.

Sources: [me_cleaner.py:517-520](), [me_cleaner.py:888-896](), [man/me_cleaner.1:85-88]()

```mermaid
flowchart TD
    subgraph "Firmware Modification Process"
        Input["Input Firmware"]
        
        Input --> Analyze["Analyze firmware structure"]
        Analyze --> FPT["Parse FPT header"]
        FPT --> FTPR["Identify FTPR partition"]
        FTPR --> Modules["Process modules"]
        
        Modules -->|"-k (keep)"| KeepAll["Keep all modules"]
        Modules -->|"default"| RemoveNonEssential["Remove non-essential modules"]
        
        RemoveNonEssential --> |"ME v6-10"| Keep2["Keep ROMP, BUP modules"]
        RemoveNonEssential --> |"ME v11+"| Keep4["Keep rbe, kernel, syslib, bup modules"]
        
        KeepAll --> Partitions["Process other partitions"]
        Keep2 --> Partitions
        Keep4 --> Partitions
        
        Partitions -->|"-w whitelist"| KeepWhitelisted["Keep whitelisted partitions"]
        Partitions -->|"-b blacklist"| RemoveBlacklisted["Remove blacklisted partitions"]
        Partitions -->|"default"| RemoveNonFTPR["Remove non-FTPR partitions"]
        
        KeepWhitelisted --> Relocate
        RemoveBlacklisted --> Relocate
        RemoveNonFTPR --> Relocate
        
        Relocate -->|"-r"| RelocateFTPR["Relocate FTPR partition to top"]
        Relocate -->|"no -r"| SkipRelocate["Keep original locations"]
        
        RelocateFTPR --> Truncate
        SkipRelocate --> Truncate
        
        Truncate -->|"-t"| TruncateImage["Truncate empty space"]
        Truncate -->|"no -t"| SkipTruncate["Keep original size"]
        
        TruncateImage --> Descriptor
        SkipTruncate --> Descriptor
        
        Descriptor -->|"-d"| ModifyDescriptor["Remove ME R/W permissions in descriptor"]
        Descriptor -->|"no -d"| SkipDescriptor["Keep original descriptor"]
        
        ModifyDescriptor --> Output["Output Firmware"]
        SkipDescriptor --> Output
    end
```

Sources: [me_cleaner.py:757-896]()

## Extraction Options

### `-D, --extract-descriptor output_descriptor`

Extracts the flash descriptor from a full firmware dump to a separate file. When used with `--truncate`, saves a descriptor with adjusted region start and end addresses to accommodate the reduced ME region size.

Sources: [me_cleaner.py:521-525](), [me_cleaner.py:898-933](), [man/me_cleaner.1:89-92]()

### `-M, --extract-me output_me_image`

Extracts the ME/TXE firmware region from a full firmware dump to a separate file. When used with `--truncate`, saves a truncated ME/TXE image.

Sources: [me_cleaner.py:526-528](), [me_cleaner.py:936-951](), [man/me_cleaner.1:93-96]()

## Utility Options

### `-c, --check`

Verifies the integrity of the fundamental parts of the firmware (particularly the FTPR RSA signature) and exits without modifying anything. This is useful to check if a firmware image is valid before attempting modifications. Cannot be used with other modification options.

Sources: [me_cleaner.py:529-531](), [me_cleaner.py:535-537](), [me_cleaner.py:953-955](), [man/me_cleaner.1:97-98]()

### `-h, --help`

Displays the help message with a brief description of all available options.

Sources: [me_cleaner.py:482-483](), [man/me_cleaner.1:45-46]()

### `-v, --version`

Shows the program's version number.

Sources: [me_cleaner.py:482-483](), [man/me_cleaner.1:48-49]()

## Option Compatibility

Not all options can be used together. Here's a compatibility matrix showing which options can be combined:

| Option | Compatible with | Incompatible with |
|--------|----------------|-------------------|
| `-O, --output` | All except `-c` | `-c` |
| `-S, --soft-disable` | Most options | `-s, -c` |
| `-s, --soft-disable-only` | Basic options | `-S, -r, -t, -c` |
| `-r, --relocate` | Most options | `-s, -w, -b, -c` |
| `-t, --truncate` | Most options | `-s, -c` |
| `-k, --keep-modules` | All except `-c` | `-c` |
| `-w, --whitelist` | Basic options | `-b, -r, -c` |
| `-b, --blacklist` | Basic options | `-w, -r, -c` |
| `-d, --descriptor` | Most options | `-c` |
| `-D, --extract-descriptor` | Most options | `-c` |
| `-M, --extract-me` | Most options | `-c` |
| `-c, --check` | None | All modification options |

Additionally, some options have specific requirements:
- `-S`, `-s`, `-d`, `-D`, and `-M` require a full firmware dump
- `-t` requires either a standalone ME/TXE image or must be used with `-M`

Sources: [me_cleaner.py:535-544](), [me_cleaner.py:556-558]()

## Required Input Types

Different options require specific types of input files:

```mermaid
flowchart LR
    subgraph "Input File Requirements"
        Input["Input File"] --> Type{"File Type"}
        
        Type -->|"Full Firmware Dump"| Full["Contains Flash Descriptor\nand all regions"]
        Type -->|"ME/TXE Image Only"| ME["Contains only\nME/TXE region"]
        
        Full --> FullOptions["Compatible Options:\n- All options"]
        ME --> MEOptions["Compatible Options:\n- Basic modifications\n- Cannot use -S, -s, -d, -D, -M"]
        
        Full --> FullCheck["Required for:\n- Disabling options (-S, -s)\n- Descriptor options (-d, -D)\n- Extraction options (-M)"]
        ME --> MECheck["Good for:\n- Simple module removal\n- Truncation (-t)\n- Testing"]
    end
```

Sources: [me_cleaner.py:553-566]()

## Return Values and Verification

After processing, me_cleaner verifies the FTPR partition RSA signature to ensure the modified firmware remains structurally valid. The final message indicates if the process completed successfully.

Note that a valid signature only means the firmware structure is intact, not that the modified firmware will work on your system. Always have a backup and recovery plan when modifying firmware.

Sources: [me_cleaner.py:953-960]()

---

# Page: Usage Examples

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [me_cleaner.py](me_cleaner.py)

</details>



This page provides practical examples of using me_cleaner in various scenarios. It demonstrates common command-line patterns and workflows for successfully modifying Intel ME/TXE firmware. For detailed descriptions of individual command-line options, see [Command-Line Options](#3.1).

## Basic Usage Patterns

The most common usage pattern for me_cleaner is to modify a full firmware dump with soft-disable functionality:

```
python me_cleaner.py -S -O modified_image.bin original_dump.bin
```

This command:
1. Reads the original firmware dump from `original_dump.bin`
2. Sets the soft-disable bit (MeAltDisable or HAP bit) on the firmware
3. Removes non-essential partitions and modules
4. Saves the modified firmware to `modified_image.bin`

Sources: [me_cleaner.py:475-533](), [README.md:46-51]()

### Basic Usage Flow

```mermaid
flowchart LR
    subgraph "Input and Output"
        A["original_dump.bin"] --> B["me_cleaner.py"]
        B --> C["modified_image.bin"]
    end
    
    subgraph "Internal Operations"
        B --> D["Detection of\nFirmware Type"]
        D --> E["Identification of\nME/TXE Region"]
        E --> F["Removal of\nNon-essential Modules"]
        F --> G["Setting Soft-disable Bit"]
    end
```

Sources: [me_cleaner.py:475-961]()

## Common Scenarios and Their Command Examples

### 1. Full Firmware Dump Processing

When working with a complete firmware dump (including flash descriptor, ME region, BIOS region, etc.):

```
python me_cleaner.py -S -O cleaned_firmware.bin full_firmware.bin
```

This is the recommended approach for most users, as it handles the ME region modification and sets the soft-disable bit.

For verification without making changes:

```
python me_cleaner.py -c full_firmware.bin
```

Sources: [me_cleaner.py:486-531](), [me_cleaner.py:566-596]()

### 2. ME/TXE Image Only Processing

When working with an extracted ME/TXE region only:

```
python me_cleaner.py -O cleaned_me.bin me_region.bin
```

Note that when using an ME-only image, soft-disable options (`-S` and `-s`) are not available as they require access to the flash descriptor region.

Sources: [me_cleaner.py:553-564](), [me_cleaner.py:556-559]()

### 3. Space-Saving Options

For maximum space reduction (useful for larger flash chips):

```
python me_cleaner.py -r -t -O minimized.bin full_firmware.bin
```

This command:
- `-r`: Relocates the FTPR partition to the top of the ME region
- `-t`: Truncates the empty space in the output file

Sources: [me_cleaner.py:500-505](), [me_cleaner.py:276-345](), [me_cleaner.py:873-875]()

## Firmware Processing Options

```mermaid
flowchart TD
    A["Firmware Input"] --> B{"Full Dump\nor ME-only?"}
    
    B -->|"Full Dump"| C["Full Processing Options"]
    B -->|"ME-only"| D["Limited Processing Options"]
    
    C --> C1["Soft-disable (-S)"]
    C --> C2["Descriptor modification (-d)"]
    C --> C3["Module removal (default)"]
    C --> C4["Partition relocation (-r)"]
    C --> C5["Truncation (-t)"]
    
    D --> D1["Module removal (default)"]
    D --> D2["Partition relocation (-r)"]
    D --> D3["Truncation (-t)"]
    
    C1 --> E["Output Firmware"]
    C2 --> E
    C3 --> E
    C4 --> E
    C5 --> E
    
    D1 --> E
    D2 --> E
    D3 --> E
```

Sources: [me_cleaner.py:475-533]()

## Advanced Usage Examples

### 1. Maintaining Specific Partitions

Keep specific partitions (such as MFS which contains PCIe and clock settings):

```
python me_cleaner.py -w MFS -O preserved_mfs.bin full_firmware.bin
```

Alternatively, specify partitions to remove explicitly:

```
python me_cleaner.py -b WCOD,LOCL -O custom_removal.bin full_firmware.bin
```

Sources: [me_cleaner.py:508-516](), [me_cleaner.py:764-771](), [me_cleaner.py:804-812]()

### 2. Extracting Components

Extract the flash descriptor (useful for manual modification):

```
python me_cleaner.py -D descriptor.bin full_firmware.bin
```

Extract the ME/TXE region only:

```
python me_cleaner.py -M me_region.bin full_firmware.bin
```

Extract and truncate both:

```
python me_cleaner.py -t -D descriptor.bin -M me_region.bin full_firmware.bin
```

Sources: [me_cleaner.py:517-528](), [me_cleaner.py:898-944]()

### 3. Soft-Disable Only

To keep all modules but set the soft-disable bit (minimal change approach):

```
python me_cleaner.py -s -O soft_disabled.bin full_firmware.bin
```

Sources: [me_cleaner.py:494-499](), [me_cleaner.py:877-886]()

## Firmware Generation-Specific Examples

The approach differs slightly depending on the ME/TXE generation:

| Generation | ME/TXE Version | Example Command | Notes |
|------------|----------------|-----------------|-------|
| Gen 1 | ME ≤ 5 | `python me_cleaner.py -O gen1_clean.bin firmware.bin` | Complete removal is possible |
| Gen 2 | ME 6-10 | `python me_cleaner.py -S -O gen2_clean.bin firmware.bin` | Keeps ROMP and BUP modules only (~90 kB) |
| Gen 3 | ME ≥ 11 | `python me_cleaner.py -S -O gen3_clean.bin firmware.bin` | Keeps rbe, kernel, syslib, bup (~300 kB) |
| TXE | TXE 2.x | `python me_cleaner.py -S -O txe_clean.bin firmware.bin` | Similar to Gen 2 |

Sources: [me_cleaner.py:28-33](), [me_cleaner.py:734-745](), [me_cleaner.py:847-859](), [README.md:58-71]()

## Complete Workflow Examples

### Example 1: Full Firmware Processing with Maximum Cleaning

This workflow represents the most thorough cleaning process:

```mermaid
flowchart LR
    A1["Read Firmware\nwith SPI Programmer"] --> B1["Save as\nfull_dump.bin"]
    B1 --> C1["Verify Integrity"]
    C1 --> D1["python me_cleaner.py -c full_dump.bin"]
    D1 --> E1["Apply Cleaning"]
    E1 --> F1["python me_cleaner.py -S -r -t -O cleaned.bin full_dump.bin"]
    F1 --> G1["Verify Signature"]
    G1 --> H1["Flash with\nSPI Programmer"]
```

Commands in sequence:
```
# Verify the firmware integrity first
python me_cleaner.py -c full_dump.bin

# Apply full cleaning (soft-disable + relocate + truncate)
python me_cleaner.py -S -r -t -O cleaned.bin full_dump.bin
```

Sources: [me_cleaner.py:529-531](), [me_cleaner.py:953-955](), [me_cleaner.py:500-505]()

### Example 2: Cautious Approach for Critical Systems

For systems where stability is crucial, this more conservative approach is recommended:

```mermaid
flowchart LR
    A2["Read Firmware\nwith SPI Programmer"] --> B2["Save as\nfull_dump.bin"]
    B2 --> C2["Make Backup"]
    C2 --> D2["Soft-disable Only"]
    D2 --> E2["python me_cleaner.py -s -O soft_disabled.bin full_dump.bin"]
    E2 --> F2["Verify System\nStability"]
    F2 -->|"Stable"| G2["Apply More\nAggressive Cleaning"]
    G2 --> H2["python me_cleaner.py -S -O cleaned.bin full_dump.bin"]
    H2 --> I2["Flash Updated\nFirmware"]
```

Commands in sequence:
```
# First, apply only soft-disable (minimal changes)
python me_cleaner.py -s -O soft_disabled.bin full_dump.bin

# After testing, if system is stable, apply more thorough cleaning
python me_cleaner.py -S -O cleaned.bin full_dump.bin
```

Sources: [me_cleaner.py:494-499](), [me_cleaner.py:490-493]()

## Detailed Operations of me_cleaner Examples

The following table details what various command combinations accomplish:

| Command Option | Operation | Details |
|----------------|-----------|---------|
| `-S` | Soft-disable | Sets MeAltDisable bit (Gen 2) or HAP bit (Gen 3) to disable ME after hardware init |
| `-s` | Soft-disable only | Only sets the disable bit without removing modules/partitions |
| `-r` | Relocate FTPR | Moves FTPR partition to the top of the ME region for better space utilization |
| `-t` | Truncate | Removes unused space from the output file |
| `-k` | Keep modules | Don't remove the FTPR modules |
| `-w x,y,z` | Whitelist | Keep specified partitions in addition to essential ones |
| `-b x,y,z` | Blacklist | Remove only the specified partitions |
| `-d` | Modify descriptor | Remove ME/TXE R/W permissions to other flash regions |
| `-c` | Check integrity | Verify the integrity of the firmware without modifying it |

Sources: [me_cleaner.py:489-531]()

## ME Cleaning Effect on Firmware Size

```mermaid
graph TD
    subgraph "Original Firmware Sizes"
        A1["ME Gen 2 (non-AMT)\n1.5 MB"]
        A2["ME Gen 2 (AMT)\n5 MB"]
        A3["ME Gen 3 (non-AMT)\n2 MB"]
        A4["ME Gen 3 (AMT)\n7 MB"]
    end
    
    subgraph "After me_cleaner"
        B1["ME Gen 2\n~90 KB"]
        B2["ME Gen 3\n~300 KB"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B2
    A4 --> B2
```

Sources: [README.md:62-71]()

## Troubleshooting Examples

### Firmware Type Detection Issues

If me_cleaner cannot detect your firmware type:

```
# Check the firmware type and structure
python me_cleaner.py -c firmware.bin
```

This will display information about the firmware without making changes, which can help identify why it's not being recognized correctly.

Sources: [me_cleaner.py:529-531](), [me_cleaner.py:553-596]()

### Signature Verification

To ensure your modifications haven't corrupted the firmware:

```
# Check the FTPR signature after modifications
python me_cleaner.py -c modified_firmware.bin
```

The script will verify if the RSA signature of the FTPR partition is still valid after the modifications.

Sources: [me_cleaner.py:247-273](), [me_cleaner.py:953-955]()

### Recovering Space Example

For systems with limited flash space, you can extract and truncate both the descriptor and ME region:

```
# Extract and truncate both descriptor and ME region
python me_cleaner.py -t -D descriptor.bin -M me_region.bin full_firmware.bin
```

This allows recovery of unused space in the ME region, which can then be reallocated to the BIOS region if needed.

Sources: [me_cleaner.py:517-528](), [me_cleaner.py:898-944]()

## Summary of Command Patterns

```mermaid
mindmap
    root("me_cleaner.py Commands")
        Basic
            ("python me_cleaner.py -S -O output.bin input.bin")
            ("python me_cleaner.py -c input.bin")
        Space Saving
            ("python me_cleaner.py -r -t -O output.bin input.bin")
        Conservative
            ("python me_cleaner.py -s -O output.bin input.bin")
        Extraction
            ("python me_cleaner.py -D descriptor.bin input.bin")
            ("python me_cleaner.py -M me_region.bin input.bin")
        Custom
            ("python me_cleaner.py -w MFS -O output.bin input.bin")
            ("python me_cleaner.py -b PART1,PART2 -O output.bin input.bin")
```

Sources: [me_cleaner.py:475-533](), [README.md:46-51]()

---

# Page: Technical Documentation

# Technical Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [me_cleaner.py](me_cleaner.py)

</details>



This document provides in-depth technical information about Intel ME/TXE firmware structure and how me_cleaner modifies it. It covers the internal architecture of firmware images, generation-specific differences, and the technical mechanisms used for deblobbing. For installation instructions, see [Installation](#2), and for usage guidance, see [Usage Guide](#3).

## Intel ME/TXE Firmware Overview

Intel Management Engine (ME) and Trusted Execution Engine (TXE) firmware are proprietary components present in post-2006 Intel platforms. This firmware exists at a privileged level with access to system memory, network, and other critical resources. Different generations of ME/TXE firmware require different deblobbing approaches.

### Firmware Generations and Characteristics

| Generation | ME/TXE Version | Platform Era | Deblobbing Result | Final Size |
|------------|----------------|--------------|-------------------|------------|
| Gen 1 | ME ≤ 5.x.x.x | Pre-Nehalem | Complete removal possible | 0 bytes |
| Gen 2 | ME 6.x.x.x - 10.x.x.x | Nehalem to Broadwell | Partial removal, keep ROMP/BUP | ~90 KB |
| Gen 3 | ME ≥ 11.x.x.x | Skylake onwards | Partial removal, keep multiple modules | ~300 KB |
| TXE | TXE 1.x.x.x - 3.x.x.x | Various low-power platforms | Similar to Gen 2 approach | Varies |

Sources: [me_cleaner.py:30-32](), [me_cleaner.py:34-53](), [README.md:59-71]()

### Basic ME/TXE Firmware Structure

The following diagram illustrates the general structure of an Intel ME/TXE firmware:

```mermaid
graph TD
    subgraph "Full Firmware Image"
        FD["Flash Descriptor"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region"]
    end
    
    subgraph "ME/TXE Region"
        FPT["Flash Partition Table (FPT)"]
        FTPR["FTPR Partition"]
        MFS["MFS Partition"]
        OTHP["Other Partitions (EFFS, etc.)"]
    end
    
    subgraph "FTPR Partition"
        MAN["Manifest (MN2/FTPR.man)"]
        MOD["Modules"]
        ESSEN["Essential Modules"]
        NONESSEN["Non-Essential Modules"]
    end
    
    FD --> ME
    FD --> BIOS
    FD --> GBE
    ME --> FPT
    FPT --> FTPR
    FPT --> MFS
    FPT --> OTHP
    FTPR --> MAN
    FTPR --> MOD
    MOD --> ESSEN
    MOD --> NONESSEN
```

Sources: [me_cleaner.py:598-614](), [me_cleaner.py:618-632](), [me_cleaner.py:634-645]()

## ME/TXE Firmware Detection and Analysis

me_cleaner first analyzes the firmware image to determine its type and structure before applying modifications.

### Firmware Type Detection

```mermaid
flowchart TD
    Input["Input File"] --> MagicCheck{"Check Magic Numbers"}
    MagicCheck -- "$FPT at 0x0/0x10" --> MEImage["ME/TXE Image"]
    MagicCheck -- "0x5A 0xA5 0xF0 0x0F" --> FullDump["Full Firmware Dump"]
    
    FullDump --> ReadFD["Read Flash Descriptor"]
    ReadFD --> ExtractRegions["Extract Region Information"]
    ExtractRegions --> LocateME["Locate ME/TXE Region"]
    
    MEImage --> FindFPT["Find FPT Header"]
    LocateME --> FindFPT
    
    FindFPT --> LocateFTPR["Locate FTPR Partition"]
    LocateFTPR --> ReadManifest["Read FTPR Manifest"]
    ReadManifest --> GetVersion["Extract Version Information"]
    GetVersion --> DetectGen["Determine Firmware Generation"]
```

Sources: [me_cleaner.py:547-597](), [me_cleaner.py:598-680]()

### Firmware Version Identification

me_cleaner extracts and verifies firmware version and type using two main techniques:

1. **Version Extraction**: Directly reading version numbers from the FTPR manifest header
2. **Public Key Identification**: Using MD5 hashes of public keys to identify specific firmware variants

```mermaid
flowchart TD
    subgraph "Version Identification"
        Read["Read FTPR Manifest"] --> Extract["Extract Version Numbers"]
        Extract --> FormVer["Format as Major.Minor.Hotfix.Build"]
    end
    
    subgraph "Public Key Verification"
        ReadKey["Read Public Key"] --> Hash["Calculate MD5 Hash"]
        Hash --> Lookup["Lookup in Known Keys Database"]
        Lookup --> Identify["Identify ME/TXE Type and Version Range"]
    end
```

Sources: [me_cleaner.py:34-53](), [me_cleaner.py:676-697]()

## Firmware Modification Process

### Module Removal Strategy

me_cleaner's primary function is to remove non-essential modules while preserving system bootability. The strategy differs by generation:

```mermaid
flowchart TD
    subgraph "Module Removal Process"
        Parse["Parse Module Headers"] --> Identify["Identify Module Attributes"]
        Identify --> IsEssential{"Is Module Essential?"}
        IsEssential -- "Yes" --> Keep["Keep Module"]
        IsEssential -- "No" --> Remove["Remove Module (Fill with 0xFF)"]
        
        Identify --> CheckComp{"Compression Type?"}
        CheckComp -- "Uncompressed/LZMA" --> DirectRemove["Direct Removal"]
        CheckComp -- "Huffman" --> CheckChunks["Process Huffman Chunks"]
        CheckChunks --> ChunkProcess{"For Each Chunk"}
        ChunkProcess -- "Used by essential module" --> KeepChunk["Keep Chunk"]
        ChunkProcess -- "Not used by essential" --> RemoveChunk["Remove Chunk"]
    end
```

Sources: [me_cleaner.py:156-244](), [me_cleaner.py:348-390](), [me_cleaner.py:393-455]()

### Generation-Specific Cleaning Details

#### Generation 1 (ME ≤ 5.x.x.x)

For these older systems, me_cleaner completely removes the ME firmware and disables the ME region:

```mermaid
flowchart TD
    G1Start["Gen 1 Detection"] --> DisableME["Set meDisable Bit in ICHSTRP0/MCHSTRP0"]
    DisableME --> DisableRegion["Disable ME Region in Flash Descriptor"]
    DisableRegion --> WipeFirmware["Wipe ME Region (Fill with 0xFF)"]
```

Sources: [me_cleaner.py:710-732](), [me_cleaner.py:734-741]()

#### Generation 2 (ME 6.x.x.x - 10.x.x.x)

For these systems, me_cleaner keeps only the essential modules:

```mermaid
flowchart TD
    G2Start["Gen 2 Detection"] --> ReadModules["Read Module List"]
    ReadModules --> FilterModules["Keep Only ROMP and BUP Modules"]
    FilterModules --> ProcessHuffman["Process Huffman-Compressed Data"]
    ProcessHuffman --> UpdateFPT["Update FPT Entries"]
    UpdateFPT --> FixChecksum["Fix FPT Checksum"]
```

Sources: [me_cleaner.py:30](), [me_cleaner.py:348-390](), [me_cleaner.py:757-845]()

#### Generation 3 (ME ≥ 11.x.x.x)

For Skylake and newer platforms:

```mermaid
flowchart TD
    G3Start["Gen 3 Detection"] --> ReadCPD["Read CPD Header"]
    ReadCPD --> ProcessMetadata["Process Module Metadata"]
    ProcessMetadata --> FilterModules["Keep Only rbe, kernel, syslib, bup Modules"]
    FilterModules --> UpdateFPT["Update FPT Entries"]
    UpdateFPT --> FixChecksum["Fix FPT Checksum"]
```

Sources: [me_cleaner.py:31](), [me_cleaner.py:393-455](), [me_cleaner.py:757-859]()

## Implementation Details

### RegionFile Class

The `RegionFile` class is a critical safety component that ensures firmware modifications remain within proper boundaries:

```mermaid
classDiagram
    class RegionFile {
        +f: file object
        +region_start: int
        +region_end: int
        +read(n): bytes
        +readinto(b): int
        +seek(offset): int
        +write_to(offset, data): int
        +fill_range(start, end, fill): void
        +fill_all(fill): void
        +move_range(offset_from, size, offset_to, fill): void
        +save(filename, size): file
    }
    class OutOfRegionException {
        <<exception>>
    }
```

All operations in this class enforce strict boundaries to prevent accidental corruption of firmware regions outside the intended target area. If an operation would exceed the defined region, an `OutOfRegionException` is raised.

Sources: [me_cleaner.py:57-127]()

### Huffman-Compressed Data Handling

ME/TXE firmware often uses Huffman compression for modules. me_cleaner includes specialized handling for these compressed regions:

```mermaid
flowchart TD
    subgraph "Huffman Data Processing"
        FindLLUT["Locate LLUT Header"] --> ReadChunks["Read Chunk Offsets"]
        ReadChunks --> SortOffsets["Sort Non-Zero Offsets"]
        SortOffsets --> MapChunks["Map Chunks to Modules"]
        MapChunks --> ClassifyChunks["Classify Essential vs. Non-Essential"]
        ClassifyChunks --> RemoveNonEssential["Remove Non-Essential Chunks"]
    end
```

Sources: [me_cleaner.py:130-153](), [me_cleaner.py:187-239]()

### Partition Relocation

me_cleaner can optionally relocate the FTPR partition to optimize space usage:

```mermaid
flowchart TD
    subgraph "Partition Relocation"
        CalcNew["Calculate New Offset"] --> AdjustFPT["Adjust FPT Entry"]
        AdjustFPT --> HuffCheck{"Contains Huffman Data?"}
        HuffCheck -- "Yes" --> FixLLUT["Adjust LLUT Start Offset"]
        FixLLUT --> FixHuffman["Adjust Huffman Data Offset"]
        FixHuffman --> UpdateChunks["Update Chunk Offsets"]
        HuffCheck -- "No" --> SkipFix["Skip LLUT Adjustments"]
        UpdateChunks --> MoveData["Move Partition Data"]
        SkipFix --> MoveData
    end
```

Sources: [me_cleaner.py:276-345]()

## Advanced Features

### Soft-Disable Capability

ME/TXE firmware can be instructed to disable itself after hardware initialization:

| Generation | Soft-Disable Method | Location | Implementation |
|------------|---------------------|----------|----------------|
| Gen 1 | meDisable bit | ICHSTRP0/MCHSTRP0 | Direct hardware disable |
| Gen 2 | AltMeDisable bit | PCHSTRP10 | Firmware-based disable after init |
| Gen 3 | HAP bit | PCHSTRP0 | High Assurance Platform mode |

Sources: [me_cleaner.py:710-732](), [me_cleaner.py:877-886]()

### Flash Descriptor Modification

me_cleaner can modify the Intel Flash Descriptor to restrict ME/TXE access to other flash regions:

```mermaid
flowchart TD
    subgraph "Flash Descriptor Modification"
        FindFD["Locate Flash Management Base Address"] --> CheckGen{"Check Generation"}
        CheckGen -- "Gen 3" --> SetDirect["Set flmstr2 = 0x00400500"]
        CheckGen -- "Gen 1/2" --> ReadFlmstr["Read Current flmstr2"]
        ReadFlmstr --> ModifyBits["Set ME R/W Restriction Bits"]
        SetDirect --> WriteBack["Write Modified Value"]
        ModifyBits --> WriteBack
    end
```

Sources: [me_cleaner.py:888-896]()

### Image Truncation

For standalone ME/TXE images, me_cleaner can truncate unused space:

```mermaid
flowchart TD
    subgraph "Image Truncation"
        CalcMin["Calculate Minimum Size"] --> AddSpare["Add Spare Blocks"]
        AddSpare --> TruncType{"Image Type?"}
        TruncType -- "Standalone ME/TXE" --> Truncate["Truncate File"]
        TruncType -- "Full Dump" --> AdjustDesc["Adjust Regions in Descriptor"]
    end
```

Sources: [me_cleaner.py:866-876](), [me_cleaner.py:902-927]()

## Signature Verification

me_cleaner verifies the RSA signature of the FTPR partition to ensure firmware integrity:

```mermaid
flowchart TD
    subgraph "Signature Verification"
        ReadHeader["Read Partition Header"] --> ReadModulus["Read RSA Modulus"]
        ReadModulus --> ReadExponent["Read Public Exponent"]
        ReadExponent --> ReadSignature["Read Signature"]
        ReadSignature --> CalcHash["Calculate SHA-256 Hash"]
        CalcHash --> VerifySig["Verify Signature"]
        VerifySig --> IsValid{"Valid?"}
        IsValid -- "Yes" --> Continue["Continue Processing"]
        IsValid -- "No" --> Abort["Abort: Invalid Image"]
    end
```

Sources: [me_cleaner.py:247-273](), [me_cleaner.py:945-955]()

This technical documentation provides detailed insights into how me_cleaner works with different generations of Intel ME/TXE firmware. For specific usage examples, please see [Usage Examples](#3.2).

---

# Page: ME/TXE Firmware Structure

# ME/TXE Firmware Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [me_cleaner.py](me_cleaner.py)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the Intel Management Engine (ME) and Trusted Execution Engine (TXE) firmware structure. Understanding this structure is essential for working with me_cleaner, as the tool identifies and modifies specific components within these firmware images. For information about how me_cleaner performs generation-specific cleaning operations, see [Generation-Specific Cleaning](#4.2).

## Flash Storage Layout

On systems with Intel chipsets, the flash storage (SPI chip) contains multiple regions, with the ME/TXE firmware being one of them.

### Full Flash Structure

```mermaid
graph TD
    subgraph "Full SPI Flash Image"
        FD["Flash Descriptor Region"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region (if present)"]
        PDR["PDR Region (Platform Data Region, if present)"]
    end

    FD --> |"Contains pointers to"| ME
    FD --> |"Contains pointers to"| BIOS
    FD --> |"Contains pointers to"| GBE
    FD --> |"Contains pointers to"| PDR

    subgraph "Flash Descriptor Components"
        FLMAP["FLMAP (Flash Map)"]
        FRBA["FRBA (Flash Region Base Address)"]
        FMBA["FMBA (Flash Master Base Address)"]
        FPSBA["FPSBA (Flash Platform Support Base Address)"]
    end
```

Sources: [me_cleaner.py:554-596](), [me_cleaner.py:467-469]()

The Flash Descriptor Region contains critical information about the layout of the entire flash chip, including:

- Flash Map (FLMAP): Points to other structures in the descriptor
- Flash Region Base Address (FRBA): Contains the start and end addresses of each region
- Flash Master Base Address (FMBA): Contains access permissions for different agents
- Flash Platform Support Base Address (FPSBA): Contains platform-specific settings

### Region Address Format

The ME/TXE firmware image can exist either as a standalone file or as part of a full SPI flash dump. In the me_cleaner code, it handles both cases:

| Format | Detection Signature | Processing |
| ------ | ------------------- | ---------- |
| ME/TXE image | `$FPT` magic at offset 0x0 or 0x10 | Direct processing |
| Full SPI dump | `0x5AA5F00F` signature | Locates ME region using Flash Descriptor |

Sources: [me_cleaner.py:549-596]()

## ME/TXE Region Internal Structure

The ME/TXE region itself contains a hierarchical structure of components.

```mermaid
graph TD
    subgraph "ME/TXE Region"
        FPT["FPT Header ('$FPT')"]
        FPT -->|"Points to"| PARTITIONS["Partition Table"]
        PARTITIONS -->|"Contains"| FTPR["FTPR Partition"]
        PARTITIONS -->|"Contains"| MFS["MFS Partition (Management File System)"]
        PARTITIONS -->|"Contains"| CODE["CODE Partition (Gen 1 only)"]
        PARTITIONS -->|"May contain"| OTHER["Other Partitions (WCOD, LOCL, etc.)"]
    end

    subgraph "Partition Structure"
        PART_HEADER["Partition Header"]
        PART_DATA["Partition Data"]
    end

    FTPR -->|"Contains"| FTPR_HEADER["Partition Header"]
    FTPR -->|"Contains"| FTPR_DATA["FTPR Data"]

    FTPR_DATA -->|"Contains"| MODULES["Modules"]
    
    MODULES -->|"May contain"| MOD_ROMP["ROMP Module (Gen 2)"]
    MODULES -->|"May contain"| MOD_BUP["BUP Module (Gen 2)"]
    MODULES -->|"May contain"| MOD_KERNEL["Kernel Module (Gen 3)"]
    MODULES -->|"May contain"| MOD_SYSLIB["Syslib Module (Gen 3)"]
    MODULES -->|"May contain"| MOD_RBE["RBE Module (Gen 3)"]
    MODULES -->|"May contain many others"| MOD_OTHER["Other Modules"]
```

Sources: [me_cleaner.py:619-644](), [me_cleaner.py:30-32]()

### Firmware Partition Table (FPT)

The FPT is the primary index of the ME/TXE firmware, located at the beginning of the ME/TXE region (either at offset 0x0 or 0x10). It contains:

- Header with signature `$FPT`
- Entry count (number of partitions)
- Checksum
- Partition entries (each 32 bytes)

Each partition entry contains:
- Name (4 bytes)
- Owner (4 bytes)
- Offset (relative to ME/TXE region start)
- Size
- Flags

Sources: [me_cleaner.py:619-626]()

### FTPR Partition

The FTPR (Firmware Trusted Platform Root) partition is the most critical partition, containing essential modules required for system operation.

```mermaid
graph TD
    subgraph "FTPR Partition Structure"
        FH["Header"]
        FM["Manifest"]
        MODTAB["Module Table"]
        MODDATA["Module Data"]
    end
    
    FH -->|"For Gen 3"| CPD["Common Platform Definition ('$CPD')"]
    FH -->|"For Gen 1/2"| MN2["Manifest Header ('$MN2'/'$MAN')"]
    
    MN2 -->|"Contains"| SIG["RSA Signature"]
    MN2 -->|"Contains"| PUBKEY["Public Key"]
    MN2 -->|"Contains"| VER["Version Information"]
    
    MODTAB -->|"Points to"| MOD1["Module 1"]
    MODTAB -->|"Points to"| MOD2["Module 2"]
    MODTAB -->|"Points to"| MODN["Module N"]
    
    subgraph "Module Structure"
        MODHDR["Module Header ('$MME')"]
        MODCOMP["Compressed/Uncompressed Data"]
    end
```

Sources: [me_cleaner.py:629-673](), [me_cleaner.py:454-464]()

## Module Organization

Modules within the FTPR partition have different structures based on the generation:

### Generation 2 Modules (ME 6-10)

In Generation 2, modules begin with a `$MME` signature and can have different compression types:

| Compression Type | Value | Description |
|-----------------|-------|-------------|
| Uncompressed | 0x00 | Raw data |
| Huffman | 0x01 | Uses LLUT (Lookup Table) for decompression |
| LZMA | 0x02 | Uses LZMA compression |

Sources: [me_cleaner.py:164-169](), [me_cleaner.py:348-390]()

### Generation 3 Modules (ME 11+)

In Generation 3, the module structure changed significantly:

- Modules are referenced in a module table
- Each module has:
  - Name (12 bytes)
  - Offset block (contains offset and compression type)
  - Size information
  - Module-specific data

Sources: [me_cleaner.py:393-455]()

## Huffman Compression Structure

For Huffman-compressed modules (common in Generation 2), there's a complex structure:

```mermaid
graph TD
    subgraph "Huffman Compression Structure"
        LLUT["LLUT Header ('LLUT')"]
        LLUT -->|"Contains"| CHUNKS["Chunk Offset Table"]
        LLUT -->|"References"| HUFF["Huffman Stream"]
        
        CHUNKS -->|"Points to"| CHUNK1["Chunk 1"]
        CHUNKS -->|"Points to"| CHUNK2["Chunk 2"]
        CHUNKS -->|"Points to"| CHUNKN["Chunk N"]
    end
```

The LLUT (Lookup Table) contains:
- Chunk count
- Base address
- SPI base
- Chunk size
- Offsets to compressed data chunks

Sources: [me_cleaner.py:130-153](), [me_cleaner.py:185-199]()

## Manifest Structure

The manifest in FTPR contains critical security and version information:

```mermaid
graph TD
    subgraph "Manifest Structure"
        MANHDR["Manifest Header"]
        MANHDR -->|"Contains"| PUBKEY["Public Key"]
        MANHDR -->|"Contains"| SIG["RSA Signature"]
        MANHDR -->|"Contains"| MODULUS["RSA Modulus"]
        MANHDR -->|"Contains"| EXPONENT["Public Exponent"]
    end
    
    MANHDR -->|"Contains"| VER["Version (4 fields)"]
```

The manifest includes version information that can be used to identify the ME/TXE generation:

| Generation | ME/TXE Version | Platform Era |
|------------|----------------|--------------|
| Gen 1 | ME ≤ 5 | Pre-Nehalem |
| Gen 2 | ME 6-10 | Nehalem to Broadwell |
| Gen 3 | ME ≥ 11 | Skylake onwards |
| Gen 2 (TXE) | TXE 1.x, 2.x | Bay Trail, Braswell, Cherry Trail |
| Gen 3 (TXE) | TXE 3.x+ | Apollo Lake onwards |

Sources: [me_cleaner.py:676-684](), [me_cleaner.py:34-53](), [me_cleaner.py:247-264]()

## Mapping to me_cleaner Implementation

The me_cleaner tool parses and modifies these structures in a specific order:

```mermaid
flowchart TD
    START["Start me_cleaner"]
    --> DETECT["Detect Image Type"]
    
    DETECT -->|"ME/TXE Image"| PARSE_FPT["Parse FPT Header"]
    DETECT -->|"Full SPI Dump"| FIND_DESC["Parse Flash Descriptor"]
    
    FIND_DESC --> FIND_ME["Locate ME/TXE Region"]
    FIND_ME --> PARSE_FPT
    
    PARSE_FPT --> FIND_FTPR["Locate FTPR Partition"]
    FIND_FTPR --> CHECK_MN2["Verify Manifest"]
    CHECK_MN2 --> GET_VER["Extract Version Info"]
    
    GET_VER --> DECIDE{"Determine Generation"}
    
    DECIDE -->|"Gen 1"| REMOVE_ALL["Remove Entire Firmware"]
    DECIDE -->|"Gen 2"| FIND_MOD2["Process Gen 2 Modules"]
    DECIDE -->|"Gen 3"| FIND_MOD3["Process Gen 3 Modules"]
    
    FIND_MOD2 --> REMOVE_MOD2["Remove Non-essential Modules"]
    FIND_MOD3 --> REMOVE_MOD3["Remove Non-essential Modules"]
    
    REMOVE_MOD2 --> OPTIONAL["Optional Operations"]
    REMOVE_MOD3 --> OPTIONAL
    
    OPTIONAL --> RELOCATE["Relocate FTPR (if requested)"]
    OPTIONAL --> TRUNCATE["Truncate Image (if requested)"]
    OPTIONAL --> SOFT_DIS["Set Disable Bit (if requested)"]
```

Sources: [me_cleaner.py:475-537](), [me_cleaner.py:554-612](), [me_cleaner.py:619-697](), [me_cleaner.py:757-869]()

## Region File Implementation

The me_cleaner tool uses the `RegionFile` class to safely access and modify specific regions of the firmware:

```mermaid
classDiagram
    class RegionFile {
        +f: file object
        +region_start: int
        +region_end: int
        +read(n)
        +readinto(b)
        +seek(offset)
        +write_to(offset, data)
        +fill_range(start, end, fill)
        +fill_all(fill)
        +move_range(offset_from, size, offset_to, fill)
        +save(filename, size)
    }
```

This class prevents operations from accidentally affecting data outside the intended region, providing a safety mechanism when modifying the firmware.

Sources: [me_cleaner.py:57-127]()

## Key Firmware Signatures and Identifiers

me_cleaner identifies different firmware components through specific signatures:

| Component | Signature | Location |
|-----------|-----------|----------|
| Flash Descriptor | `0x5AA5F00F` | Start of image or offset 0x10 |
| FPT Header | `$FPT` | Start of ME/TXE region or offset 0x10 |
| FTPR Manifest | `$MN2` (Gen 2/3) or `$MAN` (Gen 1) | Start of FTPR partition + manifest offset |
| Module Headers | `$MME` | Within FTPR data section |
| CPD Header | `$CPD` | Start of partition in Gen 3 |
| LLUT Header | `LLUT` | Within Huffman-compressed modules |

Sources: [me_cleaner.py:549-555](), [me_cleaner.py:599-612](), [me_cleaner.py:647-672]()

## Critical Firmware Modules

Different generations require different essential modules to be preserved:

| Generation | Critical Modules | Approximate Size After Cleaning |
|------------|------------------|--------------------------------|
| Gen 1 (ME ≤ 5) | None (can be removed completely) | 0 KB |
| Gen 2 (ME 6-10) | ROMP, BUP | ~90 KB |
| Gen 3 (ME ≥ 11) | rbe, kernel, syslib, bup | ~300 KB |

These critical modules must be preserved for the system to boot properly, which is why me_cleaner specifically exempts them from removal.

Sources: [me_cleaner.py:30-32](), [README.md:59-72]()

---

# Page: Generation-Specific Cleaning

# Generation-Specific Cleaning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [me_cleaner.py](me_cleaner.py)

</details>



## Purpose and Scope

This document details how `me_cleaner` handles different generations of Intel ME/TXE firmware, explaining the specific approaches used for each generation. The cleaning strategy varies significantly between generations due to fundamental differences in firmware architecture, boot requirements, and security mechanisms implemented by Intel over time. For information about the general structure of ME/TXE firmware, see [ME/TXE Firmware Structure](#4.1).

## Overview of ME/TXE Generations

Intel Management Engine has evolved through several distinct generations, each requiring different cleaning approaches.

```mermaid
flowchart LR
    subgraph "ME/TXE Generations"
        GEN1["Generation 1
        ME ≤ 5
        Pre-Nehalem
        2006-2008"]
        
        GEN2["Generation 2
        ME 6-10
        Nehalem to Broadwell
        2008-2015"]
        
        GEN3["Generation 3
        ME ≥ 11
        Skylake onwards
        2015-present"]
        
        TXE["TXE Variants
        TXE 1.x-3.x
        Low-power platforms"]
    end
    
    GEN1 --> GEN2 --> GEN3
    GEN2 -.-> TXE
```

Sources: [me_cleaner.py:34-53](), [README.md:38-44]()

## Generation Detection

Before applying generation-specific cleaning, `me_cleaner` must identify which generation a firmware image belongs to. The tool uses multiple methods to determine the firmware generation.

```mermaid
flowchart TD
    START["Start Detection"] --> CHECK_GEN1["Check magic numbers"]
    CHECK_GEN1 -->|"Magic: 0x5a 0xa5 0xf0 0x0f"| GEN1["Set gen = 1"]
    CHECK_GEN1 -->|"Otherwise"| CHECK_PARTITION
    
    CHECK_PARTITION["Check FTPR partition name"] --> |"Name = CODE"| CONFIRM_GEN1["Confirm gen = 1"]
    CHECK_PARTITION -->|"Name = FTPR"| CHECK_CPD
    
    CHECK_CPD["Check for $CPD signature"] -->|"Found"| GEN3["Set gen = 3"]
    CHECK_CPD -->|"Not found"| GEN2["Set gen = 2 (default)"]
    
    PUBKEY["Verify with pubkey_md5 table"] -.-> VERSIONS["Match version range:
    - ME ≤ 5: Gen 1
    - ME 6-10: Gen 2
    - ME ≥ 11: Gen 3
    - TXE variants"]
```

Sources: [me_cleaner.py:546-674](), [me_cleaner.py:34-53]()

## Generation 1 Cleaning (ME ≤ 5, Pre-Nehalem)

For Generation 1 systems (pre-Nehalem platforms with ME version 5 or older), `me_cleaner` can completely remove and disable the ME firmware.

### Cleaning Process

1. Set the `meDisable` bit in both `ICHSTRP0` and `MCHSTRP0` registers in the flash descriptor
2. Wipe the entire ME region by filling it with `0xFF`
3. Disable the ME region entirely by modifying the flash descriptor

```mermaid
flowchart TD
    subgraph "Generation 1 Cleaning"
        A["Check gen == 1"] -->|"Yes"| B["Set meDisable bit in ICHSTRP0/MCHSTRP0"]
        B --> C["Disable ME region in flash descriptor"]
        C --> D["Wipe entire ME region with 0xFF"]
    end
```

Sources: [me_cleaner.py:734-741](), [README.md:59-60]()

### Results and Consequences

The complete removal is possible because in these early platforms, Intel had not yet implemented the 30-minute shutdown mechanism when ME is missing. The system will operate normally without any ME functionality.

## Generation 2 Cleaning (ME 6-10, Nehalem to Broadwell)

For Generation 2 (ME versions 6-10, Nehalem to Broadwell platforms), `me_cleaner` cannot completely remove the firmware due to the 30-minute shutdown mechanism, but it can remove most modules.

### Essential Modules

Two modules must be preserved for proper system operation:

```
unremovable_modules = ("ROMP", "BUP")
```

Sources: [me_cleaner.py:30](), [README.md:62-65]()

### Cleaning Process

1. Parse the firmware and identify all modules
2. Remove all modules except `ROMP` and `BUP`
3. Handle Huffman-compressed modules differently via LLUT (Look-Up Table)
4. Optionally relocate the FTPR partition to save space

```mermaid
flowchart TD
    subgraph "Generation 2 Cleaning"
        A["Parse FTPR partition"] --> B["Identify modules"]
        B --> C["For each module"]
        C --> D{Is module ROMP or BUP?}
        D -->|"Yes"| E["Keep module"]
        D -->|"No"| F["Remove module (fill with 0xFF)"]
        C --> C
        E --> G["Optional: Relocate FTPR"]
        F --> G
    end
```

Sources: [me_cleaner.py:348-390](), [me_cleaner.py:156-244]()

### Special Case: ME 6 Ignition

ME 6 Ignition is a special variant found on some platforms. When detected, `me_cleaner` uses a more aggressive approach:

```mermaid
flowchart TD
    subgraph "ME 6 Ignition Handling"
        A["Check ME version == 6"] --> B["Look for $SKU signature"]
        B --> C{Is ME 6 Ignition?}
        C -->|"Yes"| D["Wipe entire ME region"]
        C -->|"No"| E["Standard Gen 2 cleaning"]
    end
```

Sources: [me_cleaner.py:744-755]()

### Results and Size Reduction

After cleaning, the firmware size is reduced from 1.5 MB (non-AMT firmware) or 5 MB (AMT firmware) to approximately 90 KB, containing only the minimum required for system boot.

## Generation 3 Cleaning (ME 11+, Skylake onwards)

Generation 3 (ME version 11 and higher, Skylake onwards) introduced significant changes to the ME subsystem and firmware structure, requiring a modified approach.

### Essential Modules

Four modules must be preserved for proper system operation:

```
unremovable_modules_gen3 = ("rbe", "kernel", "syslib", "bup")
```

Sources: [me_cleaner.py:31](), [README.md:67-71]()

### Cleaning Process

1. Parse the CPD (Code Partition Directory) structure
2. Identify all modules through their manifest files (*.man)
3. Preserve essential modules and module metadata
4. Remove all other modules

```mermaid
flowchart TD
    subgraph "Generation 3 Cleaning"
        A["Parse CPD structure"] --> B["Read FTPR.man manifest"]
        B --> C["For each module"]
        C --> D{Is module essential?}
        D -->|"Yes (rbe, kernel, syslib, bup)"| E["Keep module"]
        D -->|"No"| F["Remove module (fill with 0xFF)"]
        C --> G{Is it metadata (.man/.met)?}
        G -->|"Yes"| E
        G -->|"No"| D
        C --> C
    end
```

Sources: [me_cleaner.py:393-455]()

### Results and Size Reduction

After cleaning, the firmware size is reduced from 2 MB (non-AMT firmware) or 7 MB (AMT firmware) to approximately 300 KB, containing only the minimum required for system boot.

## Generation-Specific Soft-Disable Methods

In addition to removing modules, `me_cleaner` can set platform-specific bits to request the ME to disable itself after hardware initialization (soft-disable).

```mermaid
flowchart LR
    subgraph "Soft-Disable Methods"
        direction TB
        GEN1["Generation 1
        meDisable bit in
        ICHSTRP0/MCHSTRP0"]
        
        GEN2["Generation 2
        AltMeDisable bit in
        PCHSTRP10"]
        
        GEN3["Generation 3
        HAP bit in
        PCHSTRP0"]
    end
```

Sources: [me_cleaner.py:707-731](), [me_cleaner.py:877-886]()

### Implementation Details

- Generation 1: Set the `meDisable` bit in both `ICHSTRP0` and `MCHSTRP0`
- Generation 2: Set the `AltMeDisable` bit (bit 7) in `PCHSTRP10`
- Generation 3: Set the HAP (High Assurance Platform) bit (bit 16) in `PCHSTRP0`

These soft-disable methods can be used with the `-S` or `-s` options, with the latter performing only the soft-disable without module removal.

## Generation-Specific Results Table

| Generation | ME Versions | Platforms | Essential Modules | Final Size | Completely Removable? |
|------------|------------|-----------|-------------------|------------|----------------------|
| Gen 1      | ≤ 5        | Pre-Nehalem | None (complete removal) | 0 KB | Yes |
| Gen 2      | 6-10       | Nehalem to Broadwell | ROMP, BUP | ~90 KB | No |
| Gen 3      | ≥ 11       | Skylake onwards | rbe, kernel, syslib, bup | ~300 KB | No |
| TXE 2.x    | 2.x        | Braswell/Cherry Trail | Similar to Gen 2 | ~90 KB | No |

Sources: [README.md:59-71](), [me_cleaner.py:30-31]()

## Generation Detection by Public Key

`me_cleaner` includes a comprehensive table of public key MD5 hashes to help identify specific ME/TXE versions and generations:

```mermaid
flowchart TD
    subgraph "Public Key Based Detection"
        READ["Read public key from firmware"] --> HASH["Calculate MD5 hash"]
        HASH --> LOOKUP["Look up in pubkeys_md5 table"]
        LOOKUP --> MATCH{Match found?}
        MATCH -->|"Yes"| IDENTIFY["Identify ME/TXE variant and version range"]
        MATCH -->|"No"| FALLBACK["Use version number as fallback"]
    end
```

Sources: [me_cleaner.py:34-53](), [me_cleaner.py:676-697]()

The module then uses this information along with other structural clues to determine the exact generation and apply the appropriate cleaning strategy.

---

# Page: Supported Platforms

# Supported Platforms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [man/me_cleaner.1](man/me_cleaner.1)
- [man/me_cleaner.md](man/me_cleaner.md)

</details>



## Purpose and Scope

This document details the specific Intel platforms and ME/TXE firmware versions that are supported by me_cleaner. It provides information about which generations of Intel ME (Management Engine) and TXE (Trusted Execution Engine) firmware can be modified using the tool, along with platform-specific considerations. For technical details about the ME/TXE firmware structure and how me_cleaner modifies it, see [ME/TXE Firmware Structure](#4.1) and [Generation-Specific Cleaning](#4.2).

Sources: [README.md:38-43](), [man/me_cleaner.1:99-135]()

## ME/TXE Generations Overview

me_cleaner supports three distinct generations of Intel ME firmware and the related TXE firmware for low-power platforms. Each generation has different characteristics and requires specific handling methods.

```mermaid
graph LR
    subgraph "Intel ME/TXE Generations"
        direction LR
        G1["Generation 1
        ME 1.x-5.x
        Pre-Nehalem
        "]

        G2["Generation 2
        ME 6.x-10.x
        Nehalem to Broadwell
        "]

        G3["Generation 3
        ME 11.x+
        Skylake onwards
        "]

        TXE["Intel TXE
        TXE 2.x
        Braswell/Cherry Trail
        "]
    end

    G1 --"Evolution"--> G2
    G2 --"Evolution"--> G3
    G2 --"Low-power variant"--> TXE
```

**Diagram: Intel ME/TXE Generation Timeline**

Sources: [README.md:58-71](), [man/me_cleaner.1:100-133]()

## Detailed Platform Support

### Generation 1: Pre-Nehalem (ME versions 1.x-5.x)

For these earliest ME versions, me_cleaner can completely remove the ME firmware and disable it entirely. This is the most effective cleaning as it results in a system with no ME code running at all.

```mermaid
graph TD
    subgraph "Generation 1 ME (1.x-5.x)"
        Pre["Pre-Nehalem CPUs"]
        ME1["ME versions 1.x-5.x"]
        Clean["Cleaning result:
        ME completely removed"]
    end

    Pre --> ME1
    ME1 --> Clean
```

**Diagram: Generation 1 Platforms and Cleaning**

Sources: [README.md:25-27](), [README.md:58-60](), [man/me_cleaner.1:30-31]()

### Generation 2: Nehalem to Broadwell (ME versions 6.x-10.x)

This generation spans multiple CPU architectures from Nehalem to Broadwell. For these platforms, me_cleaner reduces the firmware size significantly but cannot completely remove it due to the 30-minute shutdown mechanism implemented by Intel.

| PCH | CPU | ME Version | SKU |
|-----|-----|------------|-----|
| Ibex Peak | Nehalem/Westmere | 6.0 | Ignition |
| Ibex Peak | Nehalem/Westmere | 6.x | 1.5/5 MB |
| Cougar Point | Sandy Bridge | 7.x | 1.5/5 MB |
| Panther Point | Ivy Bridge | 8.x | 1.5/5 MB |
| Lynx/Wildcat Point | Haswell/Broadwell | 9.x | 1.5/5 MB |
| Wildcat Point LP | Broadwell Mobile | 10.0 | 1.5/5 MB |

For Generation 2, me_cleaner reduces the firmware size from 1.5 MB (non-AMT) or 5 MB (AMT) to approximately 90 KB by keeping only the essential ROMP and BUP modules.

```mermaid
graph TD
    subgraph "Generation 2 ME (6.x-10.x)"
        CPU["Nehalem to Broadwell CPUs"]
        PCH["Platform Controller Hubs:
        Ibex Peak
        Cougar Point
        Panther Point
        Lynx/Wildcat Point"]
        ME["ME versions 6.x-10.x"]
        
        subgraph "Essential Modules Retained"
            ROMP["ROMP module"]
            BUP["BUP module"]
        end
        
        Result["Cleaning result:
        Size reduced from 1.5/5 MB to ~90 KB"]
    end
    
    CPU --- PCH
    PCH --> ME
    ME --> ROMP
    ME --> BUP
    ROMP --> Result
    BUP --> Result
```

**Diagram: Generation 2 Platforms and Cleaning Strategy**

Sources: [README.md:62-65](), [man/me_cleaner.1:117-124]()

### Generation 3: Skylake Onwards (ME versions 11.x+)

Starting with Skylake, Intel significantly changed the ME subsystem structure. For these platforms, me_cleaner must keep four fundamental modules.

| PCH | CPU | ME Version | SKU |
|-----|-----|------------|-----|
| Sunrise Point | Skylake/Kabylake | 11.x | CON/COR |
| Union Point | Kabylake | 11.x | CON/COR |
| Cannon Point | Coffee Lake | 11.x+ | CON/COR |

For Generation 3, me_cleaner reduces the firmware size from 2 MB (CON - Consumer) or 7 MB (COR - Corporate) to approximately 300 KB by keeping only the essential rbe, kernel, syslib, and bup modules.

```mermaid
graph TD
    subgraph "Generation 3 ME (11.x+)"
        CPU["Skylake, Kabylake, 
        Coffee Lake and newer"]
        PCH["Platform Controller Hubs:
        Sunrise Point
        Union Point
        Cannon Point and newer"]
        ME["ME versions 11.x+"]
        
        subgraph "Essential Modules Retained"
            rbe["rbe module"]
            kernel["kernel module"]
            syslib["syslib module"]
            bup["bup module"]
        end
        
        Result["Cleaning result:
        Size reduced from 2/7 MB to ~300 KB"]
    end
    
    CPU --- PCH
    PCH --> ME
    ME --> rbe
    ME --> kernel
    ME --> syslib
    ME --> bup
    rbe --> Result
    kernel --> Result
    syslib --> Result
    bup --> Result
```

**Diagram: Generation 3 Platforms and Cleaning Strategy**

Sources: [README.md:67-71](), [man/me_cleaner.1:125-126]()

### TXE Platforms (Braswell/Cherry Trail)

Intel TXE is the variant of ME used in lower-power platforms. me_cleaner supports TXE 2.x found in Braswell and Cherry Trail SoCs.

| SoC | TXE Version | SKU |
|-----|-------------|-----|
| Braswell/Cherry Trail | 2.x | 1.375 MB |

The cleaning strategy for TXE is similar to ME Generation 2.

```mermaid
graph TD
    subgraph "Intel TXE"
        SoC["Braswell/Cherry Trail SoCs"]
        TXE["TXE version 2.x"]
        Clean["Cleaning strategy:
        Similar to ME Generation 2"]
    end
    
    SoC --> TXE
    TXE --> Clean
```

**Diagram: TXE Platforms Support**

Sources: [man/me_cleaner.1:130-133]()

## SKU Variations

Intel ME/TXE firmware comes in different variants or SKUs (Stock Keeping Units) with varying features and sizes:

```mermaid
graph TD
    subgraph "ME/TXE SKU Variations"
        ME["Intel ME Firmware"]
        ME --> Gen1["Gen 1: Pre-Nehalem
        ME 1.x-5.x"]
        ME --> Gen2["Gen 2: Nehalem-Broadwell
        ME 6.x-10.x"]
        ME --> Gen3["Gen 3: Skylake onwards
        ME 11.x+"]
        
        Gen2 --> SKU1["Small SKU:
        ~1.5 MB (non-AMT)"]
        Gen2 --> SKU2["Large SKU:
        ~5 MB (AMT enabled)"]
        
        Gen3 --> SKU3["CON SKU:
        ~2 MB (Consumer)"]
        Gen3 --> SKU4["COR SKU:
        ~7 MB (Corporate/AMT)"]
        
        TXE["Intel TXE Firmware"]
        TXE --> TXESKU["TXE 2.x:
        ~1.375 MB"]
    end
```

**Diagram: ME/TXE SKU Variations by Generation**

Sources: [README.md:62-71](), [man/me_cleaner.1:115-133]()

## Platform-Specific Considerations

When applying me_cleaner to different platforms, there are some important considerations:

1. **Complete Removal (Generation 1)**: Only possible for pre-Nehalem platforms with ME versions 1.x-5.x.

2. **30-minute Shutdown Mechanism (Generations 2 & 3)**: Starting from Nehalem, Intel implemented a mechanism that forcefully shuts down the system after 30 minutes if the ME firmware is not properly functioning. This is why me_cleaner preserves essential modules rather than removing the firmware entirely.

3. **Soft-disable Option**: The `-S` option sets special bits (MeAltDisable for older platforms or HAP bit for newer ones) that instruct ME to disable itself after hardware initialization, which complements the module removal approach.

4. **Boot Compatibility**: On some boards, the OEM firmware may fail to boot without a valid ME firmware. This varies by motherboard manufacturer and BIOS implementation.

5. **Feature Loss**: All features provided by Intel ME/TXE (such as Intel AMT, Intel Boot Guard, Intel PAVP) will be non-functional after applying me_cleaner.

Sources: [README.md:29-36](), [README.md:73-78](), [man/me_cleaner.1:66-69]()

## Testing Status and Compatibility

me_cleaner has been tested successfully on numerous platforms across all supported generations. However, compatibility can vary by specific motherboard model and firmware implementation.

```mermaid
graph LR
    subgraph "Compatibility Status"
        Tested["Tested Platforms
        (See tables above)"]
        
        Tested --> Success["Fully Functional:
        Works without issues"]
        
        Tested --> Minor["Minor Issues:
        Longer boot times
        Warning messages"]
        
        Tested --> Fail["Boot Failure:
        Some OEM firmware
        requires valid ME"]
    end
```

**Diagram: Observed Compatibility Outcomes**

Sources: [README.md:40-43](), [README.md:73-75]()

## Platform Support Verification

Before attempting to modify your firmware, you can verify if your platform is supported by using the `-c` (check) option:

```
me_cleaner.py -c dumped_firmware.bin
```

This will analyze the firmware image and report its structure and version without making any modifications, allowing you to determine if your platform is compatible with me_cleaner.

Sources: [man/me_cleaner.1:97-98](), [man/me_cleaner.1:138-140]()

---

# Page: Internal Architecture

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [me_cleaner.py](me_cleaner.py)

</details>



This document provides a detailed explanation of the internal architecture of me_cleaner, focusing on the core components, data structures, and processing flows that enable the firmware modification functionality. For information about how to use me_cleaner, see [Usage Guide](#3), and for details about the ME/TXE firmware structure, see [ME/TXE Firmware Structure](#4.1).

## Core Components

At its foundation, me_cleaner consists of a single Python script ([me_cleaner.py]()), which implements all the functionality needed to identify, analyze, and modify Intel ME/TXE firmware images. The script is structured around several key components that work together to process firmware images safely and effectively.

### RegionFile Class

The `RegionFile` class serves as a fundamental safety mechanism in me_cleaner, providing controlled access to specific regions of firmware images while preventing operations from affecting areas outside their intended bounds.

```mermaid
classDiagram
    class RegionFile {
        +f: file object
        +region_start: int
        +region_end: int
        +read(n)
        +readinto(b)
        +seek(offset)
        +write_to(offset, data)
        +fill_range(start, end, fill)
        +fill_all(fill)
        +move_range(offset_from, size, offset_to, fill)
        +save(filename, size)
    }
    note for RegionFile "Provides safe access to\nfirmware regions with bounds checking"
```

The `RegionFile` class encapsulates a file object and maintains the start and end boundaries of a specific region. All its methods incorporate bounds checking to ensure operations remain within the defined region:

- `read` and `readinto`: Read data from the region, checking boundaries
- `seek`: Move to a position within the region
- `write_to`: Write data at a specific offset within the region
- `fill_range`: Fill a range with a specified byte pattern
- `fill_all`: Fill the entire region with a specified byte pattern
- `move_range`: Move data from one location to another within the region
- `save`: Save a portion of the region to a new file

If any operation would extend beyond the region boundaries, an `OutOfRegionException` is raised, preventing unintended modifications to other parts of the firmware.

Sources: [me_cleaner.py:57-127]()

### Processing Workflow

The overall processing workflow in me_cleaner follows a sequential pattern of detection, analysis, and targeted modification.

```mermaid
flowchart TD
    A["Input Processing"] --> B["Firmware Type Detection"]
    B --> C["Region Identification"]
    C --> D["Partition Parsing"]
    D --> E["Module Analysis"]
    E --> F["Modification Operations"]
    
    F --> G1["Module Removal"]
    F --> G2["Partition Relocation"]
    F --> G3["Flash Descriptor Modification"]
    F --> G4["Setting Disable Bits"]
    F --> G5["Image Truncation"]
    
    subgraph "Generation-specific Handling"
        E --> E1["Gen 1: Complete Removal"]
        E --> E2["Gen 2: Keep ROMP/BUP"]
        E --> E3["Gen 3: Keep rbe/kernel/syslib/bup"]
    end
```

Sources: [me_cleaner.py:475-957]()

## Firmware Image Detection and Parsing

The first phase of me_cleaner's operation is detecting the firmware type and locating the relevant regions and structures within it.

### Firmware Type Detection

me_cleaner handles two primary types of firmware images:

1. **ME/TXE image only**: Contains just the ME/TXE firmware region
2. **Full firmware dump**: Contains the entire flash content with multiple regions

The detection logic examines the file's magic bytes to determine its type:

```mermaid
flowchart TD
    A["Read Magic Bytes"] --> B{"Magic == '$FPT'?"}
    B -->|"Yes"| C["ME/TXE Image"]
    B -->|"No"| D{"Magic == '0x5aa5f00f'?"}
    D -->|"Yes"| E["Full Firmware Dump"]
    D -->|"No"| F["Unknown Image"]
    
    C --> G["Create RegionFile\nfor entire image"]
    E --> H["Parse Flash Descriptor"]
    H --> I["Extract ME/TXE Region"]
    I --> J["Create RegionFile\nfor ME/TXE Region"]
```

Sources: [me_cleaner.py:547-596]()

### Flash Descriptor and Region Handling

For full firmware dumps, me_cleaner parses the Flash Descriptor to identify various regions, particularly the ME/TXE region:

```mermaid
flowchart TD
    A["Parse FLMAP"] --> B["Locate FRBA\n(Flash Region Base Address)"]
    B --> C["Read Flash Region Registers"]
    C --> D["Calculate Region Boundaries"]
    D --> E["Extract ME/TXE Region"]
    E --> F["Create RegionFile for ME/TXE"]
    
    subgraph "Region Calculations"
        G["flreg_to_start_end()"] --> H["Convert register value\nto start/end addresses"]
        I["start_end_to_flreg()"] --> J["Convert start/end addresses\nto register value"]
    end
```

Sources: [me_cleaner.py:467-472](), [me_cleaner.py:568-586]()

## Partition and Module Processing

After identifying the ME/TXE region, me_cleaner analyzes its internal structure, which consists of partitions and modules.

### Partition Table Parsing

The ME/TXE region starts with a Firmware Partition Table (FPT) that lists all partitions:

```mermaid
flowchart TD
    A["Locate FPT Header"] --> B["Read Entry Count"]
    B --> C["Parse Partition Entries"]
    C --> D["Identify FTPR Partition"]
    D --> E["Extract FTPR Offset and Length"]
    E --> F["Check FTPR Signature"]
```

Sources: [me_cleaner.py:618-645](), [me_cleaner.py:267-273]()

### Module Handling

The FTPR (Firmware Trusted Platform Root) partition contains modules that may need to be removed or preserved. me_cleaner implements different module handling strategies based on the ME/TXE generation:

```mermaid
flowchart TD
    A["Identify ME/TXE Generation"] --> B{"Which Generation?"}
    
    B -->|"Gen 1"| C["Remove Entire Firmware"]
    
    B -->|"Gen 2"| D["Parse Module Headers"]
    D --> E["Identify Required Modules\n(ROMP, BUP)"]
    E --> F["Remove Other Modules"]
    
    B -->|"Gen 3"| G["Parse Module List"]
    G --> H["Identify Required Modules\n(rbe, kernel, syslib, bup)"]
    H --> I["Remove Other Modules"]
```

The module removal process is handled by two key functions:
- `check_and_remove_modules()`: For generations 1 and 2
- `check_and_remove_modules_gen3()`: For generation 3

Sources: [me_cleaner.py:348-390](), [me_cleaner.py:393-455](), [me_cleaner.py:156-244]()

### Compressed Module Handling

A significant complexity in module removal is dealing with Huffman-compressed modules, which are stored in a non-contiguous manner:

```mermaid
flowchart TD
    A["Identify Compression Type"] --> B{"Is Huffman Compressed?"}
    
    B -->|"No"| C["Simple Fill with 0xFF"]
    
    B -->|"Yes"| D["Parse LLUT (Logical Layout Unit Table)"]
    D --> E["Extract Chunk Offsets"]
    E --> F["Identify Unremovable Chunks"]
    F --> G["Fill Removable Chunks with 0xFF"]
```

For Huffman-compressed modules, me_cleaner:
1. Locates the LLUT (Logical Layout Unit Table)
2. Parses chunk offsets using `get_chunks_offsets()`
3. Identifies chunks belonging to essential modules
4. Fills only removable chunks with 0xFF

Sources: [me_cleaner.py:130-153](), [me_cleaner.py:176-239]()

## Partition Relocation

To maximize space savings, me_cleaner can relocate the FTPR partition to the top of the ME/TXE region:

```mermaid
flowchart TD
    A["relocate_partition()"] --> B["Calculate New Offset"]
    B --> C["Adjust FPT Entry"]
    
    C --> D{"LLUT Present?"}
    D -->|"Yes"| E["Adjust LUT Start Offset"]
    E --> F["Adjust Huffman Start Offset"]
    F --> G["Adjust Chunk Offsets"]
    
    D -->|"No"| H["Skip LLUT Adjustments"]
    
    G --> I["Move Partition Data"]
    H --> I
```

The partition relocation process:
1. Calculates a suitable new offset for the partition
2. Updates the partition entry in the FPT
3. Adjusts LLUT and chunk offsets for Huffman-compressed modules
4. Physically moves the partition data to the new location

Sources: [me_cleaner.py:276-345]()

## Flash Descriptor Modification

For additional security, me_cleaner can modify the Flash Descriptor to remove ME/TXE read/write access to other flash regions:

```mermaid
flowchart TD
    A["Locate Flash Master Section\n(FMBA)"] --> B["Read FLMSTR2 Register"]
    
    B --> C{"ME/TXE Generation 3?"}
    C -->|"Yes"| D["Set FLMSTR2 = 0x00400500"]
    C -->|"No"| E["Modify FLMSTR2 Bits"]
    
    D --> F["Write Modified FLMSTR2"]
    E --> F
```

Sources: [me_cleaner.py:888-896]()

## ME/TXE Disabling Mechanisms

me_cleaner implements different methods to disable ME/TXE functionality, depending on the generation:

```mermaid
flowchart TD
    A["Identify ME/TXE Generation"] --> B{"Which Generation?"}
    
    B -->|"Gen 1"| C["Set meDisable bit in\nICHSTRP0 and MCHSTRP0"]
    B -->|"Gen 2"| D["Set AltMeDisable bit\nin PCHSTRP10"]
    B -->|"Gen 3"| E["Set HAP bit\nin PCHSTRP0"]
```

For soft-disabling the ME/TXE:
- Generation 1: Set meDisable bit in ICHSTRP0 and MCHSTRP0
- Generation 2: Set AltMeDisable bit in PCHSTRP10
- Generation 3: Set HAP (High Assurance Platform) bit in PCHSTRP0

Sources: [me_cleaner.py:710-731](), [me_cleaner.py:877-886]()

## Command Line Interface Integration

The internal architecture is exposed through a comprehensive command-line interface:

```mermaid
flowchart TD
    A["Command Line Parsing\n(argparse)"] --> B["Input Validation"]
    B --> C["Operation Mode Selection"]
    
    C --> D1["Check Mode"]
    C --> D2["Modify Mode"]
    C --> D3["Extract Mode"]
    
    D2 --> E1["Module Removal"]
    D2 --> E2["Partition Relocation"]
    D2 --> E3["Set Disable Bits"]
    D2 --> E4["Modify Descriptor"]
    D2 --> E5["Truncate Image"]
```

The command-line interface is implemented using Python's `argparse` module and provides flags to control all aspects of the firmware modification process.

Sources: [me_cleaner.py:476-533](), [me_cleaner.py:547-960]()

## Error Handling

me_cleaner implements several error handling mechanisms to ensure the firmware modification process is robust:

1. `OutOfRegionException`: Raised when an operation would access data outside the intended region
2. Signature verification: Ensures the FTPR partition signature is valid before proceeding
3. Input validation: Checks for compatible combinations of command-line options
4. Firmware validation: Verifies the firmware image contains the expected structures

These error handling mechanisms help prevent unintended modifications that could render a system unbootable.

Sources: [me_cleaner.py:57-58](), [me_cleaner.py:267-273](), [me_cleaner.py:534-546]()

## Data Structures

The following table summarizes key data structures used in me_cleaner:

| Structure | Description | Location |
|-----------|-------------|----------|
| `RegionFile` | Class for safe region access | [me_cleaner.py:61-127]() |
| `FPT` | Firmware Partition Table header | [me_cleaner.py:618-627]() |
| `ME/TXE Version` | Version information structure | [me_cleaner.py:676-679]() |
| `LLUT` | Logical Layout Unit Table for Huffman compression | [me_cleaner.py:130-153]() |
| `Module Headers` | Contains module metadata | [me_cleaner.py:364-367]() |
| `Flash Descriptor` | Contains flash layout information | [me_cleaner.py:568-586]() |
| `pubkeys_md5` | Dictionary mapping public key hashes to ME/TXE versions | [me_cleaner.py:34-53]() |

These data structures collectively enable me_cleaner to navigate and modify the complex structure of Intel ME/TXE firmware images safely and effectively.

---

# Page: RegionFile Class

# RegionFile Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [me_cleaner.py](me_cleaner.py)

</details>



## Purpose and Overview

The `RegionFile` class is a fundamental component in the me_cleaner codebase that provides safe, bounded access to specific regions within firmware image files. It prevents operations from accidentally affecting data outside their intended regions, which is crucial when modifying sensitive firmware components. This class acts as a safety wrapper around a standard file object, restricting all file operations to stay within the defined boundaries.

For information about how modules are handled within these regions, see [Module Handling](#5.2).

```mermaid
classDiagram
    class RegionFile {
        +f: file object
        +region_start: int
        +region_end: int
        +__init__(f, region_start, region_end)
        +read(n): bytes
        +readinto(b): int
        +seek(offset): int
        +write_to(offset, data): int
        +fill_range(start, end, fill): void
        +fill_all(fill): void
        +move_range(offset_from, size, offset_to, fill): void
        +save(filename, size): file
    }
    
    class OutOfRegionException {
        <<Exception>>
    }
    
    RegionFile -- OutOfRegionException : "raises"
```

Sources: [me_cleaner.py:57-128]()

## Class Position in System Architecture

The RegionFile class serves as a crucial utility throughout the me_cleaner operations. It provides controlled access to different firmware regions, ensuring operations remain within the intended boundaries.

```mermaid
flowchart TD
    subgraph "me_cleaner.py"
        MainScript["Main Script"] --> |"instantiates"| RF["RegionFile instances"]
        RF --> |"safe access to"| MERegion["ME/TXE Region"]
        RF --> |"safe access to"| FDRegion["Flash Descriptor Region"]
        
        subgraph "Operations"
            RF --> ReadOps["Read Operations"]
            RF --> WriteOps["Write Operations"]
            RF --> FillOps["Fill Operations"]
            RF --> MoveOps["Move/Relocate Data"]
            RF --> ExtractOps["Extract/Save Regions"]
        end
    end
    
    MERegion --> |"contains"| Partitions["FTPR & Other Partitions"]
    Partitions --> |"contain"| Modules["Firmware Modules"]
```

Sources: [me_cleaner.py:61-128](), [me_cleaner.py:562-564](), [me_cleaner.py:704-708]()

## Initialization and Structure

The RegionFile class is initialized with three key parameters:

```python
def __init__(self, f, region_start, region_end):
    self.f = f
    self.region_start = region_start
    self.region_end = region_end
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `f` | file object | The base file object representing the entire firmware image |
| `region_start` | integer | The starting byte offset of the region within the file |
| `region_end` | integer | The ending byte offset of the region within the file |

The class maintains these boundaries for all file operations, ensuring that reads and writes don't exceed the specified region.

Sources: [me_cleaner.py:62-65]()

## Core Methods

### Reading Methods

#### read(n)
Reads `n` bytes from the current position in the file, but only if the operation stays within the region's boundaries.

```python
def read(self, n):
    if f.tell() + n <= self.region_end:
        return self.f.read(n)
    else:
        raise OutOfRegionException()
```

#### readinto(b)
Reads bytes into a pre-allocated buffer `b`, checking that the operation remains within the region.

```python
def readinto(self, b):
    if f.tell() + len(b) <= self.region_end:
        return self.f.readinto(b)
    else:
        raise OutOfRegionException()
```

#### seek(offset)
Seeks to a position based on offset from the region start, not the file start.

```python
def seek(self, offset):
    if self.region_start + offset <= self.region_end:
        return self.f.seek(self.region_start + offset)
    else:
        raise OutOfRegionException()
```

Sources: [me_cleaner.py:67-83]()

### Writing Methods

#### write_to(offset, data)
Writes data at a specific offset from the region start.

```python
def write_to(self, offset, data):
    if self.region_start + offset + len(data) <= self.region_end:
        self.f.seek(self.region_start + offset)
        return self.f.write(data)
    else:
        raise OutOfRegionException()
```

Sources: [me_cleaner.py:85-90]()

### Special Operations

#### fill_range(start, end, fill)
Fills a range within the region with a repeated byte value. Optimized to write in 4KB blocks for efficiency.

```python
def fill_range(self, start, end, fill):
    if self.region_start + end <= self.region_end:
        if start < end:
            block = fill * 4096
            self.f.seek(self.region_start + start)
            self.f.writelines(itertools.repeat(block,
                                           (end - start) // 4096))
            self.f.write(block[:(end - start) % 4096])
    else:
        raise OutOfRegionException()
```

#### fill_all(fill)
Fills the entire region with a specified byte value.

```python
def fill_all(self, fill):
    self.fill_range(0, self.region_end - self.region_start, fill)
```

Sources: [me_cleaner.py:92-104]()

#### move_range(offset_from, size, offset_to, fill)
Moves a range of data within the region and fills the source range with a specified value.

```python
def move_range(self, offset_from, size, offset_to, fill):
    if self.region_start + offset_from + size <= self.region_end and \
       self.region_start + offset_to + size <= self.region_end:
        for i in range(0, size, 4096):
            self.f.seek(self.region_start + offset_from + i, 0)
            block = self.f.read(min(size - i, 4096))
            self.f.seek(self.region_start + offset_from + i, 0)
            self.f.write(fill * len(block))
            self.f.seek(self.region_start + offset_to + i, 0)
            self.f.write(block)
    else:
        raise OutOfRegionException()
```

This method is particularly important for the partition relocation functionality described in [Partition Relocation](#5.3).

Sources: [me_cleaner.py:106-117]()

#### save(filename, size)
Saves a portion of the region to a new file and returns the file object.

```python
def save(self, filename, size):
    if self.region_start + size <= self.region_end:
        self.f.seek(self.region_start)
        copyf = open(filename, "w+b")
        for i in range(0, size, 4096):
            copyf.write(self.f.read(min(size - i, 4096)))
        return copyf
    else:
        raise OutOfRegionException()
```

Sources: [me_cleaner.py:119-127]()

## Safety Mechanism

```mermaid
flowchart LR
    subgraph "File"
        FileStart["File Start"] --- RegionStart["Region Start"]
        RegionStart --- RegionEnd["Region End"]
        RegionEnd --- FileEnd["File End"]
    end
    
    subgraph "Operation"
        ReadOp["Read Operation"] --> |"check boundary"| BoundaryCheck
        WriteOp["Write Operation"] --> |"check boundary"| BoundaryCheck
        SeekOp["Seek Operation"] --> |"check boundary"| BoundaryCheck
    end
    
    BoundaryCheck{{"Within\nBoundaries?"}}
    BoundaryCheck --> |"Yes"| PerformOp["Perform Operation"]
    BoundaryCheck --> |"No"| RaiseException["Raise OutOfRegionException"]
```

The primary purpose of the RegionFile class is to enforce safety boundaries during firmware modification. Each method first checks if the requested operation would exceed the defined region boundaries. If the operation would go out of bounds, an `OutOfRegionException` is raised, preventing potential corruption of data outside the intended region.

Sources: [me_cleaner.py:57-58](), [me_cleaner.py:67-127]()

## Usage in me_cleaner

The RegionFile class is used in several key contexts within me_cleaner:

1. **ME/TXE Region Access**: Provides safe access to the ME/TXE region of the firmware
   ```python
   mef = RegionFile(f, me_start, me_end)
   ```

2. **Flash Descriptor Access**: Provides safe access to the Flash Descriptor region
   ```python
   fdf = RegionFile(f, fd_start, fd_end)
   ```

3. **Partition Manipulation**: Used to safely move, fill, and modify firmware partitions

```mermaid
flowchart TD
    subgraph "Firmware Image"
        FD["Flash Descriptor"]
        ME["ME/TXE Region"]
        BIOS["BIOS Region"]
        GBE["GbE Region"]
    end
    
    subgraph "RegionFile Instances"
        FDF["fdf: RegionFile"] -.-> FD
        MEF["mef: RegionFile"] -.-> ME
    end
    
    subgraph "Operations"
        MEF --> RemoveMods["Remove Modules"]
        MEF --> RelocatePart["Relocate Partitions"]
        MEF --> AdjustHeader["Adjust Headers"]
        MEF --> ExtractME["Extract ME Region"]
        
        FDF --> ModifyDescriptor["Modify Descriptor"]
        FDF --> ExtractDescriptor["Extract Descriptor"]
    end
```

Sources: [me_cleaner.py:562-564](), [me_cleaner.py:704-708]()

## Key Implementation Patterns

### Block-Based Processing

The `RegionFile` class often processes data in 4KB blocks for efficiency, particularly in methods like `fill_range`, `move_range`, and `save`. This pattern can be seen in:

```python
for i in range(0, size, 4096):
    # Process a 4KB block or the remaining data if less than 4KB
    block = self.f.read(min(size - i, 4096))
```

This approach provides better performance when dealing with large firmware images by reducing the number of I/O operations.

Sources: [me_cleaner.py:95-99](), [me_cleaner.py:109-115](), [me_cleaner.py:122-124]()

### Absolute vs. Relative Offsets

The `RegionFile` class handles the translation between relative offsets (from the start of the region) and absolute offsets (from the start of the file). Methods like `seek` and `write_to` automatically convert the relative offset provided by the caller to an absolute offset within the file:

```python
def seek(self, offset):
    if self.region_start + offset <= self.region_end:
        return self.f.seek(self.region_start + offset)
```

This abstraction simplifies code that manipulates regions, as operations can specify offsets relative to the region boundary rather than needing to calculate absolute file positions.

Sources: [me_cleaner.py:79-83](), [me_cleaner.py:85-90]()

## Conclusion

The `RegionFile` class is a critical safety and abstraction layer in the me_cleaner toolkit. It encapsulates all file operations on firmware regions, ensuring they remain within specified boundaries. This approach prevents accidental corruption of firmware areas outside the intended modification targets, which is essential when working with sensitive system firmware components.

Through a combination of boundary checks and clean abstractions for relative positioning, the class simplifies the implementation of the various firmware manipulation functions provided by me_cleaner while maintaining strict safety guarantees.

---

# Page: Module Handling

# Module Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [me_cleaner.py](me_cleaner.py)

</details>



This page documents how me_cleaner identifies, processes, and removes different types of modules from Intel ME/TXE firmware. Module handling is a core functionality that enables the deblobbing process by selectively removing non-essential modules while preserving those required for system operation. For information about relocating partitions after module removal, see [Partition Relocation](#5.3).

## Module Structure Overview

Intel ME/TXE firmware contains partitions (such as FTPR), which in turn contain modules. These modules serve various functions, from hardware initialization to network services. The me_cleaner tool identifies and removes non-essential modules while preserving those required for basic operation.

```mermaid
graph TD
    ME["ME/TXE Firmware"]
    ME --> FPT["FPT Header"]
    FPT --> P1["FTPR Partition"]
    FPT --> P2["Other Partitions"]
    
    P1 --> MH["Module Headers"]
    MH --> M1["Essential Modules (kept)"]
    MH --> M2["Non-essential Modules (removed)"]
    
    M1 --> BUP["BUP Module"]
    M1 --> ROMP["ROMP Module"]
    
    M2 --> M3["Module X"]
    M2 --> M4["Module Y"]
    M2 --> M5["Module Z"]
```

Sources: [me_cleaner.py:156-244](), [me_cleaner.py:30-31]()

## Generation-Specific Module Handling

me_cleaner supports three generations of Intel ME/TXE firmware, each with different module structures and handling requirements:

```mermaid
graph TD
    subgraph "Generation Specific Module Handling"
        GEN1["Generation 1 (ME ≤ 5)"]
        GEN2["Generation 2 (ME 6-10)"]
        GEN3["Generation 3 (ME ≥ 11)"]
        
        GEN1 --> FULL["Full Removal"]
        
        GEN2 --> GEN2_FUNC["check_and_remove_modules()"]
        GEN2_FUNC --> KEEP2["Keep: ROMP, BUP"]
        
        GEN3 --> GEN3_FUNC["check_and_remove_modules_gen3()"]
        GEN3_FUNC --> KEEP3["Keep: rbe, kernel, syslib, bup"]
    end
```

Sources: [me_cleaner.py:348-390](), [me_cleaner.py:393-455](), [me_cleaner.py:30-31]()

### Generation 1 (ME ≤ 5)

For Generation 1 firmware, the entire ME region is wiped and disabled. No module-specific handling is required.

### Generation 2 (ME 6-10)

Generation 2 firmware uses the `check_and_remove_modules` function which:
1. Identifies the module header size (0x60 or 0x80 bytes)
2. Extracts module headers from the FTPR partition
3. Passes module headers to the `remove_modules` function for processing

| Module Status | Action |
|---------------|--------|
| Essential modules (ROMP, BUP) | Preserved |
| Non-essential modules | Removed (filled with 0xFF) |

Sources: [me_cleaner.py:348-390](), [me_cleaner.py:30]()

### Generation 3 (ME ≥ 11)

Generation 3 firmware uses the `check_and_remove_modules_gen3` function which:
1. Extracts the module count from the partition
2. Builds a list of modules with their names, offsets, and compression types
3. Processes each module individually

| Module Status | Action |
|---------------|--------|
| Essential modules (rbe, kernel, syslib, bup) | Preserved |
| Partition/module metadata (.man/.met) | Preserved |
| Non-essential modules | Removed (filled with 0xFF) |

Sources: [me_cleaner.py:393-455](), [me_cleaner.py:31]()

## Module Identification and Removal Process

The module identification and removal process differs between ME/TXE generations:

```mermaid
flowchart TD
    START["Start Module Processing"]
    --> CHECK_GEN{"Determine\nGeneration"}
    
    CHECK_GEN -->|"Gen 1"| GEN1["Wipe Entire Region"]
    CHECK_GEN -->|"Gen 2"| GEN2["check_and_remove_modules()"]
    CHECK_GEN -->|"Gen 3"| GEN3["check_and_remove_modules_gen3()"]
    
    GEN2 --> MOD_HEADER["Identify Module Header Size"]
    MOD_HEADER --> EXTRACT["Extract Module Headers"]
    EXTRACT --> REMOVE["remove_modules()"]
    
    GEN3 --> COUNT["Get Module Count"]
    COUNT --> LIST["Build Modules List"]
    LIST --> PROCESS["Process Each Module"]
    
    REMOVE --> CHECK_TYPE{"Check Compression\nType"}
    CHECK_TYPE -->|"Uncompressed\nor LZMA"| SIMPLE["Simple Removal"]
    CHECK_TYPE -->|"Huffman"| COMPLEX["Complex Huffman Handling"]
    
    SIMPLE --> CHECK_ESSENTIAL{"Essential\nModule?"}
    CHECK_ESSENTIAL -->|"Yes"| KEEP["Keep Module"]
    CHECK_ESSENTIAL -->|"No"| FILL["Fill with 0xFF"]
    
    COMPLEX --> LLUT["Process LLUT Structure"]
    LLUT --> CHUNKS["Get Chunk Offsets"]
    CHUNKS --> REMOVE_CHUNKS["Remove Non-essential Chunks"]
    
    PROCESS --> CHECK_ESSENTIAL2{"Essential\nModule?"}
    CHECK_ESSENTIAL2 -->|"Yes"| KEEP2["Keep Module"]
    CHECK_ESSENTIAL2 -->|"No"| FILL2["Fill with 0xFF"]
```

Sources: [me_cleaner.py:156-244](), [me_cleaner.py:348-390](), [me_cleaner.py:393-455]()

## Module Compression Types

ME/TXE modules use different compression methods that require different handling approaches:

| Compression Type | Value | Handling Method |
|------------------|-------|----------------|
| Uncompressed | 0x00 | Direct byte replacement |
| Huffman | 0x01 | Complex chunk-based handling |
| LZMA | 0x02 | Direct byte replacement |

For uncompressed and LZMA modules, removal is straightforward - the module region is filled with 0xFF bytes. For Huffman-compressed modules, the process is more complex and requires processing the LLUT (Logical Look-Up Table) structure.

Sources: [me_cleaner.py:156-244]()

## Huffman Module Handling

Huffman-compressed modules require special handling due to their fragmented nature:

1. The LLUT (Logical Look-Up Table) structure is identified
2. Chunk offsets are extracted using the `get_chunks_offsets` function
3. Non-essential chunks are identified and removed
4. Essential chunks are preserved to maintain firmware integrity

```mermaid
graph TD
    subgraph "Huffman Module Processing"
        HUFF["Huffman Module"]
        LLUT["LLUT Structure"]
        CHUNK["Chunks"]
        
        HUFF --> LLUT
        LLUT --> GET["get_chunks_offsets()"]
        GET --> CHUNK
        
        CHUNK --> ESS["Essential Chunks (kept)"]
        CHUNK --> NON["Non-essential Chunks (removed)"]
        
        ESS --> PRESERVE["Preserve Data"]
        NON --> WIPE["Fill with 0xFF"]
    end
```

Sources: [me_cleaner.py:130-153](), [me_cleaner.py:156-244]()

## Unremovable Modules

Certain modules must be preserved for the system to function properly. me_cleaner identifies these modules by name:

### Generation 2 (ME 6-10)

```python
unremovable_modules = ("ROMP", "BUP")
```

* **ROMP**: ROM Partition module - Contains critical initialization code
* **BUP**: Bring-Up module - Essential for hardware initialization

### Generation 3 (ME ≥ 11)

```python
unremovable_modules_gen3 = ("rbe", "kernel", "syslib", "bup")
```

* **rbe**: ROM Basic Extensions - Core functionality
* **kernel**: Core kernel module
* **syslib**: System library module
* **bup**: Bring-Up module - Essential for hardware initialization

Sources: [me_cleaner.py:30-31]()

## Module Removal Function

The core module removal functionality is implemented in the `remove_modules` function, which processes each module based on its compression type:

1. For each module header, extract name, offset, size, and compression type
2. For uncompressed (type 0x00) or LZMA (type 0x02) modules:
   - If essential, preserve
   - If non-essential, fill with 0xFF bytes
3. For Huffman-compressed modules (type 0x01):
   - Process LLUT structure
   - Identify chunks belonging to essential modules
   - Remove chunks not belonging to essential modules

The function returns the address of the last essential module, which is used later for partition truncation.

Sources: [me_cleaner.py:156-244]()

## Size Benefits of Module Removal

Removing non-essential modules significantly reduces the ME/TXE firmware size:

| Generation | Original Size | Size After Removal | Reduction |
|------------|---------------|-------------------|-----------|
| Gen 1 (ME ≤ 5) | 1-3 MB | 0 (completely removed) | 100% |
| Gen 2 (ME 6-10) | 1.5-5 MB | ~90 KB | ~98% |
| Gen 3 (ME ≥ 11) | 2-7 MB | ~300 KB | ~95% |

Sources: [me_cleaner.py:156-244](), [me_cleaner.py:348-390](), [me_cleaner.py:393-455]()

---

# Page: Partition Relocation

# Partition Relocation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [me_cleaner.py](me_cleaner.py)

</details>



## Purpose and Scope

This page documents the partition relocation mechanism in me_cleaner, a technique that moves the FTPR partition to optimize space usage in Intel ME/TXE firmware images. Partition relocation is used to reclaim additional space after removing unnecessary modules from the firmware. This documentation covers how the relocation process works, its implementation details, and how it interacts with other components of the system.

For information about the module handling process that may precede partition relocation, see [Module Handling](#5.2).

## Overview

Partition relocation is an optional optimization step that moves the critical FTPR (Firmware Trusted Platform Root) partition to a new location within the ME/TXE region. By default, this relocation places the FTPR partition at the top of the ME region, allowing the firmware image to be truncated more aggressively.

```mermaid
flowchart TD
    subgraph "Partition Relocation Process"
        A["Identify Partition to Relocate"] --> B["Calculate New Offset"]
        B --> C["Update FPT Entry"]
        C --> D["Adjust LLUT Pointers (if Huffman modules present)"]
        D --> E["Move Partition Data"]
        E --> F["Fill Old Location with 0xFF"]
    end
```

Sources: [me_cleaner.py:276-345]()

## Implementation Details

The partition relocation functionality is implemented in the `relocate_partition` function, which handles the entire process of moving a partition to a new location within the ME/TXE region.

### Function Parameters

| Parameter | Description |
|-----------|-------------|
| `f` | RegionFile object representing the firmware |
| `me_end` | End address of the ME/TXE region |
| `partition_header_offset` | Offset to the partition header in the FPT |
| `new_offset` | Target location for the relocated partition |
| `mod_headers` | List of module headers in the partition |

Sources: [me_cleaner.py:276-279]()

### Relocation Process

The function first reads the partition information, including its name, current offset, and size:

```mermaid
sequenceDiagram
    participant "me_cleaner" as ME
    participant "FPT (Firmware Partition Table)" as FPT
    participant "FTPR Partition" as FTPR
    participant "LLUT (Huffman Lookup Table)" as LLUT
    
    ME->>FPT: Read partition header
    FPT-->>ME: Return partition info (name, offset, size)
    ME->>ME: Calculate new offset
    ME->>FPT: Update partition entry with new offset
    
    alt Huffman modules present
        ME->>LLUT: Read LLUT data
        ME->>LLUT: Adjust LUT start offset
        ME->>LLUT: Adjust Huffman start offset
        ME->>LLUT: Adjust chunks offsets
    end
    
    ME->>FTPR: Copy data to new location
    ME->>FTPR: Fill old location with 0xFF
```

Sources: [me_cleaner.py:279-303]()

### Special Handling for Huffman Compression

When Huffman-compressed modules are present, the relocation requires additional adjustments to maintain valid pointer references:

1. The function identifies the LLUT (Logical Look-Up Table) structure used for Huffman decompression
2. It recalculates and updates the LUT start offset
3. It adjusts the Huffman start offset in the LLUT
4. It modifies individual chunk offsets in the LLUT

These adjustments ensure that compressed modules can still be correctly decompressed after relocation.

Sources: [me_cleaner.py:284-337]()

## Offset Calculation Logic

The new offset for the relocated partition must meet certain requirements:

1. It must be at least `min_ftpr_offset` (0x400) bytes from the start of the ME region
2. When Huffman modules are present, it must accommodate the AddrBase correction in the LLUT
3. It is aligned to 0x20-byte boundaries for proper alignment

```mermaid
graph TD
    subgraph "New Offset Calculation"
        A["Start with initial new_offset"] --> B{"Huffman modules present?"}
        B -->|Yes| C["Calculate lut_start_corr from LLUT"]
        C --> D["Ensure new_offset ≥ (lut_start_corr - llut_start - 0x40 + old_offset)"]
        D --> E["Align to 0x20-byte boundary"]
        B -->|No| E
        E --> F["Final new_offset"]
    end
```

Sources: [me_cleaner.py:294-299]()

## Physical Data Movement

After updating all references, the function performs the actual data movement:

1. It copies the partition data from the old location to the new location
2. It fills the old location with 0xFF bytes (effectively erasing it)
3. The size of the moved data is limited by the actual partition size or the ME region end

This approach ensures that all partition data is preserved while marking the old location as unused.

Sources: [me_cleaner.py:341-343]()

## Usage in me_cleaner

The partition relocation feature is exposed via the `-r` or `--relocate` command-line option in me_cleaner:

```
-r, --relocate    relocate the FTPR partition to the top of the ME region to save even more space
```

When this option is specified, the relocation process is triggered after module removal:

```mermaid
flowchart TD
    subgraph "me_cleaner Processing Flow"
        A["Parse Firmware"] --> B["Identify ME/TXE Region"]
        B --> C["Find FTPR Partition"]
        C --> D["Remove Unneeded Modules"]
        
        D --> E{"--relocate specified?"}
        E -->|Yes| F["Call relocate_partition()"]
        E -->|No| G
        
        F --> G["Calculate Final Image Size"]
        G --> H{"--truncate specified?"}
        H -->|Yes| I["Truncate Image"]
    end
```

Sources: [me_cleaner.py:500-502](), [me_cleaner.py:376-379](), [me_cleaner.py:451-454]()

## Limitations

The partition relocation feature has some limitations:

1. It cannot be used with custom whitelist or blacklist options
2. The relocation process depends on the ME/TXE firmware generation
3. For Huffman-compressed modules, the relocation must ensure valid LLUT references

When attempting to use relocation with whitelist or blacklist, me_cleaner will exit with an error message.

Sources: [me_cleaner.py:542-544]()

## Integration with Module Handling

Partition relocation typically follows module removal in the me_cleaner workflow. After identifying essential modules and removing non-essential ones, the FTPR partition can be relocated to optimize space usage.

For Generation 2 firmware, this integration is handled in the `check_and_remove_modules` function, which can call `relocate_partition` if the `--relocate` option is specified.

For Generation 3 firmware, the integration is in the `check_and_remove_modules_gen3` function, which follows a similar pattern.

Sources: [me_cleaner.py:348-390](), [me_cleaner.py:393-455]()

## Benefits

The primary benefit of partition relocation is increased space savings:

1. It allows the ME/TXE region to be reduced to the minimum size required
2. It enables more aggressive truncation of the firmware image
3. It helps maximize the amount of space reclaimed from the ME/TXE firmware

By relocating the FTPR partition to the top of the ME region, all unnecessary space below it can be reclaimed, potentially saving several kilobytes of firmware space.

Sources: [me_cleaner.py:866-875]()

---

# Page: License Information

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [COPYING](COPYING)

</details>



## Purpose and Scope

This document provides detailed information about the license under which the me_cleaner software is distributed. It explains the terms of the GNU General Public License version 3 (GPLv3), its implications for users and contributors, and the requirements it imposes on anyone who uses, modifies, or distributes the software.

## License Overview

me_cleaner is licensed under the GNU General Public License version 3 (GPLv3), a copyleft free software license. This license ensures that the software and all derivatives remain free and open source.

```mermaid
flowchart TD
    subgraph "me_cleaner License Structure"
        A["me_cleaner Software"]
        B["GNU GPLv3 License"]
        C["License File: COPYING"]
        D["User Rights"]
        E["Distribution Requirements"]
        
        A -->|"is licensed under"| B
        B -->|"contained in"| C
        B -->|"grants"| D
        B -->|"imposes"| E
    end
```

Sources: [COPYING:1-674]()

## Key License Terms

The GNU General Public License version 3 provides the following key freedoms and requirements:

| Freedom/Requirement | Description |
|---------------------|-------------|
| Freedom to Use | You can use me_cleaner for any purpose without restriction. |
| Freedom to Study | You can examine me_cleaner's source code to understand how it works. |
| Freedom to Modify | You can modify me_cleaner to suit your needs. |
| Freedom to Share | You can distribute original or modified versions of me_cleaner. |
| Copyleft Requirement | Any distributed modified versions must also be licensed under GPLv3. |
| Source Code Provision | When distributing me_cleaner, you must also make the source code available. |
| License Preservation | You must keep copyright notices and license information intact. |
| No Additional Restrictions | You cannot impose restrictions beyond those in the GPLv3. |

Sources: [COPYING:10-67](), [COPYING:154-193](), [COPYING:195-243]()

## License Implications

### For Users

```mermaid
flowchart LR
    subgraph "User Rights Under GPLv3"
        A["Run me_cleaner"]
        B["Examine Source Code"]
        C["Modify me_cleaner"]
        D["Distribute me_cleaner"]
        E["No Warranty"]
    end
    
    User -->|"can"| A
    User -->|"can"| B
    User -->|"can"| C
    User -->|"can"| D
    E -->|"applies to"| User
```

Users can freely use, study, modify, and distribute me_cleaner. However, they do so with no warranty, as explicitly stated in Section 15 of the license.

Sources: [COPYING:590-598]()

### For Contributors

Contributors to me_cleaner automatically license their contributions under the same terms (GPLv3). Any patents relevant to contributed code are automatically licensed to all users of the software.

Sources: [COPYING:473-490]()

### For Derivative Works

```mermaid
flowchart TD
    subgraph "License Propagation"
        A["me_cleaner"]
        B["Modified Version"]
        C["Derivative Work"]
        D["Software Using me_cleaner Code"]
        
        A -->|"modification"| B
        A -->|"derivation"| C
        A -->|"code incorporation"| D
        
        E["GPLv3"]
        
        E -->|"covers"| A
        E -->|"must cover"| B
        E -->|"must cover"| C
        E -->|"must cover"| D
    end
```

All derivative works, modified versions, or software that incorporates me_cleaner code must also be licensed under the GPLv3. This ensures that improvements and extensions to me_cleaner remain free software.

Sources: [COPYING:210-243]()

## Source Code Access

The GPLv3 requires that the complete source code for me_cleaner be made available when distributing the software. The source code is defined as the preferred form for making modifications to the software.

Sources: [COPYING:114-152]()

## License File Location

The complete text of the GNU General Public License version 3 is included in the me_cleaner repository in the file named `COPYING`. This file contains the full license text, including all terms and conditions.

Sources: [COPYING:1-674]()

## License Compatibility

```mermaid
flowchart LR
    subgraph "License Compatibility"
        A["GPLv3"]
        B["GPLv2"]
        C["LGPLv3"]
        D["Apache 2.0"]
        E["MIT"]
        F["Proprietary"]
        
        A -->|"compatible with"| A
        C -->|"compatible with"| A
        D -->|"compatible with"| A
        E -->|"compatible with"| A
        
        B --->|"incompatible with"| A
        F --->|"incompatible with"| A
    end
```

The GPLv3 is compatible with several other open source licenses, including LGPLv3, Apache 2.0, and MIT. However, it is incompatible with GPLv2-only software and proprietary software. This means me_cleaner code cannot be incorporated into GPLv2-only or proprietary software.

Sources: [COPYING:553-562]()

## Legal Notices

When distributing me_cleaner, you must include the following:

1. A copy of the GPLv3 license
2. Copyright notices
3. Disclaimer of warranty

The license explicitly states that there is no warranty for the program, to the extent permitted by applicable law. The program is provided "as is" without warranty of any kind.

Sources: [COPYING:590-610](), [COPYING:637-648]()

## License Enforcement

The Free Software Foundation is not the copyright holder for me_cleaner, but as the publisher of the GPL, it can assist in license enforcement. Copyright holders of me_cleaner can enforce the license through legal action if necessary.

Sources: [COPYING:407-433]()

## Conclusion

The GNU General Public License version 3 guarantees users' freedom to use, study, modify, and share me_cleaner. By choosing this license, the project ensures that all derived works remain free software. Users and contributors should familiarize themselves with the license terms to understand their rights and obligations when using or modifying me_cleaner.

Sources: [COPYING:1-674]()