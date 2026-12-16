<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [Module.manifest](Module.manifest)
- [README.md](README.md)
- [extension.properties](extension.properties)

</details>



## Purpose and Scope

`ghidra-firmware-utils` is a specialized Ghidra extension designed to facilitate PC firmware reverse engineering [README.md:1-4](). Firmware analysis often involves navigating complex container formats, proprietary filesystem structures, compressed binary payloads, and hardware-specific boot stages (such as Intel Flash Descriptors, coreboot, and UEFI firmware volumes). This extension integrates parsers, binary loaders, native decompression utilities, and automated analysis scripts directly into Ghidra's workflow [README.md:7-31](). 

The extension requires Ghidra 12.0 or newer and JDK 21 or newer [README.md:33](). For details on installation, environment configuration, and GUI workflows, see [Installation and Usage](#1.1). For details on the repository's directory layout and how Ghidra discovers modules, loaders, and filesystem factories, see [Module Layout and Ghidra Integration Points](#1.2).

Sources: [README.md:1-33]()

## High-Level Architecture

The extension is organized into several distinct subsystems that hook into Ghidra's loader, filesystem (`GFileSystem`), and script manager frameworks [README.md:7-31](). 

Diagram: Architecture Component Mapping

```mermaid
graph TD
    subgraph "Extension Subsystems"
        A[""Container File Systems"" --> B[""IntelFlashFileSystem (firmware.ifd)""]
        A --> C[""CBFSFileSystem (firmware.cbfs)""]
        A --> D[""UEFIFirmwareVolumeFileSystem (firmware.uefi_fv)""]
        A --> E[""FlashMapFileSystem (firmware.fmap)""]
        A --> F[""OptionROMFileSystem (firmware.optionrom)""]
        
        G[""Binary Loaders"" --> H[""TELoader (loaders.te)""]
        G --> I[""LegacyOptionROMLoader (loaders.optionrom)""]
        
        J[""Decompression Subsystem"" --> K[""EFIDecompressor / TianoDecompressor""]
        J --> L[""libefidecompress.so / .dll (efidecompress)""]
        
        M[""Analysis & Data"" --> N[""UEFIHelper.java (ghidra_scripts)""]
        M --> O[""guids.csv & .gdt Type Libraries (data)""]
    end
```

Sources: [README.md:7-31]()

### Core Subsystems

- **Firmware Container File Systems**: Implements `GFileSystem` providers to expose nested firmware volumes, flash maps, and files from container formats such as Intel Flash Descriptors (IFD), Flash Maps (FMAP), coreboot filesystems (CBFS), UEFI Firmware Volumes (FV/FFS), and PCI Option ROMs [README.md:15-21]().
- **Binary Loaders**: Implements Ghidra `AbstractLibrarySupportLoader` classes to parse and load specialized binary formats, including Terse Executable (TE) binaries and legacy x86 option ROMs [README.md:8-25]().
- **Decompression Subsystem**: Provides Java wrappers around a native C shared library (`efidecompress`) implementing UEFI/Tiano compression and decompression routines required for compressed FFS sections and CBFS files [README.md:11-19]().
- **UEFI Analysis Helpers and Data**: Supplies automated post-load helper scripts (`UEFIHelper.java`), a comprehensive GUID database (`guids.csv`), and pre-generated EDK2 data type libraries (`.gdt`) to restore type definitions, global pointers, and entry points [README.md:26-30]().

Sources: [README.md:7-31](), [extension.properties:1-5]()

## Child Pages and Documentation Structure

Detailed documentation for specific modules and subsystems is organized into the following child pages:

- [Installation and Usage](#1.1) — Instructions for building, installing, and utilizing loaders, filesystems, and scripts through the Ghidra user interface [README.md:32-102]().
- [Module Layout and Ghidra Integration Points](#1.2) — Structural breakdown of the source tree, integration descriptors, and Ghidra discovery mechanisms.
- Firmware Container File Systems [README.md:15-21]() — In-depth architectural coverage of IFD [README.md:119](), CBFS [README.md:18](), FMAP [README.md:16](), UEFI FV/FFS [README.md:20](), and PCI Option ROMs [README.md:8]().
- Binary Loaders [README.md:8-25]() — Technical documentation for TE loaders [README.md:23]() and legacy x86 Option ROM loaders [README.md:8]().
- Decompression Subsystem [README.md:11-19]() — Implementation details of the native JNI library and Java decompressor bindings.
- UEFI Analysis Helpers and Data [README.md:26-30]() — Walkthrough of `UEFIHelper.java` [README.md:94](), GUID lookup utilities [README.md:122](), and EDK2 data type library generation [README.md:124]().
- Build and CI [README.md:35-62]() — Gradle build configurations [README.md:35](), native library staging, and GitHub Actions CI pipelines.
- Glossary — Definitions of domain-specific firmware and Ghidra terms.

Sources: [README.md:8-130]()

---

