<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 5 Objective-C Runtime Processing · fetched 2026-11-16 -->

# Objective-C Runtime Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDClassFrameworkVisitor.m](Source/CDClassFrameworkVisitor.m)
- [Source/CDOCClass.h](Source/CDOCClass.h)
- [Source/CDOCClass.m](Source/CDOCClass.m)
- [Source/CDObjectiveC1Processor.m](Source/CDObjectiveC1Processor.m)
- [Source/CDObjectiveC2Processor.m](Source/CDObjectiveC2Processor.m)

</details>



This document covers the extraction and processing of Objective-C runtime metadata from Mach-O files. The system handles both legacy Objective-C 1.0 and modern Objective-C 2.0 runtime formats, converting raw binary structures into structured representations for analysis and output generation.

For information about the overall file processing pipeline, see [File Processing Pipeline](#4). For details about how the extracted class structures are represented, see [Class Structure Representation](#5.1).

## Runtime Version Detection and Processing

The Objective-C runtime processing system automatically detects and handles different runtime versions through specialized processor classes that inherit from a common base `CDObjectiveCProcessor`.

```mermaid
graph TD
    A["CDObjectiveCProcessor"] --> B["CDObjectiveC1Processor"]
    A --> C["CDObjectiveC2Processor"]
    
    D["Mach-O File"] --> E["Runtime Detection"]
    E --> F{"Runtime Version?"}
    F -->|"Legacy 1.0"| B
    F -->|"Modern 2.0"| C
    
    B --> G["Process __OBJC Segment"]
    C --> H["Process __DATA_CONST Segment"]
    
    G --> I["CDOCClass Objects"]
    H --> I
    
    I --> J["Type System Integration"]
    I --> K["Visitor Pattern Output"]
```

**Sources:** [Source/CDObjectiveC1Processor.m:148-155](), [Source/CDObjectiveC2Processor.m:24-26]()

## Objective-C 2.0 Runtime Processing

The modern Objective-C 2.0 runtime stores metadata in structured sections within the `__DATA_CONST` segment. The `CDObjectiveC2Processor` class handles this format through a series of specialized loading methods.

### Section-Based Loading Strategy

```mermaid
graph LR
    A["__DATA_CONST Segment"] --> B["__objc_classlist"]
    A --> C["__objc_catlist"] 
    A --> D["__objc_protolist"]
    A --> E["__objc_imageinfo"]
    
    B --> F["loadClasses"]
    C --> G["loadCategories"]
    D --> H["loadProtocols"]
    
    F --> I["loadClassAtAddress:"]
    G --> J["loadCategoryAtAddress:"]
    H --> K["protocolAtAddress:"]
    
    I --> L["CDOCClass"]
    J --> M["CDOCCategory"]
    K --> N["CDOCProtocol"]
```

**Sources:** [Source/CDObjectiveC2Processor.m:37-49](), [Source/CDObjectiveC2Processor.m:51-60](), [Source/CDObjectiveC2Processor.m:28-35]()

### Class Structure Processing

The processor extracts class information by reading the `cd_objc2_class` and `cd_objc2_class_ro_t` structures, handling both the class itself and its metaclass for class methods.

| Component | Address Source | Processing Method |
|-----------|---------------|-------------------|
| Instance Methods | `objc2ClassData.baseMethods` | `loadMethodsAtAddress:` |
| Instance Variables | `objc2ClassData.ivars` | `loadIvarsAtAddress:` |
| Properties | `objc2ClassData.baseProperties` | `loadPropertiesAtAddress:` |
| Protocols | `objc2ClassData.baseProtocols` | `protocolAddressListAtAddress:` |
| Class Methods | `objc2Class.isa` (metaclass) | `loadMethodsOfMetaClassAtAddress:` |

**Sources:** [Source/CDObjectiveC2Processor.m:202-309](), [Source/CDObjectiveC2Processor.m:262-299]()

### Protocol and Extended Method Types

The ObjC 2.0 processor handles advanced protocol features including extended method types for improved type information:

```mermaid
graph TD
    A["Protocol Structure"] --> B["Basic Protocol Data"]
    A --> C["Extended Method Types"]
    
    B --> D["Instance Methods"]
    B --> E["Class Methods"]
    B --> F["Optional Methods"]
    B --> G["Properties"]
    
    C --> H["extendedMethodTypesCursor"]
    H --> I["Enhanced Type Strings"]
    I --> D
    I --> E
    I --> F
```

**Sources:** [Source/CDObjectiveC2Processor.m:88-96](), [Source/CDObjectiveC2Processor.m:415-418]()

## Objective-C 1.0 Runtime Processing

The legacy Objective-C 1.0 runtime uses a module-based organization within the `__OBJC` segment. The `CDObjectiveC1Processor` handles this format through module and symbol table processing.

### Module-Based Organization

```mermaid
graph TD
    A["__OBJC Segment"] --> B["__module_info Section"]
    B --> C["cd_objc_module Structures"]
    
    C --> D["Module Name"]
    C --> E["Symbol Table Address"]
    
    E --> F["processSymtabAtAddress:"]
    F --> G["cd_objc_symtab Structure"]
    
    G --> H["Class Definition Count"]
    G --> I["Category Definition Count"]
    
    H --> J["processClassDefinitionAtAddress:"]
    I --> K["processCategoryDefinitionAtAddress:"]
    
    J --> L["CDOCClass Objects"]
    K --> M["CDOCCategory Objects"]
```

**Sources:** [Source/CDObjectiveC1Processor.m:159-193](), [Source/CDObjectiveC1Processor.m:195-232]()

### Legacy Class Structure Processing

The ObjC 1.0 format requires processing both the class structure and its associated metaclass for complete method extraction:

| Structure | Purpose | Key Fields |
|-----------|---------|------------|
| `cd_objc_class` | Main class data | `name`, `super_class`, `ivars`, `methods` |
| `cd_objc_class` (metaclass) | Class methods | `methods` (accessed via `isa` pointer) |
| `cd_objc_ivar_list` | Instance variables | Count + array of `cd_objc_ivar` |
| `cd_objc_method_list` | Methods | Count + array of `cd_objc_method` |

**Sources:** [Source/CDObjectiveC1Processor.m:234-333](), [Source/CDObjectiveC1Processor.m:298-326]()

## Protocol Processing Differences

Both runtime versions handle protocols differently, reflecting the evolution of the Objective-C runtime:

```mermaid
graph LR
    subgraph "ObjC 1.0 Protocol Processing"
        A1["__protocol Section"] --> B1["cd_objc_protocol Structures"]
        B1 --> C1["protocolAtAddress:"]
        C1 --> D1["Basic Protocol Info"]
        D1 --> E1["Instance/Class Methods Only"]
    end
    
    subgraph "ObjC 2.0 Protocol Processing"
        A2["__objc_protolist Section"] --> B2["Protocol Address List"]
        B2 --> C2["cd_objc2_protocol Structures"]
        C2 --> D2["Extended Protocol Info"]
        D2 --> E2["Optional Methods"]
        D2 --> F2["Properties"]
        D2 --> G2["Extended Method Types"]
    end
```

**Sources:** [Source/CDObjectiveC1Processor.m:504-512](), [Source/CDObjectiveC2Processor.m:62-136]()

## Swift Class Detection

The ObjC 2.0 processor includes logic to detect Swift classes, which use the Objective-C runtime but have special characteristics:

```mermaid
graph TD
    A["Class Data Pointer"] --> B["Extract Low Bits"]
    B --> C{"Bit 0 Set?"}
    C -->|"Yes"| D["isSwiftClass = YES"]
    C -->|"No"| E["isSwiftClass = NO"]
    
    F["Actual Data Address"] --> G["value & ~7"]
    G --> H["Clean Address for Processing"]
```

**Sources:** [Source/CDObjectiveC2Processor.m:222-224]()

## Integration with Type System

Both processors integrate with the broader type system through the `CDTypeController` registration process, ensuring all extracted type information is properly processed:

```mermaid
graph TD
    A["Runtime Processors"] --> B["CDOCClass Objects"]
    B --> C["registerTypesWithObject:phase:"]
    C --> D["Instance Variable Types"]
    C --> E["Method Parameter Types"]
    C --> F["Method Return Types"]
    
    D --> G["CDTypeController"]
    E --> G
    F --> G
    
    G --> H["Type System Processing"]
```

**Sources:** [Source/CDOCClass.m:48-55]()

---

