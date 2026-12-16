<!-- source: DeepWiki mcp.deepwiki.com · repo FLEXTool/FLEX · page 3 Object Exploration · fetched 2026-11-16 -->

# Object Exploration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Classes/ObjectExplorers/FLEXObjectExplorer.h](Classes/ObjectExplorers/FLEXObjectExplorer.h)
- [Classes/ObjectExplorers/FLEXObjectExplorer.m](Classes/ObjectExplorers/FLEXObjectExplorer.m)
- [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m](Classes/ObjectExplorers/FLEXObjectExplorerViewController.m)
- [Classes/ObjectExplorers/Sections/FLEXMetadataSection.h](Classes/ObjectExplorers/Sections/FLEXMetadataSection.h)
- [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m](Classes/ObjectExplorers/Sections/FLEXMetadataSection.m)
- [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h](Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h)
- [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m](Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m)

</details>



The Object Exploration system provides runtime introspection and manipulation capabilities for examining any object or class in an iOS application. This system allows developers to inspect properties, instance variables, methods, protocols, and class hierarchies at runtime, with support for editing values and calling methods dynamically.

For information about global state exploration (files, databases, logs), see [Global State Explorers](#6). For network request inspection, see [Network Monitoring](#4).

## System Architecture

The Object Exploration system is built around a layered architecture that separates data modeling, UI presentation, and runtime introspection:

```mermaid
graph TB
    subgraph "Factory Layer"
        OEFF["FLEXObjectExplorerFactory<br/>View Controller Factory"]
        SFF["FLEXShortcutsFactory<br/>Runtime Enhancement"]
    end
    
    subgraph "Core Data Model"
        OE["FLEXObjectExplorer<br/>Runtime Metadata Model"]
        OEVC["FLEXObjectExplorerViewController<br/>Main UI Controller"]
    end
    
    subgraph "Section Management"
        MS["FLEXMetadataSection<br/>Runtime Metadata Display"]
        SS["FLEXShortcutsSection<br/>Custom Actions"]
    end
    
    subgraph "Runtime Introspection"
        MIRROR["FLEXMirror<br/>Reflection Engine"]
        PROP["FLEXProperty<br/>Property Metadata"]
        METH["FLEXMethod<br/>Method Metadata"]
        IVAR["FLEXIvar<br/>Instance Variable Metadata"]
        PROT["FLEXProtocol<br/>Protocol Metadata"]
    end
    
    subgraph "Editing Interface"
        FEVC["FLEXFieldEditorViewController<br/>Property/Ivar Editor"]
        MCVC["FLEXMethodCallingViewController<br/>Method Invoker"]
    end
    
    OEFF --> OEVC
    SFF --> SS
    OEVC --> OE
    OEVC --> MS
    OEVC --> SS
    
    OE --> MIRROR
    MIRROR --> PROP
    MIRROR --> METH
    MIRROR --> IVAR
    MIRROR --> PROT
    
    MS --> PROP
    MS --> METH
    MS --> IVAR
    MS --> PROT
    
    MS --> FEVC
    MS --> MCVC
```

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:1-394](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:1-421](), [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m:1-234]()

## Core Components

### FLEXObjectExplorer

The `FLEXObjectExplorer` class serves as the central data model for object exploration, providing structured access to runtime metadata:

| Component | Purpose | Data Source |
|-----------|---------|-------------|
| `object` | Target object or class being explored | User-provided instance or class |
| `classScope` | Index into class hierarchy for scoped viewing | Class hierarchy navigation |
| `properties` | Instance properties for current scope | `FLEXMirror` reflection |
| `classMethods` | Class methods for current scope | `FLEXMirror` reflection |
| `ivars` | Instance variables for current scope | `FLEXMirror` reflection |
| `conformedProtocols` | Protocols adopted by current scope | `FLEXMirror` reflection |

The explorer maintains parallel arrays for each metadata type - one containing all metadata across the class hierarchy (`allProperties`, `allMethods`, etc.) and one containing only the metadata for the currently selected class scope.

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorer.h:21-73](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:150-322]()

### FLEXObjectExplorerViewController

