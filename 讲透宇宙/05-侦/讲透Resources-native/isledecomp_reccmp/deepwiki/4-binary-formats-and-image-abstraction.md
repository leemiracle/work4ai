<!-- source: DeepWiki mcp.deepwiki.com · repo isledecomp/reccmp · page 4 Binary Formats and Image Abstraction · fetched 2026-11-16 -->

# Binary Formaths and Image Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [reccmp/analysis/float_const.py](reccmp/analysis/float_const.py)
- [reccmp/analysis/funcinfo.py](reccmp/analysis/funcinfo.py)
- [reccmp/analysis/imports.py](reccmp/analysis/imports.py)
- [reccmp/analysis/vtordisp.py](reccmp/analysis/vtordisp.py)
- [reccmp/formats/elf.py](reccmp/formats/elf.py)
- [reccmp/formats/lx.py](reccmp/formats/lx.py)
- [reccmp/formats/macho.py](reccmp/formats/macho.py)
- [reccmp/formats/mz.py](reccmp/formats/mz.py)
- [reccmp/formats/pe.py](reccmp/formats/pe.py)
- [tests/test_image_pe.py](tests/test_image_pe.py)

</details>



The purpose of this section is to provide a high-level overview of the multi-format binary image abstraction layer in `reccmp`. This subsystem allows the comparison engine to interact with different executable binary formats (such as PE, ELF, MachO, NE, and LX/LE) through a unified programming interface, abstracting away format-specific header layouts, section mappings, and virtual address translation mechanisms.

For deep technical details, see the child pages:
- [PE Image Parsing](#4.1)
- [Other Supported Formats](#4.2)

## Image Abstraction Layer

The base `Image` class defines the abstract interface for all binary format parsers. It provides shared utilities to read raw bytes, null-terminated strings, and wide character strings from an executable using virtual addresses (`vaddr`), independent of how those addresses map to the underlying file payload [reccmp/formats/image.py:80-90]().

### Key Code Entities

| Entity | Description | Code Reference |
| :--- | :--- | :--- |
| `Image` | Abstract base class defining common binary reading and section lookup contracts. | [reccmp/formats/image.py:80]() |
| `ImageSection` | Represents an individual section of a binary image with virtual and physical address bounds. | [reccmp/formats/image.py:43]() |
| `ImageImport` | Represents a dynamically linked symbol reference (function or variable). | [reccmp/formats/image.py:72]() |
| `ImageRegion` | Generic container representing a memory block of code or data. | [reccmp/formats/image.py:20]() |

### Virtual Memory Abstraction

The core mechanism of the abstraction layer is the `seek` method, which concrete subclasses must implement to resolve a virtual address to a `memoryview` buffer and its remaining valid length [reccmp/formats/image.py:91-98]().

**Natural Language Space: Image Reading**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ReadVirtualAddress"]
        B["HandleZeroPadding"]
        C["FindTargetSection"]
    end

    subgraph "CodeEntitySpace"
        A --> D["Image.read"]
        B --> E["Image.read_uninitialized_bytes"]
        C --> F["ImageSection.contains_vaddr"]
        D --> G["Image.seek"]
    end

    subgraph "ImplementationSpace"
        G --> H["PEImage.seek"]
        H --> I["PEImageHeader"]
    end
```
Sources: [reccmp/formats/image.py:67-98](), [reccmp/formats/image.py:152-166]().

## Supported Formats

While `reccmp` was initially built for Windows PE executables, its architecture supports multiple architectures and operating system binary layouts via a factory pattern.

### PE (Portable Executable)
The `PEImage` parser handles 32-bit and 64-bit Windows PE files, managing DOS/PE headers, section alignments, relocations, imports, exports, and CodeView PDB paths [reccmp/formats/pe.py:1-12](). For details, see [PE Image Parsing](#4.1).

### ELF (Executable and Linkable Format)
The `ElfImage` parser supports Linux and Unix-like targets, incorporating robust architecture mappings such as `EM_386`, `EM_ARM`, and `EM_X86_64` [reccmp/formats/elf.py:41-87](). For details, see [Other Supported Formats](#4.2).

### Other Formats
Additional concrete image implementations include:
* **NE (New Executable):** 16-bit segmented Windows binaries.
* **LX/LE (Linear Executable):** OS/2 and DOS 32-bit linear binaries [reccmp/formats/lx.py:84]().
* **MZ:** Real-mode DOS executables [reccmp/formats/mz.py:68]().
* **MachO:** macOS and iOS binaries [reccmp/formats/macho.py:33]().

**Natural Language Space: Format Detection and Hierarchy**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["DetectBinaryFormat"]
        B["ParseHeader"]
        C["InstantiateParser"]
    end

    subgraph "CodeEntitySpace"
        A --> D["detect_image"]
        B --> E["ImageDosHeader.taste"]
        C --> F["PEImage.from_memory"]
        C --> G["ElfImage.from_memory"]
        C --> H["MZImage.from_memory"]
    end

    subgraph "AbstractionSpace"
        F --> I["Image"]
        G --> I
        H --> I
    end
```
Sources: [reccmp/formats/pe.py:19](), [reccmp/formats/elf.py:11](), [reccmp/formats/mz.py:68](), [reccmp/formats/lx.py:84](), [reccmp/formats/macho.py:33]().

## Address Translation and Relocation

A critical function of the image layer is identifying whether a particular virtual address is subject to relocation. This allows the comparison engine to separate fixed absolute addresses from relocation-dependent pointers.

* **Relocation Tracking:** `PEImage` maintains an index of relocated memory addresses to support analysis passes [tests/test_image_pe.py:138-141]().
* **Section Mapping:** Sections like `.text`, `.data`, and `.rdata` are queryable via index or name [tests/test_image_pe.py:35-42]().
* **Virtual vs. Raw Size Handling:** The abstraction layer emulates runtime behavior for uninitialized data (BSS), returning zero-filled buffers where physical file size is smaller than virtual size [tests/test_image_pe.py:80-83]().

| Feature | Code Entity / Method | Reference |
| :--- | :--- | :--- |
| Relocation Verification | `Image.is_relocated_addr` | [reccmp/formats/image.py:118-119]() |
| String Extraction | `Image.read_string` | [reccmp/formats/image.py:130-138]() |
| Section Retrieval | `PEImage.get_section_by_name` | [tests/test_image_pe.py:47]() |

Sources: [reccmp/formats/image.py:118-138](), [tests/test_image_pe.py:35-50](), [tests/test_image_pe.py:80-83](), [tests/test_image_pe.py:138-148]().

## Child Pages
- [PE Image Parsing](#4.1) — Deep dive into `PEImage`: MZ/PE header parsing, section layout, virtual address translation, relocation table handling, import/export directories, thunk detection, and PDB path extraction.
- [Other Supported Formats](#4.2) — Coverage of NE (16-bit Windows), ELF (Linux), MachO (macOS), LX/LE (OS/2), and MZ (DOS) image formats, their parsers, and the `detect_image` factory function.

---

