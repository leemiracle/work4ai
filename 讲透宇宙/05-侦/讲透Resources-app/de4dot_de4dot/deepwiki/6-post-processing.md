<!-- source: DeepWiki mcp.deepwiki.com · repo de4dot/de4dot · page 6 Post-Processing · fetched 2026-11-16 -->

# Post-Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [de4dot.code/renamer/Renamer.cs](de4dot.code/renamer/Renamer.cs)
- [de4dot.code/renamer/asmmodules/EventDef.cs](de4dot.code/renamer/asmmodules/EventDef.cs)
- [de4dot.code/renamer/asmmodules/MethodDef.cs](de4dot.code/renamer/asmmodules/MethodDef.cs)
- [de4dot.code/renamer/asmmodules/Module.cs](de4dot.code/renamer/asmmodules/Module.cs)
- [de4dot.code/renamer/asmmodules/Modules.cs](de4dot.code/renamer/asmmodules/Modules.cs)
- [de4dot.code/renamer/asmmodules/PropertyDef.cs](de4dot.code/renamer/asmmodules/PropertyDef.cs)
- [de4dot.code/renamer/asmmodules/RefDict.cs](de4dot.code/renamer/asmmodules/RefDict.cs)
- [de4dot.code/renamer/asmmodules/TypeDef.cs](de4dot.code/renamer/asmmodules/TypeDef.cs)

</details>



Post-processing in de4dot refers to the final stages of deobfuscation that improve code readability after the main obfuscation-specific transforms have been applied. This includes renaming obfuscated symbols to more meaningful names and restoring obfuscated structural elements like properties and events. These steps make the deobfuscated code significantly more understandable and closer to its original form.

