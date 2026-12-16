<!-- source: DeepWiki mcp.deepwiki.com · repo al3xtjames/ghidra-firmware-utils · page 5 UEFI Analysis Helpers and Data · fetched 2026-11-16 -->

# UEFI Analysis Helpers and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/README.txt](data/README.txt)
- [data/guids.csv](data/guids.csv)
- [ghidra_scripts/README.txt](ghidra_scripts/README.txt)
- [ghidra_scripts/UEFIHelper.java](ghidra_scripts/UEFIHelper.java)

</details>



## Purpose and Scope

This page provides an overview of the post-load analysis support infrastructure included in `ghidra-firmware-utils`. Once a UEFI or firmware binary is loaded into Ghidra, specialized automation scripts, global GUID mapping registries, and pre-compiled data type libraries are required to restore high-level semantics such as protocol interfaces, EFI service pointers, and standard entry point signatures. 

The analysis framework consists of three primary components:
1. The **`UEFIHelper`** script (`ghidra_scripts/UEFIHelper.java`), which performs automated post-load setup, signature fixing, and decompiler-based variable propagation.
2. The **GUID database** (`data/guids.csv`), which maps raw UUID byte sequences to recognizable EDK2 protocol, PPI, and file GUID names.
3. Architecture-specific **UEFI Data Type Libraries (`.gdt`)**, which supply EDK2 header definitions for structures like `EFI_BOOT_SERVICES`, `EFI_SYSTEM_TABLE`, and protocol interfaces.

For deeper technical details, refer to the child pages linked below.

Sources: `ghidra_scripts/UEFIHelper.java:48-51` (), `data/guids.csv:1-2` ()

---

## 5.1 UEFIHelper Script

The `UEFIHelper` script (`ghidra_scripts/UEFIHelper.java`) automates the tedious post-processing steps typically required when analyzing Ghidra programs imported from UEFI firmware volumes or Terse Executable (TE) images. It inspects the current program context, loads appropriate architecture-specific data type archives (`.gdt`), updates entry point signatures (such as `_ModuleEntryPoint`), and applies semantic markup via decompiler syntax trees [ghidra_scripts/UEFIHelper.java:51-177]().

Key capabilities implemented in `UEFIHelper` include:
- **Environment Detection & Archive Loading:** Locates and opens data type libraries from the plugin's data directory using Ghidra's `DataTypeManagerService` [ghidra_scripts/UEFIHelper.java:59-84]().
- **Function Signature Restoration:** Replaces generic or raw function definitions with proper parameter and return type specifications [ghidra_scripts/UEFIHelper.java:87-110]().
- **Global Variable Propagation:** Inspects decompiler token groups (`ClangTokenGroup`) to propagate data types from assignment sources to global destinations (`HighGlobal`) [ghidra_scripts/UEFIHelper.java:155-177]().

For details, see [UEFIHelper Script](#5.1).

Sources: `ghidra_scripts/UEFIHelper.java:51-177` ()

---

## 5.2 GUID Database and UUID Utilities

Firmware components rely heavily on Globally Unique Identifiers (GUIDs) to locate protocols, PPIs, event groups, and configuration tables. The extension maintains a comprehensive comma-separated value registry in `data/guids.csv` that correlates 128-bit UUID strings with symbolic names like `ZeroGuid` [data/guids.csv:1-1](), `EfiTcp4ServiceBindingProtocolGuid` [data/guids.csv:20-20](), and platform-specific drivers [data/guids.csv:2-128]().

This database is queried programmatically by binary parsers and helper utilities to automatically label GUID constants encountered in raw binary blobs, NVRAM stores, and driver headers, significantly reducing the cognitive load during reverse engineering.

For details, see [GUID Database and UUID Utilities](#5.2).

Sources: `data/guids.csv:1-128` ()

---

## 5.3 UEFI Data Type Libraries (.gdt)

Standard Ghidra installations lack the specialized UEFI/EDK2 data structures (such as EFI status codes, protocol GUID tables, EFI boot/runtime service tables, and PE/TE headers) needed to accurately decompile UEFI modules. The extension addresses this by packaging pre-compiled per-architecture data type archives (`uefi_*.gdt`).

These libraries are compiled using automated scripting (`data/gen_prf.sh`) that processes upstream EDK2 `MdePkg` headers via Ghidra's Parse C Source feature. The resulting archives are loaded dynamically by `UEFIHelper` to instantly type-cast global pointers and function arguments.

For details, see [UEFI Data Type Libraries (.gdt)](#5.3).

Sources: `ghidra_scripts/UEFIHelper.java:52-84` ()

---

## Analysis Subsystem Integration Architecture

The following diagram illustrates how the post-load analysis components interact within the Ghidra environment to transform raw imported firmware binaries into analyzed programs with restored type information.

```mermaid
graph TD
    UserScript["UEFIHelper.java"] --> LoadService["DataTypeManagerService"]
    LoadService --> GDTArchives["uefi_*.gdt"]
    UserScript --> GUIDStore["guids.csv"]
    UserScript --> Decompiler["AutoAnalysisManager / Decompiler"]
    Decompiler --> TokenGroups["ClangTokenGroup"]
    TokenGroups --> GlobalProp["propagateGlobalVariables"]
    GlobalProp --> ProgramDatabase["Ghidra Program Listing"]
    GDTArchives --> ProgramDatabase
    GUIDStore --> ProgramDatabase
```

Sources: `ghidra_scripts/UEFIHelper.java:51-177` (), `data/guids.csv:1-128` ()

---

