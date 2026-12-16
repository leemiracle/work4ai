<!-- source: DeepWiki mcp.deepwiki.com · repo nygard/class-dump · page 7 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Source/CDFindMethodVisitor.m](Source/CDFindMethodVisitor.m)
- [Source/CDMultiFileVisitor.m](Source/CDMultiFileVisitor.m)
- [Source/CDTextClassDumpVisitor.m](Source/CDTextClassDumpVisitor.m)
- [Source/CDVisitor.h](Source/CDVisitor.h)
- [Source/CDVisitor.m](Source/CDVisitor.m)

</details>



This document covers the output generation system in class-dump, which uses the visitor pattern to produce different formats of Objective-C header information from parsed Mach-O runtime metadata. The system supports multiple output formats including single consolidated output, separate header files, and method search results.

For information about the underlying Objective-C metadata processing, see [Objective-C Runtime Processing](#5). For details about type formatting and structure generation, see [Type System](#6).

## Visitor Pattern Architecture

The output generation system is built around the visitor pattern, with `CDVisitor` serving as the abstract base class that defines the interface for traversing Objective-C runtime structures.

### Visitor Class Hierarchy

```mermaid
classDiagram
    class CDVisitor {
        +CDClassDump classDump
        +BOOL shouldShowStructureSection
        +BOOL shouldShowProtocolSection
        +willBeginVisiting()
        +didEndVisiting()
        +willVisitClass(CDOCClass)
        +didVisitClass(CDOCClass)
        +willVisitCategory(CDOCCategory)
        +didVisitCategory(CDOCCategory)
        +willVisitProtocol(CDOCProtocol)
        +didVisitProtocol(CDOCProtocol)
        +visitClassMethod(CDOCMethod)
        +visitInstanceMethod(CDOCMethod, CDVisitorPropertyState)
        +visitIvar(CDOCInstanceVariable)
        +visitProperty(CDOCProperty)
    }
    
    class CDTextClassDumpVisitor {
        -NSMutableString resultString
        +writeResultToStandardOutput()
        -_visitProperty(CDOCProperty, CDType, NSArray)
    }
    
    class CDMultiFileVisitor {
        -NSString outputPath
        -NSDictionary frameworkNamesByClassName
        -NSMutableSet referencedClassNames
        -NSMutableSet referencedProtocolNames
        -NSUInteger referenceLocation
        +createOutputPathIfNecessary()
        +buildClassFrameworks()
        +generateStructureHeader()
        -importStringForClassName(NSString)
        -importStringForProtocolName(NSString)
    }
    
    class CDFindMethodVisitor {
        -NSString searchString
        -NSMutableString resultString
        -CDOCProtocol context
        -BOOL hasShownContext
        +setContext(CDOCProtocol)
        +showContextIfNecessary()
    }
    
    CDVisitor <|-- CDTextClassDumpVisitor
    CDVisitor <|-- CDMultiFileVisitor
    CDVisitor <|-- CDFindMethodVisitor
```

Sources: [Source/CDVisitor.h:9-54](), [Source/CDTextClassDumpVisitor.m:25-37](), [Source/CDMultiFileVisitor.m:43-62](), [Source/CDFindMethodVisitor.m:26-44]()

### Visitor Method Categories

The visitor interface is organized into several categories of methods that correspond to different phases of traversal:

| Method Category | Purpose | Example Methods |
|---|---|---|
| Lifecycle | Overall visit control | `willBeginVisiting`, `didEndVisiting` |
| Class Visiting | Class structure traversal | `willVisitClass`, `didVisitClass` |
| Category Visiting | Category structure traversal | `willVisitCategory`, `didVisitCategory` |
| Protocol Visiting | Protocol structure traversal | `willVisitProtocol`, `didVisitProtocol` |
| Member Visiting | Individual member output | `visitClassMethod`, `visitInstanceMethod`, `visitIvar` |
| Property Visiting | Property-specific handling | `visitProperty`, `visitRemainingProperties` |

Sources: [Source/CDVisitor.h:13-53]()

## Output Generation Flow

The output generation process follows a consistent pattern across all visitor implementations:

```mermaid
flowchart TD
    A["CDClassDump.recursivelyVisit()"] --> B["willBeginVisiting()"]
    B --> C["Setup output context"]
    C --> D["Visit structures if needed"]
    D --> E["Visit protocols"]
    E --> F["Visit classes"]
    F --> G["Visit categories"]
    
    G --> H["For each class/category/protocol"]
    H --> I["willVisitClass/Category/Protocol"]
    I --> J["Setup reference tracking"]
    J --> K["Visit members"]
    
    K --> L["visitClassMethod()"]
    K --> M["visitInstanceMethod()"]
    K --> N["visitProperty()"]
    K --> O["visitIvar()"]
    
    L --> P["didVisitClass/Category/Protocol"]
    M --> P
    N --> P
    O --> P
    
    P --> Q["Generate imports/references"]
    Q --> R["Write output"]
    R --> S["didEndVisiting()"]
```

Sources: [Source/CDVisitor.m:29-136](), [Source/CDTextClassDumpVisitor.m:41-297](), [Source/CDMultiFileVisitor.m:66-389]()

## Single File Output Generation

`CDTextClassDumpVisitor` generates a single consolidated output containing all classes, categories, and protocols. This is the default output format used by the command-line tool.

### Key Features

- **Consolidated Output**: All Objective-C declarations in a single stream
- **Property Synthesis**: Automatically handles property-to-method mapping using `CDVisitorPropertyState`
- **Attribute Processing**: Parses and formats property attributes into readable form
- **Standard Output**: Direct output to stdout via `writeResultToStandardOutput`

### Property Processing

The visitor handles complex property attribute parsing to generate proper `@property` declarations:

```mermaid
flowchart LR
    A["Property Attributes"] --> B["Parse T-type"]
    B --> C["Process R,C,&,G,S,V,N,W,P,D attributes"]
    C --> D["Generate @property declaration"]
    D --> E["Add synthesis comments"]
    
    F["visitInstanceMethod()"] --> G["Check CDVisitorPropertyState"]
    G --> H{Property exists?}
    H -->|Yes| I["visitProperty() if not used"]
    H -->|No| J["Output method declaration"]
```

Sources: [Source/CDTextClassDumpVisitor.m:122-139](), [Source/CDTextClassDumpVisitor.m:217-295]()

## Multi-File Header Generation

`CDMultiFileVisitor` generates separate `.h` files for each class, category, and protocol, along with proper import statements and forward declarations.

### File Generation Strategy

| Entity Type | Filename Pattern | Example |
|---|---|---|
| Class | `{ClassName}.h` | `NSString.h` |
| Category | `{ClassName}-{CategoryName}.h` | `NSString-MyAdditions.h` |
| Protocol | `{ProtocolName}-Protocol.h` | `NSCoding-Protocol.h` |
| Structures | `CDStructures.h` | `CDStructures.h` |

### Reference Tracking System

The multi-file visitor maintains several data structures to track dependencies:

```mermaid
graph TD
    A["referencedClassNames"] --> B["Forward class declarations"]
    C["referencedProtocolNames"] --> D["Protocol imports"]
    E["weaklyReferencedProtocolNames"] --> F["Protocol forward declarations"]
    G["frameworkNamesByClassName"] --> H["System framework imports"]
    I["frameworkNamesByProtocolName"] --> J["Protocol framework imports"]
    
    K["referenceLocation"] --> L["Insertion point for references"]
    
    M["CDTypeController delegate"] --> A
    M --> E
```

Sources: [Source/CDMultiFileVisitor.m:16-39](), [Source/CDMultiFileVisitor.m:193-201]()

### Import Generation Logic

The visitor generates different import statements based on framework mapping:

- **System Framework Classes**: `#import <Foundation/NSString.h>`
- **Local Classes**: `#import "MyClass.h"`
- **System Framework Protocols**: `#import <Foundation/NSCoding-Protocol.h>`
- **Local Protocols**: `#import "MyProtocol-Protocol.h"`

Sources: [Source/CDMultiFileVisitor.m:222-247]()

### Framework Mapping Integration

The multi-file visitor uses `CDClassFrameworkVisitor` to determine which framework each class belongs to, enabling proper import statement generation:

```mermaid
sequenceDiagram
    participant MFV as CDMultiFileVisitor
    participant CFV as CDClassFrameworkVisitor
    participant CD as CDClassDump
    
    MFV->>CFV: buildClassFrameworks()
    MFV->>CD: recursivelyVisit(CFV)
    CFV->>CFV: Build framework mappings
    CFV-->>MFV: frameworkNamesByClassName
    CFV-->>MFV: frameworkNamesByProtocolName
    
    Note over MFV: Use mappings for import generation
    MFV->>MFV: importStringForClassName()
    MFV->>MFV: importStringForProtocolName()
```

Sources: [Source/CDMultiFileVisitor.m:358-366]()

## Method Search Output

`CDFindMethodVisitor` provides method search functionality, showing only methods that match a search string along with their containing context.

### Search Process

1. **Context Tracking**: Maintains current class/category/protocol being visited
2. **String Matching**: Uses `NSRange` to find search string in method names  
3. **Lazy Context Display**: Shows context only when first match is found
4. **Minimal Output**: Focuses on matching methods only

### Context Management

```mermaid
stateDiagram-v2
    [*] --> ContextSet: willVisitClass/Category/Protocol
    ContextSet --> ContextShown: showContextIfNecessary (on first match)
    ContextShown --> ContextShown: Additional matches
    ContextShown --> [*]: didVisitClass/Category/Protocol
    ContextSet --> [*]: didVisitClass/Category/Protocol (no matches)
```

Sources: [Source/CDFindMethodVisitor.m:119-141](), [Source/CDFindMethodVisitor.m:149-164]()

## Reference Management for Multi-File Output

The multi-file visitor implements a sophisticated reference tracking system to generate minimal but complete import statements.

### Reference Categories

- **Strong References**: Classes that need `#import` statements (inheritance, composition)
- **Weak References**: Classes that can use `@class` forward declarations  
- **Protocol References**: Protocols that need `#import` statements
- **Weak Protocol References**: Protocols that can use `@protocol` forward declarations

### Reference String Generation

The `referenceString` method assembles the complete set of imports and forward declarations:

```mermaid
flowchart TD
    A["referenceString"] --> B["Protocol imports"]
    B --> C["@class forward declarations"]
    C --> D["@protocol forward declarations"]
    
    E["referencedProtocolNames"] --> F["importStringForProtocolName()"]
    F --> B
    
    G["referencedClassNames"] --> H["@class ClassName1, ClassName2;"]
    H --> C
    
    I["weaklyReferencedProtocolNames"] --> J["@protocol Protocol1, Protocol2;"]
    J --> D
```

Sources: [Source/CDMultiFileVisitor.m:322-354]()

## Integration with Type System

Output visitors integrate closely with the type system through the `CDTypeController` delegate pattern:

### Type Controller Callbacks

- `typeController:didReferenceClassName:` - Called when types reference classes
- `typeController:didReferenceProtocolNames:` - Called when types reference protocols

These callbacks ensure that all type-based dependencies are properly tracked for import generation.

Sources: [Source/CDMultiFileVisitor.m:193-201]()

---

