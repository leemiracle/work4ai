<!-- source: DeepWiki mcp.deepwiki.com · repo boricj/ghidra-delinker-extension · page 4 Object File Exporters · fetched 2026-11-16 -->

# Object File Exporters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/ExtensionPoint.manifest](data/ExtensionPoint.manifest)
- [src/main/java/ghidra/app/util/ProgramUtil.java](src/main/java/ghidra/app/util/ProgramUtil.java)
- [src/main/java/ghidra/app/util/SymbolPreference.java](src/main/java/ghidra/app/util/SymbolPreference.java)
- [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java](src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java)
- [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java)
- [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java](src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java)

</details>



## Purpose and Scope

The object file exporters subsystem transforms delinked Ghidra program segments and their synthesized relocation tables into standard, linkable object file formats (`.o` and `.obj`). Leveraging the vendored binary-file-toolkit (`bft`) library, the extension supports generating ELF, COFF, and OMF object files across multiple instruction set architectures (x86, x86_64, MIPS). 

This page provides a high-level architectural overview of the exporter pipeline, format-specific exporters, relocation table builders, and symbol handling options. For detailed implementation mechanics, refer to the child sections linked below:

- [ELF and COFF Exporters](#4.1) — Section building, symbol/string tables, header options, export pipeline for `.o` and `.obj` files.
- [OMF Exporter](#4.2) — `OmfRelocatableObjectExporter`: `THEADR`/`LNAMES`/`SEGDEF`/`EXTDEF`/`PUBDEF`/`LIDATA`/`FIXUPP` record emission.
- [Relocation Table Builders](#4.3) — Per-architecture builders for ELF (x86-32/64, MIPS), COFF (x86-32/64) and OMF (x86-32), plus the `ExtensionPoint` manifest.
- [Symbols, Visibility and Export Options](#4.4) — `SymbolPreference` mangling schemes, symbol information collection, visibility predicates, drop-down option helpers, `ProgramUtil`.

Sources: `[README.md:14-21]()`, `[data/ExtensionPoint.manifest:1-5]()`

---

## 4.1 ELF and COFF Exporters

The ELF and COFF exporters take a user-selected address range from a Ghidra program and serialize it into standard Unix (`ElfRelocatableObjectExporter`) or Windows (`CoffRelocatableObjectExporter`) relocatable object containers. These exporters configure machine architectures, section flags, symbol visibility options, and string tables through Ghidra's exporter option dialogs.

`ElfRelocatableObjectExporter` manages section building via `bft` classes such as `ElfProgBits`, `ElfSymbolTable`, and `ElfRelaTable` `[src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:69-115]().` Similarly, `CoffRelocatableObjectExporter` structures COFF sections, symbol tables, and header attributes corresponding to target architectures like `IMAGE_FILE_MACHINE_I386` and `IMAGE_FILE_MACHINE_AMD64` `[src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:68-107]().`

For details, see [ELF and COFF Exporters](#4.1).

Sources: `[src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:1-159](), [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:1-174]()`

---

## 4.2 OMF Exporter

The Intel Object Module Format (OMF) exporter (`OmfRelocatableObjectExporter`) generates legacy object modules (typically used in 16/32-bit DOS and embedded development). OMF output is stream-oriented, requiring record-by-record emission rather than a contiguous section header layout.

The internal helper class `OmfBuilder` handles sequential generation of OMF records, including module headers (`THEADR`), logical names (`LNAMES`), segment definitions (`SEGDEF`), external references (`EXTDEF`), public symbol definitions (`PUBDEF`), initialized/uninitialized data blocks (`LIDATA`), and fixup records (`FIXUPP`) `[src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:82-140]()`.

For details, see [OMF Exporter](#4.2).

Sources: `[src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:1-185]()`

---

## 4.3 Relocation Table Builders

Relocation table builders bridge Ghidra's abstract relocation model (`RelocationAbsolute`, `RelocationRelativePC`, etc.) to format-specific relocation structures. The extension uses Ghidra's `ExtensionPoint` mechanism to dynamically discover architecture-specific builders listed in `data/ExtensionPoint.manifest` `[data/ExtensionPoint.manifest:1-5]()`.

Builders such as `X86_64_ElfRelocationTableBuilder` and `X86_32_OmfRelocationTableBuilder` iterate over synthesized relocations for a given section, compute appropriate byte-level adjustments and target references, patch the section data bytes, and append corresponding relocation/fixup table entries `[src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:44-68](), [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:41-64]()`.

For details, see [Relocation Table Builders](#4.3).

Sources: `[data/ExtensionPoint.manifest:1-5](), [src/main/java/ghidra/app/util/exporter/elf/relocs/X86_64_ElfRelocationTableBuilder.java:1-134](), [src/main/java/ghidra/app/util/exporter/omf/relocs/OmfRelocationTableBuilder.java:1-95](), [src/main/java/ghidra/app/util/exporter/omf/relocs/X86_32_OmfRelocationTableBuilder.java:1-182]()`

---

## 4.4 Symbols, Visibility and Export Options

Exporting object files requires gathering symbols located inside exported address ranges and resolving naming collisions or mangled representations. The `SymbolPreference` enum provides strategies (`PRIMARY`, `MSVC`, and `ITANIUM_ABI`) for selecting preferred symbol aliases from a candidate collection `[src/main/java/ghidra/app/util/SymbolPreference.java:22-74]()`.

Additionally, utilities in `ProgramUtil` collect section and external symbols, apply visibility predicates (such as filtering dynamic or function-scoped symbols), and handle byte array extraction and patching across address set views `[src/main/java/ghidra/app/util/ProgramUtil.java:64-173]()`.

For details, see [Symbols, Visibility and Export Options](#4.4).

Sources: `[src/main/java/ghidra/app/util/SymbolPreference.java:1-74](), [src/main/java/ghidra/app/util/ProgramUtil.java:1-173]()`

---

## Exporter Architecture Overview

```mermaid
graph TD
    Program["Program Database"] --> Exporter["Exporter (Base Class)"]
    
    Exporter --> ElfExp["ElfRelocatableObjectExporter"]
    Exporter --> CoffExp["CoffRelocatableObjectExporter"]
    Exporter --> OmfExp["OmfRelocatableObjectExporter"]
    
    ElfExp --> ElfBuilder["ElfRelocationTableBuilder (ExtensionPoint)"]
    CoffExp --> CoffBuilder["CoffRelocationTableBuilder (ExtensionPoint)"]
    OmfExp --> OmfBuilder["OmfRelocationTableBuilder (ExtensionPoint)"]
    
    ElfBuilder --> BFT["binary-file-toolkit (bft)"]
    CoffBuilder --> BFT
    OmfBuilder --> BFT
    
    SymbolPref["SymbolPreference"] -.-> ElfExp
    SymbolPref -.-> CoffExp
    SymbolPref -.-> OmfExp

    subcode["Code Entities"]
    style subcode fill:none,stroke:none
```

Sources: `[src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-115](), [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-107](), [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-140](), [src/main/java/ghidra/app/util/SymbolPreference.java:22-37](), [data/ExtensionPoint.manifest:1-5]()`

---

