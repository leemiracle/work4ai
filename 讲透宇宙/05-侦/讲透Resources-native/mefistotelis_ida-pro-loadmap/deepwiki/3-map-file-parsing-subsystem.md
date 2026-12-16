<!-- source: DeepWiki mcp.deepwiki.com · repo mefistotelis/ida-pro-loadmap · page 3 MAP File Parsing Subsystem · fetched 2026-11-16 -->

# MAP File Parsing Subsystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/MAPReader.cpp](src/MAPReader.cpp)
- [src/MAPReader.h](src/MAPReader.h)

</details>



The MAP File Parsing Subsystem encapsulates the `MapFile` namespace, providing file I/O, memory mapping, section boundary recognition, and per-vendor symbol format parsing (MSVC, Borland, Watcom, and GCC). It processes raw linker map files into structured data tokens consumed by the IDA Pro plugin core.

For deep technical details, see the respective child pages:
- [MapFile API and Data Types](#3.1)
- [File Loading and Memory Mapping](#3.2)
- [Vendor Format Parsers](#3.3)
- [Shared Utilities (stdafx)](#3.4)

---

## Subsystem Architecture

The subsystem handles the ingestion of linker map files by mapping them into memory, scanning for known section headers across different compiler vendors, and tokenizing individual symbol lines into standardized `MAPSymbol` structures.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        FileOpen["File Open and Validation"]
        SectionRecog["Section Recognition"]
        SymbolParsing["Vendor Symbol Parsing"]
    end

    subgraph CodeSpace["Code Entity Space"]
        OM[MapFile::openMAP] --> CM[MapFile::closeMAP]
        RSS[MapFile::recognizeSectionStart] --> RSE[MapFile::recognizeSectionEnd]
        PM[MapFile::parseMsSymbolLine]
        PW[MapFile::parseWatcomSymbolLine]
        PG[MapFile::parseGccSymbolLine]
    end

    FileOpen --> OM
    SectionRecog --> RSS
    SymbolParsing --> PM
    SymbolParsing --> PW
    SymbolParsing --> PG
```
*Sources: [src/MAPReader.h:24-70](), [src/MAPReader.cpp:63-133]()*, [src/MAPReader.cpp:182-187]()

---

## 3.1 MapFile API and Data Types

The core types and function signatures governing map file processing are declared within the `MapFile` namespace in `src/MAPReader.h`. These include enumerations for section types (`SectionType`), file opening results (`MAPResult`), and line parsing outcomes (`ParseResult`), alongside the primary symbol container `MAPSymbol`. 

Depending on whether IDA Pro builds in 32-bit or 64-bit mode via `__EA64__`, `MAPSymbol` adapts its address width to accommodate linear or segment-offset calculations.

For details, see [MapFile API and Data Types](#3.1).

*Sources: [src/MAPReader.h:24-70]()*, [src/MAPReader.h:73-77]()

---

## 3.2 File Loading and Memory Mapping

Linker map files can be large, so the subsystem utilizes Win32 memory-mapped files for performance. The `MapFile::openMAP` function handles `CreateFile`, `CreateFileMapping`, and `MapViewOfFile`, verifying file size constraints and checking for binary or Unicode anomalies before returning a raw memory pointer.

Helper functions such as `MapFile::skipSpaces` and `MapFile::findEOL` operate directly on the memory buffer to navigate line boundaries efficiently without redundant string allocations.

For details, see [File Loading and Memory Mapping](#3.2).

*Sources: [src/MAPReader.cpp:63-179]()*, [src/MAPReader.h:61-63]()

---

## 3.3 Vendor Format Parsers

Different compilers (MSVC, Borland, Watcom, GCC) generate map files with distinct header markers, column alignments, and comment syntaxes. The parser identifies section starts and routes lines to vendor-specific line parsers such as `MapFile::parseMsSymbolLine`, `MapFile::parseWatcomSymbolLine`, and `MapFile::parseGccSymbolLine`.

These functions use tokenization logic to extract segment, address, and symbol name fields while ignoring ignorable lines, comments, and linker summary blocks.

For details, see [Vendor Format Parsers](#3.3).

*Sources: [src/MAPReader.cpp:29-52]()*, [src/MAPReader.h:64-68]()

---

## 3.4 Shared Utilities (stdafx)

The subsystem relies on common precompiled header configurations and platform macro definitions managed via `stdafx.h`. This includes trimming unnecessary Win32 API surface area, establishing standard type definitions, and implementing safe utility functions like `pathExtensionSwitch`.

For details, see [Shared Utilities (stdafx)](#3.4).

*Sources: [src/MAPReader.cpp:23]()*, [src/MAPReader.h:1-79]()

---

