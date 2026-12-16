<!-- source: DeepWiki mcp.deepwiki.com · repo rednaga/axmlprinter · page 3 Chunk Types: Sections and Tags · fetched 2026-11-16 -->

# Chunk Types: Sections and Tags

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/android/content/res/chunk/sections/ResourceSection.java](src/main/java/android/content/res/chunk/sections/ResourceSection.java)
- [src/main/java/android/content/res/chunk/sections/StringSection.java](src/main/java/android/content/res/chunk/sections/StringSection.java)
- [src/main/java/android/content/res/chunk/types/EndTag.java](src/main/java/android/content/res/chunk/types/EndTag.java)
- [src/main/java/android/content/res/chunk/types/StartTag.java](src/main/java/android/content/res/chunk/types/StartTag.java)

</details>



This page provides a high-level overview of the concrete chunk implementations within the AXML binary format. The AXML format is composed of a series of chunks, which are broadly categorized into **Global Sections** (metadata pools used for lookup) and **Tag Chunks** (the structural elements of the XML tree).

## Structural Overview

The relationship between the binary file and the code entities is defined by how `GenericChunk` is extended to handle specific data structures.

### Data Mapping: Binary Chunks to Code Entities
The following diagram maps the AXML binary structure to the corresponding Java classes responsible for their lifecycle.

"AXML Binary to Code Mapping"
```mermaid
graph TD
    subgraph "Binary Stream"
        B_Header["AXML Header"]
        B_StringPool["String Pool Chunk"]
        B_ResMap["Resource Map Chunk"]
        B_Tags["XML Tag Chunks"]
    end

    subgraph "Code Entity Space"
        C_Header["AXMLHeader"]
        C_StringSection["StringSection"]
        C_ResourceSection["ResourceSection"]
        C_TagBase["GenericChunk"]
        
        C_StartTag["StartTag"]
        C_EndTag["EndTag"]
        C_NS["NameSpace"]
    end

    B_Header --> C_Header
    B_StringPool --> C_StringSection
    B_ResMap --> C_ResourceSection
    B_Tags --> C_TagBase
    
    C_TagBase --> C_StartTag
    C_TagBase --> C_EndTag
    C_TagBase --> C_NS
```
Sources: [src/main/java/android/content/res/chunk/sections/StringSection.java:30-30](), [src/main/java/android/content/res/chunk/sections/ResourceSection.java:33-33](), [src/main/java/android/content/res/chunk/types/StartTag.java:35-35](), [src/main/java/android/content/res/chunk/types/EndTag.java:33-33]()

---

## Global Sections

Global sections appear at the beginning of the AXML file and provide a centralized repository of data that individual tags reference via integer indices. This deduplication is central to the AXML format's efficiency.

### String Pool Section
The `StringSection` handles the `RES_STRING_POOL_TYPE` chunk. It manages a pool of strings that can be encoded in either UTF-8 or UTF-16 [src/main/java/android/content/res/chunk/sections/StringSection.java:34-36](). It is responsible for:
*   **Decoding**: Reading strings based on offsets, including handling out-of-order offset tables [src/main/java/android/content/res/chunk/sections/StringSection.java:94-104]().
*   **Indexing**: Providing `getStringIndex` and `getString` methods for tags to resolve their names and attributes [src/main/java/android/content/res/chunk/sections/StringSection.java:142-171]().

### Resource Section
The `ResourceSection` handles the `RES_XML_RESOURCE_MAP_TYPE` chunk. It contains an array of 32-bit integers representing Android Resource IDs [src/main/java/android/content/res/chunk/sections/ResourceSection.java:36-36](). These IDs map to the attributes found in the `StartTag` chunks, allowing tools to resolve attribute names (like `android:name`) to their platform-defined IDs.

For details on implementation and pool item handling, see **[String Pool and Resource Sections](#3.1)**.

Sources: [src/main/java/android/content/res/chunk/sections/StringSection.java:16-171](), [src/main/java/android/content/res/chunk/sections/ResourceSection.java:16-82]()

---

## Tag Chunk Types

Tag chunks represent the actual XML elements and their hierarchy. Unlike sections, which are read in two phases, tag chunks are typically consumed sequentially to build the XML tree.

### XML Structure Chunks
The following classes represent the primary nodes of the XML document:
*   **`StartTag`**: Represents the opening of an XML element. It contains a list of `Attribute` objects and metadata such as the line number and namespace URI [src/main/java/android/content/res/chunk/types/StartTag.java:37-44]().
*   **`EndTag`**: Represents the closing of an XML element [src/main/java/android/content/res/chunk/types/EndTag.java:33-33]().
*   **`NameSpace`**: Handles both `START_NAMESPACE` and `END_NAMESPACE` chunks, defining the prefix and URI scope for elements.
*   **`TextTag`**: Represents raw text content between XML tags.

### Attributes
Attributes are not independent chunks but are 20-byte structures embedded within a `StartTag` [src/main/java/android/content/res/chunk/types/StartTag.java:81-81](). They contain references to the `StringSection` for their name and value, as well as typed data (e.g., integers, booleans, or dimensions).

### Tag Interaction and Layout
"Tag Chunk Data Flow"
```mermaid
graph LR
    subgraph "StartTag Processing"
        ST["StartTag.readHeader()"]
        ATTR["Attribute.read()"]
        MANGLE["fixMangle()"]
    end

    subgraph "Resource Resolution"
        SS["StringSection.getString()"]
        RS["ResourceSection.getResourceID()"]
    end

    ST --> ATTR
    ATTR --> SS
    ST --> MANGLE
    MANGLE --> SS
```

For details on attribute structures, mangled tag recovery (`fixMangle`), and namespace scoping, see **[Tag Chunk Types: StartTag, EndTag, NameSpace, TextTag](#3.2)**.

Sources: [src/main/java/android/content/res/chunk/types/StartTag.java:58-73](), [src/main/java/android/content/res/chunk/types/StartTag.java:110-125](), [src/main/java/android/content/res/chunk/types/EndTag.java:52-57]()

---

