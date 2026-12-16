<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · extra page Chipset Interface · fetched 2026-11-16 -->

# Chipset Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset.cc](pawn/chipset.cc)
- [pawn/chipset.h](pawn/chipset.h)

</details>



## Purpose and Scope

The Chipset Interface provides an abstraction layer for interacting with Intel chipsets in the Pawn BIOS firmware extraction tool. It handles the complexities of different chipset generations through a unified interface, allowing the tool to work with various Intel chipset models while abstracting away the hardware-specific details.

This page documents the abstract `Chipset` class, its interface, and how it enables access to SPI flash memory for BIOS firmware extraction. For information about specific PCI access mechanisms, see [PCI Access](#4.2.2), and for details on physical memory mapping, see [Physical Memory Access](#4.2.3).

Sources: [pawn/chipset.h:15-34]()

## Class Hierarchy

The `Chipset` interface is implemented through a class hierarchy that represents different generations of Intel chipsets. The base `Chipset` class is abstract, with concrete implementations for specific chipset families.

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +Create(Pci&, HardwareId&) static
        +ReadBiosCntlRegister() abstract
        +ReadRcbaRegister() abstract
        +MapRootComplex(Rcba&)
        +UnMapRootComplex()
        +ReadGcsRegister() abstract
        +ReadBfprRegister() abstract
        +ReadHsfsRegister() abstract
        +ReadSpiWithHardwareSequencing()
    }

    class IntelIch8Chipset {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
    }

    class IntelIch9Chipset {
        +SupportsDevice()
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

Sources: [pawn/chipset.h:36-271](), [pawn/chipset.cc:36-71]()

## Key Structures and Registers

The `Chipset` class defines numerous structures that represent hardware registers used for interacting with the SPI flash memory controller. These structures map directly to the bit fields in the physical hardware registers.

```mermaid
classDiagram
    class HardwareId {
        +uint16_t vendor
        +uint16_t device
        +uint8_t revision
    }

    class BiosCntl {
        +bool smm_bios_write_protect_disable
        +bool top_swap_status
        +SpiReadConfiguration spi_read_configuration
        +bool bios_lock_enable
        +bool bios_write_enable
    }

    class Rcba {
        +uint32_t base_address
        +bool enable
    }

    class Gcs {
        +BootBiosStraps boot_bios_straps
        +bool bios_interface_lockdown
    }

    class Hsfs {
        +bool flash_configuration_lockdown
        +bool flash_descriptor_valid
        +bool spi_cycle_in_progress
        +BlockSectorEraseSize blocksector_erase_size
        +bool access_error_log
        +bool flash_cycle_error
        +bool flash_cycle_done
    }

    class Hsfc {
        +bool flash_spi_smi_enable
        +uint32_t flash_data_byte_count
        +FlashCycle flash_cycle
        +bool flash_cycle_go
    }

    class Faddr {
        +uint32_t flash_linear_address
    }
```

Key register structures include:

| Structure | Purpose |
|-----------|---------|
| `HardwareId` | Identifies the chipset vendor, device ID, and revision |
| `BiosCntl` | Controls BIOS write protection and read configuration |
| `Rcba` | Contains the Root Complex Base Address for memory mapping |
| `Gcs` | General control status register with boot BIOS straps |
| `Hsfs` | Hardware sequencing flash status register |
| `Hsfc` | Hardware sequencing flash control register |
| `Faddr` | Flash address register for SPI operations |

Sources: [pawn/chipset.h:52-190]()

## Factory Pattern Implementation

The `Chipset` class uses a factory pattern to create the appropriate chipset implementation based on the detected hardware.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Factory as "Chipset::Create"
    participant PCI as "Pci Instance"
    participant Derived as "Derived Chipset"
    
    Client->>PCI: Create()
    PCI-->>Client: Pci instance
    Client->>Factory: Create(pci, hardware_id)
    Factory->>PCI: ReadConfigUint16(pci::kVidRegister)
    PCI-->>Factory: Vendor ID
    Factory->>PCI: ReadConfigUint16(pci::kDidRegister)
    PCI-->>Factory: Device ID
    Factory->>PCI: ReadConfigUint8(pci::kRidRegister)
    PCI-->>Factory: Revision ID
    
    Note over Factory: Check Intel vendor ID (0x8086)
    
    Factory->>Factory: Try each chipset implementation
    Factory->>Derived: SupportsDevice(hardware_id)
    Derived-->>Factory: true/false
    
    Note over Factory: Create appropriate instance
    
    Factory-->>Client: Concrete chipset implementation
```

The `Create` method:
1. Reads the PCI configuration space to obtain the chipset hardware ID
2. Verifies the vendor is Intel (vendor ID 0x8086)
3. Tries each chipset implementation to find one that supports the detected hardware
4. Returns the appropriate concrete implementation or an error

Sources: [pawn/chipset.cc:36-71]()

## Memory Mapping

The `Chipset` class provides methods for mapping the Root Complex Register Block (RCRB) in physical memory, which contains the SPI flash controller registers.

```mermaid
graph TD
    subgraph "Memory Mapping Flow"
        Client["Client Code"]
        ReadRcba["ReadRcbaRegister()"]
        MapRootComplex["MapRootComplex(rcba)"]
        PhysMemCreate["PhysicalMemory::Create()"]
        rcrb_mem["rcrb_mem_ (memory mapping)"]
    end

    Client -->|"1. Get RCBA"| ReadRcba
    ReadRcba -->|"2. Return Rcba structure"| Client
    Client -->|"3. Pass Rcba"| MapRootComplex
    MapRootComplex -->|"4. Check enable bit"| MapRootComplex
    MapRootComplex -->|"5. Map physical memory"| PhysMemCreate
    PhysMemCreate -->|"6. Store memory mapping"| rcrb_mem
    MapRootComplex -->|"7. Return status"| Client
```

The memory mapping process:
1. The RCBA register is read from PCI configuration space
2. The value is passed to `MapRootComplex()` which:
   - Verifies the enable bit is set
   - Maps the physical memory region starting at the base address (typically 16 KB)
   - Stores the memory mapping for use by other methods

Sources: [pawn/chipset.cc:77-96](), [pawn/chipset.h:210-212]()

## SPI Flash Access

The key functionality of the `Chipset` interface is reading the SPI flash memory to extract BIOS firmware. This is done through hardware sequencing.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Chipset as "Chipset Implementation"
    participant Memory as "Physical Memory"
    participant Flash as "SPI Flash"
    
    Client->>Chipset: ReadSpiWithHardwareSequencing(addr, size, block_size, callbacks)
    Chipset->>Chipset: ReadHsfsRegister()
    
    Note over Chipset: Check if SPI cycle in progress
    
    loop For each block
        Chipset->>Chipset: ReadHsfsRegister()
        Chipset->>Chipset: Clear status bits
        Chipset->>Memory: WriteHsfsRegister(hsfs)
        
        Chipset->>Chipset: ReadFaddrRegister()
        Chipset->>Chipset: Set flash linear address
        Chipset->>Memory: WriteFaddrRegister(faddr)
        
        Chipset->>Chipset: ReadHsfcRegister()
        Chipset->>Chipset: Set data byte count, cycle type
        Chipset->>Memory: WriteHsfcRegister(hsfc)
        
        Note over Chipset, Flash: Hardware performs SPI read
        
        loop Until flash_cycle_done
            Chipset->>Memory: Read HSFS register
            Memory-->>Chipset: HSFS value
        end
        
        alt Flash cycle error
            Chipset->>Client: Call block_read_error callback
        else No error
            loop For each 32-bit word
                Chipset->>Memory: ReadFdataNRegister(i)
                Memory-->>Chipset: Flash data
            end
            Chipset->>Client: Call block_read callback
        end
    end
    
    Chipset->>Client: Call block_read_done callback
    Chipset-->>Client: Return status
```

The `ReadSpiWithHardwareSequencing` method:
1. Checks if an SPI cycle is already in progress
2. For each block to be read:
   - Clears status bits in the HSFS register
   - Sets the flash address in the FADDR register
   - Configures and initiates the read cycle in the HSFC register
   - Polls the HSFS register until the cycle completes
   - Reads data from the FDATA registers
   - Calls the appropriate callback with the read data
3. Calls the completion callback when all blocks are read

Sources: [pawn/chipset.cc:98-175](), [pawn/chipset.h:229-243]()

## Register Interface

The `Chipset` class defines a comprehensive interface for reading and writing various chipset registers. These are implemented by the derived chipset-specific classes.

| Category | Methods |
|----------|---------|
| PCI Configuration Space | `ReadBiosCntlRegister()`, `ReadRcbaRegister()` |
| Root Complex | `ReadGcsRegister()` |
| SPI Flash | `ReadBfprRegister()`, `ReadHsfsRegister()`, `ReadHsfcRegister()`, `ReadFaddrRegister()`, `ReadFdataNRegister()`, `ReadFrapRegister()`, `ReadFregNRegister()`, `ReadPrNRegister()`, `ReadSsfsRegister()`, `ReadSsfcRegister()` |
| Register Writing | `WriteHsfsRegister()`, `WriteHsfcRegister()`, `WriteFaddrRegister()`, `WriteSsfsRegister()`, `WriteSsfcRegister()` |

These methods abstract the details of register layout and bit manipulation, providing a clean interface for the client code.

Sources: [pawn/chipset.h:206-228](), [pawn/chipset.h:261-265]()

## Usage Example

```mermaid
graph TD
    subgraph "Typical Usage Flow"
        Init["1. Initialize Pci"]
        CreateChipset["2. Create chipset instance"]
        ReadRcba["3. Read RCBA register"]
        MapMem["4. Map root complex"]
        ReadGcs["5. Read GCS register"]
        CheckBios["6. Check Boot BIOS Straps"]
        ReadSpi["7. Read SPI flash"]
        SaveData["8. Save BIOS firmware"]
    end
    
    Init --> CreateChipset
    CreateChipset --> ReadRcba
    ReadRcba --> MapMem
    MapMem --> ReadGcs
    ReadGcs --> CheckBios
    CheckBios --> ReadSpi
    ReadSpi --> SaveData
```

A typical usage pattern for the `Chipset` interface:

```
// Get access to PCI
auto pci = Pci::Create();

// Get an instance of Chipset for the current hardware
Chipset::HardwareId hw_id;
auto chipset = Chipset::Create(*pci, hw_id);

// Read the RCBA register and map the root complex
auto rcba = chipset->ReadRcbaRegister();
chipset->MapRootComplex(rcba);

// Read the GCS register to determine if BIOS is in SPI flash
auto gcs = chipset->ReadGcsRegister();
if (gcs.boot_bios_straps != Chipset::BootBiosStraps::kBbsSpi) {
  // BIOS is not in SPI flash
  return;
}

// Read the SPI flash with hardware sequencing
chipset->ReadSpiWithHardwareSequencing(
    0,                  // Flash address
    bios_size,          // Size to read
    64,                 // Block size
    ProcessData,        // Data callback
    HandleReadError,    // Error callback
    ReadComplete);      // Completion callback
```

Sources: [pawn/chipset.h:15-34](), [pawn/chipset.cc:36-71](), [pawn/chipset.cc:98-175]()

---

