<!-- source: DeepWiki mcp.deepwiki.com · repo DSecurity/efiSeek · page 3 Core Components · fetched 2026-11-16 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/efiSeek/EfiSeek.java](src/main/java/efiSeek/EfiSeek.java)
- [src/main/java/efiSeek/EfiSeekAnalyzer.java](src/main/java/efiSeek/EfiSeekAnalyzer.java)
- [src/main/java/efiSeek/EfiUtils.java](src/main/java/efiSeek/EfiUtils.java)

</details>



This document provides an overview of the three primary classes that form the foundation of efiSeek's functionality: `EfiSeekAnalyzer`, `EfiSeek`, and `EfiUtils`. These classes work together in a layered architecture to analyze UEFI firmware binaries within Ghidra's analysis framework. For detailed information about specific analysis techniques performed by these components, see [Analysis Components](#4). For information about the overall analysis pipeline, see [Analysis Pipeline](#2.1).

## Component Overview

The core of efiSeek is built around three Java classes that form a clear separation of concerns:

| Component | Type | Primary Responsibility |
|-----------|------|------------------------|
| `EfiSeekAnalyzer` | Ghidra Plugin | Entry point into Ghidra's analysis framework; validates PE files and orchestrates analysis execution |
| `EfiSeek` | Analysis Engine | Implements UEFI-specific analysis logic including GUID discovery, protocol detection, and SMI handler identification |
| `EfiUtils` | Utility Base Class | Provides Ghidra API abstractions for common operations like data definition, function creation, and memory access |

These components form an inheritance hierarchy where `EfiSeekAnalyzer` instantiates `EfiSeek`, which in turn extends `EfiUtils` to inherit all utility functionality.

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-49](), [src/main/java/efiSeek/EfiSeek.java:54](), [src/main/java/efiSeek/EfiUtils.java:46]()

## Class Hierarchy and Relationships

```mermaid
classDiagram
    class AbstractAnalyzer {
        <<Ghidra Framework>>
        +canAnalyze() boolean
        +added() boolean
        +registerOptions()
    }
    
    class FlatProgramAPI {
        <<Ghidra Framework>>
        +createData()
        +createFunction()
        +createLabel()
        +getMemoryBlock()
    }
    
    class EfiSeekAnalyzer {
        -String gdtFileName
        -NTHeader ntHeader
        +canAnalyze() boolean
        +added() boolean
    }
    
    class EfiUtils {
        <<abstract>>
        #Program currentProgram
        #TaskMonitor monitor
        +defineData()
        +defineVar()
        +createFunctionFormDifinition()
        +getEntryPoint()
        +readAddr()
        +getLabel()
    }
    
    class EfiSeek {
        -Memory mem
        -DataTypeManager uefiHeadersArchive
        -HashMap~String,String~ guids
        -VarnodeConverter varnodeConverter
        -JSONObject meta
        +findGuids()
        +defineUefiFunctions()
        +forwardSystemTable()
        +updateMemBlockPermission()
    }
    
    AbstractAnalyzer <|-- EfiSeekAnalyzer
    FlatProgramAPI <|-- EfiUtils
    EfiUtils <|-- EfiSeek
    EfiSeekAnalyzer ..> EfiSeek : instantiates
    
    note for EfiSeekAnalyzer "File: EfiSeekAnalyzer.java\nLines: 41-139"
    note for EfiUtils "File: EfiUtils.java\nLines: 46-166"
    note for EfiSeek "File: EfiSeek.java\nLines: 54-760"
```

The inheritance structure follows a clear pattern:

- **`EfiSeekAnalyzer`** extends Ghidra's `AbstractAnalyzer` to integrate with the analysis framework
- **`EfiUtils`** extends Ghidra's `FlatProgramAPI` to access program manipulation methods
- **`EfiSeek`** extends `EfiUtils`, inheriting all utility methods while adding UEFI-specific logic

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41](), [src/main/java/efiSeek/EfiUtils.java:46](), [src/main/java/efiSeek/EfiSeek.java:54]()

## Component Responsibilities

### EfiSeekAnalyzer: Plugin Entry Point

The `EfiSeekAnalyzer` class serves as the entry point that connects efiSeek to Ghidra's automatic analysis system.

**Key Responsibilities:**

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `canAnalyze()` | Validates that the binary is a UEFI PE file | Checks PE format and subsystem codes 10-13 [EfiSeekAnalyzer.java:58-89]() |
| `added()` | Orchestrates the analysis pipeline | Determines architecture, loads GDT, creates `EfiSeek` instance, runs analysis phases [EfiSeekAnalyzer.java:97-138]() |

**Key Fields:**
- `gdtFileName` (String): Architecture-specific GDT file name (`Behemotx64.gdt` or `Behemotx32.gdt`)
- `ntHeader` (NTHeader): Parsed PE NT Header for architecture and subsystem detection

The analyzer performs subsystem validation by parsing the PE Optional Header and checking if the subsystem value falls in the UEFI range:

