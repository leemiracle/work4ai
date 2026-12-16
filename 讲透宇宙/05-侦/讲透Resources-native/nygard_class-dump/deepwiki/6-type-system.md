<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 6 Type System · fetched 2026-11-16 -->

# Type System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDLCSubFramework.m](Source/CDLCSubFramework.m)
- [Source/CDType.h](Source/CDType.h)
- [Source/CDType.m](Source/CDType.m)
- [Source/CDTypeController.h](Source/CDTypeController.h)
- [Source/CDTypeController.m](Source/CDTypeController.m)
- [Source/CDTypeFormatter.h](Source/CDTypeFormatter.h)
- [Source/CDTypeFormatter.m](Source/CDTypeFormatter.m)
- [Source/CDTypeParser.m](Source/CDTypeParser.m)

</details>



The type system is responsible for parsing, representing, managing, and formatting Objective-C type encodings extracted from Mach-O files. It transforms raw type strings from the Objective-C runtime into structured representations that can be processed, merged, and output as readable C/Objective-C declarations.

For information about how types are initially extracted from Objective-C runtime data, see [Objective-C Runtime Processing](#5). For details on how formatted types are incorporated into final output, see [Output Generation](#7).

## Core Components Overview

The type system consists of four primary components that work together in a coordinated processing pipeline:

```mermaid
graph TD
    A["CDType"] --> B["CDTypeController"]
    C["CDTypeParser"] --> A
    A --> D["CDTypeFormatter"]
    B --> D
    E["CDStructureTable"] --> B
    F["Type Strings<br/>(@\"NSString\", {CGRect=ffff})"] --> C
    D --> G["Formatted Output<br/>(NSString *, struct CGRect)"]
    
    B --> H["Phase Processing<br/>(0,1,2,3)"]
    H --> I["Structure Registration<br/>& Merging"]
    
    style A fill:#e8f5e8
    style B fill:#e1f5fe
    style C fill:#fff3e0
    style D fill:#fce4ec
```

**Core Type System Components**

Sources: [Source/CDType.h:1-67](), [Source/CDTypeController.h:1-64](), [Source/CDTypeParser.m:1-538](), [Source/CDTypeFormatter.h:1-26]()

## Type Representation

The `CDType` class serves as the fundamental type representation, supporting all Objective-C type encodings including primitives, pointers, structures, unions, arrays, and blocks.

### Type Categories

```mermaid
graph TB
    subgraph "CDType Primitive Types"
        A["Simple Types<br/>'c','i','f','d','v'"]
        B["Object Types<br/>'@', T_NAMED_OBJECT"]
        C["Pointer Types<br/>'^'"]
        D["Structure Types<br/>'{'"]
        E["Union Types<br/>'('"]
        F["Array Types<br/>'['"]
        G["Bitfield Types<br/>'b'"]
        H["Block Types<br/>T_BLOCK_TYPE"]
        I["Function Pointer Types<br/>T_FUNCTION_POINTER_TYPE"]
        J["Modifier Types<br/>'r','n','N','o','O','R','V','A'"]
    end
    
    K["CDType._primitiveType"] --> A
    K --> B
    K --> C
    K --> D
    K --> E
    K --> F
    K --> G
    K --> H
    K --> I
    K --> J
```

**Type Category Mapping**

| Category | Primitive | Properties | Example |
|----------|-----------|------------|---------|
| Simple | `'c','i','f','d','v'` | None | `int`, `char`, `void` |
| Object | `'@'`, `T_NAMED_OBJECT` | `_typeName`, `_protocols` | `id`, `NSString *` |
| Pointer | `'^'` | `_subtype` | `char *`, `int **` |
| Structure | `'{'` | `_typeName`, `_members` | `struct CGRect` |
| Array | `'['` | `_subtype`, `_arraySize` | `int[10]` |
| Block | `T_BLOCK_TYPE` | `_types` | `void (^)(int)` |

Sources: [Source/CDType.m:22-65](), [Source/CDType.m:80-204](), [Source/CDType.h:25-34]()

### Type Construction and Merging

The type system supports merging compatible types to consolidate structure definitions and resolve anonymous types:

```mermaid
graph LR
    A["Type A<br/>{CGRect=}"] --> C["canMergeWithType:"]
    B["Type B<br/>{CGRect=ffff}"] --> C
    C --> D{"Compatible?"}
    D -->|Yes| E["mergeWithType:"]
    D -->|No| F["Reject Merge"]
    E --> G["Merged Type<br/>{CGRect=ffff}"]
```

**Type Merging Process**

Sources: [Source/CDType.m:650-731](), [Source/CDType.m:735-819]()

## Type Parsing

The `CDTypeParser` class converts Objective-C type encoding strings into structured `CDType` objects using a recursive descent parser with lookahead.

### Parser Architecture

```mermaid
graph TD
    A["Type String Input<br/>(@\"NSString\"i{CGRect=ffff})"] --> B["CDTypeLexer"]
    B --> C["Token Stream<br/>(TK_QUOTED_STRING, 'i', '{', etc.)"]
    C --> D["CDTypeParser"]
    D --> E["parseMethodType"]
    D --> F["_parseType"]
    F --> G["_parseTypeInStruct"]
    G --> H["parseOptionalMembers"]
    G --> I["parseTypeName"]
    E --> J["Array of CDMethodType"]
    F --> K["CDType Object"]
```

**Type Parsing Pipeline**

### Parsing Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `parseMethodType:` | Parse complete method signatures | `NSArray<CDMethodType *>` |
| `_parseType` | Parse individual type | `CDType *` |
| `_parseTypeInStruct:` | Parse type within structure context | `CDType *` |
| `parseOptionalMembers` | Parse structure/union members | `NSArray<CDType *>` |
| `parseTypeName` | Parse type names with templates | `CDTypeName *` |

Sources: [Source/CDTypeParser.m:156-173](), [Source/CDTypeParser.m:191-326](), [Source/CDTypeParser.m:355-398]()

### Token Recognition

The parser recognizes distinct token sets for different parsing contexts:

```mermaid
graph TB
    A["isTokenInTypeStartSet"] --> B["Type Start Tokens<br/>'r','n','N','o','O','R','V','A','^','b','@','{','(','['"]
    C["isTokenInSimpleTypeSet"] --> D["Simple Type Tokens<br/>'c','i','s','l','q','C','I','S','L','Q','f','d','D','B','v','*','#',':','%','?'"]
    E["isTokenInModifierSet"] --> F["Modifier Tokens<br/>'j','r','n','N','o','O','R','V','A'"]
    
    A --> G["Parser Entry Points"]
    C --> G
    E --> G
```

**Token Classification System**

Sources: [Source/CDTypeParser.m:458-536]()

## Type Formatting

The `CDTypeFormatter` class converts `CDType` objects back into human-readable C/Objective-C type declarations, with support for different formatting contexts and expansion levels.

### Formatter Configuration

```mermaid
graph LR
    A["CDTypeController"] --> B["ivarTypeFormatter<br/>shouldAutoExpand=YES"]
    A --> C["methodTypeFormatter<br/>shouldAutoExpand=NO"]
    A --> D["propertyTypeFormatter<br/>shouldAutoExpand=NO"]
    A --> E["structDeclarationTypeFormatter<br/>shouldExpand=YES"]
    
    B --> F["Instance Variable Formatting"]
    C --> G["Method Signature Formatting"]
    D --> H["Property Type Formatting"]
    E --> I["Structure Declaration Formatting"]
```

**Formatter Specialization by Context**

### Formatting Features

- **Special Case Handling**: Converts `'c'` primitive type to `BOOL` in appropriate contexts
- **Method Signature Formatting**: Parses method type strings and formats with parameter names
- **Structure Expansion Control**: Manages when to expand inline vs. reference by typedef
- **Protocol Integration**: Handles protocol specifications in object types

Sources: [Source/CDTypeFormatter.m:56-85](), [Source/CDTypeFormatter.m:106-180](), [Source/CDTypeFormatter.m:182-256]()

## Type Management and Control

The `CDTypeController` class orchestrates the entire type processing pipeline, managing structure tables and coordinating multi-phase processing.

### Controller Architecture

```mermaid
graph TB
    A["CDTypeController"] --> B["CDStructureTable<br/>_structureTable"]
    A --> C["CDStructureTable<br/>_unionTable"]
    A --> D["CDTypeFormatter<br/>_ivarTypeFormatter"]
    A --> E["CDTypeFormatter<br/>_methodTypeFormatter"]
    A --> F["CDTypeFormatter<br/>_propertyTypeFormatter"]
    A --> G["CDTypeFormatter<br/>_structDeclarationTypeFormatter"]
    
    B --> H["Structure Management<br/>anonymousBaseName: CDStruct_"]
    C --> I["Union Management<br/>anonymousBaseName: CDUnion_"]
    
    A --> J["Multi-Phase Processing<br/>workSomeMagic"]
    J --> K["Phase 0: Registration"]
    J --> L["Phase 1: Discovery"]
    J --> M["Phase 2: Merging"]
    J --> N["Phase 3: Finalization"]
```

**Type Controller Organization**

Sources: [Source/CDTypeController.m:37-89](), [Source/CDTypeController.m:184-205]()

### Structure Table Management

The type controller maintains separate tables for structures and unions, each with distinct processing characteristics:

| Table | Base Name | Primitive Type | Purpose |
|-------|-----------|----------------|---------|
| `_structureTable` | `CDStruct_` | `'{'` | Manage struct definitions and typedef generation |
| `_unionTable` | `CDUnion_` | `'('` | Manage union definitions and typedef generation |

Sources: [Source/CDTypeController.m:66-74]()

## Multi-Phase Processing Pipeline

The type system employs a sophisticated four-phase processing pipeline to handle complex type relationships, structure merging, and typedef generation.

### Phase Processing Overview

```mermaid
stateDiagram-v2
    [*] --> Phase0: "Initial Registration"
    
    state "Phase 0: Top-Level Registration" as Phase0 {
        [*] --> RegisterStructures: "phase0RegisterStructure:usedInMethod:"
        RegisterStructures --> FixNames: "phase0RecursivelyFixStructureNames:"
        FixNames --> [*]
    }
    
    Phase0 --> Phase1: "endPhase:0"
    
    state "Phase 1: Recursive Discovery" as Phase1 {
        [*] --> BuildLists: "runPhase1"
        BuildLists --> RegisterNested: "phase1RegisterStructure:"
        RegisterNested --> CalculateDepth: "Calculate max depth"
        CalculateDepth --> [*]
    }
    
    Phase1 --> Phase2: "startPhase2"
    
    state "Phase 2: Bottom-Up Merging" as Phase2 {
        [*] --> DepthProcessing: "runPhase2AtDepth:"
        DepthProcessing --> MergeTypes: "Merge by depth level"
        MergeTypes --> BuildReplacements: "Create replacement mappings"
        BuildReplacements --> [*]
    }
    
    Phase2 --> Phase3: "startPhase3"
    
    state "Phase 3: Final Integration" as Phase3 {
        [*] --> ApplyReplacements: "phase2ReplacementOnPhase0"
        ApplyReplacements --> BuildExceptions: "buildPhase3Exceptions"
        BuildExceptions --> RegisterFinal: "runPhase3"
        RegisterFinal --> GenerateNames: "generateTypedefNames"
        GenerateNames --> [*]
    }
    
    Phase3 --> [*]: "Complete"
```

**Multi-Phase Type Processing State Machine**

### Phase Details

#### Phase 0: Initial Registration
- **Purpose**: Register top-level structures encountered during Objective-C processing
- **Actions**: 
  - Call `phase0RegisterStructure:usedInMethod:` for each discovered structure
  - Fix compiler-generated names (replace `$` prefixes with `?`)
  - Track usage context (method vs. instance variable)

#### Phase 1: Recursive Discovery
- **Purpose**: Build comprehensive lists of all nested structures and unions
- **Actions**:
  - Recursively traverse all registered structures to find nested types
  - Calculate maximum nesting depth for phase 2 processing order
  - Register all discovered structures for further processing

#### Phase 2: Bottom-Up Merging
- **Purpose**: Merge compatible structures starting from deepest nesting level
- **Actions**:
  - Process structures by depth level (deepest first)
  - Merge structures with compatible signatures
  - Build replacement mappings for merged types

#### Phase 3: Final Integration
- **Purpose**: Apply all merges and generate final typedef names
- **Actions**:
  - Apply phase 2 replacements to all phase 0 structures
  - Generate typedef names for anonymous structures used in methods or referenced multiple times
  - Generate member names for unnamed structure fields

Sources: [Source/CDTypeController.m:220-312](), [Source/CDType.m:888-1027]()

### Phase Coordination Methods

```mermaid
graph TD
    A["workSomeMagic"] --> B["startPhase1"]
    A --> C["startPhase2"]
    A --> D["startPhase3"]
    A --> E["generateTypedefNames"]
    A --> F["generateMemberNames"]
    
    B --> G["structureTable.runPhase1"]
    B --> H["unionTable.runPhase1"]
    B --> I["structureTable.finishPhase1"]
    B --> J["unionTable.finishPhase1"]
    
    C --> K["runPhase2AtDepth: for each depth"]
    C --> L["structureTable.finishPhase2"]
    C --> M["unionTable.finishPhase2"]
    
    D --> N["phase2ReplacementOnPhase0"]
    D --> O["buildPhase3Exceptions"]
    D --> P["runPhase3"]
    D --> Q["finishPhase3"]
```

**Phase Coordination in CDTypeController**

Sources: [Source/CDTypeController.m:184-312]()

## Integration with Output Generation

The type system provides formatted type information to the output generation system through specialized formatters:

- **Structure Declarations**: Generated via `appendStructuresToString:` using `structDeclarationTypeFormatter`
- **Method Signatures**: Formatted through `formatMethodName:typeString:` for visitor pattern
- **Instance Variables**: Processed via `formatVariable:type:` with `ivarTypeFormatter`
- **Property Types**: Handled by `propertyTypeFormatter` for property declarations

The multi-phase processing ensures that by the time output generation occurs, all type merging is complete and typedef names are generated for optimal readability.

Sources: [Source/CDTypeController.m:144-167](), [Source/CDTypeFormatter.m:87-104](), [Source/CDTypeFormatter.m:182-256]()

---

