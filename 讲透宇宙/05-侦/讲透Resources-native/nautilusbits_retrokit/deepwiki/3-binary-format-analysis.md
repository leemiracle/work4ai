<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 3 Binary Format Analysis · fetched 2026-11-16 -->

# Binary Format Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/formats.py](retrokit/formats.py)
- [retrokit/mcp_server.py](retrokit/mcp_server.py)
- [tests/test_formats.py](tests/test_formats.py)

</details>



## Purpose and Scope

The binary format analysis subsystem of `retrokit` is responsible for identifying, validating, and parsing executable files prior to or independently of headless Ghidra ingestion. Located primarily in `[retrokit/formats.py]()`, this module inspects raw binary images to determine target architectures, detect DOS extenders [retrokit/formats.py:14-21](), compile toolchains [retrokit/formats.py:22-28](), parse Microsoft Visual C++ Rich headers [retrokit/formats.py:51-68](), and parse LE/LX Linear Executable object maps [retrokit/formats.py:150-168](). 

As a parent wiki page, this section provides a high-level architectural overview of how format identification feeds the broader reverse-engineering pipeline. For deep technical specifications, consult the dedicated child pages:
- LE/LX Linear Executables and the Ghidra Loader: See [#3.1]()
- Win32 PE: Rich Headers, RTTI and COM: See [#3.2]()
- Packer and Protection Detection: See [#3.3]()

Sources: `[retrokit/formats.py:1-168]()`, `[tests/test_formats.py:1-84]()`

---

## Architecture Overview

When a binary image enters the toolkit, `[retrokit/formats.py]()` evaluates headers to route the file to the correct analysis pipeline. The process distinguishes between linear DOS extenders (LE/LX) and Windows Portable Executables (PE), handling complex binding wrappers such as DOS/4G "BW" chains `[retrokit/formats.py:118-147]()`.

Title: "Format Identification Workflow"
```mermaid
graph TD
    Input["BinaryImageBytes"] --> Identify["formats.identify(path)"]
    Identify --> CheckLE{"find_le(d)?"}
    CheckLE -- "Found LE/LX" --> LEModel["formats.LinearExecutable"]
    CheckLE -- "Not LE/LX" --> CheckPE{"PE Header Check"}
    CheckPE -- "Valid PE" --> PERich["formats.rich_header & msvc_version"]
    CheckPE -- "Unknown/Other" --> Fallback["Plain MZ or NE Fallback"]
    
    LEModel --> CodeSpaceLE["retrokit/formats.py:find_le"]
    PERich --> CodeSpacePE["retrokit/formats.py:rich_header"]

    style Input fill:#f9f,stroke:#333,stroke-width:2px
    style LEModel fill:#dfd,stroke:#333,stroke-width:2px
    style PERich fill:#dfd,stroke:#333,stroke-width:2px
```
Sources: `[retrokit/formats.py:118-168]()`

---

## LE/LX Linear Executables and DOS Extenders

For 1993–2000 era DOS games running in protected mode, executables often employ the Linear Executable (LE/LX) format wrapped in a DOS MZ stub. `retrokit` implements a pure Python parser in `[retrokit/formats.py:150-168]()` that maps linear addresses shown by Ghidra back to exact file offsets without requiring Ghidra to be running.

The module recognizes common DOS extenders via signature matching against strings embedded in the stub `[retrokit/formats.py:14-21]()`:
- `DOS/32A` `[retrokit/formats.py:15-15]()`
- `PMODE/W` `[retrokit/formats.py:16-16]()`
- `CauseWay` `[retrokit/formats.py:17-17]()`
- `WDOSX` `[retrokit/formats.py:18-18]()`
- `Phar Lap` `[retrokit/formats.py:19-19]()`
- `DOS/4GW` `[retrokit/formats.py:20-20]()`

For comprehensive documentation on LE/LX object mapping, cspecs, and custom Ghidra loader extensions, see [LE/LX Linear Executables and the Ghidra Loader](#3.1).

Sources: `[retrokit/formats.py:14-21]`, `[retrokit/formats.py:118-168]()`

---

## Win32 PE Identification and Rich Headers

For 32-bit Windows binaries (Win32 PE), `retrokit` extracts compiler metadata, linker versions, and toolchain provenance using the MSVC Rich Header parser `[retrokit/formats.py:51-68]()`. 

Title: "PE Metadata and Rich Header Extraction"
```mermaid
graph TD
    PEFile["PEFileBytes"] --> ReadHeaders["formats.rich_header(d, lfanew)"]
    ReadHeaders --> DecodeDanS["DecryptDanSKey"]
    DecodeDanS --> ExtractProds["ExtractProductIdsAndBuilds"]
    ExtractProds --> MapVersion["formats.msvc_version(rich)"]
    MapVersion --> CodeMatch["MS_BUILDS & MS_PRODIDS Lookup"]

    style PEFile fill:#f9f,stroke:#333,stroke-width:2px
    style MapVersion fill:#dfd,stroke:#333,stroke-width:2px
    style CodeMatch fill:#dfd,stroke:#333,stroke-width:2px
```

The build numbers and product IDs extracted from the Rich header are mapped to specific Visual Studio toolchains (`[retrokit/formats.py:34-48]`). For example, product IDs `>= 0x5a` identify Visual C++ versions from VS .NET 2003 onwards `[retrokit/formats.py:78-81]()`.

For details on Run-Time Type Information (RTTI) recovery, vtable layout parsing, and COM interface type propagation, see [Win32 PE: Rich Headers, RTTI and COM](#3.2).

Sources: `[retrokit/formats.py:34-89]()`

---

## Packer, Protection, and Entropy Analysis

`retrokit` includes heuristics to flag compressed sections, custom packers, or digital rights management stubs (such as SteamStub) prior to deep analysis `[tests/test_formats.py:56-71]()`.

| Detection Type | Target Mechanism | Code Reference |
| -------------- | ---------------- | -------------- |
| **Entropy Heuristics** | High randomness in code/data sections indicating packing or encryption | `[tests/test_formats.py:67-71]()` |
| **SteamStub Detection** | Identifies bind sections and entry points situated in the final section | `[tests/test_formats.py:60-66]()` |
| **Header Integrity** | Raises `FormatError` on malformed object tables or out-of-bounds RVAs | `[tests/test_formats.py:72-81]()` |

For details on how warning flags are surfaced during `retrokit info` and `retrokit analyze`, see [Packer and Protection Detection](#3.3).

Sources: `[tests/test_formats.py:43-81]()`

---

