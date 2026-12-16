<!-- source: DeepWiki mcp.deepwiki.com · repo 0cyn/ktool · page 7 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [dev_coverage.sh](dev_coverage.sh)
- [src/ktool/loader.py](src/ktool/loader.py)
- [src/ktool/macho.py](src/ktool/macho.py)
- [src/ktool/objc.py](src/ktool/objc.py)
- [src/ktool/util.py](src/ktool/util.py)

</details>



## Purpose and Scope
This page serves as a comprehensive technical glossary for `ktool`, defining core Mach-O file format concepts, Objective-C runtime terminology, auxiliary ecosystem terms (such as TBD/TAPI and kernel caches), and internal `ktool`-specific classes and abstractions. Each term includes code pointers to its implementation within the codebase.

---

## 1. File Format & Mach-O Concepts

### BackingFile & SlicedBackingFile
* **Definition**: `BackingFile` wraps a standard file pointer or `BytesIO` stream, utilizing either standard read operations or memory-mapped files (`mmap`) for efficient binary data access. `SlicedBackingFile` creates a virtualized byte container for an individual architecture slice extracted from a FAT binary.
* **Code Pointers**: Defined in `[src/ktool/macho.py:36-108]()`.

### FAT / THIN
* **Definition**: A **THIN** Mach-O binary contains a single architecture slice, starting directly with a Mach-O header (`MH_MAGIC` or `MH_MAGIC_64`). A **FAT** (universal) binary contains a `fat_header` followed by multiple `fat_arch` structures pointing to individual THIN slices embedded at specific file offsets.
* **Code Pointers**: Handled in `MachOFile` `[src/ktool/macho.py:109-149]()` and filetype detection `[src/ktool/util.py:174-188]()`.

### Slice
* **Definition**: Represents a single architecture-specific Mach-O binary contained within either a standalone THIN file or extracted from a FAT archive. It acts as the primary input unit for the `MachOImageLoader`.
* **Code Pointers**: Defined and initialized in `[src/ktool/macho.py:146]()` and loaded via `[src/ktool/loader.py:41-69]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Fat Binary File"] --> B["Architecture Slice"]
        B --> C["Memory Mapped Bytes"]
    end
    subgraph "Code Entity Space"
        D["MachOFile"] --> E["Slice"]
        E --> F["SlicedBackingFile"]
        F --> G["BackingFile"]
    end
    A --> D
    B --> E
    C --> G
```
*Sources: [src/ktool/macho.py:36-149](), [src/ktool/loader.py:41-69]()*

---

## 2. Loader & Fixup Concepts

### Load Command
* **Definition**: Variable-length metadata structures located immediately after the Mach-O header (`mach_header` or `mach_header_64`). They describe segments, sections, symbol tables, dependencies, and code signatures.
* **Code Pointers**: Enumerated in `LOAD_COMMAND` `[src/ktool_macho/__init__.py]()` and parsed in `MachOImageLoader._parse_load_commands` `[src/ktool/loader.py:72-169]()`.

### Export Trie
* **Definition**: A compact, prefix-tree (trie) data structure encoding exported symbols, their virtual memory offsets, and flags. `ktool` traverses this trie to recover all symbols exported by a library without relying entirely on the legacy symbol table.
* **Code Pointers**: Implemented and parsed via `ExportTrie` `[src/ktool/loader.py:122]()` and `[src/ktool/loader.py:142-144]()`.

### Chained Fixups
* **Definition**: A modern macOS/iOS binary format (`LC_DYLD_CHAINED_FIXUPS`) that replaces traditional rebase and bind tables with an in-place linked list of fixup pointers embedded directly into the binary's data segments.
* **Code Pointers**: Parsed via `ChainedFixups` `[src/ktool/loader.py:146-148]()`.

### ULEB128
* **Definition**: Unsigned Little-Endian Base 128 variable-length integer encoding used extensively in Mach-O export tries, function starts, and compressed binding opcodes to save space.
* **Code Pointers**: Read via `image.read_uleb128` `[src/ktool/loader.py:138]()`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Load Commands"] --> I["Export Trie"]
        H --> J["Chained Fixups"]
        I --> K["Variable-Length Integers"]
    end
    subgraph "Code Entity Space"
        L["LOAD_COMMAND"] --> M["ExportTrie"]
        L --> N["ChainedFixups"]
        K --> O["Image.read_uleb128"]
    end
    H --> L
    I --> M
    J --> N
    K --> O
```
*Sources: [src/ktool/loader.py:72-169]()*, `[src/ktool_macho/__init__.py]()`

---

## 3. Objective-C Runtime Metadata

### ObjCImage
* **Definition**: The high-level aggregation container for Objective-C runtime metadata within a Mach-O image. It scans sections like `__objc_classlist`, `__objc_catlist`, and `__objc_protolist` to construct Python representations of classes, categories, and protocols.
* **Code Pointers**: Defined in `ObjCImage` `[src/ktool/objc.py:49-142]()`.

### class_ro (Class Read-Only Data)
* **Definition**: The `class_ro_t` structure (`objc2_class_ro`) contains immutable class metadata compiled into the binary, including instance variable lists, method lists, protocol lists, and property lists.
* **Code Pointers**: Struct definition in `[src/ktool/structs.py]()`, parsed across `[src/ktool/objc.py]()`.

### ivar (Instance Variable)
* **Definition**: Metadata describing an object's instance variable, including its name, type encoding string, offset, and alignment.
* **Code Pointers**: Parsed and structured via `objc2_ivar` in `[src/ktool/structs.py]()` and `[src/ktool/objc.py]()`.

### Relative Methods
* **Definition**: An optimization used in modern Apple runtimes where method lists store 32-bit PC-relative offsets to selectors and implementations rather than absolute pointers, reducing rebase overhead.
* **Code Pointers**: Flags defined by `RELATIVE_METHOD_FLAG` and `RELATIVE_METHODS_SELECTORS_ARE_DIRECT_FLAG` `[src/ktool/objc.py:44-46]()`.

*Sources: [src/ktool/objc.py:44-142](), [src/ktool/structs.py]()*

---

## 4. Kernel, Code Signing & Auxiliary Formats

### kext (Kernel Extension) & Prelink
* **Definition**: A **kext** is a kernel-space loadable module. In iOS/macOS kernel caches, individual kexts are bundled together into a single prelinked kernel file (`KernelCache`), resolving symbols across modules prior to boot.
* **Code Pointers**: Parsed via `KernelCache` in `[src/ktool/kcache.py]`.

### Entitlements
* **Definition**: XML-based permission plists embedded within a binary's code signature (`LC_CODE_SIGNATURE`) that dictate sandbox rules and system capabilities permitted to the application.
* **Code Pointers**: Extracted via `CodesignInfo` `[src/ktool/loader.py:105]()` and `[src/ktool/codesign.py]()`.

### TBD / TAPI
* **Definition**: Text-Based Stub Libraries (`.tbd` files based on TAPI YAML format) used by Xcode to represent dynamic libraries during linking without shipping the actual compiled binary code. `ktool` generates these stubs from compiled Mach-Os.
* **Code Pointers**: Serialized via `TapiYAMLWriter` `[src/ktool/util.py:190-203]()`.

*Sources: [src/ktool/kcache.py](), [src/ktool/codesign.py](), [src/ktool/util.py:190-203]()*