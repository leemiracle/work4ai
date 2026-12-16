<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · page 5 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/CMakeLists.txt](pawn/CMakeLists.txt)
- [pawn/bits.h](pawn/bits.h)
- [pawn/bits_test.cc](pawn/bits_test.cc)
- [pawn/chipset.h](pawn/chipset.h)

</details>



This guide provides essential information for developers who want to contribute to or extend the Pawn BIOS firmware extraction tool. It covers the codebase structure, key abstractions, and how to implement new features such as support for additional chipsets.

For a high-level overview of Pawn's architecture, refer to the [Architecture](#4) page. If you need information on building and installing Pawn, see the [Building and Installation](#2) guide.

## Codebase Organization

Pawn is organized into distinct libraries, each with a specific responsibility in the firmware extraction process. Understanding this modular structure is essential for working with the codebase.

### Library Structure

```mermaid
graph TD
    subgraph "Library Organization"
        pawn_base["pawn_base"]
        pawn_bits["pawn_bits"]
        pawn_memory["pawn_memory"]
        pawn_pci["pawn_pci"]
        pawn_chipsets["pawn_chipsets"]
        pawn_executable["pawn (executable)"]
        
        pawn_bits --> pawn_base
        pawn_memory --> pawn_base
        pawn_pci --> pawn_base
        pawn_pci --> pawn_bits
        
        pawn_chipsets --> pawn_base
        pawn_chipsets --> pawn_bits
        pawn_chipsets --> pawn_memory
        pawn_chipsets --> pawn_pci
        
        pawn_executable --> pawn_chipsets
        pawn_executable --> pawn_memory
        pawn_executable --> pawn_pci
    end
```

Sources: [pawn/CMakeLists.txt:17-101]()

The diagram shows the dependency relationships between Pawn's libraries:

| Library | Purpose | Key Files |
|---------|---------|-----------|
| pawn_base | Common utilities and base functionality | - |
| pawn_bits | Bit manipulation utilities | bits.h |
| pawn_memory | Physical memory access | physical_memory.h, physical_memory.cc |
| pawn_pci | PCI configuration space access | pci.h, pci.cc |
| pawn_chipsets | Chipset abstraction and implementations | chipset.h, chipset_*.h, chipset_*.cc |
| pawn (executable) | Main application entry point | pawn.cc |

## Core Abstractions

### Chipset Abstraction

The `Chipset` class provides a unified interface for interacting with different Intel chipsets. This abstraction is the core of Pawn's extensibility, allowing support for new chipsets to be added without changing the main extraction logic.

```mermaid
classDiagram
    class "Chipset" {
        <<abstract>>
        +static Create(Pci&, HardwareId&)
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +MapRootComplex(Rcba&)
        +ReadGcsRegister()
        +ReadSpiWithHardwareSequencing()
        #SpiBar(int) virtual
    }
    
    class "IntelIch8Chipset" {
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
    }
    
    class "IntelIch9Chipset" {
        +SupportsDevice()
    }
    
    class "Other Chipsets" {
        +Implementation specific methods
    }
    
    Chipset <|-- "IntelIch8Chipset"
    "IntelIch8Chipset" <|-- "IntelIch9Chipset"
    "IntelIch9Chipset" <|-- "Other Chipsets"
```

Sources: [pawn/chipset.h:15-275]()

The `Chipset` class exposes methods for:
- Reading and writing hardware registers
- Mapping memory regions
- Extracting SPI flash content
- Handling chipset-specific behaviors

Each chipset implementation inherits from the base `Chipset` class and adds specific functionality based on the chipset's features and register layouts.

### Hardware Register Access Pattern

```mermaid
sequenceDiagram
    participant "Main Code" as main
    participant "Chipset" as chipset
    participant "PCI" as pci
    participant "Physical Memory" as mem
    
    main->>chipset: Create(pci, &hwId)
    chipset->>pci: Check device ID
    pci-->>chipset: Device information
    
    main->>chipset: ReadRcbaRegister()
    chipset->>pci: Read from PCI config space
    pci-->>chipset: RCBA value
    
    main->>chipset: MapRootComplex(rcba)
    chipset->>mem: Create(physical_offset, length)
    mem-->>chipset: Memory mapping handle
    
    main->>chipset: ReadGcsRegister()
    chipset->>mem: ReadUint32(offset)
    mem-->>chipset: Register value
    chipset-->>main: Parsed struct
```

Sources: [pawn/chipset.h:196-248]()

## Working with Hardware Registers and Bits

### Bit Manipulation Utilities

Pawn provides template-based bit manipulation utilities in `bits.h` that are safer and more readable than traditional macro-based approaches. These utilities are used throughout the codebase to handle hardware registers.

```mermaid
graph TD
    subgraph "bits Namespace Functions"
        raw["Raw<MSB, LSB>()
        Extract raw bit pattern"]
        value["Value<MSB, LSB>()
        Extract shifted bit value"]
        test["Test<BIT>()
        Test if bit is set"]
        set["Set<MSB, LSB>()
        Construct bit pattern"]
    end
    
    register["Hardware Register (uint32_t)"] --> |"Extract fields"| raw
    register --> |"Get field value"| value
    register --> |"Check flag"| test
    
    fieldValue["Field Value"] --> |"Create register value"| set
    set --> updatedRegister["Updated Register Value"]
```

