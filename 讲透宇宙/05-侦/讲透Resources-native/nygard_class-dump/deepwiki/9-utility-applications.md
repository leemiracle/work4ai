<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 9 Utility Applications · fetched 2026-11-16 -->

# Utility Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSegment.m](Source/CDLCSegment.m)
- [Source/CDOCInstanceVariable.h](Source/CDOCInstanceVariable.h)
- [Source/CDOCInstanceVariable.m](Source/CDOCInstanceVariable.m)
- [Source/CDSection.m](Source/CDSection.m)
- [deprotect.m](deprotect.m)
- [formatType.m](formatType.m)

</details>



This document covers the additional utility applications provided with class-dump beyond the main command-line interface. These utilities leverage the core MachObjC library to provide specialized functionality for Mach-O file processing and Objective-C type manipulation.

For information about the main class-dump application, see [Command Line Interface](#8). For details about the core file processing system these utilities use, see [File Processing Pipeline](#4).

## Overview

The class-dump project includes two standalone utility applications that complement the main class-dump functionality:

| Utility | Purpose | Primary Use Case |
|---------|---------|------------------|
| `deprotect` | Remove encryption from protected Mach-O segments | Decrypt binaries for analysis |
| `formatType` | Format and validate Objective-C type strings | Debug type parsing and formatting |

Both utilities are built as separate executables that link against the MachObjC static library, reusing the same core components as the main class-dump application.

## Utility Architecture

```mermaid
flowchart TD
    subgraph "Utility Applications"
        A["deprotect executable"]
        B["formatType executable"]
    end
    
    subgraph "MachObjC Library"
        C["CDFile Factory"]
        D["CDMachOFile"]
        E["CDFatFile"] 
        F["CDLCSegment"]
        G["CDTypeFormatter"]
        H["CDBalanceFormatter"]
        I["CDOCInstanceVariable"]
    end
    
    subgraph "Core Services"
        J["Architecture Selection"]
        K["Segment Decryption"]
        L["Type Parsing"]
        M["Format Output"]
    end
    
    A --> C
    A --> D
    A --> E
    A --> F
    A --> J
    A --> K
    
    B --> G
    B --> H
    B --> I
    B --> L
    B --> M
    
    C --> D
    C --> E
    D --> F
    
    style A fill:#e1f5fe
    style B fill:#e1f5fe
```

**Sources:** [deprotect.m:1-164](), [formatType.m:1-152]()

## Deprotect Utility Architecture

The `deprotect` utility removes encryption from protected Mach-O segments, enabling analysis of previously encrypted binaries.

### Deprotect Workflow

```mermaid
flowchart TD
    A["Command Line Input"] --> B["Parse Arguments"]
    B --> C{"Architecture Specified?"}
    C -->|No| D["Use Local Architecture"]
    C -->|Yes| E["Validate Architecture"]
    D --> F["Load Input File"]
    E --> F
    F --> G["CDFile Factory"]
    G --> H{"File Type?"}
    H -->|Single| I["CDMachOFile"]
    H -->|Universal| J["CDFatFile"]
    J --> K["Select Architecture"]
    K --> I
    I --> L["Process Load Commands"]
    L --> M["Find CDLCSegment Commands"]
    M --> N{"Segment Protected?"}
    N -->|No| O["Skip Segment"]
    N -->|Yes| P["Decrypt Segment Data"]
    P --> Q["Clear Protection Flags"]
    Q --> R["Update File Data"]
    O --> S["Next Segment"]
    R --> S
    S --> T{"More Segments?"}
    T -->|Yes| M
    T -->|No| U["Write Output File"]
```

**Sources:** [deprotect.m:80-164](), [deprotect.m:33-78]()

### Segment Decryption Process

The core decryption logic in `saveDeprotectedFileToPath` handles multiple encryption types:

```mermaid
flowchart TD
    A["Protected Segment"] --> B["Get Decrypted Data"]
    B --> C["CDLCSegment.decryptedData"]
    C --> D{"Encryption Type?"}
    D -->|None| E["Copy Original Data"]
    D -->|AES| F["AES Decryption"]
    D -->|Blowfish| G["Blowfish Decryption"]
    E --> H["Replace Segment Data"]
    F --> H
    G --> H
    H --> I["Clear SG_PROTECTED_VERSION_1 Flag"]
    I --> J["Update Mach-O Header"]
```

The utility supports architecture selection and handles both single-architecture and universal binary files. Protection flag removal is performed by clearing the `SG_PROTECTED_VERSION_1` bit in the segment flags field.

**Sources:** [deprotect.m:33-78](), [Source/CDLCSegment.m:250-356]()

## FormatType Utility Architecture

The `formatType` utility processes Objective-C type strings and formats them according to different output modes.

### FormatType Operation Modes

```mermaid
flowchart TD
    A["Input File"] --> B["Parse Command Line"]
    B --> C{"Format Mode?"}
    C -->|Default| D["CDFormat_Ivar"]
    C -->|"-m"| E["CDFormat_Method"]
    C -->|"-b"| F["CDFormat_Balance"]
    
    D --> G["CDTypeFormatter with Expansion"]
    E --> H["CDTypeFormatter without Expansion"]
    F --> I["CDBalanceFormatter"]
    
    G --> J["Process as Instance Variable"]
    H --> K["Process as Method Signature"]
    I --> L["Process as Balanced Expression"]
    
    J --> M["Format Variable Declaration"]
    K --> N["Format Method Declaration"]
    L --> O["Format Balanced Brackets"]
    
    M --> P["Output Result"]
    N --> P
    O --> P
```

**Sources:** [formatType.m:30-34](), [formatType.m:87-91](), [formatType.m:123-138]()

### Type Processing Pipeline

The formatType utility reads input files line by line, expecting pairs of lines containing name and type information:

```mermaid
flowchart LR
    A["Input Lines"] --> B{"Line Type?"}
    B -->|Comment/Empty| C["Echo to Output"]
    B -->|Name| D["Store Name"]
    B -->|Type| E["Store Type"]
    
    D --> F["Wait for Type"]
    E --> G["Create Processing Object"]
    
    G --> H{"Format Mode?"}
    H -->|Ivar| I["CDOCInstanceVariable"]
    H -->|Method| J["CDTypeFormatter.formatMethodName"]
    H -->|Balance| K["CDBalanceFormatter"]
    
    I --> L["CDTypeFormatter.formatVariable"]
    J --> M["Format Method"]
    K --> N["Format Balance"]
    
    L --> O["Output Formatted Result"]
    M --> O
    N --> O
    
    C --> P["Continue Processing"]
    O --> P
```

The utility creates different formatter objects based on the selected mode:
- **Ivar mode**: Uses `CDOCInstanceVariable` with type expansion enabled
- **Method mode**: Uses `CDTypeFormatter` with expansion disabled  
- **Balance mode**: Uses `CDBalanceFormatter` for bracket balancing

**Sources:** [formatType.m:110-147](), [formatType.m:39-47](), [Source/CDOCInstanceVariable.m:31-44]()

## Integration with Core System

Both utilities leverage the same core infrastructure as the main class-dump application:

| Component | deprotect Usage | formatType Usage |
|-----------|-----------------|------------------|
| `CDFile` | File loading and architecture detection | Not used |
| `CDMachOFile` | Mach-O parsing and segment access | Not used |
| `CDLCSegment` | Segment decryption and flag manipulation | Not used |
| `CDTypeFormatter` | Not used | Type string formatting |
| `CDOCInstanceVariable` | Not used | Instance variable creation |

The utilities demonstrate the modularity of the class-dump architecture, where the core parsing and processing components can be reused for different specialized tasks beyond the main class dumping functionality.

**Sources:** [deprotect.m:14-18](), [formatType.m:12-15]()

---