The main UI controller orchestrates the object exploration interface with the following key responsibilities:

```mermaid
graph TB
    subgraph "UI Components"
        SEARCH["Search Bar<br/>Filter metadata"]
        CAROUSEL["Scope Carousel<br/>Class hierarchy navigation"]
        TOOLBAR["Toolbar<br/>Actions and options"]
        SECTIONS["Table Sections<br/>Metadata display"]
    end
    
    subgraph "Data Management"
        EXPLORER["FLEXObjectExplorer<br/>Data model"]
        FILTER["Filter Logic<br/>Search and scope"]
        PREFS["User Preferences<br/>Display options"]
    end
    
    subgraph "User Actions"
        SHARE["Share Options<br/>Copy, bookmark"]
        MORE["More Options<br/>Display preferences"]
        SWIPE["Swipe Gestures<br/>Hierarchy navigation"]
    end
    
    SEARCH --> FILTER
    CAROUSEL --> FILTER
    FILTER --> EXPLORER
    SECTIONS --> EXPLORER
    
    TOOLBAR --> SHARE
    TOOLBAR --> MORE
    MORE --> PREFS
    PREFS --> EXPLORER
    
    SWIPE --> CAROUSEL
```

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:87-139](), [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:160-213]()

## Runtime Metadata Protocol

The object exploration system uses the `FLEXRuntimeMetadata` protocol to provide a unified interface for all types of runtime metadata:

```mermaid
graph TB
    subgraph "Metadata Protocol"
        PROTO["FLEXRuntimeMetadata<br/>Protocol"]
    end
    
    subgraph "Core Metadata Types"
        PROP["FLEXProperty<br/>Properties"]
        IVAR["FLEXIvar<br/>Instance Variables"]
        METH["FLEXMethod<br/>Methods"]
        PROT_IMPL["FLEXProtocol<br/>Protocols"]
        STATIC["FLEXStaticMetadata<br/>Static Information"]
    end
    
    subgraph "Protocol Methods"
        NAME["name<br/>Identifier"]
        DESC["description<br/>Display name"]
        PREVIEW["previewWithTarget:<br/>Value preview"]
        VIEWER["viewerWithTarget:<br/>Detail view"]
        EDITOR["editorWithTarget:<br/>Edit interface"]
        ACCESSORY["suggestedAccessoryType<br/>UI hints"]
    end
    
    PROTO --> PROP
    PROTO --> IVAR
    PROTO --> METH
    PROTO --> PROT_IMPL
    PROTO --> STATIC
    
    PROP --> NAME
    PROP --> DESC
    PROP --> PREVIEW
    PROP --> VIEWER
    PROP --> EDITOR
    PROP --> ACCESSORY
```

Each metadata type implements specific behavior for editing capabilities, value preview, and navigation options. Properties and ivars support editing when their types are compatible with the argument input system, while methods provide calling interfaces.

**Sources:** [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.h:30-61](), [Classes/Utility/Categories/FLEXRuntime+UIKitHelpers.m:32-635]()

## Metadata Sections

The `FLEXMetadataSection` class handles the display of runtime metadata in table view sections:

| Section Type | Content | Filter Behavior |
|--------------|---------|-----------------|
| `FLEXMetadataKindProperties` | Instance properties | Name-based filtering |
| `FLEXMetadataKindClassProperties` | Class properties | Name-based filtering |
| `FLEXMetadataKindIvars` | Instance variables | Name-based filtering |
| `FLEXMetadataKindMethods` | Instance methods | Name-based filtering |
| `FLEXMetadataKindClassMethods` | Class methods | Name-based filtering |
| `FLEXMetadataKindProtocols` | Adopted protocols | Name-based filtering |
| `FLEXMetadataKindClassHierarchy` | Superclass chain | No filtering |
| `FLEXMetadataKindOther` | Instance size, image name | No filtering |

Each section automatically updates its title to show filtered vs. total counts and provides context menus with metadata-specific actions.

**Sources:** [Classes/ObjectExplorers/Sections/FLEXMetadataSection.h:12-37](), [Classes/ObjectExplorers/Sections/FLEXMetadataSection.m:118-160]()

