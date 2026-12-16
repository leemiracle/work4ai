<!-- source: DeepWiki mcp.deepwiki.com · repo google/pawn · extra page Series Chipsets · fetched 2026-11-16 -->

# Series Chipsets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pawn/chipset_intel_6_series.cc](pawn/chipset_intel_6_series.cc)
- [pawn/chipset_intel_6_series.h](pawn/chipset_intel_6_series.h)
- [pawn/chipset_intel_7_series.h](pawn/chipset_intel_7_series.h)
- [pawn/chipset_intel_8_series.cc](pawn/chipset_intel_8_series.cc)
- [pawn/chipset_intel_8_series.h](pawn/chipset_intel_8_series.h)
- [pawn/chipset_intel_9_series.h](pawn/chipset_intel_9_series.h)
- [pawn/chipset_intel_ich10.h](pawn/chipset_intel_ich10.h)
- [pawn/chipset_intel_ich8.h](pawn/chipset_intel_ich8.h)
- [pawn/chipset_intel_ich9.h](pawn/chipset_intel_ich9.h)

</details>



This document provides detailed technical information about Intel's 6, 7, 8, and 9 Series chipsets as implemented in the pawn codebase. It covers the class hierarchy, supported devices, register interfaces, and implementation details specific to these modern Intel chipset families. For information about older Intel chipsets (ICH8, ICH9, ICH10), see [ICH Chipsets](#4.3.1).

## Class Hierarchy

The Series chipsets in pawn follow an inheritance pattern that reflects Intel's incremental architectural evolution, with each newer chipset class inheriting from its predecessor:

```mermaid
classDiagram
    class Chipset {
        <<abstract>>
        +ReadBiosCntlRegister()
        +ReadRcbaRegister()
        +ReadGcsRegister()
        +ReadBfprRegister()
    }
    
    class IntelIch8Chipset {
        +SpiBar(offset)
    }
    
    class IntelIch9Chipset {
        +SpiBar(offset)
    }
    
    class IntelIch10Chipset
    
    class Intel6SeriesChipset {
        +ReadBiosCntlRegister()
        +ReadGcsRegister()
    }
    
    class Intel7SeriesChipset
    
    class Intel8SeriesChipset {
        +ReadGcsRegister()
        +IsIntegratedIo()
    }
    
    class Intel9SeriesChipset {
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

Sources: [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h]()

## Supported Device IDs

Each chipset class implements the static `SupportsDevice()` method to identify the specific Intel chipset models it supports:

```mermaid
graph TD
    subgraph "Series Chipsets Support"
        Intel6["Intel6SeriesChipset"] --> |supports| ID6["Device IDs:<br/>1C44-1C56, 1C5C,<br/>1D40, 1D41 (X79)"]
        Intel7["Intel7SeriesChipset"] --> |supports| ID7["Device IDs:<br/>1E44-1E4A (Desktop),<br/>1E53-1E5F (Mobile)"]
        Intel8["Intel8SeriesChipset"] --> |supports| ID8["Device IDs:<br/>8C41-8C56, 8C5C (Desktop),<br/>9C41-9C4F (Mobile/Integrated)"]
        Intel9["Intel9SeriesChipset"] --> |supports| ID9["Device IDs:<br/>8CC2-8CC6 (Desktop),<br/>9CC1-9CC9 (Mobile/Integrated)"]
    end