For information about the specific deobfuscators that run before post-processing, see [Obfuscator-Specific Deobfuscators](#5). For details about the overall deobfuscation pipeline, see [Deobfuscation Pipeline](#2.2).

## Overview of Post-Processing

Post-processing is executed after the obfuscator-specific deobfuscation is complete. It applies generic improvements to make the code more readable, regardless of which obfuscator was used.

```mermaid
flowchart TB
    subgraph "Deobfuscation Pipeline"
        ObfDetect["Obfuscator Detection"]
        SpecificDeob["Obfuscator-Specific Deobfuscation"]
        PostProc["Post-Processing"]
    end
    
    subgraph "Post-Processing Components"
        SymbolRenamer["Symbol Renamer"]
        TypeRestorer["Type Restorer"]
        PropEventRestorer["Property/Event Restorer"]
        ResourceRenamer["Resource Renamer"]
    end

    ObfDetect --> SpecificDeob
    SpecificDeob --> PostProc
    PostProc --> SymbolRenamer
    SymbolRenamer --> TypeRestorer
    TypeRestorer --> PropEventRestorer
    PropEventRestorer --> ResourceRenamer
```

Sources: [de4dot.code/renamer/Renamer.cs:232-251]()

## Symbol Renaming

The Symbol Renamer is responsible for replacing obfuscated symbol names with more meaningful alternatives. It handles renaming of various symbol types, which can be configured via `RenamerFlags`.

```mermaid
classDiagram
    class "Renamer" {
        +RenamerFlags RenamerFlags
        +bool RenameNamespaces
        +bool RenameTypes
        +bool RenameProperties
        +bool RenameEvents
        +bool RenameFields
        +bool RenameMethods
        +bool RenameMethodArgs
        +bool RenameGenericParams
        +void Rename()
    }
    
    class "RenamerFlags" {
        <<enumeration>>
        RenameNamespaces
        RenameTypes
        RenameProperties
        RenameEvents
        RenameFields
        RenameMethods
        RenameMethodArgs
        RenameGenericParams
        RestoreProperties
        RestorePropertiesFromNames
        RestoreEvents
        RestoreEventsFromNames
        DontCreateNewParamDefs
        DontRenameDelegateFields
    }
    
    "Renamer" --> "RenamerFlags"
```

Sources: [de4dot.code/renamer/Renamer.cs:30-45](), [de4dot.code/renamer/Renamer.cs:47-174]()

### Renaming Process Flow

The renaming process follows a specific order to ensure all symbol references are correctly updated:

```mermaid
flowchart TD
    Start["Start Renaming"] --> RenameResourceKeys["Rename Resource Keys"]
    RenameResourceKeys --> RenameTypeDefs["Rename Type Definitions"]
    RenameTypeDefs --> RenameTypeRefs["Rename Type References"]
    RenameTypeRefs --> RestorePropEvents["Restore Properties and Events"]
    RestorePropEvents --> PrepareMemberRename["Prepare Member Renames"]
    PrepareMemberRename --> RenameMemberDefs["Rename Member Definitions"]
    RenameMemberDefs --> RenameMemberRefs["Rename Member References"]
    RenameMemberRefs --> RemoveOverrides["Remove Useless Overrides"]
    RemoveOverrides --> RenameResources["Rename Resources"]
    RenameResources --> End["End Renaming"]
```

Sources: [de4dot.code/renamer/Renamer.cs:232-251]()

### Type and Member Renaming

Type renaming is performed first, as types are the foundation for all other symbols. The process handles special cases, such as:

1. Preserving visibility of types (public vs. private)
2. Handling nested types appropriately
3. Fixing CLS-compliant type names for generic types (e.g., `Class1`2`)
4. Removing unnecessary namespaces with only one class

```mermaid
flowchart TD
    RenameTypes["Rename Types"] --> RemoveOneClassNS["Remove Single-Class Namespaces"]
    RemoveOneClassNS --> PrepareRename["Prepare Rename Types"]
    PrepareRename --> FixCLSNames["Fix CLS Type Names"]
    FixCLSNames --> RenameNonNested["Rename Non-Nested Types"]
    RenameNonNested --> RenameNested["Rename Nested Types"]
```

Sources: [de4dot.code/renamer/Renamer.cs:286-302](), [de4dot.code/renamer/Renamer.cs:332-339]()

Member renaming follows a hierarchical approach, working its way through types and their members:

1. Fields are renamed first
2. Properties and events are renamed next
3. Methods and their parameters are renamed last

Sources: [de4dot.code/renamer/Renamer.cs:401-407]()

## Property and Event Restoration

A significant part of post-processing is restoring properties and events that obfuscators often convert to plain methods.

### Property Restoration

Properties in .NET are implemented using special methods with names like `get_PropertyName` and `set_PropertyName`. The property restorer identifies these method patterns and recreates the properties.

```mermaid
flowchart TD
    Start["Start Property Restoration"] --> DetectVirtual["Restore Virtual Properties"]
    DetectVirtual --> DetectExplicit["Restore Explicit Virtual Properties"]
    DetectExplicit --> DetectNames["Restore Properties from Names"]
    DetectNames --> RestoreGetter["Create Property Getter if get_* method"]
    RestoreGetter --> RestoreSetter["Create Property Setter if set_* method"]
    RestoreSetter --> End["End Property Restoration"]
```

Sources: [de4dot.code/renamer/Renamer.cs:586-746]()

### Event Restoration

Similarly, events in .NET use methods with names like `add_EventName` and `remove_EventName`. The event restorer identifies these patterns and reconstructs the events.

```mermaid
flowchart TD
    Start["Start Event Restoration"] --> RestoreVirtual["Restore Virtual Events"]
    RestoreVirtual --> RestoreExplicit["Restore Explicit Virtual Events"]
    RestoreExplicit --> RestoreFromNames["Restore Events from Names"]
    RestoreFromNames --> RestoreAdder["Create Event Adder if add_* method"]
    RestoreAdder --> RestoreRemover["Create Event Remover if remove_* method"]
    RestoreRemover --> End["End Event Restoration"]
```

Sources: [de4dot.code/renamer/Renamer.cs:847-973]()

## Module and Assembly Handling

Post-processing handles multiple modules and assemblies, with special care for references between them.

```mermaid
classDiagram
    class "Modules" {
        +IList~Module~ TheModules
        +IEnumerable~MTypeDef~ AllTypes
        +void Initialize()
        +void Add(Module)
        +void OnTypesRenamed()
        +MethodNameGroups InitializeVirtualMembers()
    }
    
    class "Module" {
        +IObfuscatedFile ObfuscatedFile
        +ModuleDefMD ModuleDefMD
        +IEnumerable~MTypeDef~ GetAllTypes()
        +void FindAllMemberRefs()
        +void ResolveAllRefs()
    }
    
    class "MTypeDef" {
        +TypeDef TypeDef
        +bool HasModule
        +IList~MGenericParamDef~ GenericParams
        +IEnumerable~MTypeDef~ NestedTypes
        +void AddMembers()
        +void InitializeVirtualMembers()
    }
    
    Modules "1" --> "*" Module: contains
    Module "1" --> "*" MTypeDef: contains
```

Sources: [de4dot.code/renamer/asmmodules/Modules.cs:26-39](), [de4dot.code/renamer/asmmodules/Module.cs:56-63](), [de4dot.code/renamer/asmmodules/TypeDef.cs:214-220]()

## Resource Renaming

As a final step, resources that reference renamed types are updated to maintain consistency:

```mermaid
flowchart TD
    Start["Start Resource Renaming"] --> FindResources["Find Resources in Each Module"]
    FindResources --> CollectRenamedTypes["Collect Renamed Types"]
    CollectRenamedTypes --> UpdateResources["Update Resource References"]
    UpdateResources --> End["End Resource Renaming"]
```

Sources: [de4dot.code/renamer/Renamer.cs:520-542]()

## Configuration Options

Post-processing behavior can be extensively configured through the `RenamerFlags` enumeration:

| Flag | Description |
|------|-------------|
| `RenameNamespaces` | Rename obfuscated namespaces |
| `RenameTypes` | Rename obfuscated types |
| `RenameProperties` | Rename obfuscated properties |
| `RenameEvents` | Rename obfuscated events |
| `RenameFields` | Rename obfuscated fields |
| `RenameMethods` | Rename obfuscated methods |
| `RenameMethodArgs` | Rename obfuscated method arguments |
| `RenameGenericParams` | Rename obfuscated generic parameters |
| `RestoreProperties` | Restore properties from getter/setter methods |
| `RestorePropertiesFromNames` | Restore properties based on method name patterns |
| `RestoreEvents` | Restore events from add/remove methods |
| `RestoreEventsFromNames` | Restore events based on method name patterns |
| `DontCreateNewParamDefs` | Don't create new parameter definitions |
| `DontRenameDelegateFields` | Don't rename fields in delegate classes |

Sources: [de4dot.code/renamer/Renamer.cs:30-45]()

## Special Handling

### XAML Detection

The post-processor includes special handling for XAML-based applications. Since XAML relies heavily on reflection and exact naming, renaming can break XAML applications. The system detects XAML resources and warns users accordingly.

Sources: [de4dot.code/renamer/Renamer.cs:200-229]()

### Virtual Method Handling

Special care is taken when handling virtual methods to preserve the inheritance hierarchy. This includes:

1. Identifying method overrides
2. Maintaining consistent naming across an inheritance chain
3. Removing unnecessary override directives

Sources: [de4dot.code/renamer/Renamer.cs:262-284]()

### Interface Implementation Detection

The system detects and correctly handles interface implementations, which is crucial for maintaining program semantics:

```mermaid
flowchart TD
    Start["Detect Interface Implementations"] --> FindInterfaces["Find All Implemented Interfaces"]
    FindInterfaces --> CheckDeclarations["Check Interface Method Declarations"]
    CheckDeclarations --> FindImplementations["Find Implementation Methods"]
    FindImplementations --> MatchMethods["Match Interface Methods to Implementations"]
    MatchMethods --> FixNames["Ensure Consistent Naming"]
```

Sources: [de4dot.code/renamer/asmmodules/TypeDef.cs:392-529]()

## Integration with Overall Deobfuscation Process

Post-processing is executed as the final major phase of the deobfuscation pipeline:

```mermaid
sequenceDiagram
    participant CLI as "Command Line Interface"
    participant Core as "Core Deobfuscation Engine"
    participant ObfDetect as "Obfuscator Detection"
    participant SpecDeob as "Specific Deobfuscator"
    participant PostProc as "Post-Processing"
    
    CLI->>Core: Start Deobfuscation
    Core->>ObfDetect: Detect Obfuscator
    ObfDetect->>SpecDeob: Apply Specific Deobfuscator
    SpecDeob-->>Core: Deobfuscation Complete
    Core->>PostProc: Begin Post-Processing
    PostProc->>PostProc: Rename Symbols
    PostProc->>PostProc: Restore Types
    PostProc->>PostProc: Restore Properties/Events
    PostProc-->>Core: Post-Processing Complete
    Core-->>CLI: Save Deobfuscated Files
```

Sources: [de4dot.code/renamer/Renamer.cs:232-251]()

## Conclusion

Post-processing is a critical step in making deobfuscated code usable and understandable. It transforms the syntactically valid but difficult-to-read code produced by the main deobfuscation into a form that more closely resembles the original code before obfuscation. The Symbol Renamer and Type Restorer work together to provide meaningful names and restore object-oriented constructs, making the code amenable to further analysis or modification.

For more detailed information about specific components, see [Symbol Renaming](#6.1) and [Type Restoration](#6.2).

---

