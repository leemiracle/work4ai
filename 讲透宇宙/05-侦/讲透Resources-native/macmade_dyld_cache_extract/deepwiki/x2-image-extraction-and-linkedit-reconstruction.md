<!-- source: DeepWiki mcp.deepwiki.com · repo macmade/dyld_cache_extract · extra page Image Extraction and __LINKEDIT Reconstruction · fetched 2026-11-16 -->

# Image Extraction and __LINKEDIT Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DCE/include/DCE/CacheFile.hpp](DCE/include/DCE/CacheFile.hpp)
- [DCE/source/CacheFile.cpp](DCE/source/CacheFile.cpp)
- [DCE/source/MachO/Commands/SegmentCommand.cpp](DCE/source/MachO/Commands/SegmentCommand.cpp)
- [DCE/source/MachO/Commands/SegmentCommand64.cpp](DCE/source/MachO/Commands/SegmentCommand64.cpp)

</details>



## Purpose and Scope
This section covers the core extraction engine responsible for materializing individual Mach-O binaries from a parsed dynamic linker (`dyld`) shared cache file. It details how the library computes slice sizes, processes duplicate output policies via the `ExtractDuplicateHandling` enum, drives both single and batch extractions through `CacheFile::ExtractImage` and `CacheFile::ExtractAll`, and reconstructs the monolithic `__LINKEDIT` segments [DCE/include/DCE/CacheFile.hpp:48-77]().

Sources: [DCE/include/DCE/CacheFile.hpp:48-77]()

---

## Duplicate-Handling Policy Enum
When extracting images to disk, potential collisions may occur if an output file already exists at the target path. The library defines an enumeration `ExtractDuplicateHandling` within the `CacheFile` class to govern policy decisions through a callback interface [DCE/include/DCE/CacheFile.hpp:48-54]().

*   `ExtractDuplicateHandlingStop`: Halts the extraction process immediately upon encountering an existing file.
*   `ExtractDuplicateHandlingSkip`: Bypasses the conflicting file and continues extraction with subsequent images.
*   `ExtractDuplicateHandlingOverwrite`: Overwrites the existing file on disk with the newly extracted image slice.

```cpp
typedef enum
{
    ExtractDuplicateHandlingStop      = 0,
    ExtractDuplicateHandlingSkip      = 1,
    ExtractDuplicateHandlingOverwrite = 2
}
ExtractDuplicateHandling;
```

Sources: [DCE/include/DCE/CacheFile.hpp:48-54]()

---

## Extraction Control: `ExtractImage` and `ExtractAll`
The public interface provides two primary extraction entry points on `CacheFile`:

1.  `CacheFile::ExtractImage`: Locates a specific image matching `imagePath`, resolves its associated `ImageInfo` and `MachO::File` structures, and writes it to `outDirPath` using the provided `duplicateHandler` callback [DCE/include/DCE/CacheFile.hpp:75]().
2.  `CacheFile::ExtractAll`: Iterates over all parsed images contained within the shared cache and invokes extraction for each one [DCE/include/DCE/CacheFile.hpp:76]().

### Extraction Workflow Data Flow

```mermaid
graph TD
    A["CacheFile::ExtractAll"] -->|Iterates over image list| B["CacheFile::ExtractImage"]
    B -->|Searches imagePath| C["CacheFile::GetImageInfos"]
    C -->|Matches ImageInfo| D["IMPL::SaveMachOFile"]
    D -->|Applies Policy| E["ExtractDuplicateHandling Callback"]
    E -->|Stop / Skip / Overwrite| F[Disk Output]

    sub:CacheFile::ExtractAll[CacheFile::ExtractAll]
    sub:CacheFile::ExtractImage[CacheFile::ExtractImage]
    sub:IMPL::SaveMachOFile[IMPL::SaveMachOFile]
```
Sources: [DCE/include/DCE/CacheFile.hpp:75-76](), [DCE/source/CacheFile.cpp:158-211]()

---

## Slice Size Computation and Offset Mapping
Because a `dyld` shared cache packs numerous libraries into a single continuous address space, individual Mach-O binaries do not possess standard standalone file offsets for all segments. `CacheFile` utilizes `MappingInfo` and `ImageInfo` structures to determine slice bounds. 

When `IMPL::SaveMachOFile` executes, it calculates the file offsets for each load command by mapping virtual memory addresses (`vmAddress`) to cache file offsets. For segments residing inside the shared cache, headers, load commands, and section data must be relocated or read directly from the appropriate shared cache mapping region.

### Slice Mapping Architecture

```mermaid
graph TD
    A["BinaryStream"] -->|Reads cache regions| B["CacheFile::ParseMachOFiles"]
    B -->|Extracts headers & commands| C["MachO::File"]
    C -->|Calculates slice boundaries| D["IMPL::SaveMachOFile"]
    D -->|Writes segment data| E["SegmentCommand::Read"]
    D -->|Writes segment 64 data| F["SegmentCommand64::Read"]

    sub:CacheFile::ParseMachOFiles[CacheFile::ParseMachOFiles]
    sub:IMPL::SaveMachOFile[IMPL::SaveMachOFile]
    sub:SegmentCommand::Read[SegmentCommand::Read]
    sub:SegmentCommand64::Read[SegmentCommand64::Read]
```
Sources: [DCE/source/CacheFile.cpp:59-61](), [DCE/source/MachO/Commands/SegmentCommand.cpp:74-105](), [DCE/source/MachO/Commands/SegmentCommand64.cpp:74-105]()

---

## `__LINKEDIT` Reconstruction
In a standard `dyld` shared cache, the `__LINKEDIT` segments of all constituent libraries are stripped or coalesced into a single global region to save space and optimize load times. When extracting a standalone Mach-O file, a raw copy would have invalid or broken `__LINKEDIT` offsets (such as symbol tables, string tables, and code signatures).

To produce a valid, independently loadable MachO binary, the extraction engine reconstructs the `__LINKEDIT` segment by:
*   Parsing segment definitions via `SegmentCommand` [DCE/source/MachO/Commands/SegmentCommand.cpp:74-105]() and `SegmentCommand64` [DCE/source/MachO/Commands/SegmentCommand64.cpp:74-105]().
*   Adjusting file offsets (`_fileOffset`) and file sizes (`_fileSize`) to point to the correct sub-ranges within the extracted image buffer.
*   Ensuring symbol tables (`LC_SYMTAB`) and dynamic link-edit information (`LC_DYLD_INFO`) point to valid byte offsets within the newly bounded file.

Sources: [DCE/source/MachO/Commands/SegmentCommand.cpp:74-105](), [DCE/source/MachO/Commands/SegmentCommand64.cpp:74-105]()

---