```

Sources: [pawn/chipset_intel_6_series.h:28-39](), [pawn/chipset_intel_7_series.h:28-41](), [pawn/chipset_intel_8_series.h:39-52](), [pawn/chipset_intel_9_series.h:43-49]()

## Intel 6 Series Chipset

The Intel 6 Series chipset represents Intel's move to a more integrated platform design. This implementation inherits from the ICH10 chipset but overrides key register access methods.

Key features:
- Supports various 6 Series models including Z68, P67, H67, and X79 Express
- Redefines the BIOS Control and GCS register access methods
- Aligns with Intel's May 2011 datasheet (document number 324645-006)

### BIOS Control Register

```c
Chipset::BiosCntl Intel6SeriesChipset::ReadBiosCntlRegister() {
  auto bios_cntl = pci().ReadConfigUint8(kBiosCntlRegister);
  return {
      bits::Test<5>(bios_cntl),  // SMM_BWP
      bits::Test<4>(bios_cntl),  // TSS
      static_cast<Chipset::SpiReadConfiguration>(bits::Value<3, 2>(
          bios_cntl)),           // SRC, these bits map directly for 6 Series
      bits::Test<1>(bios_cntl),  // BLE
      bits::Test<0>(bios_cntl),  // BWE
  };
}
```

Sources: [pawn/chipset_intel_6_series.cc:23-33](), [pawn/chipset_intel_6_series.h:45-46]()

### General Control and Status (GCS) Register

```c
Chipset::Gcs Intel6SeriesChipset::ReadGcsRegister() {
  auto gcs = rcrb_mem()->ReadUint32(kGcsRegister);
  return {
      static_cast<Chipset::BootBiosStraps>(
          bits::Value<11, 10>(gcs)),  // BBS, 6-Series, these bits map directly.
      bits::Test<0>(gcs),             // BILD
  };
}
```

Sources: [pawn/chipset_intel_6_series.cc:35-42](), [pawn/chipset_intel_6_series.h:46]()

## Intel 7 Series Chipset

The Intel 7 Series chipset represents an evolutionary update to the 6 Series. In the pawn implementation, it inherits all functionality from the 6 Series chipset without overriding any methods.

Key features:
- Supports Z77, Z75, H77, Q77, Q75, B75 (desktop models)
- Supports QM77, QS77, HM77, HM76, HM75, HM70, UM77, NM70 (mobile models)
- Based on Intel 7 Series / C216 Chipset Datasheet (document number 326776-003)

Sources: [pawn/chipset_intel_7_series.h:28-46]()

## Intel 8 Series Chipset

The Intel 8 Series chipset introduced support for Integrated I/O on processor packages, requiring special handling for various register layouts.

### Integrated I/O Detection

The 8 Series chipset implementation adds methods to detect and handle integrated I/O variations:

```c
static constexpr bool IsIntegratedIo(uint16_t device) {
  // Device ids were taken from the mobile datasheet, page 63.
  return (device == 0x9C41 /* Engineering Sample */ ||
          device == 0x9C43 /* QM87 Premium (i.e. HP EliteBook 840 G1) */ ||
          device == 0x9C45 /* Base SKU */);
}
```

This is used by the overridden `ReadGcsRegister()` method to handle different register layouts:

```mermaid
flowchart TD
    Start["ReadGcsRegister()"] --> ReadGcs["Read GCS register from RCRB"]
    ReadGcs --> CheckIntegrated{"IsIntegratedIo()?"}
    CheckIntegrated -->|"Yes (Mobile)"| Integrated["Use 1-bit BBS mapping<br/>from bit 10 only"]
    CheckIntegrated -->|"No (Desktop)"| Desktop["Use 2-bit BBS mapping<br/>from bits 10-11"]
    Integrated --> ReturnGcs["Return GCS structure"]
    Desktop --> ReturnGcs
