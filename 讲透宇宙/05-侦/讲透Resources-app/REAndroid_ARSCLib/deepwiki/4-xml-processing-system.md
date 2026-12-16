<!-- source: DeepWiki mcp.deepwiki.com · repo REAndroid/ARSCLib · page 4 XML Processing System · fetched 2026-11-16 -->

# XML Processing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/reandroid/arsc/ApkFile.java](src/main/java/com/reandroid/arsc/ApkFile.java)
- [src/main/java/com/reandroid/arsc/chunk/MainChunk.java](src/main/java/com/reandroid/arsc/chunk/MainChunk.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java](src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlNode.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlStartElement.java)
- [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java](src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java)
- [src/main/java/com/reandroid/arsc/value/ValueItem.java](src/main/java/com/reandroid/arsc/value/ValueItem.java)

</details>



The XML Processing System in ARSCLib provides comprehensive capabilities for parsing, manipulating, sanitizing, querying, and serializing binary Android XML (`compiled XML`) resources as well as standard plain-text XML documents. It forms the backbone for handling both `AndroidManifest.xml` and compiled layout or resource files within APK modules.

This is a parent page. For detailed technical information, refer to the child sections:
- [Android Manifest](#4.1) — APIs for manipulating `AndroidManifestBlock`, split detection, and manifest merging/sanitizing helpers.
- [XML Elements and Attributes](#4.2) — Tree structures via `ResXmlElement`, `ResXmlAttribute`, `ResXmlNode`, and namespace internals.
- [Pull Parsers and Serializers](#4.3) — Event-driven `ResXmlPullParser`, `ResXmlSerializer`, KXml bridging, and `XmlSanitizer` utilities.
- [Generic XML DOM, Styles and XMLPath](#4.4) — `com.reandroid.xml` DOM classes, `StyleDocument` text formatting spans, and `XMLPath` query syntax.

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-40](), [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-47]()

## Architecture Overview

The XML module bridges binary XML chunk containers (`ResXmlDocumentChunk`, `ResXmlElementChunk`) with higher-level tree nodes (`ResXmlDocument`, `ResXmlElement`, `ResXmlTextNode`) and standard XML APIs. 

```mermaid
graph TD
    A["Binary APK / File"] -->|"Read Bytes"| B["ResXmlDocument"]
    B -->|"Contains"| C["ResXmlDocumentChunk"]
    C -->|"Node Tree"| D["ResXmlElement"]
    D -->|"Attributes"| E["ResXmlAttribute"]
    
    B -->|"toXml()"| F["XMLDocument (com.reandroid.xml)"]
    B -->|"getResourceParser()"| G["ResXmlPullParser"]
```

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:33-40](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-44]()

## Sub-Topics and Child Pages

### 4.1 Android Manifest
`AndroidManifestBlock` extends `ResXmlDocument` to provide high-level application manifest parsing and manipulation. It exposes helper methods for inspecting package names, activity components, split configurations, core app flags, and injecting fused modules.
- For details, see [Android Manifest](#4.1).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/AndroidManifestBlock.java:40-48]()

### 4.2 XML Elements and Attributes
The core node hierarchy (`ResXmlNode`, `ResXmlElement`, `ResXmlAttribute`, `ResXmlTextNode`) models the compiled binary chunks in memory. Attributes manage strong typing, namespaces, and reference linkages back to resource tables and string pools.
- For details, see [XML Elements and Attributes](#4.2).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlElement.java:40-44](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlAttribute.java:51-56]()

### 4.3 Pull Parsers and Serializers
To integrate with standard Android parsing contracts (`XmlResourceParser`) and XML pipelines, ARSCLib implements `ResXmlPullParser` and `ResXmlSerializer`. These wrap node event streams or bridge KXml components while applying sanitizers (`XmlSanitizer`) for escaping/unescaping text.
- For details, see [Pull Parsers and Serializers](#4.3).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlPullParser.java:32-37](), [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlTextNode.java:181-204]()

### 4.4 Generic XML DOM, Styles and XMLPath
The `com.reandroid.xml` package provides standard generic DOM elements (`XMLDocument`, `XMLElement`), style string documentation (`StyleDocument`) for formatted text spans, and an expressive `XMLPath` query engine for querying elements and attributes across documents.
- For details, see [Generic XML DOM, Styles and XMLPath](#4.4).

Sources: [src/main/java/com/reandroid/arsc/chunk/xml/ResXmlDocument.java:17-21](), [src/main/java/com/reandroid/arsc/value/ValueItem.java:40-42]()

---

