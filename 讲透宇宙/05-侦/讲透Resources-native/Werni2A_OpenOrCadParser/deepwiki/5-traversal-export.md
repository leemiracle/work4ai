<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 5 Traversal & Export · fetched 2026-11-16 -->

# Traversal & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/CMakeLists.txt](lib/CMakeLists.txt)
- [src/StreamFactory.cpp](src/StreamFactory.cpp)
- [src/VisitorPattern.hpp](src/VisitorPattern.hpp)
- [src/XmlExporter.hpp](src/XmlExporter.hpp)

</details>



## Purpose & Scope
This page provides a high-level overview of the traversal mechanisms and output generation pathways implemented in `OpenOrCadParser`. Once CFBF streams are parsed into the domain object model (consisting of streams, structures, and primitives), visitors traverse these hierarchies to perform serialization or data export. 

For detailed deep-dives, see the child pages:
- [Visitor Pattern](#5.1)
- [XML Exporter](#5.2)

Sources: `[src/VisitorPattern.hpp:1-182]()`, `[src/XmlExporter.hpp:1-335]()`

---

## 5.1 Visitor Pattern
The parser leverages the Visitor design pattern to decouple the object model from operations performed on it. The central interface is `OOCP::Visitor`, which declares pure virtual `visit` overloads for every stream type, data structure, and geometric primitive in the domain model (`[src/VisitorPattern.hpp:85-182]()`). 

Concrete classes implement `OOCP::Visitor` to inspect or export parsed data without modifying the underlying domain classes. Each node in the object hierarchy implements an `accept` method that dispatches the visitor to its children.

```mermaid
classDiagram
    class "OOCP::Visitor" {
        +visit(Library)
        +visit(StreamPage)
        +visit(StructPackage)
        +visit(PrimLine)
    }
    class "OOCP::XmlExporter" {
        +visit(Library)
        +visit(StreamPackage)
        +visit(PrimLine)
    }
    class "OOCP::Visitor" <|-- "OOCP::XmlExporter"
    
    title "Visitor Pattern Architecture"
```
Sources: `[src/VisitorPattern.hpp:85-182]()`, `[src/XmlExporter.hpp:33-43]()`

For full details on interface definitions, `accept` chaining, and participation across all primitives, see [Visitor Pattern](#5.1).

---

## 5.2 XML Exporter
The `XmlExporter` class is a concrete implementation of `OOCP::Visitor` (`[src/XmlExporter.hpp:33-43]`). It uses the `tinyxml2` library (`[lib/CMakeLists.txt:7]`) to build a Document Object Model (DOM) tree representing the parsed OrCAD design or library file, and serializes it to disk (`[src/XmlExporter.hpp:45-54]()`).

```mermaid
graph TD
    A["OOCP::ContainerContext"] --> B["OOCP::StreamFactory"]
    B --> C["Parsed Domain Model"]
    C --> D["OOCP::XmlExporter"]
    D --> E["tinyxml2::XMLDocument"]
    E --> F["XML File Output"]

    title "XML Export Pipeline"
```
Sources: `[lib/CMakeLists.txt:7]`, `[src/XmlExporter.hpp:33-54]`, `[src/StreamFactory.cpp:28-32]`

While the XML exporter serves as a reference implementation for data extraction, attention has shifted toward direct importer directions (such as direct KiCad conversion paths). Note that the XML exporter target is currently commented out in the primary build configuration (`[lib/CMakeLists.txt:94]()`).

For details on exported element shapes, DOM node mapping, and deprecation status relative to KiCad workflows, see [XML Exporter](#5.2).

Sources: `[lib/CMakeLists.txt:94]`, `[src/XmlExporter.hpp:1-335]()`

---

