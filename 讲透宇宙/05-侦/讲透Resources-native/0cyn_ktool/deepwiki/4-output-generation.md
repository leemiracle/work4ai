<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · page 4 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/generator.py](src/ktool/generator.py)
- [src/ktool/headers.py](src/ktool/headers.py)
- [src/ktool/structs.py](src/ktool/structs.py)

</details>



## Purpose and Scope

The output generation subsystem in `ktool` is responsible for translating parsed binary representations, metadata structures, and runtime images back into human-readable or build-compatible formats. This includes reconstructing Objective-C interface headers (`.h`), generating Text-Based Stub (`.tbd`) files for SDK linking, bundling separate Mach-O slices into multi-architecture fat binaries, and serializing internal state to JSON. 

Because this is a parent page, this document provides a high-level overview of the architectural components involved in output generation. For comprehensive technical details, consult the child pages:
- [Header Generation](#4.1)
- [TBD Stubs and Fat Binaries](#4.2)

```mermaid
graph TD
    Image["Image (ktool.loader:Image)"] --> ObjCImage["ObjCImage (ktool.objc:ObjCImage)"]
    ObjCImage --> HeaderGen["HeaderGenerator (ktool.headers:HeaderGenerator)"]
    ObjCImage --> TBDGen["TBDGenerator (ktool.generator:TBDGenerator)"]
    SliceList["List[Slice] (ktool.macho:Slice)"] --> FatGen["FatMachOGenerator (ktool.generator:FatMachOGenerator)"]
    HeaderGen --> TypeRes["TypeResolver (ktool.headers:TypeResolver)"]
    HeaderGen --> StructH["StructHeader (ktool.headers:StructHeader)"]
```
Sources: `[src/ktool/headers.py:139-165](), [src/ktool/generator.py:25-115]()`

---

## 4.1 Header Generation Overview

Objective-C header generation takes raw binary metadata extracted by `ObjCImage` and reconstructs standard class, category, protocol, and structure declarations. The core orchestrator is `HeaderGenerator`, which iterates through classes (`objc_image.classlist`), categories (`objc_image.catlist`), and protocols (`objc_image.protolist`) to instantiate file-specific header objects `[src/ktool/headers.py:139-165]()`.

Dependency resolution and forward declarations are handled by `TypeResolver`, which inspects image import symbols (`SymbolType.CLASS`) to determine which framework or library an external type originates from `[src/ktool/headers.py:79-137]()`. Additionally, `StructHeader` scans cached structures within the type processor to emit a dedicated structure definition header `[src/ktool/headers.py:167-172]()`.

For details on individual header classes, type resolution rules, umbrella headers, and HTML syntax highlighting using Pygments (`HeaderUtils`), see [Header Generation](#4.1).

```mermaid
graph TD
    ObjCImageEntity["ObjCImage (ktool.objc:ObjCImage)"] --> HeaderGenObj["HeaderGenerator (ktool.headers:HeaderGenerator)"]
    HeaderGenObj --> ClassHeader["Header (Class)"]
    HeaderGenObj --> CatHeader["CategoryHeader"]
    HeaderGenObj --> ProtoHeader["ProtocolHeader"]
    HeaderGenObj --> UmbrellaHeader["UmbrellaHeader"]
    HeaderGenObj --> StructHeaderObj["StructHeader"]
    HeaderGenObj --> TypeResolverObj["TypeResolver (ktool.headers:TypeResolver)"]
```
Sources: `[src/ktool/headers.py:79-165]()`

---

## 4.2 TBD Stubs and Fat Binaries Overview

Beyond source-level header reconstruction, `ktool` supports generating build artifacts such as TAPI Text-Based Stubs (`.tbd`) and multi-architecture FAT binaries.

- **TBD Generation**: `TBDGenerator` inspects an `Image` object's export trie, symbol table, and allowed clients, compiling them into a dictionary layout (`.dict`) that mirrors TAPI YAML format specifications `[src/ktool/generator.py:25-82]()`.
- **Fat Binary Assembly**: `FatMachOGenerator` takes a collection of `Slice` objects, computes required slice alignments and file offsets, builds the `fat_header` and `fat_arch` structs, and combines raw slice data into a unified multi-architecture Mach-O binary `[src/ktool/generator.py:88-162]()`.

For details on dictionary serialization, slice alignment math, and binary combining utilities, see [TBD Stubs and Fat Binaries](#4.2).

```mermaid
graph TD
    TargetImage["Image (ktool.loader:Image)"] --> TBDGenEntity["TBDGenerator (ktool.generator:TBDGenerator)"]
    TBDGenEntity --> TBDDict["TBD Dictionary (.dict)"]
    
    SliceCollection["List[Slice] (ktool.macho:Slice)"] --> FatGenEntity["FatMachOGenerator (ktool.generator:FatMachOGenerator)"]
    FatGenEntity --> FatHeaderObj["fat_header & fat_arch (ktool_macho.structs)"]
    FatGenEntity --> CombinedBinary["Combined Fat Binary Bytes"]
```
Sources: `[src/ktool/generator.py:25-162]()`

---

