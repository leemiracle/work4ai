<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [repos.yaml](repos.yaml)
- [src/DataStream.cpp](src/DataStream.cpp)
- [src/DataStream.hpp](src/DataStream.hpp)
- [src/Enums/Color.hpp](src/Enums/Color.hpp)
- [src/Enums/FillStyle.hpp](src/Enums/FillStyle.hpp)
- [src/Enums/HatchStyle.hpp](src/Enums/HatchStyle.hpp)
- [src/Enums/ImplementationType.hpp](src/Enums/ImplementationType.hpp)
- [src/Enums/LineStyle.hpp](src/Enums/LineStyle.hpp)
- [src/Enums/LineWidth.hpp](src/Enums/LineWidth.hpp)
- [src/Enums/PortType.hpp](src/Enums/PortType.hpp)
- [src/Enums/Rotation.hpp](src/Enums/Rotation.hpp)
- [src/General.hpp](src/General.hpp)
- [src/Streams/StreamCache.cpp](src/Streams/StreamCache.cpp)
- [src/Win32/LOGFONTA.hpp](src/Win32/LOGFONTA.hpp)
- [src/main.cpp](src/main.cpp)
- [test/py/testing.py](test/py/testing.py)
- [test/src/Helper.hpp](test/src/Helper.hpp)

</details>



## Purpose and Scope

This page provides technical definitions and code pointers for core domain terms, file formats, parser components, data structures, and utility functions specific to **OpenOrCadParser** (`OOCP`). It serves as a reference for developers navigating the codebase architecture, binary stream parsers, and data models.

---

## 1. File Formats & Containers

### CFBF (Compound File Binary Format)
* **Definition**: A structured storage container format (OLE/COM compound file) used by OrCAD to encapsulate hierarchical streams of binary data.
* **Code Pointer**: Handled via container extraction and parsing utilities [src/Container.hpp]().

### DSN / DBK / OLB / OBK
* **Definition**: The primary file extensions for OrCAD binary databases:
  * `.DSN`: OrCAD Capture Design file (schematics, pages, hierarchy).
  * `.DBK`: OrCAD Design Backup file.
  * `.OLB`: OrCAD Library file (symbols, packages, pin definitions).
  * `.OBK`: OrCAD Library Backup file.
* **Code Pointer**: Referenced across test pipelines and file collectors [test/py/testing.py:17-18]().

### DatabaseType
* **Definition**: An enumeration distinguishing whether a container represents a schematic design or a component library.
* **Code Pointer**: Defined in [src/General.hpp:52-56]().

### FileFormatVersion
* **Definition**: An internal enumeration (`FileFormatVersion::A` through `FileFormatVersion::P`) used to track evolving binary format revisions across different OrCAD application generations.
* **Code Pointer**: Defined in [src/General.hpp:31-50]().

```mermaid
graph TD
    A["FileFormatVersion::A to P"] --> B["DatabaseType::Design or Library"]
    B --> C["CFBF Container File (.DSN / .OLB)"]
    C --> D["ContainerContext"]

    sub: "Sources: src/General.hpp:31-56"
```
*Sources: src/General.hpp:31-56()*

---

## 2. Core Architecture & Parsing Contexts

### OOCP (OpenOrCadParser)
* **Definition**: The root C++ namespace encompassing all classes, parsers, enums, and visitors for the parser library.
* **Code Pointer**: Root namespace declared throughout [src/General.hpp:21-195]().

### Stream
* **Definition**: The base interface representing a distinct binary stream inside a CFBF container (e.g., library streams, schematic pages, caches).
* **Code Pointer**: [src/Stream.hpp]() (implied by stream hierarchy under `src/Streams/`).

### Structure
* **Definition**: High-level domain objects parsed from binary streams, mapped via the `Structure` enumeration.
* **Code Pointer**: [src/Enums/Structure.hpp]() (referenced in stream readers like [src/Streams/StreamCache.cpp:144]()).

### Primitive
* **Definition**: Low-level graphical drawing elements (lines, arcs, polygons, text) making up symbols and schematic graphics.
* **Code Pointer**: [src/Enums/Primitive.hpp]().

### Record
* **Definition**: Encapsulated binary blocks read by the parser engine, representing structural records or property units.
* **Code Pointer**: [src/Record.hpp]().

### GenericParser
* **Definition**: The central parser engine responsible for reading record prefixes, predicting file format versions, and dispatching structure parsers.
* **Code Pointer**: [src/GenericParser.hpp]() (and utilized in [src/Streams/StreamCache.cpp:9-15]()).

### FutureDataLst
* **Definition**: A deferred offset tracking mechanism used for error recovery and postponed record parsing when unknown trailing bytes are encountered.
* **Code Pointer**: [src/FutureDataLst.hpp]().

