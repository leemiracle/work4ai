<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · page 3 Usage Guide · fetched 2026-11-16 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ubuntu-cmake.yml](.github/workflows/ubuntu-cmake.yml)
- [README.md](README.md)
- [pawn/pawn.cc](pawn/pawn.cc)

</details>



This document provides comprehensive instructions on how to use the Pawn tool to extract BIOS firmware from Intel-based workstations and laptops. For information about building and installing Pawn, see [Building and Installation](#2).

## Prerequisites

Before using Pawn, ensure you have:

- Linux operating system on x86_64 architecture
- Root (sudo) privileges
- If running Linux kernel > 4.8.4:
  - Either `CONFIG_IO_DEVMEM=n` kernel configuration 
  - Or boot with the `iomem=relaxed` kernel parameter

Sources: [README.md:42-44](), [pawn/pawn.cc:91-97]()

## Basic Command Usage

The basic syntax for using Pawn is:

```bash
sudo path/to/pawn [OPTIONS] [OUTPUT_FILE]
```

If `OUTPUT_FILE` is not specified, Pawn defaults to saving the firmware as "bios_via_spi_hs.bin".

### Command-line Options

| Option        | Description                                   | Default |
|---------------|-----------------------------------------------|---------|
| `--logo`      | Display version and copyright information     | true    |
| `--nologologo` | Hide version and copyright information        | -       |

Sources: [pawn/pawn.cc:39](), [pawn/pawn.cc:53-54](), [README.md:35-40]()

## Extraction Process Flow

The diagram below shows the typical flow of BIOS extraction using Pawn:

```mermaid
sequenceDiagram
    participant "User" as user
    participant "Pawn" as pawn
    participant "Hardware" as hw
    participant "Output File" as file
    
    user->>pawn: Execute with sudo
    pawn->>hw: Acquire I/O port permissions
    pawn->>hw: Read chipset identification
    Note over pawn,hw: Vendor ID, Device ID, Revision
    pawn->>hw: Map chipset configuration space
    pawn->>hw: Read Boot BIOS Straps (BBS)
    
    alt BIOS not in SPI
        pawn->>user: "Error: BIOS not located in SPI flash"
    else BIOS in SPI
        pawn->>hw: Read flash regions and protection
        pawn->>hw: Verify flash descriptor validity
        
        alt Invalid descriptor
            pawn->>user: "Error: System not in descriptor mode"
        else Valid descriptor
            pawn->>hw: Read SPI flash data (with progress indication)
            pawn->>file: Write firmware to output file
            pawn->>user: Extraction complete
        end
    end
```

Sources: [pawn/pawn.cc:44-201]()

## Detailed Extraction Steps

### 1. Acquiring I/O Permissions

Pawn first needs to access the PCI configuration space, requiring ring-3 I/O privileges:

```mermaid
flowchart TD
    A["Start Pawn"] --> B["Acquire I/O port permissions"]
    B --> C["Create Pci object"]
    C --> D["Read chipset device identification"]
    D --> E["Create appropriate Chipset object"]
```

Sources: [pawn/pawn.cc:63-80]()

### 2. Mapping Chipset Configuration

Pawn maps the chipset configuration space to access necessary registers:

```mermaid
flowchart TD
    E["Create Chipset object"] --> F["Read RCBA Register"]
    F --> G["Map 16KiB chipset configuration space"]
    G --> H["Access mapped memory via /dev/mem"]
```

Sources: [pawn/pawn.cc:84-99]()

### 3. Verifying BIOS Location

The tool verifies that the BIOS is located in SPI flash:

```mermaid
flowchart TD
    H["Access mapped memory"] --> I["Read GCS Register"]
    I --> J{"Check Boot BIOS Straps (BBS)"}
    J -->|"Not SPI"| K["Error: BIOS not in SPI flash"]
    J -->|"SPI"| L["Continue extraction"]
```

Sources: [pawn/pawn.cc:101-109]()

### 4. Reading Flash Information

Pawn reads various registers to gather information about the flash memory:

```mermaid
flowchart TD
    L["Continue extraction"] --> M["Read BFPR Register"]
    M --> N["Read FRAP Register"]
    N --> O["Read FREG and PR Registers"]
    O --> P["Display BIOS protection mechanisms"]
```

Sources: [pawn/pawn.cc:111-155]()

### 5. Extracting Firmware

Finally, Pawn reads the SPI flash and saves it to the output file:

```mermaid
flowchart TD
    P["Display BIOS protection"] --> Q["Verify Flash Descriptor Valid (FDV)"]
    Q -->|"Invalid"| R["Error: System not in descriptor mode"]
    Q -->|"Valid"| S["Open output file"]
    S --> T["Read SPI flash with hardware sequencing"]
    T --> U["Write data to output file"]
    U --> V["Display progress (dots)"]
    V --> W["Close file when complete"]
```

Sources: [pawn/pawn.cc:157-199]()

## Understanding the Output

During extraction, Pawn displays detailed information about the chipset and BIOS:

1. **Chipset Identification**:
   - Vendor ID (VID): Intel is 0x8086
   - Device ID (DID): Identifies specific chipset model
   - Revision ID (RID): Hardware revision number

2. **Boot BIOS Straps (BBS)**:
   - Indicates where the BIOS is located (LPC, PCI, or SPI)
   - Pawn requires BBS to be "SPI"

3. **Flash Regions and Protection Information**:
   - BIOS Flash Primary Region (BFPR)
   - Flash Regions (FREG0-FREG4)
   - Protection Registers (PR0-PR4)

4. **Progress Indication**:
   - Each dot (.) represents 16KiB blocks (256 blocks = 4MiB)

Sources: [pawn/pawn.cc:73-79](), [pawn/pawn.cc:102-105](), [pawn/pawn.cc:123-155](), [pawn/pawn.cc:177-199]()

## Troubleshooting Common Issues

### Memory Mapping Failures

```
Error: mmap /dev/mem failed: Operation not permitted
       Check if your kernel was compiled with IO_STRICT_DEVMEM=y.
       On Debian kernels > 4.8.4, boot with iomem=relaxed to
       temporarily disable /dev/mem IO protection.
```

**Solution**: Reboot with kernel parameter `iomem=relaxed`

### BIOS Location Errors

```
Boot BIOS Straps (BBS): LPC
Error: BIOS not located in SPI flash.
```

**Solution**: None. Pawn only works with SPI-based BIOS storage.

### Descriptor Mode Errors

```
Flash Descriptor Valid (FDV): 0
Error: System not in descriptor mode!
```

**Solution**: None. Pawn requires descriptor mode (typically systems after 2009).

### Permission Errors

```
Acquiring I/O port read permissions, this may fail...
```

**Solution**: Run Pawn with sudo or as root.

Sources: [pawn/pawn.cc:91-97](), [pawn/pawn.cc:106-109](), [pawn/pawn.cc:161-164](), [pawn/pawn.cc:64-66]()

## Hardware Interaction Diagram

The following diagram shows how Pawn interacts with hardware components:

```mermaid
flowchart TD
    subgraph "Pawn Tool Components"
        Main["PawnMain()"]
        Chipset["Chipset Class"]
        PCI["Pci Class"]
        Memory["PhysicalMemory"]
    end
    
    subgraph "Hardware Components"
        PCICfgSpace["PCI Configuration Space"]
        DevMem["/dev/mem"]
        SPI["SPI Flash Memory"]
        RCBA["Root Complex Base Address"]
    end
    
    Main --> PCI
    Main --> Chipset
    Chipset --> Memory
    
    PCI --> PCICfgSpace
    Memory --> DevMem
    DevMem --> RCBA
    RCBA --> SPI
    
    Main --> |"ReadSpiWithHardwareSequencing()"| SPI
    SPI --> |"BIOS Firmware Data"| Main
```

Sources: [pawn/pawn.cc:34-37](), [pawn/pawn.cc:65-80](), [pawn/pawn.cc:84-97](), [pawn/pawn.cc:186-199]()

## Next Steps

After successfully extracting the BIOS firmware, you can:

1. Analyze the firmware with tools like [UEFITool](https://github.com/LongSoft/UEFITool)
2. Examine firmware components and structure
3. Look for security vulnerabilities or perform forensic analysis

Sources: [README.md:46-48]()

---