## Configuration and Filtering

The object exploration system supports extensive configuration through user defaults:

```mermaid
graph TB
    subgraph "User Preferences"
        HIDE_IVARS["Hide Property-Backing Ivars<br/>kFLEXDefaultsHidePropertyIvarsKey"]
        HIDE_METHODS["Hide Property-Backing Methods<br/>kFLEXDefaultsHidePropertyMethodsKey"]
        HIDE_PRIVATE["Hide Private Methods<br/>kFLEXDefaultsHidePrivateMethodsKey"]
        SHOW_OVERRIDES["Show Method Overrides<br/>kFLEXDefaultsShowMethodOverridesKey"]
        HIDE_PREVIEWS["Hide Variable Previews<br/>kFLEXDefaultsHideVariablePreviewsKey"]
    end
    
    subgraph "Filter Logic"
        PROPERTY_FILTER["Property Method Filter<br/>Remove getters/setters"]
        IVAR_FILTER["Backing Ivar Filter<br/>Remove property ivars"]
        PRIVATE_FILTER["Private Method Filter<br/>Remove underscore methods"]
        OVERRIDE_FILTER["Override Filter<br/>Remove superclass duplicates"]
    end
    
    subgraph "Data Pipeline"
        RAW_DATA["Raw Metadata<br/>From FLEXMirror"]
        FILTERED_DATA["Filtered Metadata<br/>Applied preferences"]
        DISPLAY_DATA["Display Data<br/>Current scope"]
    end
    
    HIDE_IVARS --> IVAR_FILTER
    HIDE_METHODS --> PROPERTY_FILTER
    HIDE_PRIVATE --> PRIVATE_FILTER
    SHOW_OVERRIDES --> OVERRIDE_FILTER
    
    RAW_DATA --> PROPERTY_FILTER
    RAW_DATA --> IVAR_FILTER
    RAW_DATA --> PRIVATE_FILTER
    RAW_DATA --> OVERRIDE_FILTER
    
    PROPERTY_FILTER --> FILTERED_DATA
    IVAR_FILTER --> FILTERED_DATA
    PRIVATE_FILTER --> FILTERED_DATA
    OVERRIDE_FILTER --> FILTERED_DATA
    
    FILTERED_DATA --> DISPLAY_DATA
```

The filtering system applies preferences at metadata load time and maintains separate filtered arrays for each class in the hierarchy. This allows for efficient scope switching without recomputing filters.

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorer.m:163-321](), [Classes/ObjectExplorers/FLEXObjectExplorerViewController.m:298-337]()

## Swift Integration

The object exploration system includes support for Swift objects through the optional Reflex integration:

```mermaid
graph TB
    subgraph "Mirror Selection"
        CHECK["FLEXIsSwiftObjectOrClass<br/>Swift object detection"]
        AVAILABLE["reflexAvailable<br/>Feature flag"]
        DECIDE["Mirror Selection Logic"]
    end
    
    subgraph "Mirror Implementations"
        OBJC_MIRROR["FLEXMirror<br/>Objective-C reflection"]
        SWIFT_MIRROR["FLEXSwiftMirror<br/>Swift reflection"]
    end
    
    subgraph "Unified Interface"
        PROPS["properties<br/>Property metadata"]
        METHODS["methods<br/>Method metadata"]
        IVARS["ivars<br/>Instance variables"]
    end
    
    CHECK --> DECIDE
    AVAILABLE --> DECIDE
    DECIDE --> OBJC_MIRROR
    DECIDE --> SWIFT_MIRROR
    
    OBJC_MIRROR --> PROPS
    OBJC_MIRROR --> METHODS
    OBJC_MIRROR --> IVARS
    
    SWIFT_MIRROR --> PROPS
    SWIFT_MIRROR --> METHODS
    SWIFT_MIRROR --> IVARS
```

The system automatically detects Swift objects and uses the appropriate mirror implementation when available, providing a seamless experience across both Objective-C and Swift objects.

**Sources:** [Classes/ObjectExplorers/FLEXObjectExplorer.m:75-90](), [Classes/ObjectExplorers/FLEXObjectExplorer.m:414-421]()

---

