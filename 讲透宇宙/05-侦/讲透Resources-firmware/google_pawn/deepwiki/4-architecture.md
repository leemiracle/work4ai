<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · page 4 Architecture · fetched 2026-11-16 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/CMakeLists.txt](pawn/CMakeLists.txt)
- [pawn/chipset.h](pawn/chipset.h)
- [pawn/pawn.cc](pawn/pawn.cc)

</details>



This document provides a detailed overview of the Pawn system architecture, focusing on the core components and their interactions for extracting BIOS firmware from Intel-based systems. This page explains the layered design of Pawn, from command-line interface to low-level hardware access. For information about building the system, see [Building and Installation](#2), and for specific usage instructions, see [Usage Guide](#3).

## System Overview

Pawn is structured as a layered system that progressively abstracts hardware access, with each layer building upon lower-level components to provide a cohesive firmware extraction tool.

```mermaid
graph TD
    subgraph "Application Layer"
        PawnExecutable["Pawn Executable"]
    end

    subgraph "Hardware Abstraction Layer"
        ChipsetAbstraction["Chipset Abstraction"]
        PciAccess["PCI Access"]
        MemoryAccess["Physical Memory Access"]
    end

    subgraph "Hardware Interface"
        SpiFlash["SPI Flash Memory"]
        PciConfigSpace["PCI Configuration Space"]
        PhysicalMem["/dev/mem"]
    end

    PawnExecutable --> ChipsetAbstraction
    PawnExecutable --> PciAccess
    PawnExecutable --> MemoryAccess
    
    ChipsetAbstraction --> PciAccess
    ChipsetAbstraction --> MemoryAccess
    
    PciAccess --> PciConfigSpace
    MemoryAccess --> PhysicalMem
    
    ChipsetAbstraction --> SpiFlash
```

Sources: [pawn/CMakeLists.txt:16-103](), [pawn/pawn.cc:44-202]()

## Core Components

Pawn is organized into several modular components, each with specific responsibilities:

| Component | Library | Purpose |
|-----------|---------|---------|
| Bit Manipulation | `pawn_bits` | Utilities for manipulating hardware register bits |
| Physical Memory Access | `pawn_memory` | Maps and accesses physical memory regions |
| PCI Access | `pawn_pci` | Interfaces with PCI configuration space |
| Chipset Abstraction | `pawn_chipsets` | Provides a unified interface to various Intel chipsets |
| Main Application | `pawn` | Orchestrates the firmware extraction process |

Sources: [pawn/CMakeLists.txt:16-103]()

### Execution Flow

The main execution flow of Pawn follows these steps:

```mermaid
sequenceDiagram
    participant "User" as User
    participant "PawnMain" as Main
    participant "Pci" as Pci
    participant "Chipset" as Chipset
    participant "PhysicalMemory" as Memory
    participant "SPI Flash" as SPI

    User->>Main: Execute pawn command
    Main->>Pci: Create()
    Note over Pci: Acquire I/O port permissions
    Main->>Pci: Read hardware IDs
    Main->>Chipset: Create(pci, hw_id)
    Note over Chipset: Select appropriate chipset implementation
    Main->>Chipset: ReadRcbaRegister()
    Chipset-->>Main: RCBA value
    Main->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map /dev/mem
    Main->>Chipset: ReadGcsRegister()
    Note over Main: Verify BIOS in SPI flash
    Main->>Chipset: ReadBfprRegister()
    Main->>Chipset: ReadFrapRegister()
    Main->>Chipset: Read SPI protection registers
    Main->>Chipset: ReadSpiWithHardwareSequencing()
    loop For each block
        Chipset->>Memory: Access SPI registers
        Memory->>SPI: Read flash data
        Memory-->>Chipset: Return data
        Chipset-->>Main: Return block
        Main->>User: Write to output file
    end
```

Sources: [pawn/pawn.cc:44-202]()

## Chipset Abstraction Layer

The chipset abstraction layer is a core component that provides a uniform interface to interact with different Intel chipset generations, abstracting away hardware-specific details.

### Chipset Class Hierarchy

```mermaid
classDiagram
    class "Chipset" {
        <<abstract>>
        +Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadSpiWithHardwareSequencing()
    }

    class "IntelIch8Chipset" {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
    }

    class "IntelIch9Chipset" {
        +SupportsDevice()
        +SpiBar(int offset)
    }

    class "IntelIch10Chipset" {
        +SupportsDevice()
    }

    class "Intel6SeriesChipset" {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class "Intel7SeriesChipset" {
        +SupportsDevice()
    }

    class "Intel8SeriesChipset" {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class "Intel9SeriesChipset" {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    "Chipset" <|-- "IntelIch8Chipset"
    "IntelIch8Chipset" <|-- "IntelIch9Chipset"
    "IntelIch9Chipset" <|-- "IntelIch10Chipset"
    "IntelIch10Chipset" <|-- "Intel6SeriesChipset"
    "Intel6SeriesChipset" <|-- "Intel7SeriesChipset"
    "Intel7SeriesChipset" <|-- "Intel8SeriesChipset"
    "Intel8SeriesChipset" <|-- "Intel9SeriesChipset"
```

Sources: [pawn/chipset.h:50-271](), [pawn/CMakeLists.txt:58-82]()

### Chipset Interface

The `Chipset` class defines a common interface for accessing chipset-specific registers and functionality. It includes:

- Hardware identification structures
- Register access methods
- SPI flash access methods

Key structures and enums include:

| Structure/Enum | Purpose |
|----------------|---------|
| `HardwareId` | Stores vendor, device, and revision information |
| `BiosCntl` | BIOS Control Register fields |
| `Rcba` | Root Complex Base Address Register fields |
| `Gcs` | General Control Status Register fields |
| `Hsfs` | Hardware Sequencing Flash Status Register fields |
| `Hsfc` | Hardware Sequencing Flash Control Register fields |
| `Faddr` | Flash Address Register fields |
| `Frap` | Flash Regions Access Permissions Register fields |

Sources: [pawn/chipset.h:50-271]()

## Hardware Access Components

### PCI Access

The PCI access component provides an interface to the PCI configuration space, allowing Pawn to:

1. Identify the chipset vendor and device ID
2. Read chipset-specific configuration registers
3. Determine the location of memory-mapped registers

This component requires elevated privileges (root access) to operate, as it needs to use I/O port operations.

### Physical Memory Access

The Physical Memory Access component provides a way to:

1. Map physical memory regions into the process address space
2. Read and write to memory-mapped chipset registers
3. Access the SPI controller registers located in the chipset configuration space

This component maps `/dev/mem` to access the physical memory, which also requires root privileges.

Sources: [pawn/CMakeLists.txt:36-44]()

## Firmware Extraction Process

The firmware extraction process combines all components to read the BIOS firmware from SPI flash:

```mermaid
flowchart TD
    Start["Start Pawn"] --> CheckArgs["Process arguments"]
    CheckArgs --> InitPCI["Initialize PCI access"]
    InitPCI --> DetectChipset["Detect chipset"]
    DetectChipset --> MapRCBA["Map Root Complex Base Address"]
    MapRCBA --> ReadGCS["Read GCS register"]
    
    ReadGCS --> CheckBBS{"Check Boot BIOS Straps"}
    CheckBBS -->|"BBS = SPI"| ReadRegs["Read SPI registers"]
    CheckBBS -->|"BBS ≠ SPI"| Error1["Error: BIOS not in SPI flash"]
    
    ReadRegs --> CheckFDV{"Check Flash Descriptor Valid"}
    CheckFDV -->|"Valid"| ReadBIOS["Read SPI with Hardware Sequencing"]
    CheckFDV -->|"Invalid"| Error2["Error: System not in descriptor mode"]
    
    ReadBIOS --> WriteFile["Write to output file"]
    WriteFile --> End["End"]

    Error1 --> End
    Error2 --> End
```

Sources: [pawn/pawn.cc:100-185]()

### SPI Flash Reading Algorithm

The firmware is read from SPI flash using hardware sequencing:

1. Set the Flash Address Register (`FADDR`) to the starting address
2. Set the Hardware Sequencing Flash Control Register (`HSFC`) to initiate a read operation
3. Wait for the Hardware Sequencing Flash Status Register (`HSFS`) to indicate completion
4. Read the data from the Flash Data Registers (`FDATA0-15`)
5. Repeat for each block until the entire firmware image is read

Sources: [pawn/pawn.cc:186-199](), [pawn/chipset.h:239-243]()

## Hardware Register Interaction

Pawn interacts with several key chipset registers to perform firmware extraction:

| Register | Acronym | Purpose |
|----------|---------|---------|
| BIOS Control | BIOS_CNTL | Controls BIOS write protection |
| Root Complex Base Address | RCBA | Defines the base address for chipset configuration space |
| General Control Status | GCS | Contains Boot BIOS Straps information |
| BIOS Flash Primary Region | BFPR | Defines the BIOS region in SPI flash |
| Hardware Sequencing Flash Status | HSFS | Indicates SPI flash operation status |
| Hardware Sequencing Flash Control | HSFC | Controls SPI flash operations |
| Flash Address | FADDR | Specifies the SPI flash address to access |
| Flash Data | FDATA0-15 | Contains data read from SPI flash |

Sources: [pawn/chipset.h:65-173]()

## Memory Map and Security Mechanisms

The tool also checks the security mechanisms that might prevent firmware reading:

1. BIOS Lock Enable (BLE) status
2. SMM BIOS Write Protect Disable (SMM_BWP) status
3. Flash Configuration Lock-Down (FLOCKDN) status
4. Protected Range Registers (PR0-PR4) settings

These mechanisms may restrict access to certain SPI flash regions, but Pawn uses the same hardware interface that the CPU itself would use to read the firmware, allowing it to bypass some protections.

Sources: [pawn/pawn.cc:131-155]()

---

