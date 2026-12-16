<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · extra page ICH Chipsets · fetched 2026-11-16 -->

# ICH Chipsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset_intel_6_series.h](pawn/chipset_intel_6_series.h)
- [pawn/chipset_intel_7_series.h](pawn/chipset_intel_7_series.h)
- [pawn/chipset_intel_9_series.h](pawn/chipset_intel_9_series.h)
- [pawn/chipset_intel_ich10.h](pawn/chipset_intel_ich10.h)
- [pawn/chipset_intel_ich8.cc](pawn/chipset_intel_ich8.cc)
- [pawn/chipset_intel_ich8.h](pawn/chipset_intel_ich8.h)
- [pawn/chipset_intel_ich9.h](pawn/chipset_intel_ich9.h)

</details>



This page documents the support for Intel ICH (I/O Controller Hub) chipsets in pawn, specifically covering the ICH8, ICH9, and ICH10 series. These chipsets are the earlier generations of Intel's southbridge controllers that provide access to the system's SPI flash memory where the BIOS firmware is stored. For information about newer Intel chipsets, see [Series Chipsets](#4.3.2).

## Overview of ICH Chipsets

The Intel ICH chipsets are I/O controller hubs that were commonly used in Intel-based systems from approximately 2007 to 2010. They provide the interface between the CPU and various I/O devices, including the SPI flash memory that stores the system's BIOS firmware.

In the pawn architecture, the ICH chipset classes provide the implementation for accessing and reading BIOS firmware from the SPI flash on systems equipped with these chipsets.

```mermaid
graph TD
    subgraph "ICH Chipset Support in Pawn"
        User["User"] --> |executes| Pawn["Pawn Tool"]
        Pawn --> ChipsetDetection["Chipset Detection"]
        ChipsetDetection --> |creates| ICHChipset["ICH Chipset Handler"]
        ICHChipset --> |reads registers| SPI["SPI Flash Controller"]
        SPI --> |extracts| BIOS["BIOS Firmware"]
        BIOS --> |written to| OutputFile["Output File"]
    end
```

Sources: [pawn/chipset_intel_ich8.h:1-96](), [pawn/chipset_intel_ich9.h:1-54](), [pawn/chipset_intel_ich10.h:1-46]()

## Supported Chipset Variants

Pawn supports three generations of ICH chipsets, each with multiple variants:

| Chipset | Supported Variants | Device IDs | Implementation Class |
|---------|-------------------|------------|---------------------|
| ICH8    | ICH8/ICH8R, ICH8DH, ICH8DO, ICH8M-E | 0x2810, 0x2812, 0x2814, 0x2811 | `IntelIch8Chipset` |
| ICH9    | ICH9DH, ICH9DO, ICH9R, ICH9, ICH9M-E, ICH9M | 0x2912, 0x2914, 0x2916, 0x2918, 0x2917, 0x2919 | `IntelIch9Chipset` |
| ICH10   | ICH10DO, ICH10D, ICH10R, ICH10 | 0x3A14, 0x3A1A, 0x3A16, 0x3A18 | `IntelIch10Chipset` |

Sources: [pawn/chipset_intel_ich8.h:53-61](), [pawn/chipset_intel_ich9.h:30-40](), [pawn/chipset_intel_ich10.h:28-37]()

## Class Hierarchy

The ICH chipset support in pawn is implemented using inheritance, reflecting the evolutionary nature of these chipsets. Each newer ICH chipset class inherits from the previous generation, overriding only the functionality that differs.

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
        +SupportsDevice(HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +SpiBar(int offset)
        +ReadBfprRegister()
        +ReadHsfsRegister()
        +ReadHsfcRegister()
        +ReadFaddrRegister()
    }

    class IntelIch9Chipset {
        +SupportsDevice(HardwareId&)
        +SpiBar(int offset)
    }

    class IntelIch10Chipset {
        +SupportsDevice(HardwareId&)
    }

    Chipset <|-- IntelIch8Chipset
    IntelIch8Chipset <|-- IntelIch9Chipset
    IntelIch9Chipset <|-- IntelIch10Chipset
```

Sources: [pawn/chipset_intel_ich8.h:28-92](), [pawn/chipset_intel_ich9.h:28-50](), [pawn/chipset_intel_ich10.h:26-42]()

## Key Registers and Memory Regions

ICH chipsets use a set of registers to control access to the SPI flash memory. The following are the primary registers used by pawn for BIOS firmware extraction:

### PCI Configuration Space Registers

| Register | Offset | Purpose |
|----------|--------|---------|
| BIOS Control Register (BIOS_CNTL) | 0xDC | Controls access to the BIOS flash memory |
| Root Complex Base Address Register (RCBA) | 0xF0 | Points to the memory-mapped register space for the Root Complex |

Sources: [pawn/chipset_intel_ich8.h:31-35]()

### Memory Mapped Registers

| Register | Offset | Purpose |
|----------|--------|---------|
| General Control and Status (GCS) | 0x3410 | Contains Boot BIOS Straps indicating boot device |
| BIOS Flash Primary Region (BFPR) | SpiBar + 0x00 | Defines the primary BIOS region in flash |
| Hardware Sequencing Flash Status (HSFS) | SpiBar + 0x04 | Reports status of flash operations |
| Hardware Sequencing Flash Control (HSFC) | SpiBar + 0x06 | Controls flash operations |
| Flash Address (FADDR) | SpiBar + 0x08 | Address in flash memory to read/write |
| Flash Data (FDATA0-15) | SpiBar + 0x10 | Data read from flash memory |
| Flash Region Access Permissions (FRAP) | SpiBar + 0x50 | Access permissions to flash regions |
| Flash Region (FREG0-4) | SpiBar + 0x54 | Defines regions in flash memory |
| Protected Range (PR0-4) | SpiBar + 0x74 | Defines protected ranges in flash memory |

Sources: [pawn/chipset_intel_ich8.h:37-51](), [pawn/chipset_intel_ich8.cc:41-162]()

Note: The `SpiBar` base address differs between chipset generations:
- ICH8: 0x3020
- ICH9/ICH10: 0x3800

Sources: [pawn/chipset_intel_ich8.h:83-85](), [pawn/chipset_intel_ich9.h:47-49]()

## Register Access and SPI Flash Operations

The ICH chipset classes implement methods to read and write the various SPI controller registers. These operations are critical for accessing the BIOS firmware stored in SPI flash.

```mermaid
sequenceDiagram
    participant Pawn as "Pawn Main"
    participant Chipset as "ICH Chipset"
    participant Memory as "Physical Memory"
    participant SPI as "SPI Flash"
    
    Pawn->>Chipset: ReadRcbaRegister()
    Chipset->>Memory: Read PCI config space
    Memory-->>Chipset: RCBA value
    Chipset-->>Pawn: RCBA value
    
    Pawn->>Chipset: MapRootComplex(rcba)
    Chipset->>Memory: Map /dev/mem at RCBA
    
    Pawn->>Chipset: ReadGcsRegister()
    Chipset->>Memory: Read GCS register
    Memory-->>Chipset: GCS value
    Chipset-->>Pawn: Boot BIOS Straps info
    
    Note over Pawn,Chipset: Verify BIOS is in SPI flash
    
    Pawn->>Chipset: ReadBfprRegister()
    Chipset->>Memory: Read BFPR register
    Memory-->>Chipset: BFPR value
    Chipset-->>Pawn: BIOS flash primary region
    
    loop For each block of BIOS firmware
        Pawn->>Chipset: ReadSpiWithHardwareSequencing()
        Chipset->>Memory: Write FADDR register
        Chipset->>Memory: Write HSFC register
        
        Chipset->>Memory: Poll HSFS register
        Memory-->>Chipset: HSFS value
        
        Chipset->>Memory: Read FDATA registers
        Memory-->>Chipset: SPI flash data
        Chipset-->>Pawn: BIOS data block
    end
```

Sources: [pawn/chipset_intel_ich8.cc:24-162]()

## Hardware Sequencing Process

The ICH chipsets support a "hardware sequencing" method for reading the SPI flash. This process involves:

1. Setting up the flash memory address in the FADDR register
2. Configuring the Hardware Sequencing Flash Control (HSFC) register with:
   - The operation type (read)
   - The number of bytes to read
   - The "flash cycle go" bit to start the operation
3. Polling the Hardware Sequencing Flash Status (HSFS) register for operation completion
4. Reading the data from the FDATA registers
5. Repeating for each block of the BIOS firmware

This hardware sequencing approach is implemented in the `ReadSpiWithHardwareSequencing()` method inherited from the base `Chipset` class.

Sources: [pawn/chipset_intel_ich8.cc:52-74](), [pawn/chipset_intel_ich8.cc:92-101](), [pawn/chipset_intel_ich8.cc:114-124]()

## Register Decoding Example

As an example of how register values are decoded, the BIOS Control Register (BIOS_CNTL) is processed as follows:

```
auto bios_cntl = pci().ReadConfigUint8(kBiosCntlRegister);
return {
    0,                         // Reserved, SMM_BWP on PCH platforms.
    bits::Test<4>(bios_cntl),  // TSS
    static_cast<Chipset::SpiReadConfiguration>(bits::Value<3, 2>(bios_cntl)),  // SRC
    bits::Test<1>(bios_cntl),  // BLE
    bits::Test<0>(bios_cntl),  // BWE
};
```

This extracts individual bits and bit fields from the register value:
- TSS (Top Swap Status): Bit 4
- SRC (SPI Read Configuration): Bits 3:2
- BLE (BIOS Lock Enable): Bit 1
- BWE (BIOS Write Enable): Bit 0

Sources: [pawn/chipset_intel_ich8.cc:24-34]()

## Differences Between ICH Generations

While the ICH8, ICH9, and ICH10 chipsets share much functionality, there are some key differences:

1. **SPI Base Address**: 
   - ICH8: 0x3020
   - ICH9/ICH10: 0x3800

2. **Supported Device IDs**: Each generation supports a different set of device IDs.

3. **Register Layout**: The register layout is largely consistent across generations, but there may be subtle differences in how certain bits are interpreted.

The inheritance hierarchy in the code allows these differences to be isolated to the specific chipset classes, with common functionality shared through the parent classes.

Sources: [pawn/chipset_intel_ich8.h:83-85](), [pawn/chipset_intel_ich9.h:47-49]()

---