### StreamContext
* **Definition**: Contextual state passed to individual stream parsers containing active loggers, configurations, and data streams.
* **Code Pointer**: Referenced in [src/Win32/LOGFONTA.hpp:13]() and [src/DataStream.hpp:25]().

### ContainerContext
* **Definition**: Global container state tracking extracted paths, file structures, and parser options across the entire CFBF archive.
* **Code Pointer**: Managed within [src/Container.hpp]() and referenced in [src/main.cpp:176]().

### ParserConfig
* **Definition**: Configuration structure controlling thread counts, debug output, and whether to skip unknown or invalid structures/primitives.
* **Code Pointer**: Defined in [test/src/Helper.hpp:25-37]().

```mermaid
graph TD
    CFBF["CFBF Container"] --> ContainerContext["ContainerContext"]
    ContainerContext --> StreamContext["StreamContext"]
    StreamContext --> GenericParser["GenericParser"]
    GenericParser --> Record["Record / Structure"]
    Record --> Primitive["Primitive"]

    sub: "Sources: src/GenericParser.hpp, src/StreamContext.hpp, src/Container.hpp"
```
*Sources: src/GenericParser.hpp, src/StreamContext.hpp, src/Container.hpp()*

---

## 3. DataStream Utilities & Diagnostics

### DataStream
* **Definition**: Custom binary file input stream extending `std::ifstream` with specialized primitives for reading integers, strings, and validating offsets.
* **Code Pointer**: Defined in [src/DataStream.hpp:27-224]() and implemented in [src/DataStream.cpp]().

### sanitizeEoF
* **Definition**: A validation method on `DataStream` that asserts the parsing cursor has exactly reached the end of the stream or block, throwing an exception if unexpected trailing bytes remain.
* **Code Pointer**: [src/DataStream.hpp:60-66]() and utilized in [src/Streams/StreamCache.cpp:43]().

### printUnknownData
* **Definition**: Diagnostic helper that reads a specified number of unknown bytes and dumps them in hexadecimal format to the debug logger.
* **Code Pointer**: [src/DataStream.cpp:137-146]() and [src/DataStream.hpp:203]() (used in [src/Streams/StreamCache.cpp:52]()).

### HACKY_VALUE
* **Definition**: Annotations and temporary heuristics embedded in parser logic to handle undocumented format variations or offset alignments.
* **Code Pointer**: Referenced in various experimental parser modules.

---

## 4. Domain Data & Win32 Types

### strLst
* **Definition**: A string list data structure commonly found in library and design streams to store metadata, pin names, or property bags.
* **Code Pointer**: [src/Streams/StreamLibrary.cpp]() (implied stream structures).

### textFonts
* **Definition**: Font table structures defining typography properties for schematic and symbol text rendering.
* **Code Pointer**: [src/Streams/StreamLibrary.cpp]() (implied stream structures).

### LOGFONTA
* **Definition**: Win32 logical font structure (`tagLOGFONTA`) mirrored in the parser to decode embedded font descriptors (`lfHeight`, `lfFaceName`, etc.) from OrCAD files.
* **Code Pointer**: Defined in [src/Win32/LOGFONTA.hpp:19-128]() with a strict size assertion (`static_assert(sizeof(LOGFONTA) == 60U)`).

### ERC
* **Definition**: Electrical Rule Check objects and symbols embedded in schematics to flag unconnected pins or rule violations.
* **Code Pointer**: Defined under `StreamERC` [src/Streams/StreamERC.hpp]() (implied).

### refdes
* **Definition**: Reference designator (e.g., `U1`, `R1`, `C1`) identifying component instances within a design cache or schematic page.
* **Code Pointer**: Read and logged as `someRefDes` in [src/Streams/StreamCache.cpp:66]().

### T0xNN structures
* **Definition**: Undocumented or reverse-engineered binary block types identified by hex markers (e.g., `T0x10`, `T0x34`, `T0x35`, `T0x45`, `T0x5b`) encountered in auxiliary streams like `StreamHSObjects`.
* **Code Pointer**: Implemented across auxiliary stream parsers under [src/Streams/]().

```mermaid
graph TD
    LOGFONTA["LOGFONTA struct"] --> Win32Font["Win32 Font Properties (lfFaceName, lfHeight)"]
    refdes["refdes"] --> StreamCache["StreamCache.cpp:66"]
    ERC["ERC Objects"] --> StreamERC["StreamERC.hpp"]
    T0xNN["T0xNN Structures"] --> StreamHSObjects["StreamHSObjects.cpp"]

    sub: "Sources: src/Win32/LOGFONTA.hpp, src/Streams/StreamCache.cpp"
```
*Sources: src/Win32/LOGFONTA.hpp:19-128, src/Streams/StreamCache.cpp:66()*