Sources: [pawn/bits.h:15-71](), [pawn/bits_test.cc:1-32]()

The bit manipulation utilities include:

| Function | Purpose | Example |
|----------|---------|---------|
| `Raw<MSB, LSB>()` | Extract the raw (unshifted) bit pattern | `bits::Raw<15>(0xFFFF) == 0x8000` |
| `Value<MSB, LSB>()` | Extract shifted bit value | `bits::Value<6, 2>(0xFF) == 0x1F` |
| `Test<BIT>()` | Test if specific bit is set | `bits::Test<15>(0xFFFF) == true` |
| `Set<MSB, LSB>()` | Construct a bit pattern | `bits::Set<6, 2>(0x1F) == 0x7C` |

These utilities make the code more readable when working with hardware registers. For example, instead of writing:

```
uint32_t value = (register_value >> 2) & 0x1F;  // Extract bits 6:2
```

You can write:

```
uint32_t value = bits::Value<6, 2>(register_value);
```

## Adding Support for New Chipsets

To add support for a new Intel chipset, follow these steps:

1. Create a new chipset implementation class that inherits from the appropriate base class
2. Implement the required virtual methods
3. Update the factory method in `chipset.cc` to detect and instantiate your new chipset

### Chipset Implementation Pattern

```mermaid
flowchart TD
    subgraph "Adding New Chipset Support"
        start["Identify chipset PCI IDs"]
        create["Create new chipset_*.h/cc files"]
        inherit["Inherit from closest existing chipset"]
        implement["Implement virtual methods"]
        factory["Update Chipset::Create factory method"]
        test["Test with actual hardware"]
    end
    
    start --> create --> inherit --> implement --> factory --> test
```

Sources: [pawn/chipset.h:50-271](), [pawn/CMakeLists.txt:58-82]()

When implementing a new chipset, you'll need to:

1. Define register layouts specific to your chipset
2. Implement methods to read/write those registers
3. Handle any quirks or special behaviors

### Key Methods to Implement

When adding a new chipset class, you'll need to implement these key methods:

| Method | Purpose |
|--------|---------|
| `SupportsDevice()` | Determine if this chipset implementation supports the detected hardware |
| `SpiBar()` | Return the SPI BAR offset for your chipset |
| `ReadXxxRegister()` | Implement register-specific read methods |
| `WriteXxxRegister()` | Implement register-specific write methods |

## Testing Chipset Implementations

Testing your chipset implementation is critical. Pawn uses GoogleTest for unit testing, but testing chipset implementations often requires actual hardware.

```mermaid
flowchart TD
    subgraph "Testing Strategy"
        unit["Unit tests
        For bit manipulation"]
        
        hardware["Hardware testing
        With actual chipsets"]
        
        simulation["Optional: Register simulation
        For basic testing"]
    end
    
    unit --> integration["Integration testing"]
    simulation --> integration
    integration --> hardware
```

Sources: [pawn/bits_test.cc:1-32](), [pawn/CMakeLists.txt:25-34]()

## BIOS Extraction Flow

Understanding the full extraction flow is essential when extending Pawn:

```mermaid
sequenceDiagram
    participant "Pawn Main" as main
    participant "Chipset" as chipset
    participant "Hardware" as hw
    
    main->>chipset: Create()
    main->>chipset: ReadRcbaRegister()
    main->>chipset: MapRootComplex()
    main->>chipset: ReadGcsRegister()
    
    Note over main,chipset: Verify BIOS is in SPI flash
    
    main->>chipset: Read SPI registers (HSFS, BFPR, etc.)
    
    main->>chipset: ReadSpiWithHardwareSequencing()
    
    loop For each block
        chipset->>hw: Set up registers (FADDR, HSFC)
        chipset->>hw: Initiate read
        chipset->>hw: Poll for completion
        hw-->>chipset: Flash data
        chipset-->>main: Block data
        main->>main: Write to output file
    end
```

Sources: [pawn/chipset.h:229-243]()

## Contribution Guidelines

When contributing to Pawn:

1. Follow the existing code style
2. Add appropriate comments, especially for hardware-specific behavior
3. Add tests where possible
4. Document register layouts and behaviors based on Intel datasheets
5. Be explicit about which chipsets your code supports

### Handling Hardware-Specific Register Layouts

Always reference the appropriate Intel datasheets when implementing register access code:

| Chipset Family | Example Datasheet |
|----------------|-------------------|
| ICH8/9/10 | "Intel I/O Controller Hub 9 (ICH9) Family Datasheet" |
| 6/7 Series | "Intel 7 Series Chipset Family Platform Controller Hub (PCH)" |
| 8/9 Series | "Intel 8 Series/C220 Series Chipset Family Platform Controller Hub (PCH)" |

## Debugging Techniques

When debugging chipset interactions:

1. Use the `--verbose` flag to enable detailed logging
2. Check hardware datasheets for register behaviors
3. Compare with known-working chipsets for similar behavior
4. Use binary tools to verify extracted firmware images

Remember that working with hardware registers requires careful attention to detail, as incorrect access patterns can cause system instability.

---

