<!-- source: DeepWiki mcp.deepwiki.com · repo flashrom/flashrom · page 4 Hardware Platform Support · fetched 2026-11-16 -->

# Hardware Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [board_enable.c](board_enable.c)
- [cbtable.c](cbtable.c)
- [chipset_enable.c](chipset_enable.c)
- [dmi.c](dmi.c)
- [ich_descriptors.c](ich_descriptors.c)
- [internal.c](internal.c)
- [platform/memaccess.c](platform/memaccess.c)
- [print.c](print.c)
- [util/ich_descriptors_tool/ich_descriptors_tool.c](util/ich_descriptors_tool/ich_descriptors_tool.c)

</details>



## Purpose and Scope

This document describes how Flashrom detects and provides support for different hardware platforms when using the internal programmer. Hardware Platform Support is responsible for enabling flash ROM access on various motherboards and chipsets, applying board-specific configurations, and implementing safety measures to prevent accidental hardware damage.

For information about specific programmer interfaces (external devices), see [Programmer Interfaces](#6).

## Hardware Detection Architecture

Flashrom uses multiple mechanisms to identify the system hardware:

```mermaid
graph TD
    subgraph "Hardware Detection"
        DMI["DMI Detection"]
        CBTABLE["Coreboot Table"]
        PCI["PCI Enumeration"]
    end
    
    subgraph "Platform Support"
        BOARD["Board-specific Support"]
        CHIPSET["Chipset-specific Support"]
        SAFETY["Safety Mechanisms"]
    end
    
    DMI --> BOARD
    DMI --> SAFETY
    CBTABLE --> BOARD
    PCI --> CHIPSET
    
    BOARD --> FLASH["Flash Access"]
    CHIPSET --> FLASH
    SAFETY --> FLASH
```

### DMI Detection

The Desktop Management Interface (DMI) provides system information such as manufacturer, model, and chassis type. This information is crucial for identifying specific motherboards and detecting laptops.

```mermaid
flowchart TD
    DMI["DMI Initialization"] --> ReadDMI["Read DMI Table"]
    ReadDMI --> ExtractInfo["Extract System Information"]
    ExtractInfo --> StoreData["Store Vendor/Model Data"]
    ExtractData["Extract Chassis Type"] --> IsLaptop{"Chassis Type\nIndicates Laptop?"}
    IsLaptop -->|"Yes"| MarkLaptop["Mark as Laptop"]
    IsLaptop -->|"No"| MarkDesktop["Mark as Desktop"]
    IsLaptop -->|"Uncertain"| MarkUnknown["Mark as Unknown"]
```

Flashrom extracts these key fields from DMI:
- System manufacturer
- System product name 
- System version
- Baseboard manufacturer
- Baseboard product name
- Baseboard version
- Chassis type

DMI chassis type is especially important for laptop detection. The system checks whether the chassis type indicates a laptop (e.g., "Notebook", "Laptop", "Portable").

Sources: [dmi.c:50-96](), [dmi.c:395-422]()

### Coreboot Table Parsing

On systems running Coreboot, Flashrom can parse the Coreboot table to identify the mainboard vendor and model. This information is more reliable than DMI on Coreboot-based systems.

```mermaid
flowchart TD
    Start["Coreboot Table Parsing"] --> ScanMemory["Scan Memory for Table Signature"]
    ScanMemory --> TableFound{"Table Found?"}
    TableFound -->|"Yes"| ValidateTable["Validate Table Checksums"]
    TableFound -->|"No"| Exit["Return Not Found"]
    ValidateTable --> ExtractVendor["Extract Board Vendor"]
    ExtractVendor --> ExtractModel["Extract Board Model"]
    ExtractModel --> StoreInfo["Store Board Info"]
    StoreInfo --> End["Return Success"]
```

The process involves searching for the Coreboot table signature ("LBIO") in memory, validating checksums, and extracting the mainboard vendor and model information.

Sources: [cbtable.c:311-363]()

### PCI Enumeration

Flashrom uses PCI enumeration to identify chipsets by their vendor and device IDs. This information is used to determine which chipset-specific enabling functions to call.

## Board-Specific Enabling

Once the hardware is identified, Flashrom applies board-specific configurations required for flash access.

```mermaid
flowchart TD
    BoardEnable["Board Enable"] --> MatchBoard{"Match Board\nto Database?"}
    MatchBoard -->|"Found"| SelectEnableFunc["Select Board Enable Function"]
    MatchBoard -->|"Not Found"| DefaultConfig["Use Default Configuration"]
    SelectEnableFunc --> ConfigIO["Configure I/O Ports"]
    ConfigIO --> SetGPIO["Set GPIO Pins"]
    SetGPIO --> ConfigSuperIO["Configure Super I/O Chips"]
    ConfigSuperIO --> FlashAccess["Enable Flash Access"]
```

### GPIO Manipulation

Many motherboards require specific GPIO pins to be set to enable flash write access. Flashrom includes handlers for various chipsets:

- **Winbond Super I/O GPIO**: For boards using Winbond/Nuvoton Super I/O chips
- **ITE Super I/O GPIO**: For boards using ITE Super I/O controllers
- **Intel chipset GPIO**: For Intel chipset-based motherboards
- **NVIDIA chipset GPIO**: For NVIDIA chipset-based motherboards
- **VIA chipset GPIO**: For VIA chipset-based motherboards
- **AMD chipset GPIO**: For AMD chipset-based motherboards

For example, here's how GPIO manipulation typically works for a Winbond Super I/O:

```mermaid
sequenceDiagram
    participant App as Flashrom
    participant SIO as Super I/O
    participant GPIO as GPIO Pin
    participant Flash as Flash Chip
    
    App->>SIO: Enter Configuration Mode
    App->>SIO: Select GPIO Logical Device
    App->>SIO: Enable GPIO Function
    App->>SIO: Set GPIO as Output
    App->>SIO: Set GPIO Level (High/Low)
    App->>SIO: Exit Configuration Mode
    SIO->>GPIO: Change Signal Level
    GPIO->>Flash: Enable Write Access
```

Sources: [board_enable.c:39-83](), [board_enable.c:153-450]()

### Super I/O Support

Super I/O chips often control flash write-protection and chip-select signals. Flashrom supports numerous Super I/O chips from vendors including:

- Winbond/Nuvoton (W83627, W83697, etc.)
- ITE (IT8705F, IT8712F, etc.)
- SMSC/Microchip
- Fintek

Flashrom includes functions to enter configuration mode, modify registers, and set up flash access for these Super I/O chips.

Sources: [board_enable.c:604-722]()

## Chipset-Specific Enabling

Different chipsets require specific configuration to enable flash access.

```mermaid
flowchart TD
    ChipsetEnable["Chipset Enable"] --> DetectChipset["Detect Chipset"]
    DetectChipset --> SelectHandler["Select Chipset Handler"]
    SelectHandler --> ConfigMemory["Configure Memory Mapping"]
    ConfigMemory --> DisableWP["Disable Write Protection"]
    DisableWP --> SetupSPI["Setup SPI/LPC/FWH Interface"]
    SetupSPI --> FlashAccess["Enable Flash Access"]
```

### Intel Chipset Support

Intel chipsets are extensively supported, with handlers for:

- Intel ICH series (ICH7-ICH10)
- Intel 5/6/7/8/9/100/300/400/500/600/700 series chipsets
- Intel Apollo Lake, Bay Trail, and other SoCs

For Intel chipsets with SPI flash, Flashrom configures:

1. BIOS Control Register (BIOS_CNTL) to enable write access
2. Flash Descriptor to determine flash regions
3. SPI Controller for communication with the flash chip

Sources: [chipset_enable.c:264-379](), [chipset_enable.c:779-838]()

### AMD, NVIDIA, and Other Chipsets

Flashrom also supports various non-Intel chipsets:

- AMD chipsets (SB600, etc.)
- NVIDIA chipsets (nForce series)
- VIA chipsets (VT823x, etc.)
- SiS chipsets
- ALi chipsets

Each chipset has specific registers and configuration sequences to enable flash access.

Sources: [chipset_enable.c:45-216]()

## ICH Descriptor Support

Intel platforms since ICH8 use a flash descriptor that defines flash regions and access permissions.

```mermaid
graph TD
    subgraph "Flash Descriptor Structure"
        FLVALSIG["Flash Valid Signature"]
        FLMAP["Flash Map Registers"]
        COMPONENT["Component Section"]
        REGION["Region Section"]
        MASTER["Master Section"]
    end
    
    FLVALSIG --> FLMAP
    FLMAP --> COMPONENT
    FLMAP --> REGION
    FLMAP --> MASTER
    
    REGION --> BIOS["BIOS Region"]
    REGION --> ME["Management Engine Region"]
    REGION --> GBE["GbE Region"]
    REGION --> PLATFORM["Platform Region"]
    
    MASTER --> HOST["Host CPU Access Rights"]
    MASTER --> ME_ACCESS["ME Access Rights"]
    MASTER --> GBE_ACCESS["GbE Access Rights"]
```

Flashrom parses this descriptor to determine:
- Flash regions (BIOS, ME, GbE, Platform, etc.)
- Region access permissions
- Flash component parameters
- Boot configuration

Sources: [ich_descriptors.c:40-75](), [ich_descriptors.c:138-173]()

## Laptop Detection and Safety Mechanisms

Laptops require special handling due to the risks of flash operations on these platforms.

```mermaid
flowchart TD
    LaptopDetect["Laptop Detection"] --> DMICheck["Check DMI Chassis Type"]
    DMICheck --> IsLaptop{"Laptop\nChassis Type?"}
    IsLaptop -->|"Yes"| DefiniteLaptop["Mark as Laptop"]
    IsLaptop -->|"No"| DefiniteDesktop["Mark as Desktop"]
    IsLaptop -->|"Unknown"| KnownModel{"Known Laptop\nModel?"}
    KnownModel -->|"Yes"| DefiniteLaptop
    KnownModel -->|"No"| UnsureLaptop["Mark as Uncertain"]
    
    DefiniteLaptop --> DisableBuses["Disable Internal Buses"]
    UnsureLaptop --> DisableBuses
    DisableBuses --> Override{"User Override?"}
    Override -->|"Yes"| ShowWarning["Show Warning Message"]
    Override -->|"No"| RestrictedMode["Restricted Operations"]
    ShowWarning --> AllowAccess["Allow Flash Access"]
```

### Laptop Detection Logic

Flashrom identifies laptops through:
1. **DMI chassis type** - Checks if the chassis is identified as "Laptop," "Notebook," "Portable," etc.
2. **Known laptop model database** - Compares against a database of known laptop models
3. **Uncertain cases** - When the chassis type is not specific enough, it defaults to caution

### Safety Measures

To prevent accidental damage to laptops:
1. Internal buses are disabled by default on detected laptops
2. Explicit override is required through command-line options
3. Clear warnings are displayed about the risks

Sources: [internal.c:108-140](), [internal.c:231-232](), [dmi.c:74-94]()

## Initialization Workflow

The overall hardware platform support workflow follows this sequence:

```mermaid
sequenceDiagram
    participant User as User
    participant Internal as Internal Programmer
    participant Detection as Hardware Detection
    participant Board as Board Enabler
    participant Chipset as Chipset Enabler
    participant Flash as Flash Access
    
    User->>Internal: Initialize
    Internal->>Detection: Detect Hardware Platform
    Detection->>Detection: Check DMI Data
    Detection->>Detection: Parse Coreboot Table
    Detection->>Detection: Enumerate PCI Devices
    Detection-->>Internal: Return Platform Info
    
    Internal->>Internal: Check for Laptop
    Internal->>Chipset: Enable Chipset Flash Access
    Chipset-->>Internal: Report Status
    
    Internal->>Board: Enable Board-specific Configuration
    Board-->>Internal: Report Status
    
    alt Is Laptop without Override
        Internal->>Flash: Restrict Access
    else Not Laptop or Override Set
        Internal->>Flash: Full Access
    end
    
    Internal->>User: Report Status and Warnings
```

This sequence ensures that Flashrom is properly configured for the specific hardware platform before performing any flash operations.

Sources: [internal.c:142-271]()

## Final Notes

The hardware platform support subsystem is crucial for Flashrom's operation with the internal programmer. It ensures flash operations are performed safely and correctly on the wide variety of supported hardware.

Users should be aware that:
1. Not all hardware platforms are fully supported
2. Laptop detection is not perfect - always verify your system type
3. Using force parameters can bypass safety measures but significantly increases risk

Sources: [internal.c:108-140]()

---

