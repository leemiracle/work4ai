<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · extra page GUID Discovery and Categorization · fetched 2026-11-16 -->

# GUID Discovery and Categorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/guids-db.ini](data/guids-db.ini)
- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)

</details>



## Purpose and Scope

This page describes the GUID discovery and categorization subsystem within the `EfiSeek` analysis engine. This component scans firmware memory for 16-byte GUID patterns, matches them against a known protocol database, and categorizes SMI handler types based on the identified protocols. The categorization results are stored as JSON metadata for use in analysis reporting and batch processing.

For information about how the GUID database is structured and maintained, see [GUID Database](#6.2). For details on how the discovered protocols are analyzed through API call detection, see [Protocol Analysis](#3.2.2). For SMI handler registration detection through function calls, see [SMI Handler Detection](#3.2.3).

## Overview

GUID discovery operates in two phases:

1. **Database Loading**: Parse `guids-db.ini` to build an in-memory mapping of GUID strings to protocol names
2. **Memory Scanning**: Iterate through firmware memory in 4-byte increments, extract 16-byte sequences, compare against the database, and categorize matches

The categorization system identifies three classes of SMI handlers:

| Category | Description | JSON Object |
|----------|-------------|-------------|
| Hardware SMI | Handlers triggered by hardware events (GPIO, USB, power button, etc.) | `hwSmi` |
| Software SMI | Handlers triggered by software interrupt (SW_DISPATCH2) | `swSmi` |
| Child SMI | Handlers registered through INTERRUPT_REGISTER | `childSmi` |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:54-69](), [src/main/java/efiSeek/EfiSeek.java:134-214]()

## GUID Database Structure

The `guids` HashMap stores the mapping from GUID string representations to protocol names. The database is populated from the `guids-db.ini` file during `EfiSeek` constructor execution.

### Database Loading Process

```mermaid
flowchart TD
    Constructor["EfiSeek Constructor"] --> GetPath["guidBasePath = get path to guids-db.ini"]
    GetPath --> Parse["parseGuidsBase()"]
    Parse --> Read["Files.readString(guidBasePath)"]
    Read --> Split["Split by delimiters: spaces, braces, equals, newlines"]
    Split --> Filter["Filter section headers: [EDK], [AMI], [INTEL], etc."]
    Filter --> Populate["Populate guids HashMap<String, String>"]
    Populate --> Store["Key: GUID string<br/>Value: Protocol name"]
    
    Store --> Ready["Database ready for lookup"]
```

**Diagram: GUID Database Loading Pipeline**

The parser uses a delimiter pattern `"[ {}=\n\r\t]+"` to tokenize the file, then iterates in pairs, skipping vendor section headers. Each pair consists of a protocol name followed by its GUID string.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:98-106](), [src/main/java/efiSeek/EfiSeek.java:108-132]()

### In-Memory Storage

| Field | Type | Purpose |
|-------|------|---------|
| `guids` | `HashMap<String, String>` | Maps GUID strings to protocol names |
| `guidBasePath` | `Path` | File path to guids-db.ini |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:58-59]()

## Memory Scanning Algorithm

The `findGuids()` method performs exhaustive memory scanning to identify GUID patterns. The algorithm prioritizes coverage over performance by checking every 4-byte aligned address.

### Scanning Process

```mermaid
flowchart TD
    Start["findGuids() called"] --> GetBounds["start = mem.getMinAddress()<br/>end = mem.getMaxAddress()"]
    GetBounds --> Loop["for Addr in [start, end-4], step=4"]
    
    Loop --> ReadBytes["Read 16 bytes at Addr"]
    ReadBytes --> CatchErr{MemoryAccessException?}
    CatchErr -->|Yes| Continue["continue to next address"]
    CatchErr -->|No| CreateGuid["Convert bytes to Guid object"]
    
    CreateGuid --> CheckNull{"GUID == 00000000-0000-0000-0000-000000000000?"}
    CheckNull -->|Yes| Continue
    CheckNull -->|No| Lookup["Check if GUID in guids HashMap"]
    
    Lookup --> Found{Found in database?}
    Found -->|No| Continue
    Found -->|Yes| Categorize["Categorize by protocol name"]
    
    Categorize --> DefineData["defineData() with EFI_GUID type<br/>Label with protocol name"]
    DefineData --> Continue
    
    Continue --> Loop
```

