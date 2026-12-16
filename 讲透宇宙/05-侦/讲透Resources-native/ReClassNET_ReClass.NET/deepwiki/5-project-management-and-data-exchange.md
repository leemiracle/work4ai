<!-- source: DeepWiki mcp.deepwiki.com · repo ReClassNET/ReClass.NET · page 5 Project Management and Data Exchange · fetched 2026-11-16 -->

# Project Management and Data Exchange

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs](ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassFile.cs](ReClass.NET/DataExchange/ReClass/ReClassFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs](ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs)
- [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs](ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs)
- [ReClass.NET/Nodes/ClassUtil.cs](ReClass.NET/Nodes/ClassUtil.cs)
- [ReClass.NET/Project/ReClassNetProject.cs](ReClass.NET/Project/ReClassNetProject.cs)

</details>



This page provides an overview of how ReClass.NET manages its in-memory project state and exchanges that state with persistent storage and other applications. It covers the `ReClassNetProject` container, the native `.rcnet` file format, legacy file format importers, and clipboard-based node transfer.

For detailed coverage of each subsystem, see:
- [ReClassNetProject](#5.1) — the runtime project object
- [ReClass.NET File Format](#5.2) — `.rcnet` save/load and clipboard serialization
- [Legacy File Format Import](#5.3) — `.reclass` and `.reclassqt` importers

---

## Responsibilities and Scope

The project management subsystem is responsible for three things:

1. **Runtime state** — `ReClassNetProject` holds the authoritative list of `ClassNode` and `EnumDescription` objects that the rest of the application reads and mutates.
2. **Persistence** — `ReClassNetFile` serializes that state to and from a ZIP-packaged XML file (`.rcnet`).
3. **Interoperability** — `ReClassFile` and `ReClassQtFile` import data from earlier ReClass variants; `ReClassClipboard` allows node data to flow between ReClass.NET windows via the OS clipboard.

---

## High-Level Component Map

*How the project state and data exchange classes relate to each other.*

```mermaid
flowchart TD
    MainForm["MainForm\n(UI orchestrator)"]
    RCP["ReClassNetProject\n(runtime state)"]
    RCF["ReClassNetFile\n(native .rcnet)"]
    RCLegacy["ReClassFile\n(.reclass legacy)"]
    RCQt["ReClassQtFile\n(.reclassqt legacy)"]
    RCClip["ReClassClipboard\n(clipboard I/O)"]
    ZIP["ZIP archive\n(Data.xml inside)"]
    XmlLegacy["Plain XML file\n(.reclass / .reclassqt)"]
    Clipboard["OS Clipboard\n(custom format)"]

    MainForm -->|"owns"| RCP
    RCP -->|"read/write via"| RCF
    RCF -->|"wraps"| ZIP
    RCP -->|"import only via"| RCLegacy
    RCP -->|"import only via"| RCQt
    RCLegacy -->|"reads"| XmlLegacy
    RCQt -->|"reads"| XmlLegacy
    RCClip -->|"calls SerializeNodesToStream /\nDeserializeNodesFromStream"| RCF
    RCClip -->|"reads/writes"| Clipboard
```

Sources: [ReClass.NET/Project/ReClassNetProject.cs:1-216](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:1-83](), [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:1-30](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:1-58]()

---

## ReClassNetProject — Runtime State

`ReClassNetProject` ([ReClass.NET/Project/ReClassNetProject.cs:10-180]()) is the single source of truth for a loaded project. All UI components, code generators, and file I/O operate against this object.

| Member | Type | Purpose |
|---|---|---|
| `Classes` | `IReadOnlyList<ClassNode>` | All class nodes in the project |
| `Enums` | `IReadOnlyList<EnumDescription>` | All enum descriptors |
| `CustomData` | `CustomDataMap` | Plugin-specific key-value storage |
| `TypeMapping` | `CppTypeMapping` | C++ type overrides for code generation |
| `Path` | `string` | File system path of the last save/load |
| `ClassAdded` | event | Fired when a class is added |
| `ClassRemoved` | event | Fired when a class is removed |
| `EnumAdded` | event | Fired when an enum is added |
| `EnumRemoved` | event | Fired when an enum is removed |

Key mutating methods:

| Method | Behavior |
|---|---|
| `AddClass(ClassNode)` | Appends to `classes`, subscribes `NodesChanged_Handler`, fires `ClassAdded` |
| `Remove(ClassNode)` | Throws `ClassReferencedException` if other classes reference it |
| `RemoveUnusedClasses()` | Removes classes with no inbound references that contain only hex nodes |
| `AddEnum(EnumDescription)` | Appends to `enums`, fires `EnumAdded` |
| `RemoveEnum(EnumDescription)` | Throws `EnumReferencedException` if `EnumNode`s reference it |
| `Clear()` | Removes all classes and enums, fires all removal events |
| `ContainsClass(Guid)` | UUID-based existence check |
| `GetClassByUuid(Guid)` | UUID-based lookup |

Sources: [ReClass.NET/Project/ReClassNetProject.cs:10-180]()

---

## File Format Overview

### Native Format: `.rcnet`

The `.rcnet` file is a ZIP archive containing a single entry named `Data.xml`. The XML root element is `<reclass>` and carries a `version` attribute and a `type` (platform) attribute.

```mermaid
flowchart LR
    RCNET[".rcnet file\n(ZIP archive)"]
    DataXml["Data.xml\n(XML document)"]
    Root["&lt;reclass version=... type=...&gt;"]
    CustomData["&lt;custom_data&gt;"]
    TypeMapping["&lt;type_mapping&gt;"]
    Enums["&lt;enums&gt;\n  &lt;enum name size flags&gt;\n    &lt;item name value/&gt;\n  &lt;/enum&gt;"]
    Classes["&lt;classes&gt;\n  &lt;class uuid name comment address&gt;\n    &lt;node type name .../&gt;\n  &lt;/class&gt;"]

    RCNET --> DataXml
    DataXml --> Root
    Root --> CustomData
    Root --> TypeMapping
    Root --> Enums
    Root --> Classes
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Constants.cs:1-43](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:23-45](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:25-131]()

### Node Type Serialization

`ReClassNetFile` maintains two static dictionaries that map between .NET `Type` objects and their XML string identifiers:

- `buildInStringToTypeMap` — used during **load** to convert the `type` attribute string to a `Type`
- `buildInTypeToStringMap` — used during **save** to convert a `Type` back to a string; it is the inverse of the above

[ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:39-81]() lists all registered built-in node types. The static constructor [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:22-37]() adds legacy and renamed entries (e.g., `"VTableNode"` → `VirtualMethodTableNode`) so older files continue to load correctly.

### Per-Node XML Attributes

| Node kind | Extra XML attributes / children |
|---|---|
| All nodes | `name`, `comment`, `hidden` |
| `BaseClassWrapperNode` | `reference` (UUID of the inner `ClassNode`) |
| `BaseWrapperNode` (non-class) | nested `<node>` child element |
| `VirtualMethodTableNode` | `<method>` child elements |
| `UnionNode` | nested `<node>` child elements |
| `BaseWrapperArrayNode` | `count` |
| `BaseTextNode` | `length` |
| `BitFieldNode` | `bits` |
| `FunctionNode` | `signature`, `reference` (UUID of `BelongsToClass`) |
| `EnumNode` | `reference` (name of the `EnumDescription`) |

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:79-177](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:134-307]()

---

## Serialization and Deserialization Flow

*How `ReClassNetFile.Save` and `ReClassNetFile.Load` process a project.*

```mermaid
sequenceDiagram
    participant Caller
    participant RCF as "ReClassNetFile"
    participant ZIP as "ZipArchive"
    participant XML as "XDocument (Data.xml)"
    participant RCP as "ReClassNetProject"

    Note over Caller,RCP: Save path
    Caller->>RCF: "Save(filePath, logger)"
    RCF->>ZIP: "CreateEntry(\"Data.xml\")"
    RCF->>XML: "Build XDocument from project.Classes / Enums / CustomData / TypeMapping"
    RCF->>XML: "CreateClassElements → CreateElementFromNode (recursive)"
    RCF->>ZIP: "document.Save(entryStream)"

    Note over Caller,RCP: Load path
    Caller->>RCF: "Load(filePath, logger)"
    RCF->>ZIP: "GetEntry(\"Data.xml\")"
    RCF->>XML: "XDocument.Load(entryStream)"
    RCF->>RCP: "CustomData.Deserialize / TypeMapping.Deserialize"
    RCF->>RCP: "AddEnum for each <enum>"
    RCF->>RCP: "AddClass for each <class> (first pass, no children)"
    RCF->>RCP: "CreateNodeFromElement (second pass, fill children)"
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:18-131](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:16-45]()

The two-pass load strategy (first create all `ClassNode` shells, then populate children) ensures that forward class references within the XML are resolved correctly.

---

## Clipboard Transfer

`ReClassClipboard` ([ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55]()) transfers node data between ReClass.NET instances using a custom Windows clipboard format identified by the string `"ReClass.NET::Nodes"`.

| Method | What it does |
|---|---|
| `ContainsNodes` | Returns `true` if the clipboard contains data in the custom format |
| `Copy(nodes, logger)` | Calls `ReClassNetFile.SerializeNodesToStream` into a `MemoryStream`, stores bytes on clipboard |
| `Paste(templateProject, logger)` | Reads bytes from clipboard, calls `ReClassNetFile.DeserializeNodesFromStream` |

`SerializeNodesToStream` ([ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:179-240]()) builds a temporary `ReClassNetProject`, walks the node graph recursively to collect all referenced `ClassNode` objects, and serializes everything. Non-class nodes are wrapped in a synthetic class named `__Serialization_Class__`.

`DeserializeNodesFromStream` ([ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:315-339]()) loads into a temporary project seeded with the caller's existing classes (to resolve references), then separates the output into new `ClassNode` objects and raw `BaseNode` objects from the synthetic serialization class.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Write.cs:179-240](), [ReClass.NET/DataExchange/ReClass/ReClassNetFile.Read.cs:315-339]()

---

## Legacy Format Importers

Both legacy importers implement `IReClassImport` and populate an existing `ReClassNetProject`. Neither supports saving.

### `ReClassFile` — `.reclass` format

[ReClass.NET/DataExchange/ReClass/ReClassFile.cs:1-359]()

ReClass 2011–2016 files are plain XML. Node types are stored as integer indices. `ReClassFile` selects between two type index arrays based on a version comment at the top of the document:

| Version comment prefix | Type array |
|---|---|
| `reclass 2011`, `reclass 2013` | `typeMap2013` (30 entries) |
| `reclass 2015`, `reclass 2016` | `typeMap2016` (35 entries) |

Address strings from legacy files (e.g., `"game.exe" + *0x12345678`) are rewritten by `TransformAddressString` into the ReClass.NET expression format (e.g., `<game.exe> + [0x12345678]`).

### `ReClassQtFile` — `.reclassqt` format

[ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:1-184]()

ReClassQt files are also plain XML but use a `ClassId` attribute for class identity (instead of `Name`). Classes are nested under `<Namespace>` elements. The type map has 22 entries. Address dereference is controlled by a `DerefTwice` attribute on the class element.

### Legacy Node Type Migration

Both importers handle `ClassPointerNode` and `ClassInstanceArrayNode` — node types that were removed in ReClass.NET — by calling `GetEquivalentNode` to substitute a supported type at load time.

Sources: [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:28-87](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:53-89](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:278-356]()

---

## Interface Summary

```mermaid
classDiagram
    class IReClassImport {
        +Load(filePath, logger)
    }
    class IReClassExport {
        +Save(filePath, logger)
    }
    class ReClassNetFile {
        +Load(filePath, logger)
        +Load(stream, logger)
        +Save(filePath, logger)
        +Save(stream, logger)
        +SerializeNodesToStream(output, nodes, logger)$
        +DeserializeNodesFromStream(input, templateProject, logger)$
    }
    class ReClassFile {
        +Load(filePath, logger)
    }
    class ReClassQtFile {
        +Load(filePath, logger)
    }
    class ReClassClipboard {
        +ContainsNodes$
        +Copy(nodes, logger)$
        +Paste(templateProject, logger)$
    }
    class ReClassNetProject {
        +Classes
        +Enums
        +CustomData
        +TypeMapping
        +AddClass()
        +Remove()
        +AddEnum()
        +RemoveEnum()
        +Clear()
    }

    IReClassImport <|.. ReClassNetFile
    IReClassExport <|.. ReClassNetFile
    IReClassImport <|.. ReClassFile
    IReClassImport <|.. ReClassQtFile
    ReClassNetFile --> ReClassNetProject
    ReClassFile --> ReClassNetProject
    ReClassQtFile --> ReClassNetProject
    ReClassClipboard ..> ReClassNetFile : "uses static methods"
```

Sources: [ReClass.NET/DataExchange/ReClass/ReClassNetFile.cs:11](), [ReClass.NET/DataExchange/ReClass/ReClassFile.cs:14](), [ReClass.NET/DataExchange/ReClass/ReClassQtFile.cs:14](), [ReClass.NET/DataExchange/ReClass/ReClassClipboard.cs:1-55](), [ReClass.NET/Project/ReClassNetProject.cs:10-50]()

---

