<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 3 Binary Loaders · fetched 2026-11-16 -->

# Binary Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/firmware/option_rom/DeviceList.java](src/main/java/firmware/option_rom/DeviceList.java)
- [src/main/java/firmware/option_rom/LegacyOptionROMLoader.java](src/main/java/firmware/option_rom/LegacyOptionROMLoader.java)
- [src/main/java/firmware/uefi_te/TELoader.java](src/main/java/firmware/uefi_te/TELoader.java)

</details>



## Purpose and Scope

The `ghidra-firmware-utils` extension provides specialized Ghidra `AbstractLibrarySupportLoader` implementations to ingest non-standard firmware binary formats [src/main/java/firmware/uefi_te/TELoader.java:25](), [src/main/java/option_rom/LegacyOptionROMLoader.java:23](). Standard Ghidra analysis pipelines often fail to recognize stripped UEFI binaries or legacy real-mode option ROMs without custom header parsing, machine type mapping, and memory block registration.

This parent page outlines the shared loading workflow across loaders and introduces the specific formats supported by the extension. For deep technical details, see the respective child pages:
- [Terse Executable (TE) Loader](#3.1)
- [Legacy x86 Option ROM Loader](#3.2)

```mermaid
graph TD
  BinaryLoaders["Binary Loaders Module"] --> TELoaderNode["TELoader (src/main/java/firmware/uefi_te/TELoader.java)"]
  BinaryLoaders --> LegacyLoaderNode["LegacyOptionROMLoader (src/main/java/option_rom/LegacyOptionROMLoader.java)"]
  TELoaderNode --> TEChild["Child Page: Terse Executable (TE) Loader (#3.1)"]
  LegacyLoaderNode --> OptionROMChild["Child Page: Legacy x86 Option ROM Loader (#3.2)"]
```
Sources: `src/main/java/firmware/uefi_te/TELoader.java:25-50`(), `src/main/java/option_rom/LegacyOptionROMLoader.java:23-40`()

---

## Shared Load Pipeline

All loaders in the extension inherit from Ghidra's `AbstractLibrarySupportLoader` and adhere to a common two-phase execution lifecycle:

1. **Load Spec Discovery (`findSupportedLoadSpecs`)**: The loader inspects the incoming `ByteProvider` via a `BinaryReader` [src/main/java/firmware/uefi_te/TELoader.java:52-54](), [src/main/java/option_rom/LegacyOptionROMLoader.java:41-43](). If signature validation succeeds, it returns a collection of `LoadSpec` objects matching specific language and compiler specs [src/main/java/firmware/uefi_te/TELoader.java:62-75](), [src/main/java/option_rom/LegacyOptionROMLoader.java:50-51]().
2. **Program Ingestion (`load`)**: Once a user selects a load spec, the `load` method instantiates a `FlatProgramAPI` wrapper to construct memory blocks, apply data type structures over headers, and establish entry point functions [src/main/java/firmware/uefi_te/TELoader.java:81-150](), [src/main/java/option_rom/LegacyOptionROMLoader.java:56-91]().

```mermaid
graph TD
  Provider["ByteProvider"] --> FindSpecs["TELoader.findSupportedLoadSpecs() / LegacyOptionROMLoader.findSupportedLoadSpecs()"]
  FindSpecs --> CheckValid["Validate Header Signature"]
  CheckValid --> SpecList["Return LoadSpec Collection"]
  SpecList --> ExecLoad["load() Method Execution"]
  ExecLoad --> CreateMem["Create MemoryBlock via FlatProgramAPI"]
  CreateMem --> ApplyData["Apply Structure Data Types"]
  ApplyData --> SetEntry["Define Entry Point Function"]
```
Sources: `src/main/java/firmware/uefi_te/TELoader.java:52-151](), `src/main/java/option_rom/LegacyOptionROMLoader.java:41-91`()

---

## 3.1 Terse Executable (TE) Loader

The Terse Executable (TE) loader handles simplified PE/COFF executables used throughout the UEFI Platform Initialization (PI) firmware stage [src/main/java/firmware/uefi_te/TELoader.java:43-46](). It maps header machine types (such as `IMAGE_FILE_MACHINE_I386`, `IMAGE_FILE_MACHINE_AMD64`, and `IMAGE_FILE_MACHINE_ARM64`) to their respective Ghidra language specifications [src/main/java/firmware/uefi_te/TELoader.java:62-75]().

For detailed information regarding header parsing, section header mapping, memory block attributes, and `_ModuleEntryPoint` creation, see [Terse Executable (TE) Loader](#3.1).

Sources: `src/main/java/firmware/uefi_te/TELoader.java:43-157`()

---

## 3.2 Legacy x86 Option ROM Loader

The legacy option ROM loader processes 16-bit real-mode x86 option ROM binaries [src/main/java/option_rom/LegacyOptionROMLoader.java:39-53](). It maps the raw ROM image into memory at offset `0`, parses the legacy header, PCIR data structure, and device ID lists (`DeviceList`), and establishes the initial execution entry point [src/main/java/option_rom/LegacyOptionROMLoader.java:56-91](), [src/main/java/option_rom/DeviceList.java:31-82]().

For detailed information regarding real-mode segmentation, ROM memory mapping, and structure markup, see [Legacy x86 Option ROM Loader](#3.2).

Sources: `src/main/java/firmware/uefi_te/TELoader.java:43-157`(), `src/main/java/option_rom/LegacyOptionROMLoader.java:39-97`(), `src/main/java/option_rom/DeviceList.java:31-82`()

---