**Diagram: Memory Scanning and GUID Identification Flow**

**Sources:** [src/main/java/efiSeek/EfiSeek.java:134-214]()

### Key Implementation Details

| Aspect | Implementation | Rationale |
|--------|---------------|-----------|
| Alignment | 4-byte boundaries | GUIDs in UEFI are typically aligned to 4 bytes |
| Step size | `Addr = Addr.add(4)` | Balance between coverage and performance |
| Null filtering | Skip `00000000-0000-0000-0000-000000000000` | Eliminate false positives from zero-filled memory |
| Error handling | Catch `MemoryAccessException`, continue | Handle unmapped or protected memory regions |

The `Guid` class handles byte-to-string conversion following UEFI specification endianness rules.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:138-148]()

## SMI Handler Categorization

When a GUID is found in the database, its protocol name determines the SMI handler category. The categorization uses a switch statement mapping protocol names to JSON boolean flags.

### Hardware SMI Handler Mapping

```mermaid
graph TD
    subgraph "Hardware SMI Categories"
        GPI["EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.gpiHandler"]
        ICHN["EFI_SMM_ICHN_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.ichnHandler"]
        IOTRAP["EFI_SMM_IO_TRAP_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.ioTrapHandler"]
        TIMER["EFI_SMM_PERIODIC_TIMER_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.periodicTimerHandler"]
        PWR["EFI_SMM_POWER_BUTTON_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.pwrButtonHandler"]
        SX["EFI_SMM_SX_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.sxHandler"]
        USB["EFI_SMM_USB_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.usbHandler"]
        STANDBY["EFI_SMM_STANDBY_BUTTON_DISPATCH2_PROTOCOL_GUID<br/>→ hwSmi.standbyButtonHandler"]
        TCO["PCH_TCO_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchTcoHandler"]
        PCIE["PCH_PCIE_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchPcieHandler"]
        ACPI["PCH_ACPI_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchAcpiHandler"]
        GPIO["PCH_GPIO_UNLOCK_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchGpioUnlockHandler"]
        PCH["PCH_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchHandler"]
        ESPI["PCH_ESPI_SMI_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.pchEspiHandler"]
        ACPIEN["EFI_ACPI_EN_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.acpiEnHandler"]
        ACPIDIS["EFI_ACPI_DIS_DISPATCH_PROTOCOL_GUID<br/>→ hwSmi.acpiDisHandler"]
    end
```

**Diagram: Hardware SMI Protocol GUID to Handler Type Mapping**

**Sources:** [src/main/java/efiSeek/EfiSeek.java:152-199]()

### Software SMI Handler Mapping

| Protocol GUID | JSON Field | Handler Type |
|--------------|------------|--------------|
| `EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID` | `swSmi.swSmiHandler` | Software interrupt handler |

**Sources:** [src/main/java/efiSeek/EfiSeek.java:200-202]()

### Categorization Implementation

The switch statement in `findGuids()` uses string comparison on protocol names to set boolean flags in the appropriate JSON object:

```
case ("EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"):
    this.hwSmi.put("gpiHandler", true);
    break;
```

This approach enables:
- Multiple handler types per firmware module
- Boolean presence detection (not counting instances)
- Simple serialization to JSON metadata

**Sources:** [src/main/java/efiSeek/EfiSeek.java:151-205]()

## Ghidra Annotation

After categorization, each discovered GUID is defined as structured data in Ghidra's memory model, enabling proper visualization and cross-referencing.

### Data Definition Process

```mermaid
flowchart LR
    Match["GUID matched in database"] --> GetType["Get EFI_GUID DataType<br/>from uefiHeadersArchive"]
    GetType --> GetName["protocolName = guids.get(strGuid)"]
    GetName --> Define["defineData(Addr, EFI_GUID, protocolName, null)"]
    Define --> Result["Data defined in Ghidra listing"]
```

**Diagram: GUID Data Type Application in Ghidra**

