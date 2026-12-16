<!-- source: DeepWiki mcp.deepwiki.com · repo secrary/Andromeda · page 5 Vendored Third-Party Libraries · fetched 2026-11-16 -->

# Vendored Third-Party Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party.md](third_party.md)

</details>



The Andromeda codebase relies on several vendored third-party libraries housed locally within the repository under the `libs/` and `slicer/` directories [third_party.md:1-13](). Bundling these dependencies directly ensures a self-contained build process, eliminates external package manager requirements, and guarantees API stability across platforms. These libraries provide specialized capabilities ranging from low-level DEX intermediate representation (IR) manipulation and binary XML parsing to cryptographic hashing, compression, and terminal line editing.

For detailed technical breakdowns, see the child pages:
- [slicer: DEX IR Library](#5.1) — Details on Google `slicer` integration, including `dex_format`, `dex_ir`, `code_ir`, and control flow graph generation.
- [digestpp Hashing Library](#5.2) — Details on the header-only hashing library structure, its templates, providers, and algorithms used by Andromeda.
- [Parsing and I/O Libraries](#5.3) — Details on binary AXML parsing (`AxmlParser`), DOM manipulation (`pugixml`), archive handling (`miniz`), terminal styling (`color`), line editing (`linenoise`), and instruction disassembly.

---

```mermaid
graph TD
    A["Andromeda Core Subsystems"] --> B["slicer Module"]
    A --> C["miniz Archive Handler"]
    A --> D["pugixml & AxmlParser"]
    A --> E["digestpp Crypto"]
    A --> F["linenoise & color"]

    B --> B1["slicer/dex_ir.h"]
    B --> B2["slicer/code_ir.h"]
    
    C --> C1["libs/miniz/miniz.h"]
    
    D --> D1["libs/pugixml/pugixml.hpp"]
    D --> D2["libs/axml/AxmlParser.h"]
    
    E --> E1["libs/digestpp/digestpp.hpp"]
    
    F --> F1["libs/linenoise/linenoise.hpp"]
    F --> F2["libs/color/color.hpp"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 5.1: Mapping of Andromeda subsystems to vendored third-party library paths.*

**Sources:** `third_party.md:1-13`

---

## 5.1 slicer: DEX IR Library

Google's `slicer` library is integrated directly into the root `slicer/` directory under the Apache License 2.0 [third_party.md:1-1](). It provides the foundational data structures required to read, manipulate, and write Dalvik Executable (DEX) bytecode. Andromeda uses `slicer` to inspect class definitions, resolve methods, extract string pools, and construct intermediate representations for disassembly.

For a comprehensive review of the `slicer` architecture, exported headers, bytecode encoders, and integration specifics, see [slicer: DEX IR Library](#5.1).

**Sources:** `third_party.md:1-1`

---

## 5.2 digestpp Hashing Library

The `digestpp` library is a header-only cryptographic hashing library located under `libs/digestpp/`. It offers a flexible template-based interface supporting a wide variety of message digest algorithms. Andromeda leverages `digestpp` to compute cryptographic hashes (such as SHA-1) for APK verification, native library identification, and integrity checks.

For details on the template structure, underlying providers, and specific hashing algorithms utilized by Andromeda, see [digestpp Hashing Library](#5.2).

**Sources:** `third_party.md:1-13`

---

## 5.3 Parsing and I/O Libraries

Andromeda bundles several utility libraries under `libs/` to handle file archiving, XML parsing, terminal UX, and instruction decoding:

- **`miniz`**: A single-file ZIP compression and decompression library used by the APK facade to unpack `.apk` structures and extract embedded assets, certificates, and native libraries [third_party.md:10-10].
- **`pugixml` & `AxmlParser`**: Used in tandem to parse standard XML documents and binary Android XML (`.xml`) files extracted from APK manifests [third_party.md:4-5, 11-13].
- **`linenoise` & `color`**: Provide interactive command-line REPL features, tab-completion, history buffers, and ANSI color formatting for terminal outputs [third_party.md:7-7].
- **Disassembler**: Utilities for interpreting raw byte arrays into human-readable assembly instructions.

For deeper architectural details on these components, see [Parsing and I/O Libraries](#5.3).

---

```mermaid
graph TD
    APK["APK Package File"] --> Unzip["miniz Extraction\nlibs/miniz/"]
    Unzip --> Manifest["Binary AXML\nlibs/axml/AxmlParser.h"]
    Manifest --> Dom["DOM Parsing\nlibs/pugixml/pugixml.hpp"]
    
    APK --> Dex["DEX Bytecode"]
    Dex --> Slicer["Intermediate Representation\nslicer/"]
    
    APK --> Hashes["Integrity Check\nlibs/digestpp/"]
    
    Repl["CLI Terminal\nlibs/linenoise/"] --> Output["Styled Output\nlibs/color/"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 5.2: Data ingestion pipeline utilizing vendored libraries across Andromeda features.*

**Sources:** `third_party.md:1-13`

---

