<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 7 Android Resource Processing · fetched 2026-11-16 -->

# Android Resource Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-cli/src/main/java/jadx/cli/JadxCLI.java](jadx-cli/src/main/java/jadx/cli/JadxCLI.java)
- [jadx-cli/src/main/java/jadx/cli/LogHelper.java](jadx-cli/src/main/java/jadx/cli/LogHelper.java)
- [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java](jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java](jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java](jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java](jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java](jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java)
- [jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java](jadx-core/src/main/java/jadx/core/xmlgen/entry/EntryConfig.java)
- [jadx-gui/src/main/java/jadx/gui/JadxWrapper.java](jadx-gui/src/main/java/jadx/gui/JadxWrapper.java)
- [jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java](jadx-plugins/jadx-aab-input/src/main/java/jadx/plugins/input/aab/parsers/CommonProtoParser.java)

</details>



The Android Resource Processing subsystem in JADX handles the conversion of Android's binary resource formats into human-readable representations. This system processes three primary resource types:

1.  **Binary XML files** — `AndroidManifest.xml` and other compiled XML layouts.
2.  **Resource tables** — `resources.arsc` (binary) or `resources.pb` (protobuf) containing resource definitions and values.
3.  **Other resources** — Images (including 9-patch decoding), fonts, native libraries, and raw files.

The resource processing system operates in parallel with code decompilation. While the decompilation pipeline processes DEX bytecode, resource processors decode binary formats into XML and other readable formats. 

This page provides a high-level overview. For detailed implementation details, see:
*   [Binary XML Parsing](#7.1) — Document `BinaryXMLParser`, `ParserStream` for binary I/O, `BinaryXMLStrings` string pools, `CommonBinaryParser`, and the chunk-based parsing process.
*   [Resource Value Decoding](#7.2) — Explain `ValuesParser`, `ResXmlGen`, `ManifestAttributes` and `attrs.xml` resources for Android-specific attribute interpretation and type-specific decoding logic.
*   [Resource Storage and Integration](#7.3) — Document `ResourcesLoader`, `ResourceFile`/`ResourceType`, `ResourceStorage`, `ResourcesSaver`, `AndroidManifestParser`/`ApplicationParams`, `R` class synthesis and resource name resolution.

## System Architecture

The following diagram illustrates the relationship between input loading, specialized parsers, and the final generation of readable resources, mapping architectural concepts directly to code entities.

**High-Level Component Overview**

```mermaid
graph TB
    subgraph "Input Loading"
        ResourcesLoader["ResourcesLoader"]
        InputFiles["APK/AAB Files"]
    end
    
    subgraph "Binary XML Processing"
        BinaryXMLParser["BinaryXMLParser"]
        BinaryXMLStrings["BinaryXMLStrings"]
    end
    
    subgraph "Resource Table Processing"
        ResTableBinaryParser["ResTableBinaryParser"]
        ResourceStorage["ResourceStorage"]
        ValuesParser["ValuesParser"]
    end
    
    subgraph "Resource Generation"
        ResXmlGen["ResXmlGen"]
    end
    
    subgraph "Data Containers"
        ResContainer["ResContainer"]
    end
    
    InputFiles --> ResourcesLoader
    ResourcesLoader --> BinaryXMLParser
    ResourcesLoader --> ResTableBinaryParser
    
    BinaryXMLParser --> BinaryXMLStrings
    BinaryXMLParser --> ResContainer
    
    ResTableBinaryParser --> ResourceStorage
    ResourceStorage --> ValuesParser
    ValuesParser --> ResXmlGen
    ResXmlGen --> ResContainer
    
    style BinaryXMLParser fill:none
    style ResTableBinaryParser fill:none
    style ResXmlGen fill:none
```

Sources:
* [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:26-82]()
* [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:13-53]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:24-52]()

## Resource Table Processing

The resource table (`resources.arsc`) contains the mapping of resource IDs to values across different configurations (locale, screen density, etc.).

1.  **Parsing**: `ResTableBinaryParser` reads the binary table structure, including package chunks, type specs, and entry configs, utilizing `ParserStream` to handle little-endian binary I/O [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:37-52]().
2.  **Storage**: Parsed entries are stored as `ResourceEntry` objects and managed by `ResourceStorage`, which organizes resources by their full name and provides ID resolution.
3.  **Value Decoding**: `ValuesParser` converts raw data types defined in `ParserConstants` into human-readable strings.
4.  **Integration**: The `ResXmlGen` class uses the decoded values and storage to generate the final `values.xml` and related files.

For details, see [Resource Value Decoding](#7.2) and [Resource Storage and Integration](#7.3).

**Resource Entry Data Flow**

```mermaid
graph LR
    ResTableBinaryParser["ResTableBinaryParser"] -- "creates" --> RE["ResourceEntry"]
    RE -- "stores ID/Name" --> RS["ResourceStorage"]
    RS -- "getResourcesNames()" --> VP["ValuesParser"]
    VP -- "decodeValue()" --> FinalXML["Readable XML Value"]
    
    style ResTableBinaryParser fill:none
    style RE fill:none
    style RS fill:none
    style VP fill:none
```

Sources:
* [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:37-52]()
* [jadx-core/src/main/java/jadx/core/xmlgen/entry/ValuesParser.java:16-25]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:208-223]()

## Binary XML Parsing

Android compiles XML files into a chunk-based binary format. `BinaryXMLParser` reverses this by iterating through chunks and reconstructing the XML tree, backed by `BinaryXMLStrings` for string pool resolution and `CommonBinaryParser` for shared chunk reading logic. It also coordinates with `ParserStream` for byte-level parsing operations [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:32-52]() and uses `ManifestAttributes` [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:174-206]() for attribute mapping.

For details, see [Binary XML Parsing](#7.1).

Sources:
* [jadx-core/src/main/java/jadx/core/xmlgen/BinaryXMLParser.java:64-136]()
* [jadx-core/src/main/java/jadx/core/xmlgen/CommonBinaryParser.java:13-53]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ParserStream.java:32-52]()
* [jadx-core/src/main/java/jadx/core/xmlgen/ManifestAttributes.java:174-206]()

## Loading and Saving

The resource subsystem handles file I/O, resource file identification, and persistence through loaders and savers:
* **ResourcesLoader**: Identifies file types and extracts container files.
* **ResourcesSaver**: Writes `ResContainer` data to disk securely, leveraging utility methods from `FileUtils` [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:120-164]().

For details, see [Resource Storage and Integration](#7.3).

Sources:
* [jadx-core/src/main/java/jadx/core/utils/files/FileUtils.java:120-164]()

---

