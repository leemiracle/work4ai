<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ubuntu-cmake.yml](.github/workflows/ubuntu-cmake.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [pawn/pawn.cc](pawn/pawn.cc)
- [pawn/version.h.in](pawn/version.h.in)

</details>



## Purpose and Scope

Pawn is a Linux-based tool designed to extract BIOS/UEFI firmware from Intel-based workstations and laptops. It provides direct hardware access to the SPI flash memory where BIOS firmware is typically stored, allowing for reliable extraction of firmware images. This overview page introduces the key components, architecture, and capabilities of the Pawn system, serving as an entry point for understanding the codebase.

For specific information about building and installing Pawn, see [Building and Installation](#2).

Sources: [README.md:10-14](), [pawn/pawn.cc:15-15]()

## Key Capabilities

- Direct extraction of BIOS firmware from SPI flash memory on Intel chipsets
- Support for multiple Intel chipset generations (ICH8, ICH9, ICH10, 6-Series, 7-Series, 8-Series, 9-Series)
- Hardware abstraction layer that provides consistent access across different chipset implementations
- Safe access to hardware using Intel's Hardware Sequencing mechanism
- Complete firmware extraction with detailed progress reporting

Sources: [pawn/pawn.cc:73-80](), [pawn/pawn.cc:177-199](), [README.md:10-14]()

## System Architecture

The following diagram illustrates the high-level architecture of Pawn:

```mermaid
graph TD
    User([User]) --> |"sudo pawn [output_file]"| PawnMain["PawnMain function"]
    
    subgraph "Hardware Abstraction Layer"
        PawnMain --> |creates| PciAccess["Pci object"]
        PawnMain --> |creates| ChipsetObject["Chipset object"]
        PawnMain --> |maps memory| RootComplex["Root Complex"]
        
        ChipsetObject -.-> |inheritance| ChipsetTypes["Specific Chipset\n(ICH8, ICH9, etc.)"]
        ChipsetObject --> |reads registers| SpiRegisters["SPI Registers\n(HSFS, BIOS_CNTL, etc.)"]
        ChipsetObject --> |reads via HW sequencing| SpiFlash["SPI Flash Memory"]
    end
    
    PawnMain --> |writes to| OutputFile[(Output File)]
```

The architecture consists of several key components:

1. **Main Application (`PawnMain`)**: Orchestrates the overall extraction process, handling command-line arguments and coordinating the hardware access components.

2. **Hardware Abstraction Layer**:
   - **PCI Access (`Pci` class)**: Provides access to the PCI configuration space, which is necessary to identify and communicate with the chipset.
   - **Chipset Interface (`Chipset` class)**: Abstract interface for interacting with different Intel chipset generations.
   - **Physical Memory Access (`PhysicalMemory` class)**: Maps physical memory regions (like the Root Complex Base Address) into the process's address space.

3. **Chipset Implementations**: Concrete implementations for different Intel chipset generations that inherit from the `Chipset` base class.

4. **Output Handling**: Manages writing the extracted firmware data to the output file.

Sources: [pawn/pawn.cc:44-201](), [README.md:10-14]()

## Chipset Class Hierarchy

Pawn supports multiple generations of Intel chipsets through an inheritance-based class hierarchy:

```mermaid
classDiagram
    class Chipset {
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

    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
    }

    class IntelIch9Chipset {
        +SupportsDevice()
        +SpiBar(int offset)
    }

    class IntelIch10Chipset {
        +SupportsDevice()
    }

    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
        +SupportsDevice()
    }

    class Intel7SeriesChipset {
        +SupportsDevice()
    }

    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +SupportsDevice()
        +IsIntegratedIo()
    }

    class Intel9SeriesChipset {
        +SupportsDevice()
        +IsIntegratedIo()
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
    IntelIch10Chipset <|-- Intel6SeriesChipset
    Intel6SeriesChipset <|-- Intel7SeriesChipset
    Intel7SeriesChipset <|-- Intel8SeriesChipset
    Intel8SeriesChipset <|-- Intel9SeriesChipset
```

This inheritance structure allows Pawn to handle differences between chipset generations while maintaining a consistent interface. Each chipset implementation overrides specific methods that vary across generations, while inheriting common functionality from parent classes.

Sources: [pawn/pawn.cc:73-80]()

## Operation Flow

The following sequence diagram illustrates the typical operation flow when executing Pawn:

```mermaid
sequenceDiagram
    participant User as "User"
    participant PawnMain as "PawnMain function"
    participant Pci as "Pci object"
    participant Chipset as "Chipset object"
    participant Memory as "PhysicalMemory"
    participant SPI as "SPI Flash"
    
    User->>PawnMain: sudo pawn [output_file]
    
    PawnMain->>Pci: Create()
    Note over Pci: Acquire I/O privileges
    
    PawnMain->>Chipset: Create(pci, hardwareId)
    Chipset-->>PawnMain: Chipset instance for detected hardware
    
    PawnMain->>Chipset: ReadRcbaRegister()
    Chipset-->>PawnMain: RCBA value
    
    PawnMain->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map /dev/mem
    
    PawnMain->>Chipset: ReadGcsRegister()
    Chipset-->>PawnMain: Boot BIOS Straps info
    
    Note over PawnMain: Verify BIOS is in SPI flash
    
    PawnMain->>Chipset: Read chipset registers
    Chipset-->>PawnMain: Register values (BFPR, FRAP, FREG, etc.)
    
    PawnMain->>Chipset: ReadSpiWithHardwareSequencing()
    
    loop For each block of BIOS image
        Chipset->>SPI: Hardware sequencing read
        SPI-->>Chipset: Flash data
        Chipset-->>PawnMain: BIOS data block
        PawnMain->>User: Write to output file
    end
```

The process includes these key steps:

1. **Initialization**: Acquire necessary I/O privileges and detect the chipset.
2. **Memory Mapping**: Map the Root Complex Base Address (RCBA) to access chipset registers.
3. **Configuration Verification**: Ensure the BIOS is stored in SPI flash and accessible.
4. **Register Reading**: Access various chipset registers to determine the flash configuration.
5. **SPI Flash Reading**: Extract the BIOS firmware using hardware sequencing.
6. **Output**: Write the extracted data to the specified output file.

Sources: [pawn/pawn.cc:44-201]()

## System Requirements

Pawn has specific requirements to function correctly:

1. **Linux on x86_64 architecture**: Pawn uses `/dev/mem` to access hardware directly, which is Linux-specific.
2. **Root privileges**: Required to gain I/O port and memory access permissions.
3. **Kernel configuration**: On newer Linux kernels (> 4.8.4), either `CONFIG_IO_DEVMEM=n` must be set or the kernel must be booted with the `iomem=relaxed` option to disable I/O protection.
4. **Supported Intel chipset**: Pawn works with Intel chipsets from ICH8 through 9-Series.

Sources: [README.md:16-24](), [pawn/pawn.cc:62-67](), [pawn/pawn.cc:91-99]()

## Build System

Pawn uses CMake as its build system, with the following structure:

```mermaid
flowchart TD
    Main["CMakeLists.txt\n(Root)"] --> |configures| PawnCMake["pawn/CMakeLists.txt"]
    Main --> |includes| PawnOptions["cmake/PawnOptions.cmake"]
    Main --> |includes| PawnDeps["cmake/PawnDeps.cmake"]
    Main --> |includes| CompileOptions["cmake/CompileOptions.cmake"]
    
    PawnCMake --> pawn_base["pawn_base\n(Interface Library)"]
    PawnCMake --> pawn_bits["pawn_bits\n(Bit Manipulation)"]
    PawnCMake --> pawn_memory["pawn_memory\n(Memory Access)"]
    PawnCMake --> pawn_pci["pawn_pci\n(PCI Access)"]
    PawnCMake --> pawn_chipsets["pawn_chipsets\n(Chipset Implementations)"]
    PawnCMake --> pawn_executable["pawn\n(Main Executable)"]
    
    pawn_executable --> |depends on| pawn_chipsets
    pawn_executable --> |depends on| pawn_memory
    pawn_executable --> |depends on| pawn_pci
    
    pawn_chipsets --> |depends on| pawn_base
    pawn_chipsets --> |depends on| pawn_bits
    pawn_chipsets --> |depends on| pawn_memory
    pawn_chipsets --> |depends on| pawn_pci
```

The build system is organized into several components:

1. **Interface Libraries**:
   - `pawn_base`: Provides common include paths and settings
   - `pawn_bits`: Utilities for bit manipulation
   - `pawn_memory`: Physical memory access functionality
   - `pawn_pci`: PCI configuration space access
   - `pawn_chipsets`: Implementations of various Intel chipsets

2. **Main Executable**:
   - `pawn`: The main application executable that users interact with

The project also includes a continuous integration pipeline that automatically builds and tests the code on changes.

Sources: [CMakeLists.txt:15-77](), [.github/workflows/ubuntu-cmake.yml:1-49]()

## Usage Example

To use Pawn, you run it with root privileges, optionally specifying an output file:

```bash
sudo ./pawn [OUTPUT_FILE]
```

If no output file is specified, the firmware will be written to `bios_via_spi_hs.bin` by default.

During execution, Pawn will:
1. Display version and copyright information
2. Identify the chipset
3. Map chipset configuration space
4. Verify that the BIOS is located in SPI flash
5. Display detailed information about the system's firmware protection settings
6. Extract the BIOS firmware and save it to the specified file

Sources: [README.md:33-44](), [pawn/pawn.cc:43-201]()

---

