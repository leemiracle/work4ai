<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/axmlprinter · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [src/main/java/android/content/res/AXMLResource.java](src/main/java/android/content/res/AXMLResource.java)
- [src/main/java/android/content/res/IntReader.java](src/main/java/android/content/res/IntReader.java)
- [src/main/java/android/content/res/ProtobufXMLResource.java](src/main/java/android/content/res/ProtobufXMLResource.java)
- [src/main/java/android/content/res/chunk/AttributeType.java](src/main/java/android/content/res/chunk/AttributeType.java)
- [src/main/java/android/content/res/chunk/ChunkType.java](src/main/java/android/content/res/chunk/ChunkType.java)
- [src/main/java/android/content/res/chunk/ChunkUtil.java](src/main/java/android/content/res/chunk/ChunkUtil.java)
- [src/main/java/android/content/res/chunk/PoolItem.java](src/main/java/android/content/res/chunk/PoolItem.java)
- [src/main/java/android/content/res/chunk/sections/ChunkSection.java](src/main/java/android/content/res/chunk/sections/ChunkSection.java)
- [src/main/java/android/content/res/chunk/sections/StringSection.java](src/main/java/android/content/res/chunk/sections/StringSection.java)
- [src/main/java/android/content/res/chunk/types/StartTag.java](src/main/java/android/content/res/chunk/types/StartTag.java)
- [src/main/proto/Resources.proto](src/main/proto/Resources.proto)
- [src/test/java/android/content/res/TestChunkUtil.java](src/test/java/android/content/res/TestChunkUtil.java)
- [src/test/java/android/content/res/TestIssue8.java](src/test/java/android/content/res/TestIssue8.java)
- [src/test/java/android/content/res/TestProtobufXMLResource.java](src/test/java/android/content/res/TestProtobufXMLResource.java)
- [src/test/java/android/content/res/chunk/types/GenericChunkTest.java](src/test/java/android/content/res/chunk/types/GenericChunkTest.java)
- [src/test/resources/qihoo_jiagu_issue8.xml](src/test/resources/qihoo_jiagu_issue8.xml)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used in the `axmlprinter` project. It serves as a reference for onboarding engineers to understand the mapping between Android binary formats and the internal class structures.

## Core Concepts

### AXML (Android Binary XML)
The proprietary binary format used by Android to store XML files (like `AndroidManifest.xml`) within an APK. It is optimized for reading on mobile devices by replacing strings with numeric indices and using a chunk-based structure.
*   **Implementation**: Handled primarily by the `AXMLResource` class [src/main/java/android/content/res/AXMLResource.java:44-44]().
*   **Data Flow**: Raw bytes are consumed by `IntReader` [src/main/java/android/content/res/IntReader.java:30-30](), converted into `Chunk` objects by `ChunkUtil` [src/main/java/android/content/res/chunk/ChunkUtil.java:45-45](), and stored in a `LinkedHashSet` within `AXMLResource` [src/main/java/android/content/res/AXMLResource.java:50-50]().

### Protobuf XML
A modern alternative to AXML used in Android App Bundles (AAB). It uses Google's Protocol Buffers to serialize the XML structure.
*   **Implementation**: Handled by `ProtobufXMLResource` [src/main/java/android/content/res/ProtobufXMLResource.java:38-38]().
*   **Schema**: Defined in `Resources.proto` using message types like `XmlNode`, `XmlElement`, and `XmlAttribute` [src/main/java/android/content/res/ProtobufXMLResource.java:18-20]().

### Chunk
The fundamental building block of an AXML file. Every AXML file is a sequence of chunks, each starting with a type and a size.
*   **Base Class**: `GenericChunk` [src/main/java/android/content/res/chunk/types/GenericChunk.java:35-35]() (implements `Chunk` interface).
*   **Factory**: `ChunkUtil.createChunk(IntReader)` [src/main/java/android/content/res/chunk/ChunkUtil.java:45-45]().

### String Pool (StringSection)
A central table in AXML files containing all unique strings used in the document. Tags and attributes refer to these strings by their 0-based index.
*   **Implementation**: `StringSection` [src/main/java/android/content/res/chunk/sections/StringSection.java:30-30]().
*   **Storage**: Uses `PoolItem` to track string values and their byte offsets [src/main/java/android/content/res/chunk/sections/StringSection.java:45-46]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **AAB** | Android App Bundle; uses Protobuf format for resources. | [README.md:13-13]() |
| **Attribute Type** | Enumeration of possible data types for XML attributes (e.g., INT, STRING, RESOURCE, BOOLEAN). | [src/main/java/android/content/res/chunk/AttributeType.java:23-23]() |
| **Big Endian / Little Endian** | Byte order. AXML typically uses Little Endian. | [src/main/java/android/content/res/IntReader.java:42-44]() |
| **Chunk Type** | A 4-byte magic number identifying the purpose of a chunk (e.g., `0x00080003` for AXML Header). | [src/main/java/android/content/res/chunk/ChunkType.java:18-18]() |
| **Mangled Tag** | A technique used by obfuscators where tag names are stripped (empty string in pool). The printer attempts to recover these by looking at attribute names. | [src/main/java/android/content/res/chunk/types/StartTag.java:110-125]() |
| **Resource ID** | A unique integer identifying an Android resource (e.g., `0x01010003` for `android:name`). | [src/main/java/android/content/res/chunk/sections/ResourceSection.java:20-20]() |

