<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE-GUI/Classes/FileWindowController.m](DCE-GUI/Classes/FileWindowController.m)
- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/include/DCE/Objective-C/DCECacheFile.h](DCE/include/DCE/Objective-C/DCECacheFile.h)
- [DCE/include/DCE/Objective-C/DCEImageInfo.h](DCE/include/DCE/Objective-C/DCEImageInfo.h)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)
- [DCE/source/Objective-C/DCECacheFile.mm](DCE/source/Objective-C/DCECacheFile.mm)

</details>



## Purpose and Scope

This page provides comprehensive technical definitions for core concepts, system architecture components, design patterns, data structures, and enums used throughout the `dyld_cache_extract` codebase. Each entry details its role in the system and provides direct code pointers to its implementation in the C++ core library (`libDCE.a`), the Objective-C bridge layer, or the Cocoa GUI application.

---

## Core Architectural Concepts

### dyld Shared Cache
A single pre-linked, optimized file containing multiple dynamic libraries (dylibs) and bundles provided by macOS (`/var/db/dyld/`). It reduces launch times and memory footprints by sharing common system libraries across processes.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:44-79]()`, `[DCE/source/CacheFile.cpp:46-76]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:44-79]()`, `[DCE/source/CacheFile.cpp:46-76]()`

### DCE (dyld_cache_extract)
The primary namespace and project identifier for the C++ parsing and extraction engine (`libDCE.a`), along with its associated command-line interface and macOS application targets.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:42-80]()`, `[DCE/source/Objective-C/DCECacheFile.mm:44-256]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:42-80]`, `[DCE/source/Objective-C/DCECacheFile.mm:44-256]()`

### PIMPL Idiom (Pointer to Implementation)
A C++ design pattern used extensively in `libDCE.a` to decouple class interfaces from their implementations, eliminate build-time dependencies, and ensure binary compatibility. Implemented via the `XS::PIMPL` helper library.
- **Code Pointers:** `[DCE/source/CacheFile.cpp:46-76]()`, `[DCE/include/DCE/CacheFile.hpp:40-40]()`
- **Sources:** `[DCE/source/CacheFile.cpp:46-76]()`, `[DCE/include/DCE/CacheFile.hpp:40-40]()`

---

## Data Structures and Mappings

### Mapping Info (`MappingInfo`)
Represents a virtual memory region mapping defined within the dyld shared cache header, mapping file offsets to memory addresses and protection flags.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:72-72]()`, `[DCE/source/CacheFile.cpp:74-74]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:72-72]`, `[DCE/source/CacheFile.cpp:74-74]()`

### Image Info (`ImageInfo` / `DCEImageInfo`)
Metadata describing an individual Mach-O image (dylib or bundle) embedded inside the shared cache, tracking properties such as its load address, inode, modification timestamp, and disk file path.
- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:71-71]`, `[DCE/include/DCE/Objective-C/DCEImageInfo.h:39-51]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:71-71]`, `[DCE/include/DCE/Objective-C/DCEImageInfo.h:39-51]()`

### LINKEDIT Segment (`__LINKEDIT`)
A critical Mach-O segment containing raw link-edit data (symbol tables, string tables, relocation entries, and dynamic loader info) that must be relocated and reconstructed when extracting individual dylibs out of a monolithic shared cache.
- **Code Pointers:** `[DCE/source/CacheFile.cpp:158-211]()`
- **Sources:** `[DCE/source/CacheFile.cpp:158-211]()`

---

## Enums and Policies

### Duplicate Handling Enums
Policies governing file extraction behavior when a destination file already exists on disk. Supported behaviors include stopping execution, skipping the file, or overwriting it.

| Enum (C++) | Enum (Objective-C) | Value | Description |
| :--- | :--- | :--- | :--- |
| `ExtractDuplicateHandlingStop` | `DCECacheFileExtractDuplicateHandlingStop` | `0` | Aborts the extraction process immediately. |
| `ExtractDuplicateHandlingSkip` | `DCECacheFileExtractDuplicateHandlingSkip` | `1` | Skips extracting the current conflicting item. |
| `ExtractDuplicateHandlingOverwrite` | `DCECacheFileExtractDuplicateHandlingOverwrite` | `2` | Overwrites the existing file on disk. |

- **Code Pointers:** `[DCE/include/DCE/CacheFile.hpp:48-54]`, `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-48]()`
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:48-54]`, `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-48]()`

---

## Natural Language Space to Code Entity Bridges

The following diagrams bridge high-level architectural terminology to their exact concrete code representations in `libDCE.a` and the Objective-C bridging layer.

### Diagram: Core Engine Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        CacheFileConcept["Cache File Parser"]
        ImageInfoConcept["Embedded Image Metadata"]
        MappingConcept["Memory Mapping Region"]
        StreamConcept["Binary Reader Utility"]
    end

    subgraph "Code Entity Space"
        CacheFileClass["DCE::CacheFile"]
        ImageInfoClass["DCE::ImageInfo"]
        MappingInfoClass["DCE::MappingInfo"]
        BinaryStreamClass["DCE::BinaryStream"]
    end

    CacheFileConcept --> CacheFileClass
    ImageInfoConcept --> ImageInfoClass
    MappingConcept --> MappingInfoClass
    StreamConcept --> BinaryStreamClass
```
- **Sources:** `[DCE/include/DCE/CacheFile.hpp:44-79]()`, `[DCE/source/CacheFile.cpp:46-76]()`

### Diagram: Objective-C Bridge and Extraction Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        ObjCWrapper["Objective-C Cache Wrapper"]
        DuplicatePolicy["Extraction Duplicate Policy"]
        ExtractionTrigger["Extract Image Method"]
    end

    subgraph "Code Entity Space"
        DCECacheFileObjC["DCECacheFile"]
        DuplicateEnum["DCECacheFileExtractDuplicateHandling"]
        ExtractMethod["-extractImage:toDirectory:duplicateHandler:"]
    end

    ObjCWrapper --> DCECacheFileObjC
    DuplicatePolicy --> DuplicateEnum
    ExtractionTrigger --> ExtractMethod
```
- **Sources:** `[DCE/include/DCE/Objective-C/DCECacheFile.h:42-74]()`, `[DCE/source/Objective-C/DCECacheFile.mm:44-256]()`