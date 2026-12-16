<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/ARSCLib · page 6 Utility Systems · fetched 2026-11-16 -->

# Utility Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/value/Value.java](src/main/java/com/reandroid/arsc/value/Value.java)
- [src/main/java/com/reandroid/arsc/value/ValueType.java](src/main/java/com/reandroid/arsc/value/ValueType.java)
- [src/main/java/com/reandroid/graphics/AndroidColor.java](src/main/java/com/reandroid/graphics/AndroidColor.java)
- [src/main/java/com/reandroid/utils/HexUtil.java](src/main/java/com/reandroid/utils/HexUtil.java)
- [src/main/java/com/reandroid/utils/NumbersUtil.java](src/main/java/com/reandroid/utils/NumbersUtil.java)
- [src/main/java/com/reandroid/utils/ObjectsUtil.java](src/main/java/com/reandroid/utils/ObjectsUtil.java)
- [src/main/java/com/reandroid/utils/StringsUtil.java](src/main/java/com/reandroid/utils/StringsUtil.java)
- [src/main/java/com/reandroid/utils/collection/ComputeIterator.java](src/main/java/com/reandroid/utils/collection/ComputeIterator.java)
- [src/main/java/com/reandroid/utils/collection/IndexIterator.java](src/main/java/com/reandroid/utils/collection/IndexIterator.java)
- [src/main/java/com/reandroid/utils/collection/SwapListener.java](src/main/java/com/reandroid/utils/collection/SwapListener.java)
- [src/main/java/com/reandroid/utils/collection/Swappable.java](src/main/java/com/reandroid/utils/collection/Swappable.java)
- [src/test/java/com/reandroid/utils/StringsUtilTest.java](src/test/java/com/reandroid/utils/StringsUtilTest.java)

</details>



The ARSCLib utility systems provide foundational support for core library operations, handling common low-level concerns such as binary block abstraction, string processing, number manipulation, collections, iterators, JSON serialization, and stream helpers. These classes enable higher-level components to focus entirely on APK, DEX, and resource table processing.

As a parent page, this section offers a high-level overview of the utility subsystems. For detailed architectural breakdowns and advanced implementations, refer to the respective child pages:
- For block hierarchies and memory alignment, see [Block System](#6.1).
- For text, number, hexadecimal, object utilities, and color formatting, see [String and Number Utilities](#6.2).
- For custom collection wrappers, mapping structures, and iterator decorators, see [Collections and Iterators](#6.3).
- For bundled JSON serialization and stream/file helpers, see [JSON and IO Helpers](#6.4).

## Overview of Utility Subsystems

The utility architecture bridges raw data parsing and structured resource management via modular helper classes.

Title: Utility Subsystems Overview
```mermaid
graph TD
    subgraph "UtilitySpace"
        StringUtils["StringsUtil"]
        NumberUtils["NumbersUtil"]
        HexUtils["HexUtil"]
        ObjectUtils["ObjectsUtil"]
        ValueTypeEnum["ValueType"]
        ColorClass["AndroidColor"]
    end
    
    NumberUtils --> StringUtils
    HexUtils --> StringUtils
    ValueTypeEnum --> ColorClass
    ColorClass --> HexUtils
```

Sources:
- [src/main/java/com/reandroid/utils/StringsUtil.java:1-35]()
- [src/main/java/com/reandroid/utils/NumbersUtil.java:16-30]()
- [src/main/java/com/reandroid/utils/HexUtil.java:16-35]()
- [src/main/java/com/reandroid/utils/ObjectsUtil.java:16-30]()
- [src/main/java/com/reandroid/graphics/AndroidColor.java:25-45]()
- [src/main/java/com/reandroid/arsc/value/ValueType.java:24-42]()

## 6.1 Block System

The Block System forms the backbone of ARSCLib's memory and serialization model. Classes inherit from abstract base blocks, array containers, and list containers to manage byte arrays and stream parsing automatically. 

For complete details on block structures, readers, headers, and alignment, see [Block System](#6.1).

Sources:
- [src/main/java/com/reandroid/utils/collection/Swappable.java:18-20]()

## 6.2 String and Number Utilities

String and number utilities provide specialized helpers for validation, conversion, and formatting. `StringsUtil` handles ASCII conversions [src/main/java/com/reandroid/utils/StringsUtil.java:28-35]() and character tests [src/main/java/com/reandroid/utils/StringsUtil.java:120-140](), while `NumbersUtil` manages bit widths, unsigned masks, and signed conversions [src/main/java/com/reandroid/utils/NumbersUtil.java:20-58](). `HexUtil` offers robust hex encoding and decoding [src/main/java/com/reandroid/utils/HexUtil.java:19-66](), and `AndroidColor` parses color resource values [src/main/java/com/reandroid/graphics/AndroidColor.java:25-46]().

For complete details on string manipulation, numeric transforms, objects, and color utilities, see [String and Number Utilities](#6.2).

Title: String and Number Utilities Architecture
```mermaid
graph TD
    subgraph "CodeSpace"
        SU["StringsUtil"]
        NU["NumbersUtil"]
        HU["HexUtil"]
        OU["ObjectsUtil"]
        AC["AndroidColor"]
    end
    
    SU -->|"Uses"| OU
    NU -->|"BitWidth"| HU
    HU -->|"HexChar"| SU
    AC -->|"ToHexString"| HU
```

Sources:
- [src/main/java/com/reandroid/utils/StringsUtil.java:24-35]()
- [src/main/java/com/reandroid/utils/NumbersUtil.java:20-58]()
- [src/main/java/com/reandroid/utils/HexUtil.java:19-88]()
- [src/main/java/com/reandroid/utils/ObjectsUtil.java:18-32]()
- [src/main/java/com/reandroid/graphics/AndroidColor.java:25-46]()

## 6.3 Collections and Iterators

ARSCLib implements custom collections and iterator decorators to optimize traversal performance over resource structures. Implementations such as `IndexIterator` [src/main/java/com/reandroid/utils/collection/IndexIterator.java:22-30]() and `ComputeIterator` [src/main/java/com/reandroid/utils/collection/ComputeIterator.java:23-32]() avoid unnecessary object allocations during resource filtering and transformations.

For complete details on custom collections, sorting, swappable interfaces, and iterator decorators, see [Collections and Iterators](#6.3).

Sources:
- [src/main/java/com/reandroid/utils/collection/IndexIterator.java:22-79]()
- [src/main/java/com/reandroid/utils/collection/ComputeIterator.java:23-69]()
- [src/main/java/com/reandroid/utils/collection/SwapListener.java:18-25]()
- [src/main/java/com/reandroid/utils/collection/Swappable.java:18-20]()

## 6.4 JSON and IO Helpers

The library embeds lightweight JSON serialization mechanisms and stream/file helpers to support exporting resource tables, manifests, and module trees into human-readable configuration formats.

For complete details on bundled JSON implementations, resource serialization, and I/O streams, see [JSON and IO Helpers](#6.4).

Sources:
- [src/main/java/com/reandroid/utils/StringsUtil.java:1-25]()

---

