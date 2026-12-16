<!-- source: DeepWiki mcp.deepwiki.com · repo boricj/ghidra-delinker-extension · page 1 Overview · fetched 2026-11-16 -->

# Overview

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



The `ghidra-delinker-extension` is a Ghidra extension designed to export portions of compiled binaries back into valid, relocatable object files (such as ELF, COFF, and OMF) [README.md:1-3](). This process—referred to as "delinking"—reconstructs necessary metadata including symbol tables and relocation tables so that standard toolchains (linkers, assemblers) can further process, patch, or port the extracted code [README.md:3-78](). Common use cases include advanced binary patching, software ports, library creation, format conversions, and iterative decompilation projects [README.md:5-11]().

Sources: `README.md:1-13`

## Supported Architectures and Formats

The extension provides varying levels of support for different instruction set architectures and object file container formats, mapping Ghidra program metadata to standard linker inputs [README.md:14-21]().

|               | x86  | x86_64 | MIPS |
| ------------- | ---- | ------ | ---- |
| COFF          | ✅ | ✅ | ❌ |
| ELF           | ✅ | ✅ | ✅ |
| OMF           | ✅ | ❌ | ❌ |

Sources: `README.md:14-21`

## High-Level Architecture

Object files generally consist of relocatable section bytes, a symbol table, and a relocation table [README.md:65-70](). During compilation, linkers resolve symbols and apply relocations, discarding these tables in the final executable [README.md:71-78](). The delinker reverses this by analyzing program references, synthesizing a per-program relocation table (`RelocationTable`), and packaging the output using specific exporter classes [README.md:65-78](), [src/main/java/ghidra/app/util/ProgramUtil.java:162-164]().

The primary export entry points are `ElfRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-108](), `CoffRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-95](), and `OmfRelocatableObjectExporter` [src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-84](). These classes coordinate with underlying binary file toolkit structures and architecture-specific builders to emit fully compliant object files.

```mermaid
graph TD
  UserSelection[""AddressSelection""] --> Analyzer[""RelocationTableSynthesizerAnalyzer""]
  Analyzer --> RelocTable[""RelocationTable""]
  RelocTable --> ElfExporter[""ElfRelocatableObjectExporter""]
  RelocTable --> CoffExporter[""CoffRelocatableObjectExporter""]
  RelocTable --> OmfExporter[""OmfRelocatableObjectExporter""]
  ElfExporter --> ElfOutput[""ElfFile""]
  CoffExporter --> CoffOutput[""CoffFile""]
  OmfExporter --> OmfOutput[""OmfFile""]
```
Sources: `README.md:65-79`, `src/main/java/ghidra/app/util/exporter/ElfRelocatableObjectExporter.java:94-108`, `src/main/java/ghidra/app/util/exporter/CoffRelocatableObjectExporter.java:85-95`, `src/main/java/ghidra/app/util/exporter/OmfRelocatableObjectExporter.java:79-84`

## Exporter and Relocation Pipeline

The export pipeline relies on helper utilities like `ProgramUtil` [src/main/java/ghidra/app/util/ProgramUtil.java:47-47]() and `SymbolPreference` [src/main/java/ghidra/app/util/SymbolPreference.java:22-24]() to resolve symbol name mangling (such as MSVC or Itanium ABI conventions) and patch bytes appropriately during object emission.

```mermaid
graph LR
  Program[""Program""] --> ProgramUtil[""ProgramUtil""]
  ProgramUtil --> SymPref[""SymbolPreference""]
  SymPref --> ElfBuilder[""ElfRelocationTableBuilder""]
  SymPref --> CoffBuilder[""CoffRelocationTableBuilder""]
  SymPref --> OmfBuilder[""OmfRelocationTableBuilder""]
```
Sources: `src/main/java/ghidra/app/util/ProgramUtil.java:47-47`, `src/main/java/ghidra/app/util/SymbolPreference.java:22-24`

## Child Pages

- **1.1 Getting Started & Build System**: Covers building the extension with Gradle, configuring `GHIDRA_INSTALL_DIR`, managing the `binary-file-toolkit` submodule, standalone dependencies, and setting up VS Code. For details, see [Getting Started & Build System](#1.1) [README.md:22-41]().
- **1.2 Delinking Workflow & Scripts**: Covers end-to-end usage (running the analyzer, selecting addresses, exporting object files) and headless automation scripts located in `ghidra_scripts/` (such as `DelinkProgram`, `MakeSelectionUninitialized`, `MipsDetectMissingHI16Relocations`). For details, see [Delinking Workflow & Scripts](#1.2) [README.md:42-64]().

Sources: `README.md:22-64`

---

