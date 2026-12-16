<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 11 Mach-O Binary Analysis · fetched 2026-11-16 -->

# Mach-O Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/dyld/dyld_macho.go](cmd/ipsw/cmd/dyld/dyld_macho.go)
- [cmd/ipsw/cmd/macho/macho_info.go](cmd/ipsw/cmd/macho/macho_info.go)
- [hack/extras/MachO.bt](hack/extras/MachO.bt)
- [pkg/disass/disass.go](pkg/disass/disass.go)
- [pkg/disass/disass_test.go](pkg/disass/disass_test.go)
- [pkg/disass/macho.go](pkg/disass/macho.go)
- [pkg/disass/macho_test.go](pkg/disass/macho_test.go)
- [pkg/dyld/disass.go](pkg/dyld/disass.go)
- [pkg/kernelcache/mig.go](pkg/kernelcache/mig.go)

</details>



This page provides a high-level overview of the tools and subsystems within `ipsw` dedicated to the analysis of Mach-O binaries. The project provides a comprehensive suite for inspecting binary metadata, disassembling ARM64 code, dumping Objective-C and Swift runtime information, and performing binary patches.

For deep technical details, refer to the child pages:
- [Mach-O Inspection and Info](#11.1) — Explain macho info command, load command parsing, section analysis, imports, exports, binary metadata, basic block listing, decrypt, lipo, and a2o/o2a conversions
- [Disassembly and AI Decompilation](#11.2) — Document ARM64 disassembly engine, emulation, AI-assisted decompilation with Claude/OpenAI/Gemini/Ollama/Copilot/OpenRouter/ACP, and the --dec flag workflow
- [ObjC and Swift Class Dumping](#11.3) — Explain class-dump and swift-dump commands, ObjC runtime metadata extraction, Swift demangling, and header generation
- [Binary Patching and Signing](#11.4) — Document macho patch commands (add/rm/mod), code signing, entitlement injection, and CMS operations
- [Search and Cross-Reference](#11.5) — Explain searching Mach-O binaries for strings, symbols, ObjC selectors, Swift types, and cross-references

---

## Mach-O Inspection and Metadata

The foundation of binary analysis in `ipsw` is the ability to parse the Mach-O file format, including fat (universal) binaries, filesets, and individual object files. The `macho info` command serves as the primary entry point for exploring binary structures.

### Core Capabilities
*   **Header and Load Commands**: Detailed parsing of the Mach-O header and all load commands [cmd/ipsw/cmd/macho/macho_info.go:83-84]().
*   **Code Signing**: Extraction and display of code signatures, entitlements (both XML and DER), and CMS certificates [cmd/ipsw/cmd/macho/macho_info.go:87-89]().
*   **Section Analysis**: Identification of segments and sections, including specialized data like function starts, fixup chains, and basic block listing [cmd/ipsw/cmd/macho/macho_info.go:95-97]().
*   **Fileset Handling**: Support for modern macOS/iOS kernel filesets, allowing users to analyze or extract specific entries within the combined binary [cmd/ipsw/cmd/macho/macho_info.go:99-119]().
*   **Universal Binaries**: Robust handling of Fat Mach-O files, including interactive architecture selection or automated filtering via flags [cmd/ipsw/cmd/macho/macho_info.go:83]().
*   **Address Conversion**: Utilities for converting between virtual addresses and file offsets (`a2o`/`o2a`) and thinning fat binaries (`lipo`).

For details, see [Mach-O Inspection and Info](#11.1).

Sources: [cmd/ipsw/cmd/macho/macho_info.go:65-124]()

---

## Disassembly and AI Decompilation

`ipsw` includes a sophisticated ARM64 disassembly engine tailored for Apple Silicon and iOS/macOS binaries, with the ability to bridge raw instructions to high-level logic using AI.

### Analysis Pipeline
The disassembly process involves opening a Mach-O target—optionally from within a dyld shared cache or a kernelcache—and applying a disassembly engine [pkg/disass/macho.go:37-39]() that supports:
*   **Symbolication**: Automatically mapping addresses to symbols and C-strings using internal metadata [cmd/ipsw/cmd/macho/macho_info.go:94-95]().
*   **AI Integration**: Support for piping disassembled functions to Large Language Models (LLMs) like Claude, OpenAI, Gemini, or local Ollama instances for high-level decompilation via the `--dec` flag.
*   **Caching**: AI responses are cached in a local database to minimize API costs and improve performance.
*   **Contextual Analysis**: The decompiler can use symbol context and demangled names to improve the accuracy of the generated code [cmd/ipsw/cmd/dyld/dyld_macho.go:117-118]().

For details, see [Disassembly and AI Decompilation](#11.2).

### Code Entity Space Mapping
The following diagram illustrates how the `ipsw` Mach-O commands bridge raw binary data to high-level code entities and analysis engines.

Title: Mach-O Analysis Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest[""Explain this function""]
        Decompilation[""AI Decompiled C Code""]
    end

    subgraph "Code Entity Space"
        OpenMachO[""github.com/blacktop/ipsw/internal/commands/macho.OpenMachO""]
        MachoFile[""github.com/blacktop/go-macho.File""]
        MachoDisass[""github.com/blacktop/ipsw/pkg/disass.MachoDisass""]
        FindSwiftStrings[""github.com/blacktop/ipsw/pkg/disass.MachoDisass.FindSwiftStrings""]
        
        OpenMachO -->|"returns"| MachoFile
        MachoFile -->|"analyzed by"| MachoDisass
        MachoDisass -->|"scanned by"| FindSwiftStrings
    end

    UserRequest --> MachoDisass
    MachoDisass -->|"returns"| Decompilation
```
Sources: [pkg/disass/macho.go:37-39](), [pkg/disass/macho.go:186-189]()

---

## ObjC and Swift Class Dumping

Apple's runtimes embed significant metadata within binaries. `ipsw` can reconstruct class headers and protocols by parsing these structures.

| Feature | Description |
| :--- | :--- |
| **ObjC Dump** | Extracts classes, categories, protocols, and methods from `__objc_` sections [cmd/ipsw/cmd/macho/macho_info.go:90-91](). |
| **Swift Dump** | Parses Swift metadata sections (e.g., `__swift5_types`) to reconstruct Swift type definitions [cmd/ipsw/cmd/macho/macho_info.go:92-93](). |
| **Demangling** | Integrated support for demangling complex Swift and C++ symbol names into human-readable forms [cmd/ipsw/cmd/macho/macho_info.go:122](). |
| **Header Generation** | Automatic generation of `.h` or Swift interface files with full dependency resolution. |

For details, see [ObjC and Swift Class Dumping](#11.3).

Sources: [cmd/ipsw/cmd/macho/macho_info.go:90-93]()

---

## Binary Patching and Signing

Beyond static analysis, `ipsw` provides utilities for modifying Mach-O binaries. This includes adding or removing load commands and modifying existing segments.

*   **Patching**: Support for modifying binary content and load commands (add/rm/mod).
*   **Signing**: Tools for re-signing binaries or injecting new entitlements, essential for running modified code on iOS or macOS [cmd/ipsw/cmd/macho/macho_info.go:87-89]().
*   **Entitlement Analysis**: Ability to dump and compare entitlements across different binary versions.
*   **Dylib Extraction**: Capability to extract and rebase dylibs from the dyld shared cache for standalone analysis [cmd/ipsw/cmd/dyld/dyld_macho.go:123-125]().

For details, see [Binary Patching and Signing](#11.4).

Sources: [cmd/ipsw/cmd/macho/macho_info.go:87-89](), [cmd/ipsw/cmd/dyld/dyld_macho.go:123-125]()

---

## Search and Cross-Reference

`ipsw` provides high-performance searching across Mach-O binaries and the dyld shared cache.

### Search Mechanisms
*   **Pattern Matching**: Searching for byte patterns or specific hex sequences across dylibs [cmd/ipsw/cmd/dyld/dyld_macho.go:70]().
*   **String Search**: Efficiently finding and filtering C-strings across segments [cmd/ipsw/cmd/macho/macho_info.go:95]().
*   **Symbol Lookup**: Finding addresses for specific symbols or demangling them for better readability [cmd/ipsw/cmd/dyld/dyld_macho.go:65-66]().
*   **Dependency Tracking**: Resolving and dumping imported private frameworks to provide complete type information during dumping.

For details, see [Search and Cross-Reference](#11.5).

### Binary Analysis Workflow
The diagram below shows the flow from a raw file to a symbolicated analysis.

Title: Mach-O Processing Pipeline
```mermaid
graph LR
    subgraph "Code Entity Space"
        DyldOpen[""github.com/blacktop/ipsw/pkg/dyld.Open""]
        MachoFile[""github.com/blacktop/go-macho.File""]
        MachoInfoCmd[""github.com/blacktop/ipsw/cmd/ipsw/cmd/macho.machoInfoCmd""]
        DyldMachoCmd[""github.com/blacktop/ipsw/cmd/ipsw/cmd/dyld.MachoCmd""]
        MachoDisass[""github.com/blacktop/ipsw/pkg/disass.MachoDisass""]
    end

    File["".macho file""] --> MachoFile
    DSC["".dyld_shared_cache""] --> DyldOpen
    DyldOpen --> MachoFile
    MachoFile --> MachoInfoCmd
    MachoFile --> MachoDisass
    
    subgraph "Natural Language Space"
        InfoOut[""Binary Metadata (UUID, Arch, Load Commands)""]
        DisassOut[""Disassembled Instructions""]
        SwiftOut[""Swift Type Definitions""]
    end

    MachoInfoCmd --> InfoOut
    MachoDisass --> DisassOut
    MachoInfoCmd --> SwiftOut
```
Sources: [cmd/ipsw/cmd/dyld/dyld_macho.go:94-98](), [pkg/disass/macho.go:37-39]()

---

