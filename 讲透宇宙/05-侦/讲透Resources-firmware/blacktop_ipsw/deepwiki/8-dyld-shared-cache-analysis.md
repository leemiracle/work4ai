<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 8 Dyld Shared Cache Analysis · fetched 2026-11-16 -->

# Dyld Shared Cache Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/dyld/dyld_dump.go](cmd/ipsw/cmd/dyld/dyld_dump.go)
- [cmd/ipsw/cmd/dyld/dyld_extract.go](cmd/ipsw/cmd/dyld/dyld_extract.go)
- [cmd/ipsw/cmd/dyld/dyld_stubs.go](cmd/ipsw/cmd/dyld/dyld_stubs.go)
- [hack/extras/Dyld.bt](hack/extras/Dyld.bt)
- [pkg/dyld/file.go](pkg/dyld/file.go)
- [pkg/dyld/file_test.go](pkg/dyld/file_test.go)
- [pkg/dyld/format.go](pkg/dyld/format.go)
- [pkg/dyld/image.go](pkg/dyld/image.go)
- [pkg/dyld/image_test.go](pkg/dyld/image_test.go)
- [pkg/dyld/mmap_unix_test.go](pkg/dyld/mmap_unix_test.go)
- [pkg/dyld/objc.go](pkg/dyld/objc.go)
- [pkg/dyld/symbols.go](pkg/dyld/symbols.go)
- [pkg/dyld/types.go](pkg/dyld/types.go)
- [pkg/dyld/types_test.go](pkg/dyld/types_test.go)
- [pkg/dyld/utils.go](pkg/dyld/utils.go)
- [pkg/dyld/utils_test.go](pkg/dyld/utils_test.go)
- [www/docs/guides/aea.md](www/docs/guides/aea.md)
- [www/docs/guides/device_list.md](www/docs/guides/device_list.md)
- [www/docs/guides/dyld.md](www/docs/guides/dyld.md)
- [www/docs/guides/ent.md](www/docs/guides/ent.md)
- [www/docs/guides/extract.md](www/docs/guides/extract.md)
- [www/docs/guides/img4.md](www/docs/guides/img4.md)
- [www/docs/guides/info.md](www/docs/guides/info.md)
- [www/docs/guides/macho.md](www/docs/guides/macho.md)
- [www/sidebars.js](www/sidebars.js)
- [www/tsconfig.json](www/tsconfig.json)

</details>



The dyld shared cache analysis subsystem provides comprehensive parsing, symbol extraction, and metadata interpretation capabilities for Apple's `dyld_shared_cache` files. This system processes prelinked collections of system libraries and frameworks across iOS, macOS, tvOS, and watchOS firmware, enabling deep reverse engineering, symbol resolution, and binary inspection.

