<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · page 3 Metadata Analysis Subsystems · fetched 2026-11-16 -->

# Metadata Analysis Subsystems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ktool/codesign.py](src/ktool/codesign.py)
- [src/ktool/kcache.py](src/ktool/kcache.py)
- [src/ktool/objc.py](src/ktool/objc.py)
- [src/ktool/swift.py](src/ktool/swift.py)
- [src/ktool_macho/load_commands.py](src/ktool_macho/load_commands.py)

</details>



The metadata analysis subsystems in `ktool` provide high-level inspection and reconstruction capabilities for language-specific runtime structures (Objective-C and Swift), cryptographic code signatures, entitlements, and monolithic kernel caches (`kernelcollections`). Because `ktool` operates as a pure-Python static analysis toolkit, these subsystems parse raw byte structures directly from Mach-O load commands and section mappings without relying on a live operating system runtime.

This page serves as a high-level parent overview. For detailed technical mechanics, struct layouts, and parsing algorithms, consult the respective child pages linked throughout this document.

---

## 3.1. Objective-C Metadata (objc.py)

The Objective-C metadata subsystem parses class definitions, categories, protocols, methods, instance variables (ivars), and properties from standard Mach-O Objective-C segment sections. The central orchestrator is `ObjCImage.from_image`, which inspects sections such as `__objc_classlist`, `__objc_catlist`, and `__objc_protolist` to initialize runtime structures [src/ktool/objc.py:49-142]().

For detailed mechanics on relative method flags, metaclass associations, and queue-based multi-item resolution, see [Objective-C Metadata (objc.py)](#3.1).

### 3.1.1. Type Encoding & Struct Reconstruction

Objective-C type encodings (e.g., `@`, `#`, `:`, `^{objc_object}`) are processed by a tokenizer layer (`TypeProcessor`) that translates runtime type strings into C/C++ type declarations [src/ktool/objc.py:158-166](). This subsystem reconstructs composite struct representations and maintains a struct cache utilized during header generation.

### 3.1.2. objc2_* Struct Layouts

The low-level memory layouts mirroring the Objective-C 2.0 runtime (`objc2_class`, `class_ro_t`, `method_list_t`, `objc2_ivar`, `objc2_prop`, `objc2_prot`) are defined using `ktool`'s metaprogramming struct framework in `src/ktool/structs.py`.

Title: Objective-C Metadata Parsing Flow
```mermaid
graph TD
    Image["Image"] -->|passes image| ObjCImage["ObjCImage.from_image"]
    ObjCImage -->|scans __objc_classlist| ClassParser["Class.from_image"]
    ObjCImage -->|scans __objc_catlist| CatParser["Category.from_image"]
    ObjCImage -->|scans __objc_protolist| ProtoParser["Protocol.from_image"]
    ClassParser -->|reads structs| StructLayout["objc2_class"]
    ClassParser -->|parses ro data| ClassRo["class_ro_t"]
```

Sources: [src/ktool/objc.py:49-176](), [src/ktool/structs.py:1-50]()

---

## 3.2. Swift Metadata

The Swift metadata subsystem parses runtime type descriptors, field metadata, and witness tables for compiled Swift binaries. Implemented primarily in `src/ktool/swift.py`, it leverages `SwiftImage` and context descriptors to resolve Swift classes, structs, and enums [src/ktool/swift.py:180-213]().

The parser coordinates with an integrated demangler (`ktool_swift.demangle`) to reconstruct fully qualified mangled symbol names into readable type hierarchies [src/ktool/swift.py:29-29](). It also bridges Swift classes back to their Objective-C runtime counterparts when interop metadata is present [src/ktool/swift.py:119-137]().

For detailed structural specifications of `FieldDescriptor`, `ClassDescriptor`, and context descriptors, see [Swift Metadata](#3.2).

Sources: [src/ktool/swift.py:1-213]()

---

## 3.3. Code Signing & Entitlements

Code signing analysis is handled by `CodesignInfo` in `src/ktool/codesign.py`, which parses `LC_CODE_SIGNATURE` load commands (`linkedit_data_command`) to extract embedded cryptographic signatures, requirements blobs, and XML entitlements [src/ktool/codesign.py:28-63]().

The parser unpacks Mach-O `SuperBlob` and `BlobIndex` structures, iterating through slot types such as `CSSLOT_ENTITLEMENTS` and `CSSLOT_REQUIREMENTS` to retrieve entitlement plists and restriction rules [src/ktool/codesign.py:39-61]().

Title: Code Signing and Entitlement Extraction
```mermaid
graph TD
    LoadCmd["linkedit_data_command"] -->|dataoff| Codesign["CodesignInfo.from_image"]
    Codesign -->|reads superblob| SuperBlob["SuperBlob"]
    SuperBlob -->|iterates slots| BlobIndex["BlobIndex"]
    BlobIndex -->|matches type| Entitlements["CSSLOT_ENTITLEMENTS"]
    BlobIndex -->|matches type| Requirements["CSSLOT_REQUIREMENTS"]
    Entitlements -->|extracts plist| XML["Entitlements XML String"]
```

For details on blob header structures and CLI entitlement dumping (`ktool cs`), see [Code Signing & Entitlements](#3.3).

Sources: [src/ktool/codesign.py:28-75](), [src/ktool_macho/codesign.py:1-50]()

---

## 3.4. Kernel Caches

Kernel cache parsing is managed by `KernelCache` in `src/ktool/kcache.py`, enabling the static analysis of monolithic kernel collections (`kernelcache`) and embedded kernel extensions (kexts) [src/ktool/kcache.py:102-137]().

The subsystem extracts embedded prelink plists from the `__PRELINK_INFO` segment using `lib0cyn.kplistlib`, and processes individual kext binaries through two distinct mechanisms:
- **Embedded Kexts (`EmbeddedKext`)**: Standalone binary images sliced from prelink load addresses [src/ktool/kcache.py:57-69]().
- **Merged Kexts (`MergedKext`)**: Kexts linked directly into the kernel binary, identified via `kmod_info_64` structures and bootstrapped into isolated `Image` instances [src/ktool/kcache.py:25-101]().

For comprehensive documentation on prelink decoding and kext hierarchy traversal, see [Kernel Caches](#3.4).

Sources: [src/ktool/kcache.py:25-191]()

---