The `defineData()` method (inherited from `EfiUtils`) creates a structured data item at the GUID's memory address, with:
- **Type**: `EFI_GUID` from the behemot.h GDT archive
- **Label**: The protocol name from the database
- **Effect**: Ghidra displays the GUID as a structured type with a meaningful name

**Sources:** [src/main/java/efiSeek/EfiSeek.java:206-211]()

## Output JSON Structure

The categorization results populate three JSON objects that are later merged into the metadata block.

### JSON Object Schema

```mermaid
classDiagram
    class hwSmi {
        +Boolean gpiHandler
        +Boolean ichnHandler
        +Boolean ioTrapHandler
        +Boolean periodicTimerHandler
        +Boolean pwrButtonHandler
        +Boolean sxHandler
        +Boolean usbHandler
        +Boolean standbyButtonHandler
        +Boolean pchTcoHandler
        +Boolean pchPcieHandler
        +Boolean pchAcpiHandler
        +Boolean pchGpioUnlockHandler
        +Boolean pchHandler
        +Boolean pchEspiHandler
        +Boolean acpiEnHandler
        +Boolean acpiDisHandler
    }
    
    class swSmi {
        +Boolean swSmiHandler
    }
    
    class childSmi {
        +Object registered_handlers
    }
    
    class interrupts {
        +hwSmi hwSmi
        +swSmi swSmi
        +childSmi child
    }
    
    class meta {
        +Object locate_protocol
        +Object install_protocol
        +interrupts interrupts
    }
    
    interrupts --> hwSmi
    interrupts --> swSmi
    interrupts --> childSmi
    meta --> interrupts
```

**Diagram: JSON Metadata Structure for SMI Handler Categorization**

The `createMeta()` method consolidates these objects into the hierarchical structure that is serialized to the `metaBlock` memory block.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:66-69](), [src/main/java/efiSeek/EfiSeek.java:693-703]()

## Integration with Analysis Pipeline

GUID discovery executes early in the analysis pipeline, before function-level analysis, to establish foundational knowledge about the firmware module's capabilities.

### Execution Context

```mermaid
sequenceDiagram
    participant Analyzer as EfiSeekAnalyzer
    participant EfiSeek as EfiSeek
    participant Memory as Ghidra Memory
    participant DB as guids HashMap
    
    Analyzer->>EfiSeek: new EfiSeek(program, gdtFileName)
    EfiSeek->>DB: parseGuidsBase()
    activate DB
    DB-->>EfiSeek: Database loaded
    deactivate DB
    
    Analyzer->>EfiSeek: findGuids()
    activate EfiSeek
    
    loop For each 4-byte aligned address
        EfiSeek->>Memory: Read 16 bytes
        Memory-->>EfiSeek: Raw GUID bytes
        EfiSeek->>DB: Lookup GUID string
        alt GUID found
            DB-->>EfiSeek: Protocol name
            EfiSeek->>EfiSeek: Update hwSmi/swSmi/childSmi
            EfiSeek->>Memory: defineData(EFI_GUID, name)
        end
    end
    
    deactivate EfiSeek
    
    Analyzer->>EfiSeek: defineUefiFunctions()
    Note over Analyzer,EfiSeek: Function analysis uses<br/>categorization results
```

**Diagram: GUID Discovery in Analysis Pipeline Sequence**

The categorization metadata guides subsequent analysis phases and enables the `TransferEfiFilesToProject` script to organize modules by SMI type.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:134-214]()

## Data Flow Summary

| Stage | Input | Processing | Output |
|-------|-------|------------|--------|
| Database Load | guids-db.ini file | Parse and populate HashMap | `guids` HashMap |
| Memory Scan | Firmware memory bytes | 16-byte pattern matching | GUID addresses |
| Database Lookup | GUID string | HashMap lookup | Protocol name |
| Categorization | Protocol name | Switch statement logic | JSON boolean flags |
| Annotation | GUID address + protocol name | Ghidra data definition | Structured data in listing |
| Persistence | JSON objects | Serialize to metaBlock | Persistent metadata |

This systematic approach ensures comprehensive coverage of GUID-based protocol references in UEFI firmware, forming the foundation for deeper semantic analysis of SMI handlers and protocol interactions.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:108-214]()

---