---

## Implementation Diagrams

### AXML Parsing Pipeline
This diagram shows how the system moves from raw bytes to a structured `AXMLResource` object.

**Binary Data to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        A["Binary AndroidManifest.xml"]
    end

    subgraph "Code Entity Space"
        B["IntReader"]
        C["ChunkUtil.createChunk()"]
        D["AXMLResource.read()"]
        E["StringSection"]
        F["ResourceSection"]
        G["StartTag / EndTag"]
    end

    A -->|"InputStream"| B
    B -->|"readInt()"| C
    C -->|"new StringSection()"| E
    C -->|"new ResourceSection()"| F
    C -->|"new StartTag()"| G
    E -.->|"stored in"| D
    F -.->|"stored in"| D
    G -.->|"added to chunks List"| D
```
**Sources**: [src/main/java/android/content/res/AXMLResource.java:88-126](), [src/main/java/android/content/res/chunk/ChunkUtil.java:45-83](), [src/main/java/android/content/res/IntReader.java:80-82]()

### Chunk Class Hierarchy
This diagram illustrates the relationship between the base `Chunk` interface and the specialized implementations.

**System Structure**
```mermaid
classDiagram
    class Chunk {
        <<interface>>
        +getChunkType()
        +getSize()
        +readHeader(IntReader)
        +toXML(...)
        +toBytes()
    }
    class GenericChunk {
        <<abstract>>
        #chunkType
        #size
    }
    class GenericChunkSection {
        <<abstract>>
        +readSection(IntReader)
    }
    class StartTag {
        -attributes: List~Attribute~
        +fixMangle()
    }
    class StringSection {
        -stringChunkPool: List~PoolItem~
        +getString(index)
    }

    Chunk <|.. GenericChunk
    GenericChunk <|-- GenericChunkSection
    GenericChunk <|-- StartTag
    GenericChunk <|-- EndTag
    GenericChunk <|-- NameSpace
    GenericChunkSection <|-- StringSection
    GenericChunkSection <|-- ResourceSection
```
**Sources**: [src/main/java/android/content/res/chunk/types/GenericChunk.java:35-35](), [src/main/java/android/content/res/chunk/sections/GenericChunkSection.java:24-24](), [src/main/java/android/content/res/chunk/sections/StringSection.java:30-30](), [src/main/java/android/content/res/chunk/types/StartTag.java:35-35]()

---

## Key Functions Reference

### `ChunkUtil.createChunk(IntReader reader)`
The primary factory method that reads the `ChunkType` from the stream and instantiates the correct subclass (e.g., `StartTag`, `StringSection`).
*   **Source**: [src/main/java/android/content/res/chunk/ChunkUtil.java:45-83]()

### `AXMLResource.read(InputStream stream)`
The main entry point for parsing. It iterates through the input stream until it has consumed all chunks, populating the `header`, `stringSection`, and `resourceSection` fields.
*   **Source**: [src/main/java/android/content/res/AXMLResource.java:88-136]()

### `StartTag.fixMangle(StringSection stringSection)`
A recovery function for obfuscated AXML. If a tag name is empty, it scans attributes for known identifiers (like `protectionLevel`) to guess if the tag should be `uses-permission`.
*   **Source**: [src/main/java/android/content/res/chunk/types/StartTag.java:110-125]()

### `StringSection.readPool(ArrayList<PoolItem> pool, ...)`
Handles the complexities of reading the string table, including support for out-of-order string offsets and both UTF-8/UTF-16 encodings.
*   **Source**: [src/main/java/android/content/res/chunk/sections/StringSection.java:86-140]()

---
**Sources**:
*   [README.md:1-112]()
*   [src/main/java/android/content/res/AXMLResource.java:16-193]()
*   [src/main/java/android/content/res/IntReader.java:30-143]()
*   [src/main/java/android/content/res/chunk/ChunkUtil.java:30-84]()
*   [src/main/java/android/content/res/chunk/sections/StringSection.java:30-171]()
*   [src/main/java/android/content/res/chunk/types/StartTag.java:35-193]()
*   [src/main/java/android/content/res/ProtobufXMLResource.java:38-180]()