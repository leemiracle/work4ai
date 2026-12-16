<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 3 Stream Parsers · fetched 2026-11-16 -->

# Stream Parsers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)

</details>



The purpose of this section is to provide a high-level overview of the stream parsers implemented under `src/Streams/` in `OpenOrCadParser`. OrCAD design (`.dsn`) and library (`.olb`) files are structured as Compound File Binary Format (CFBF) containers holding distinct data streams. The `OOCP::StreamFactory` inspects stream paths within the container and dispatches them to specialized `OOCP::Stream` subclasses for byte-level parsing and structure extraction.

For complete details on specific stream categories, refer to the child pages:
- [Library & Package Streams](#3.1)
- [Design, Schematic & Page Streams](#3.2)
- [Hierarchy, Cache & Auxiliary Streams](#3.3)

---

### Stream Dispatch Architecture

```mermaid
graph TD
    CFBFContainer["CFBFContainerFile"] --> |"ContainerExtractor"| StreamFactoryCode["OOCP::StreamFactory::build"]
    StreamFactoryCode --> |"/Library"| StreamLibrary["OOCP::StreamLibrary"]
    StreamFactoryCode --> |"/DsnStream"| StreamDsnStream["OOCP::StreamDsnStream"]
    StreamFactoryCode --> |"/Cache"| StreamCache["OOCP::StreamCache"]
    StreamFactoryCode --> |"/AdminData"| StreamAdminData["OOCP::StreamAdminData"]
```
*Sources: [lib/CMakeLists.txt:29-43](), [src/StreamFactory.cpp:28-56]()*

---

## 3.1 Library & Package Streams

Library and package streams are responsible for reading parts, symbols, fonts, and bill-of-materials metadata stored in `.olb` files or embedded design caches. These streams parse primitive graphical shapes and hierarchical library definitions into structured objects like `OOCP::StructLibraryPart` and `OOCP::StreamPackage`.

For comprehensive technical details, see [Library & Package Streams](#3.1).

*Sources: [lib/CMakeLists.txt:30-43](), [src/VisitorPattern.hpp:105-119]()*

---

## 3.2 Design, Schematic & Page Streams

Design, schematic, and page streams process the core schematic hierarchy of a `.dsn` file. `OOCP::StreamDsnStream` handles top-level design configuration, while `OOCP::StreamSchematic` and `OOCP::StreamPage` parse individual schematic sheets, wire connections, ports, and placed instances.

For comprehensive technical details, see [Design, Schematic & Page Streams](#3.2).

*Sources: [lib/CMakeLists.txt:33-42](), [src/VisitorPattern.hpp:109-118]()*

---

## 3.3 Hierarchy, Cache & Auxiliary Streams

Auxiliary streams manage cross-sheet references, design caches, net bundle mapping data, administrative properties, and electrical rule checking (ERC) data. Classes such as `OOCP::StreamHierarchy`, `OOCP::StreamCache`, and `OOCP::StreamERC` extract metadata that supports design traversal and verification.

For comprehensive technical details, see [Hierarchy, Cache & Auxiliary Streams](#3.3).

*Sources: [lib/CMakeLists.txt:29-39](), [src/VisitorPattern.hpp:105-115]()*

---

### Stream Traversal and Export Pipeline

```mermaid
graph TD
    ParsedStreams["ParsedStreamObjects"] --> |"accept(Visitor&)"| VisitorInterface["OOCP::Visitor"]
    VisitorInterface --> |"implements"| XmlExportCode["OOCP::XmlExporter"]
    XmlExportCode --> |"visit(const StreamPackage&)"| XmlPackage["XmlExporter::visit(const StreamPackage& aObj)"]
    XmlExportCode --> |"visit(const StructLibraryPart&)"| XmlPart["XmlExporter::visit(const StructLibraryPart& aObj)"]
```
*Sources: [src/VisitorPattern.hpp:85-154](), [src/XmlExporter.hpp:33-233]*

---