For information about extracting caches from IPSW archives, see [Dyld Shared Cache Extraction](#6.5). For analyzing individual dylibs as standalone Mach-O binaries, see [Mach-O Binary Analysis](#11).

## System Overview

The dyld shared cache architecture is coordinated by the `dyld.File` struct [pkg/dyld/file.go:70-127](), which manages cache headers, memory mappings, subcaches, and embedded dylib images (`dyld.CacheImage` [pkg/dyld/image.go:267-297]()). The parser handles single-file caches as well as modern multi-cache layouts introduced in dyld4.

Title: Dyld File Architecture
```mermaid
graph TB
    subgraph "Code Entity Space"
        File["dyld.File<br/>pkg/dyld/file.go:70"]
        CacheHeader["dyld.CacheHeader<br/>pkg/dyld/types.go:128"]
        CacheImage["dyld.CacheImage<br/>pkg/dyld/image.go:267"]
        A2STable["dyld.A2STable<br/>pkg/dyld/a2s.go:32"]
        SubcacheEntry["dyld.SubcacheEntry<br/>pkg/dyld/file.go:96"]
    end

    File -->|"Headers map[UUID]CacheHeader"| CacheHeader
    File -->|"Images cacheImages"| CacheImage
    File -->|"AddressToSymbol *A2STable"| A2STable
    File -->|"SubCacheInfo []SubcacheEntry"| SubcacheEntry

    style File fill:none
    style CacheHeader fill:none
    style CacheImage fill:none
    style A2STable fill:none
    style SubcacheEntry fill:none
```

Sources: [pkg/dyld/file.go:70-127](), [pkg/dyld/types.go:128-157](), [pkg/dyld/image.go:267-297](), [pkg/dyld/a2s.go:32-41]()

---

## 8.1. Cache File Structure and Organization

The cache file layout begins with the `CacheHeader` structure [pkg/dyld/types.go:128-157](), followed by mapping definitions (`dyld_cache_mapping_info`), image arrays, and slide information. The header defines file offsets and memory load addresses for all mapped segments, while `CacheMapping` structures dictate how virtual memory regions map to disk offsets.

For detailed information on cache headers, memory mappings, image arrays, and overall cache organization, see [Cache File Structure and Organization](#8.1).

Sources: [pkg/dyld/types.go:128-157](), [pkg/dyld/format.go:15-67](), [hack/extras/Dyld.bt:91-140]()

---

## 8.2. Multi-Cache Architecture and Sub-Caches

Modern Apple operating systems (macOS 12.5+, iOS 15+) split the dyld shared cache across multiple files (`.1`, `.2`, etc.) alongside companion `.symbols` files. The parser in `dyld.Open` [pkg/dyld/file.go:170-212]() coordinates opening primary caches, validating subcache UUIDs against `SubCacheInfo`, and integrating symbol files via `openSubCaches` [pkg/dyld/file.go:218-236]().

Title: Dyld4 Multi-Cache Opening Sequence
```mermaid
graph TB
    subgraph "Code Entity Space"
        Open["dyld.Open<br/>pkg/dyld/file.go:170"]
        NewFile["dyld.NewFile<br/>pkg/dyld/file.go:181"]
        ParseCache["dyld.File.openSubCaches<br/>pkg/dyld/file.go:218"]
    end

    Open -->|"reads"| NewFile
    NewFile -->|"checks IsDyld4"| ParseCache
    ParseCache -->|"iterates SubCacheInfo"| SubcacheLoop["Open Subcaches & .symbols"]

    style Open fill:none
    style NewFile fill:none
    style ParseCache fill:none
    style SubcacheLoop fill:none
```

For detailed coverage of dyld4 multi-cache design, UUID-based indexing, prebuilt loaders, and closures, see [Multi-Cache Architecture and Sub-Caches](#8.2).

Sources: [pkg/dyld/file.go:170-254]()

---

## 8.3. CacheImage Analysis Pipeline

Each dylib within the cache is represented by a `CacheImage` struct [pkg/dyld/image.go:269-297]() that tracks analysis state (`astate` [pkg/dyld/image.go:114-266]()), Global Offset Table (GOT) pointers, symbol stubs, helper trampolines, and dependencies. The analysis pipeline lazily evaluates these structures to resolve internal pointers and external references.

For a comprehensive breakdown of per-dylib analysis including ObjC, Swift, slide info, GOT, and stubs, see [CacheImage Analysis Pipeline](#8.3).

Sources: [pkg/dyld/image.go:114-297]()

---

## 8.4. Symbol Resolution System

Symbol discovery leverages multiple sources: public export tries (`GetExportTrieSymbols` [pkg/dyld/symbols.go:128-175]()), local private symbols (`ParseLocalSyms` [pkg/dyld/symbols.go:96-104]()), symtab entries, and dynamic binding info. These are unified into an efficient address-to-symbol lookup table (`AddressToSymbol` [pkg/dyld/file.go:92]()).

Title: Symbol Resolution Pipeline
```mermaid
graph TB
    subgraph "Code Entity Space"
        FileSymbol["dyld.File<br/>pkg/dyld/file.go:70"]
        GetExportTrie["dyld.File.GetExportTrieSymbols<br/>pkg/dyld/symbols.go:128"]
        ParseLocalSyms["dyld.File.ParseLocalSyms<br/>pkg/dyld/symbols.go:96"]
        FindLocalSymbol["dyld.File.FindLocalSymbol<br/>pkg/dyld/symbols.go:119"]
    end

    FileSymbol -->|"discovers exports"| GetExportTrie
    FileSymbol -->|"parses private symbols"| ParseLocalSyms
    ParseLocalSyms -->|"queries address/name"| FindLocalSymbol

    style FileSymbol fill:none
    style GetExportTrie fill:none
    style ParseLocalSyms fill:none
    style FindLocalSymbol fill:none
```

For details on multi-source symbol discovery, export tries, and the internal symbols layer, see [Symbol Resolution System](#8.4).

Sources: [pkg/dyld/symbols.go:36-175]()

---

## 8.5. Objective-C Runtime Analysis

Objective-C optimization structures (`ObjcOptT` [pkg/dyld/objc.go:83-138]() and `ObjCOptimizationHeader` [pkg/dyld/objc.go:154-195]()) store precomputed selector, class, and protocol hash tables in the shared cache. The analysis engine parses these optimization headers to extract runtime classes, methods, and protocols without requiring live device execution.

For details on optimization tables, hashes, and method extraction, see [Objective-C Runtime Analysis](#8.5).

Sources: [pkg/dyld/objc.go:35-195]()

---

## 8.6. Swift Metadata Extraction

Swift metadata extraction parses type descriptors, field metadata, protocol conformances, and string tables. The system integrates with the binary demangling engine to recover original Swift symbol names and class hierarchies.

For information on Swift string extraction, demangling, and class dumping, see [Swift Metadata Extraction](#8.6).

Sources: [pkg/dyld/image.go:246-256]()

---

## 8.7. Slide Info and Rebase Processing

Shared caches use slide info versions 1 through 5 to support Address Space Layout Randomization (ASLR). The rebase engine decodes pointer encoding formats, including chained fixups and authenticated pointer modifiers on arm64e architectures.

For details on slide info versions, pointer encoding schemes, and ASLR support, see [Slide Info and Rebase Processing](#8.7).

Sources: [pkg/dyld/file.go:76-82](), [pkg/dyld/types.go:138-139]()

---

## 8.8. Address Translation and Memory Access

Translating virtual memory addresses (VMAs) to file offsets requires querying the cache's mapping segments (`CacheMapping` [pkg/dyld/format.go:52-67]()). The `CacheReader` interface provides transparent `mmap`-backed read operations across split subcache files using UUID-keyed readers.

For details on virtual address translation, UUID-keyed mappings, and read operations, see [Address Translation and Memory Access](#8.8).

Sources: [pkg/dyld/file.go:112-114](), [pkg/dyld/format.go:52-67](), [pkg/dyld/utils.go:31-142]()

---

## 8.9. Dyld CLI Commands

The command-line interface exposes dyld capabilities under the `ipsw dyld` command group. Tools include `info`, `extract`, `symaddr`, `disass`, `objc`, `swift`, `split`, `ida`, `emu`, `tbd`, and `diff`.

For complete documentation of all dyld command-line tools and options, see [Dyld CLI Commands](#8.9).

Sources: [pkg/dyld/file.go:1-112](), [cmd/ipsw/cmd/dyld/dyld_extract.go:121-170]()

---

