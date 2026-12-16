<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/axmlprinter · page 2 Core Architecture: Parsing Pipeline · fetched 2026-11-16 -->

# Core Architecture: Parsing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/AXMLResource.java](src/main/java/android/content/res/AXMLResource.java)
- [src/main/java/android/content/res/IntReader.java](src/main/java/android/content/res/IntReader.java)
- [src/main/java/android/content/res/ProtobufXMLResource.java](src/main/java/android/content/res/ProtobufXMLResource.java)
- [src/main/java/diff/rednaga/AXMLPrinter.java](src/main/java/diff/rednaga/AXMLPrinter.java)
- [src/test/java/android/content/res/TestChunkUtil.java](src/test/java/android/content/res/TestChunkUtil.java)
- [src/test/java/android/content/res/TestProtobufXMLResource.java](src/test/java/android/content/res/TestProtobufXMLResource.java)

</details>



The AXMLPrinter architecture is designed around a dual-path parsing pipeline that processes both traditional Android Binary XML (AXML) and the modern Protocol Buffers format used in Android App Bundles (AAB). The system utilizes a format-detection mechanism at the entry point to route the raw byte stream to the appropriate engine.

### Pipeline Overview

The entry point for the application is `diff.rednaga.AXMLPrinter` [diff/rednaga/AXMLPrinter.java:34-157](). It performs initial validation and format detection before delegating the parsing logic to specialized resource handlers.

#### Format Detection Logic
The system distinguishes between formats by inspecting the first 4 bytes of the input stream:
*   **AXML Magic**: `0x00080003` identifies traditional binary XML [diff/rednaga/AXMLPrinter.java:36]().
*   **Protobuf Signature**: Identified via `ProtobufXMLResource.isProtobufFormat(header)`, which checks for specific field/wire type markers (e.g., `0x0A` or `0x12`) [android/content/res/ProtobufXMLResource.java:113-124]().

### Data Flow Diagram

The following diagram illustrates the flow from a raw file to the final XML output, showing the association between system components and their implementation classes.

**Data Routing and Entity Mapping**
```mermaid
graph TD
    subgraph "Entry Point"
        [InputFile] --> ["AXMLPrinter.main()"]
    end

    subgraph "Format Detection"
        ["AXMLPrinter.main()"] -- "Read 4 Bytes" --> [MagicBytes]
        [MagicBytes] -- "0x00080003" --> [AXML_PATH]
        [MagicBytes] -- "0x0A/0x12" --> [PROTO_PATH]
    end

    subgraph "AXML Engine [Code Entity Space]"
        [AXML_PATH] --> ["AXMLResource.read()"]
        ["AXMLResource.read()"] --> ["IntReader"]
        ["IntReader"] --> ["ChunkUtil.createChunk()"]
        ["ChunkUtil.createChunk()"] --> ["ChunkImplementations"]
    end

    subgraph "Protobuf Engine [Code Entity Space]"
        [PROTO_PATH] --> ["ProtobufXMLResource.read()"]
        ["ProtobufXMLResource.read()"] --> ["com.android.aapt.Resources.XmlNode"]
    end

    subgraph "Output Generation"
        ["ChunkImplementations"] -- "toXML()" --> [XML_String]
        ["com.android.aapt.Resources.XmlNode"] -- "elementToXML()" --> [XML_String]
        [XML_String] --> ["System.out"]
    end
```
**Sources:** [diff/rednaga/AXMLPrinter.java:87-127](), [android/content/res/AXMLResource.java:88-136](), [android/content/res/ProtobufXMLResource.java:51-64]().

---

### AXML Binary Parsing Engine

The traditional parsing path is managed by `android.content.res.AXMLResource` [android/content/res/AXMLResource.java:44](). It treats the binary file as a sequence of discrete data "chunks."

*   **Byte Consumption**: The `IntReader` class provides low-level utility for reading little-endian integers and shorts from the `InputStream` [android/content/res/IntReader.java:30-143]().
*   **Chunk Factory**: `ChunkUtil` acts as a factory, identifying the `ChunkType` and instantiating the appropriate object (e.g., `StartTag`, `StringSection`) [android/content/res/chunk/ChunkUtil.java:13]().
*   **Resource Management**: The engine maintains a `StringSection` for string lookup and a `ResourceSection` for mapping resource IDs [android/content/res/AXMLResource.java:47-48]().

For a deep dive into the chunk lifecycle and tag recovery, see [AXML Binary Parsing Engine](#2.1).

**Sources:** [android/content/res/AXMLResource.java:88-126](), [android/content/res/IntReader.java:91-119]().

---

### Protobuf XML Parsing Engine

The Protobuf path is handled by `android.content.res.ProtobufXMLResource` [android/content/res/ProtobufXMLResource.java:38](). Unlike the AXML path, which is read/write, the Protobuf engine is currently **read-only** [diff/rednaga/AXMLPrinter.java:115-117]().

*   **Schema**: It utilizes generated classes from `Resources.proto`, specifically `XmlNode`, `XmlElement`, and `XmlAttribute` [android/content/res/ProtobufXMLResource.java:18-25]().
*   **Recursive Processing**: The XML structure is reconstructed by recursively traversing the `XmlNode` tree via `elementToXML` [android/content/res/ProtobufXMLResource.java:87-178]().
*   **Namespace Scoping**: Namespaces are managed using a `Stack<Map<String, String>>` to ensure correct prefix resolution across nested elements [android/content/res/ProtobufXMLResource.java:79-81]().

For details on the Protobuf schema and resource resolution, see [Protobuf XML Parsing Engine](#2.2).

**Sources:** [android/content/res/ProtobufXMLResource.java:56-61](), [android/content/res/ProtobufXMLResource.java:87-98]().

---

### Chunk Type System

The AXML format relies on a structured type system where every block of data implements a common interface.

*   **Contract**: Every chunk must implement `android.content.res.chunk.types.Chunk`, providing methods for `getSize()`, `toXML()`, and `toBytes()` [android/content/res/chunk/types/Chunk.java:24]().
*   **Base Classes**: Most chunks extend `GenericChunk`, which handles the standard 8-byte header (type and size) [android/content/res/chunk/types/GenericChunk.java:27]().

**AXML Parsing Sequence**
```mermaid
sequenceDiagram
    participant AR as AXMLResource
    participant CU as ChunkUtil
    participant IR as IntReader
    participant C as ConcreteChunk

    AR->>CU: createChunk(IntReader)
    CU->>IR: readInt() (Get Type)
    CU->>IR: readInt() (Get Size)
    CU->>C: new Instance()
    C->>IR: readRemainingBytes()
    C-->>AR: Return Chunk
    AR->>AR: Add to LinkedHashSet<Chunk>
```
**Sources:** [android/content/res/AXMLResource.java:95-119](), [android/content/res/chunk/ChunkUtil.java:29-82]().

For a full reference of magic numbers and chunk implementations, see [Chunk Type System](#2.3).

---

