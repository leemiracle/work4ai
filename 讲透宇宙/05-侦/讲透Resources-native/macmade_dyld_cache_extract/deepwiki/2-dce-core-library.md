<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · page 2 DCE Core Library · fetched 2026-11-16 -->

# DCE Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)

</details>



The DCE Core Library (`libDCE.a`) serves as the core C++ parsing and extraction engine for `dyld_cache_extract`. It is designed as a multi-layered architecture responsible for low-level binary stream reading, dyld shared cache structure parsing (`CacheFile`), internal Mach-O reconstruction, and an Objective-C bridge layer enabling integration with Cocoa applications [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Shared Cache Parser"]
        B["Binary I/O Stream"]
        C["Mach-O Binaries"]
        D["Objective-C Wrappers"]
    end
    subgraph "Code Entity Space"
        E["DCE::CacheFile"]
        F["DCE::BinaryStream"]
        G["DCE::MachO::File"]
        H["DCECacheFile"]
    end
    A --> E
    B --> F
    C --> G
    D --> H

    style A fill:none,stroke:#000,stroke-width:1px
    style B fill:none,stroke:#000,stroke-width:1px
    style C fill:none,stroke:#000,stroke-width:1px
    style D fill:none,stroke:#000,stroke-width:1px
    style E fill:none,stroke:#000,stroke-width:1px
    style F fill:none,stroke:#000,stroke-width:1px
    style G fill:none,stroke:#000,stroke-width:1px
    style H fill:none,stroke:#000,stroke-width:1px
```
*Sources: [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]()*

## Layered Architecture Overview

The library separates concerns across distinct subsystems, moving from raw byte parsing up to application-facing Objective-C objects. 

```mermaid
graph TD
    subgraph "Cocoa Framework"
        ObjC["DCECacheFile / DCEMachOFile"]
    end
    subgraph "Core Engine"
        Cache["DCE::CacheFile"]
        MachO["DCE::MachO::File"]
    end
    subgraph "Foundation Utilities"
        Stream["DCE::BinaryStream"]
    end
    ObjC --> Cache
    Cache --> MachO
    Cache --> Stream
    MachO --> Stream

    style ObjC fill:none,stroke:#000,stroke-width:1px
    style Cache fill:none,stroke:#000,stroke-width:1px
    style MachO fill:none,stroke:#000,stroke-width:1px
    style Stream fill:none,stroke:#000,stroke-width:1px
```
*Sources: [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]()*

---

## 2.1 CacheFile Parsing Pipeline

The `DCE::CacheFile` class manages the lifecycle of parsing a dyld shared cache file. Using the PIMPL idiom to hide internal data structures, it coordinates header validation, mapping information parsing, image info discovery, and nested Mach-O binary parsing [DCE/source/CacheFile.cpp:45-76]().

For deep technical details on the parsing stages, binary stream utilities, image extraction, and LINKEDIT reconstruction, see [CacheFile Parsing Pipeline](#2.1).

*Sources: [DCE/source/CacheFile.cpp:45-76](), [DCE/include/DCE/CacheFile.hpp:44-79]()*

---

## 2.2 Mach-O Parsing Subsystem

Encapsulated under the `DCE::MachO` namespace, this subsystem handles the parsing of individual Mach-O file headers, load commands, and section data extracted from the shared cache. It abstracts 32-bit and 64-bit architectural differences transparently.

For details on the command catalog (segments, symbol tables, dylibs, encryption info, etc.), see [Mach-O Parsing Subsystem](#2.2).

*Sources: [DCE/include/DCE/CacheFile.hpp:39-39]()`

---

## 2.3 Objective-C Bridge Layer

To support the macOS Cocoa application (`DCE-GUI`), `libDCE.a` provides an Objective-C wrapper layer. Classes such as `DCECacheFile`, `DCEImageInfo`, `DCEMappingInfo`, and `DCEMachOFile` wrap their C++ counterparts, bridging C++ std::function blocks to blocks and ensuring thread-safe access with `@synchronized` blocks.

For complete coverage of the Objective-C bridge layer, see [Objective-C Bridge Layer](#2.3).

*Sources: [DCE/include/DCE/CacheFile.hpp:44-79]()*

---