```

Sources: [pawn/chipset_intel_8_series.h:32-37](), [pawn/chipset_intel_8_series.h:60-62](), [pawn/chipset_intel_8_series.cc:23-38]()

### Boot BIOS Straps (BBS) Handling

The 8 Series implementation contains special handling for Boot BIOS Straps (BBS) interpretation based on whether the chipset is integrated or discrete:

```c
Chipset::Gcs Intel8SeriesChipset::ReadGcsRegister() {
  auto gcs = rcrb_mem()->ReadUint32(kGcsRegister);
  constexpr Chipset::BootBiosStraps kBootBiosStraps[] = {
      Chipset::kBbsLpc, Chipset::kBbsReserved, Chipset::kBbsReserved,
      Chipset::kBbsSpi};
  constexpr Chipset::BootBiosStraps kIntegratedIoBootBiosStrap[] = {
      Chipset::kBbsSpi, Chipset::kBbsLpc};
  return {
      // Integrated on-processor chipsets only use 1-bit for BBS.
      IsIntegratedIo()
          ? kIntegratedIoBootBiosStrap[bits::Value<10>(
                gcs)] /* See Mobile p. 351 */
          : kBootBiosStraps[bits::Value<11, 10>(gcs)] /* See p. 358 */,
      bits::Test<0>(gcs),  // BILD
  };
}
```

Sources: [pawn/chipset_intel_8_series.cc:23-38]()

## Intel 9 Series Chipset

The Intel 9 Series chipset continues the evolution with additional integrated I/O variants. In the pawn implementation, it inherits from the 8 Series chipset and extends the `IsIntegratedIo()` method to support 9 Series device IDs.

Key features:
- Supports Z97, H97, and engineering samples (desktop models)
- Supports various U-Processor and M-Processor integrated variants
- Based on Intel 9 Series Chipset Datasheet (document number 330550-001)

### Extended Integrated I/O Detection

```c
static constexpr bool IsIntegratedIo(uint16_t device) {
  // Device ids were taken from the mobile datasheet, page 63.
  return (device == 0x9CC1 /* Engineering Sample, U-Processor */ ||
          device == 0x9CC2 /* Engineering Sample, U-Processor */ ||
          device == 0x9CC3 /* Premium SKU, U-Processor */ ||
          device == 0x9CC5 /* Base SKU, U-Processor */ ||
          device == 0x9CC6 /* Engineering Sample, M-Processor */ ||
          device == 0x9CC7 /* Premium SKU, M-Processor */ ||
          device == 0x9CC9 /* Base SKU, M-Processor */);
}
```

Sources: [pawn/chipset_intel_9_series.h:32-41](), [pawn/chipset_intel_9_series.h:56-60]()

## Series Chipset Implementation Patterns

The Series chipsets follow several implementation patterns in the pawn codebase:

1. **Incremental Inheritance**: Each chipset builds upon its predecessor, overriding only the methods that need modification
2. **Static Device Detection**: Each chipset class provides a static `SupportsDevice()` method to identify supported hardware
3. **Register Access Abstraction**: Methods like `ReadBiosCntlRegister()` and `ReadGcsRegister()` abstract register access details
4. **Specialized Handling**: Later chipsets implement special cases for integrated I/O variants

```mermaid
graph TD
    subgraph "BIOS Firmware Extraction Flow"
        Detect["Detect Chipset<br/>via PCI vendor/device ID"] --> Create["Create appropriate<br/>chipset instance"]
        Create --> ReadRegs["Read chipset registers<br/>BIOS_CNTL, RCBA, GCS"]
        ReadRegs --> CheckBBS["Check Boot BIOS Straps<br/>in GCS register"]
        CheckBBS --> CheckSPI["Verify BIOS is in SPI"]
        CheckSPI --> Extract["Extract firmware using<br/>Hardware Sequencing"]
    end

    subgraph "Register Access Patterns"
        Intel6Regs["Intel6SeriesChipset<br/>ReadBiosCntlRegister()<br/>ReadGcsRegister()"] --> Intel7Regs["Intel7SeriesChipset<br/>(inherits register access)"]
        Intel7Regs --> Intel8Regs["Intel8SeriesChipset<br/>ReadGcsRegister()<br/>(specialized for integrated IO)"]
        Intel8Regs --> Intel9Regs["Intel9SeriesChipset<br/>(inherits register access)"]
    end
```

Sources: [pawn/chipset_intel_6_series.cc](), [pawn/chipset_intel_8_series.cc](), [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h]()

## Register Layout Differences

Series chipsets show some key differences in register layouts and interpretations:

| Register | 6/7 Series | 8 Series (Desktop) | 8/9 Series (Integrated) |
|----------|------------|--------------------|-----------------------|
| GCS (Boot BIOS Straps) | Bits 11-10 | Bits 11-10 | Bit 10 only |
| BIOS Control | Standard layout | Standard layout | Standard layout |
| SPI BAR offset | Same as ICH9/10 | Same as ICH9/10 | Same as ICH9/10 |

Sources: [pawn/chipset_intel_6_series.cc](), [pawn/chipset_intel_8_series.cc]()

## Summary

The Intel Series chipsets (6, 7, 8, and 9 Series) form a natural evolution in the pawn codebase's chipset support, building upon the older ICH chipsets. The implementation leverages inheritance to minimize code duplication while handling special cases for newer integrated variants. The class hierarchy and method overrides reflect Intel's architectural changes across chipset generations, particularly the shift toward integrated I/O controllers within the processor package in later generations.

Sources: [pawn/chipset_intel_6_series.h](), [pawn/chipset_intel_7_series.h](), [pawn/chipset_intel_8_series.h](), [pawn/chipset_intel_9_series.h](), [pawn/chipset_intel_6_series.cc](), [pawn/chipset_intel_8_series.cc]()

---

