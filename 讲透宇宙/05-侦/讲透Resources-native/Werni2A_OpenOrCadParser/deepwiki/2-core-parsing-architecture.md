<!-- source: DeepWiki mcp.deepwiki.com · repo Werni2A/OpenOrCadParser · page 2 Core Parsing Architecture · fetched 2026-11-16 -->

# Core Parsing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Container.cpp](src/Container.cpp)
- [src/Container.hpp](src/Container.hpp)
- [src/Stream.hpp](src/Stream.hpp)
- [src/StreamFactory.hpp](src/StreamFactory.hpp)
- [src/Structures/StructBookMarkSymbolInst.cpp](src/Structures/StructBookMarkSymbolInst.cpp)

</details>



This page provides a high-level overview of the core parsing architecture in `OpenOrCadParser`, covering container opening, stream dispatch, byte-level reading primitives, record structures, and deferred offset management. 

For deep technical details, implementation specifics, and edge cases, please refer to the respective child pages linked in each section below.

---

## 2.1 Container & Extraction

The parsing lifecycle begins when an OLE Compound File Binary Format (CFBF) container (such as a `.dsn`, `.olb`, or `.dbk` file) is opened by `OOCP::Container` [src/Container.hpp:28-99](). The container constructor initializes a unique temporary directory path within the system temporary folder, extracts the CFBF container contents there using `OOCP::ContainerExtractor`, and configures the logging subsystem [src/Container.cpp:41-64](). Upon destruction, temporary files are cleaned up unless persistence is requested via `ParserConfig` [src/Container.cpp:66-75]().

```mermaid
graph TD
    Container["OOCP::Container"] -->|extractContainer| Extractor["OOCP::ContainerExtractor"]
    Container -->|configures| Logger["spdlog Logger"]
    Container -->|destroys tmp| Cleanup["fs::remove_all"]
```
Sources: `[src/Container.cpp:41-75]()`, `[src/Container.hpp:28-99]()`

For details on container context management, CFBF tree printing, and temporary file extraction, see [Container & Extraction](#2.1).

---

## 2.2 DataStream: Byte-level Reading

Byte-level operations are centralized around `DataStream` primitives managed within a `StreamContext`. Every `OOCP::Stream` encapsulates an input stream [src/Stream.hpp:77](), handling file opening (`openFile`), closing (`closeFile`), and robust exception catching (`exceptionHandling`) [src/Stream.hpp:38-72](). When parsing fails, `StreamContext` tracks byte offsets to generate diagnostic error reports [src/Stream.hpp:52-72]().

Sources: `[src/Stream.hpp:22-78]()`

For details on primitive readers, string decoding, unknown data printing, and EoF sanitization, see [DataStream: Byte-level Reading](#2.2).

---

## 2.3 GenericParser, Records & Prefixes

Streams contain binary records and hierarchical structures governed by preambles and version headers. The `OOCP::GenericParser` class automates the reading of structure prefixes [src/Structures/StructBookMarkSymbolInst.cpp:16-22]() and file format version predictions. Structures implement a virtual `read` method (e.g., `OOCP::StructBookMarkSymbolInst::read`) that coordinates base structure parsing and future offset validation [src/Structures/StructBookMarkSymbolInst.cpp:13-30]().

```mermaid
graph TD
    Stream["OOCP::Stream"] -->|calls read| Struct["OOCP::StructBookMarkSymbolInst::read"]
    Struct -->|instantiates| Parser["OOCP::GenericParser"]
    Parser -->|auto_read_prefixes| FutureLst["OOCP::FutureDataLst"]
    Struct -->|parses base| BaseStruct["OOCP::StructGraphicInst::read"]
```
Sources: `[src/Structures/StructBookMarkSymbolInst.cpp:13-30]()`

For details on preamble parsing, record dispatching, and parser notes, see [GenericParser, Records & Prefixes](#2.3).

---

## 2.4 FutureData & Checkpoints

To handle variable-length records, undocumented fields, and layout changes across OrCAD versions, the parser uses deferred offset tracking via `OOCP::FutureData` and `OOCP::FutureDataLst` [src/Structures/StructBookMarkSymbolInst.cpp:20-26](). These classes track expected stream pointers and allow checkpoint sanitization (`sanitizeCheckpoints`) to recover gracefully from layout drift or parsing discrepancies [src/Structures/StructBookMarkSymbolInst.cpp:26]().

Sources: `[src/Stream.hpp:52-72]()`, `[src/Structures/StructBookMarkSymbolInst.cpp:13-30]()`

For details on deferred offset tracking, checkpoint validation, and exception handling, see [FutureData & Checkpoints](#2.4).

---

## 2.5 StreamFactory Dispatch

Once a CFBF container is extracted into individual files on disk, `OOCP::Container::parseDatabaseFile` iterates over the directory tree and delegates path inspection to `OOCP::StreamFactory::build` [src/Container.cpp:142-168](). `StreamFactory` maps specific CFBF stream paths and naming patterns to concrete `OOCP::Stream` subclasses (such as library, design, or schematic streams) [src/StreamFactory.hpp:12-16](). 

Sources: `[src/Container.cpp:142-168]()`, `[src/StreamFactory.hpp:12-16]()`

For details on pattern matching, stream type enumerations, and the `Stream` base interface, see [StreamFactory Dispatch](#2.5).

---