```java
int subsystem = optionalHeader.getSubsystem();
if (subsystem >= 10 && subsystem <= 13) {
    return true;
}
```

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:41-139]()

### EfiSeek: Analysis Engine

The `EfiSeek` class implements all UEFI-specific analysis logic, including GUID discovery, protocol tracking, and SMI handler detection.

**Key Responsibilities:**

| Method | Primary Function | Line Range |
|--------|-----------------|------------|
| `findGuids()` | Scans memory for 16-byte GUID patterns and categorizes SMI types | [EfiSeek.java:134-214]() |
| `defineUefiFunctions()` | Decompiles functions, identifies UEFI API calls via Pcode matching | [EfiSeek.java:592-691]() |
| `forwardSystemTable()` | Traces SystemTable parameter propagation through call graph | [EfiSeek.java:739-747]() |
| `locateProtocol()` | Analyzes `LOCATE_PROTOCOL` calls and defines protocol interfaces | [EfiSeek.java:247-290]() |
| `installProtocol()` | Analyzes `INSTALL_PROTOCOL_INTERFACE` calls | [EfiSeek.java:292-351]() |
| `Reg2()` | Identifies SMI handler registration functions | [EfiSeek.java:353-435]() |
| `childIterReg()` | Detects child SMI interrupt registration | [EfiSeek.java:437-483]() |

**Key Fields:**
- `uefiHeadersArchive` (DataTypeManager): Loaded UEFI type definitions from GDT
- `guids` (HashMap<String, String>): GUID-to-name mappings from `guids-db.ini`
- `varnodeConverter` (VarnodeConverter): Helper for Pcode Varnode analysis
- `meta`, `locateProtocol`, `installProtocol`, `interrupts` (JSONObject): Metadata storage structures
- `uefiFuncList` (String[]): List of UEFI function types to search for: `["EFI_LOCATE_PROTOCOL", "EFI_SMM_GET_SMST_LOCATION2", ...]`

**Sources:** [src/main/java/efiSeek/EfiSeek.java:54-760]()

### EfiUtils: Utility Layer

The `EfiUtils` abstract class provides a simplified interface to Ghidra's program manipulation APIs, encapsulating common patterns used throughout the analysis.

**Key Responsibilities:**

| Method | Purpose | Line Range |
|--------|---------|-----------|
| `defineData()` | Creates data structures at specified addresses with labels and comments | [EfiUtils.java:48-83]() |
| `defineVar()` | Assigns data types and names to function variables | [EfiUtils.java:85-90]() |
| `createFunctionFormDifinition()` | Creates functions from UEFI function signatures | [EfiUtils.java:134-165]() |
| `getEntryPoint()` | Extracts the entry point address from PE header | [EfiUtils.java:101-120]() |
| `readAddr()` | Reads a pointer value from memory (handles endianness) | [EfiUtils.java:122-132]() |
| `getLabel()` | Retrieves the label/symbol name at an address | [EfiUtils.java:92-99]() |

The `defineData()` method handles cleanup of existing data/instructions before creating new data structures:

```java
for (int i = 0; i < dataType.getLength(); i++) {
    Address currentAddress = address.add(i);
    Data existingData = this.getDataAt(currentAddress);
    if (existingData != null) {
        this.removeData(existingData);
    } else {
        Instruction existingInstruction = this.getInstructionAt(currentAddress);
        if (existingInstruction != null) {
            this.removeInstruction(existingInstruction);
        }
    }
}
```

**Sources:** [src/main/java/efiSeek/EfiUtils.java:46-166]()

## Component Interaction Flow

The following diagram shows how the three core components interact during a typical analysis session:

```mermaid
sequenceDiagram
    participant Ghidra as "Ghidra Framework"
    participant Analyzer as "EfiSeekAnalyzer"
    participant Engine as "EfiSeek"
    participant Utils as "EfiUtils (inherited)"
    participant Program as "Program/Memory"
    
    Ghidra->>Analyzer: canAnalyze(Program)
    Analyzer->>Program: Read PE headers
    Analyzer->>Analyzer: Check subsystem 10-13
    Analyzer-->>Ghidra: boolean (true/false)
    
    Ghidra->>Analyzer: added(Program, AddressSetView)
    Analyzer->>Analyzer: Determine architecture
    Analyzer->>Analyzer: Select gdtFileName
    
    Analyzer->>Engine: new EfiSeek(program, gdtFileName)
    Engine->>Engine: Load GDT archive
    Engine->>Engine: Parse guids-db.ini
    Engine->>Engine: Initialize VarnodeConverter
    
    Analyzer->>Engine: updateMemBlockPermission()
    Engine->>Program: Set memory blocks RWX
    
    Analyzer->>Engine: findGuids()
    Engine->>Program: Scan memory for GUIDs
    Engine->>Engine: Categorize SMI types
    Engine->>Utils: defineData(addr, EFI_GUID)
    Utils->>Program: Create data structure
    
    Analyzer->>Engine: forwardSystemTable()
    Engine->>Utils: getEntryPoint()
    Utils->>Program: Parse PE headers
    Utils-->>Engine: Entry point address
    Engine->>Engine: Create FuncParamForwarding
    Engine->>Engine: Trace parameters
    
    Analyzer->>Engine: defineUefiFunctions()
    Engine->>Program: Decompile all functions
    Engine->>Engine: Match Pcode patterns
    Engine->>Engine: locateProtocol(PcodeOpAST)
    Engine->>Utils: defineVar/defineData
    Utils->>Program: Apply types
    Engine->>Engine: Store metadata (JSON)
    Engine->>Program: Save to metaBlock
    
    Analyzer-->>Ghidra: Analysis complete
```

