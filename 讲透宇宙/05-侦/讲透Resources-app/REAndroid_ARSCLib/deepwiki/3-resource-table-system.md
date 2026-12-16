<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/ARSCLib · page 3 Resource Table System · fetched 2026-11-16 -->

# Resource Table System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/array/EntryArray.java](src/main/java/com/reandroid/arsc/array/EntryArray.java)
- [src/main/java/com/reandroid/arsc/array/PackageArray.java](src/main/java/com/reandroid/arsc/array/PackageArray.java)
- [src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java](src/main/java/com/reandroid/arsc/array/SpecTypePairArray.java)
- [src/main/java/com/reandroid/arsc/array/TypeBlockArray.java](src/main/java/com/reandroid/arsc/array/TypeBlockArray.java)
- [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java](src/main/java/com/reandroid/arsc/chunk/PackageBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/SpecBlock.java](src/main/java/com/reandroid/arsc/chunk/SpecBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TableBlock.java](src/main/java/com/reandroid/arsc/chunk/TableBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java](src/main/java/com/reandroid/arsc/chunk/TypeBlock.java)
- [src/main/java/com/reandroid/arsc/container/SpecTypePair.java](src/main/java/com/reandroid/arsc/container/SpecTypePair.java)
- [src/main/java/com/reandroid/arsc/model/ResourceEntry.java](src/main/java/com/reandroid/arsc/model/ResourceEntry.java)
- [src/main/java/com/reandroid/arsc/value/Entry.java](src/main/java/com/reandroid/arsc/value/Entry.java)

</details>



The Resource Table System is a core component of ARSCLib that manages Android's binary resource tables (`resources.arsc`). It provides a structured representation of all resources in an Android application, enabling programmatic access, modification, and creation of resources.

For information about XML processing, see [XML Processing System](#4). For details on APK bundling and loading, see [APK Module System](#2).

## Overview

The Resource Table System represents the hierarchical structure of Android resources, organized into packages, types, and entries. It handles resource configurations, allowing applications to provide alternative resources for different device configurations (languages, screen sizes, etc.).

```mermaid
graph TD
    TableBlock["TableBlock"] --> StringPool["TableStringPool"]
    TableBlock --> PackageArray["PackageArray"]
    PackageArray --> PackageBlock["PackageBlock"]
    
    PackageBlock --> TypeStringPool["TypeStringPool"]
    PackageBlock --> SpecStringPool["SpecStringPool"]
    PackageBlock --> PackageBody["PackageBody"]
    
    PackageBody --> SpecTypePairArray["SpecTypePairArray"]
    SpecTypePairArray --> SpecTypePair["SpecTypePair"]
    
    SpecTypePair --> SpecBlock["SpecBlock"]
    SpecTypePair --> TypeBlockArray["TypeBlockArray"]
    
    TypeBlockArray --> TypeBlock["TypeBlock"]
    TypeBlock --> EntryArray["EntryArray"]
    EntryArray --> Entry["Entry"]
    
    Entry --> TableEntry["TableEntry"]
    TableEntry --> ValueHeader["ValueHeader"]
    TableEntry --> ResValue["ResValue/ResValueMapArray"]
```

Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-66](). [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97](). [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-67]().

## Resource Table Structure

The resource table follows a hierarchical structure that maps to how Android organizes resources:

```mermaid
classDiagram
    class TableBlock {
        +TableStringPool stringPool
        +PackageArray packageArray
        +getResource(int resourceId)
        +getResource(String type, String name)
    }
    
    class PackageBlock {
        +int id
        +String name
        +TypeStringPool typeStringPool
        +SpecStringPool specStringPool
        +SpecTypePairArray specTypePairArray
        +getResource(int typeId, int entryId)
    }
    
    class SpecTypePair {
        +SpecBlock specBlock
        +TypeBlockArray typeBlockArray
        +getTypeId()
        +getTypeName()
    }
    
    class TypeBlock {
        +byte typeId
        +ResConfig resConfig
        +EntryArray entryArray
        +getEntry(int entryId)
    }
    
    class Entry {
        +getResourceId()
        +getName()
        +getValueType()
        +getValueAsString()
    }
    
    TableBlock "1" --> "*" PackageBlock
    PackageBlock "1" --> "*" SpecTypePair
    SpecTypePair "1" --> "*" TypeBlock
    TypeBlock "1" --> "*" Entry
```

Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:47-66](). [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97](). [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-67](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-64](). [src/main/java/com/reandroid/arsc/value/Entry.java:48-64]().

---

## 3.1. Package Blocks

The `PackageBlock` class acts as the container for a single resource package (such as app resources at `0x7f` or framework resources at `0x01`). It organizes resources using `SpecTypePair` instances which pair `SpecBlock` declarations with `TypeBlockArray` containers holding configuration-specific `TypeBlock` instances. Chunk headers and body structures govern serialization and memory layout.

For full technical details, chunk headers, and package body manipulation, see [Package Blocks](#3.1).

Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:69-97](). [src/main/java/com/reandroid/arsc/container/SpecTypePair.java:47-67](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-64]().

---

## 3.2. Resource Entries and Values

Resource entries (`Entry`) represent individual resources within a `TypeBlock`. They wrap either standard `ResValue` instances or complex `ResValueMap` bag structures (used for styles, arrays, and plurals). ARSCLib provides extensive typing, attribute formats, and value coding utilities to encode and decode values seamlessly.

For full details on entry layouts, bags, value types, and coding, see [Resource Entries and Values](#3.2).

Sources: [src/main/java/com/reandroid/arsc/value/Entry.java:48-64](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:43-64]().

---

## 3.3. String Pools

String management is central to `resources.arsc` efficiency. ARSCLib implements specialized string pools (`TableStringPool`, `TypeStringPool`, and `SpecStringPool`) using `StringPool` and `StringItem` abstractions, supporting styles, global table strings, type names, and resource name mappings, alongside binary XML string pools and ID maps.

For in-depth information on string pool indexing, styles, and deduplication, see [String Pools](#3.3).

Sources: [src/main/java/com/reandroid/arsc/chunk/TableBlock.java:50-66](). [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:75-76]().

---

## 3.4. Resource Configurations

The `ResConfig` class represents device configuration qualifiers such as locales, screen densities, orientations, and SDK version flags. It handles parsing qualifiers from string representations (e.g., `en-rUS-xxhdpi-v21`), matching configurations against device specs, and binary serialization.

For detailed parsing rules, specificity comparisons, and configuration serialization, see [Resource Configurations](#3.4).

Sources: [src/main/java/com/reandroid/arsc/value/ResConfig.java:28-40](). [src/main/java/com/reandroid/arsc/chunk/TypeBlock.java:28-29]().

---

## 3.5. Overlayables, Staged Aliases and Identifiers

Advanced features of resource tables include overlayable resource policies (`OverlayableList`), staged API aliases (`StagedAliasList`), and identifier tracking packages (`com.reandroid.arsc.model`). These components enable APK overlay enforcement, API staging compatibility, and robust resource name/ID tracking.

For technical specifics on overlay policies, staged mappings, and identifiers, see [Overlayables, Staged Aliases and Identifiers](#3.5).

Sources: [src/main/java/com/reandroid/arsc/chunk/PackageBlock.java:32-36](). [src/main/java/com/reandroid/arsc/value/StagedAliasEntry.java:1-30]().

---