**Execution Sequence:**

1. **Validation Phase**: Ghidra calls `canAnalyze()` on `EfiSeekAnalyzer`, which validates the PE format and UEFI subsystem code [EfiSeekAnalyzer.java:58-89]()

2. **Initialization Phase**: `EfiSeekAnalyzer.added()` creates an `EfiSeek` instance, passing the program and architecture-specific GDT filename [EfiSeekAnalyzer.java:122]()

3. **Setup Phase**: `EfiSeek` constructor loads type definitions, parses the GUID database, and initializes helper objects [EfiSeek.java:76-106]()

4. **Memory Configuration**: `updateMemBlockPermission()` sets all memory blocks to read-write-execute [EfiSeek.java:749-759]()

5. **GUID Discovery**: `findGuids()` scans memory for GUID patterns, using `EfiUtils.defineData()` to annotate found GUIDs [EfiSeek.java:134-214]()

6. **Parameter Forwarding**: `forwardSystemTable()` uses `EfiUtils.getEntryPoint()` to locate the entry function and traces SystemTable parameters [EfiSeek.java:739-747]()

7. **Function Analysis**: `defineUefiFunctions()` decompiles functions and matches UEFI API call patterns, using various `EfiUtils` methods to apply types [EfiSeek.java:592-691]()

8. **Metadata Storage**: Analysis results are consolidated into JSON structures and saved to the `metaBlock` memory block [EfiSeek.java:693-737]()

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138](), [src/main/java/efiSeek/EfiSeek.java:76-106](), [src/main/java/efiSeek/EfiSeek.java:592-691]()

## Key Data Structures

### GUID Mapping

The `guids` HashMap maps 128-bit GUID strings to protocol names loaded from `guids-db.ini`:

```
guids: HashMap<String, String>
  "8F0E5CA4-..." -> "EFI_SMM_SW_DISPATCH2_PROTOCOL_GUID"
  "4CEC368E-..." -> "EFI_SMM_GPI_DISPATCH2_PROTOCOL_GUID"
```

This mapping enables semantic identification of protocols during GUID scanning and protocol analysis.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:59](), [src/main/java/efiSeek/EfiSeek.java:108-132]()

### Metadata JSON Structure

Analysis results are accumulated in multiple `JSONObject` instances that are merged into a single `meta` structure:

```json
{
  "locate protocol": {
    "offset": {
      "name": "protocol_name",
      "function name": "containing_function",
      "guid": "XXXXXXXX-XXXX-..."
    }
  },
  "install protocol": { /* similar structure */ },
  "interrupts": {
    "child": { /* child SMI handlers */ },
    "swSmi": { /* software SMI handlers */ },
    "hwSmi": { /* hardware SMI handlers */ }
  }
}
```

This structure is serialized to the `metaBlock` overlay memory block for persistence across Ghidra sessions.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:63-69](), [src/main/java/efiSeek/EfiSeek.java:693-703](), [src/main/java/efiSeek/EfiSeek.java:727-737]()

## Design Patterns

### Template Method Pattern

`EfiSeekAnalyzer.added()` implements the template method pattern, defining the high-level analysis algorithm while delegating specific steps to `EfiSeek`:

```
added() {
  1. Determine architecture
  2. Set image base
  3. Create EfiSeek instance
  4. updateMemBlockPermission()  // Delegated
  5. findGuids()                 // Delegated
  6. forwardSystemTable()        // Delegated
  7. defineUefiFunctions()       // Delegated
}
```

**Sources:** [src/main/java/efiSeek/EfiSeekAnalyzer.java:97-138]()

### Inheritance for Code Reuse

The inheritance hierarchy (`EfiSeek` → `EfiUtils` → `FlatProgramAPI`) provides progressive specialization:
- `FlatProgramAPI`: Generic Ghidra program operations
- `EfiUtils`: UEFI-specific operation patterns (data definition with cleanup, function creation from definitions)
- `EfiSeek`: Complete UEFI analysis algorithms

This allows `EfiSeek` to call utility methods like `this.defineData()` and `this.getEntryPoint()` as if they were its own methods.

**Sources:** [src/main/java/efiSeek/EfiSeek.java:54](), [src/main/java/efiSeek/EfiUtils.java:46]()

---

