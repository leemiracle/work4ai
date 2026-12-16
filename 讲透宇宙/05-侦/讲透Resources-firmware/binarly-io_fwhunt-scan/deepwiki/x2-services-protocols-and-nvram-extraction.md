<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · extra page Services, Protocols and NVRAM Extraction · fetched 2026-11-16 -->

# Services, Protocols and NVRAM Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_protocols.py](fwhunt_scan/uefi_protocols.py)
- [fwhunt_scan/uefi_tables.py](fwhunt_scan/uefi_tables.py)
- [fwhunt_scan/uefi_types.py](fwhunt_scan/uefi_types.py)

</details>



## Purpose and Scope
This page details the implementation of service, protocol, PPI, and NVRAM variable extraction within the firmware analysis subsystem of `fwhunt-scan`. The extraction pipeline relies on disassembler interactions via `rzpipe` in `[fwhunt_scan/uefi_analyzer.py]()`, predefined UEFI specification tables in `[fwhunt_scan/uefi_tables.py]()`, known GUID definitions in `[fwhunt_scan/uefi_protocols.py]`, and structured data types defined in `[fwhunt_scan/uefi_types.py]()`. 

---

## Extraction Pipeline Architecture

The following diagram bridges the high-level firmware components (Natural Language Space) to the concrete classes, tables, and analysis routines (Code Entity Space) responsible for recovering UEFI system state.

```mermaid
graph TD
    subgraph Natural_Language_Space
        BS["Boot/Runtime Services"]
        PEI["PEI Services & PPIs"]
        PROT["Protocols & GUIDs"]
        NVRAM["NVRAM Variables"]
    end

    subgraph Code_Entity_Space
        TA["UefiAnalyzer (uefi_analyzer.py)"]
        UTables["EFI_BOOT_SERVICES_64_BIT / EFI_PEI_SERVICES_32_BIT (uefi_tables.py)"]
        UProt["PROTOCOLS_GUIDS (uefi_protocols.py)"]
        UTypes["UefiService / UefiProtocol / NvramVariable (uefi_types.py)"]
    end

    BS --> TA
    PEI --> TA
    PROT --> TA
    NVRAM --> TA

    TA --> UTables
    TA --> UProt
    TA --> UTypes

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

**Sources:** `[fwhunt_scan/uefi_analyzer.py:1-205]()`, `[fwhunt_scan/uefi_tables.py:1-151]()`, `[fwhunt_scan/uefi_protocols.py:1-20]()`, `[fwhunt_scan/uefi_types.py:1-174]()`

---

## Boot and Runtime Services Recovery (`g_bs`, `g_rt`)

UEFI drivers interact with the firmware environment through Global Boot Services (`g_bs`) and Runtime Services (`g_rt`) pointer tables. `UefiAnalyzer` identifies references to these services by analyzing disassembled instructions and matching offsets against standardized UEFI table layouts.

- **Tables:** `[fwhunt_scan/uefi_tables.py:5-67]()` defines `EFI_BOOT_SERVICES_64_BIT` and `EFI_RUNTIME_SERVICES_64_BIT` which map service table byte offsets to their respective function names (e.g., `AllocatePool`, `GetVariable`).
- **Service Mapping:** `[fwhunt_scan/uefi_tables.py:110-128]()` defines `BS_PROTOCOLS_INFO_64_BIT` and `OFFSET_TO_SERVICE`, associating specific register usage and offsets with high-level service invocations.
- **Cache Properties:** `UefiAnalyzer` manages private caches such as `self._g_bs`, `self._g_rt`, `self._bs_list_g_bs`, and `self._rt_list` inside `[fwhunt_scan/uefi_analyzer.py:109-123]()` to avoid redundant disassembler queries.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:109-123]`, `[fwhunt_scan/uefi_tables.py:5-67]`, `[fwhunt_scan/uefi_tables.py:110-128]()`

---

## PEI Services and PPI Extraction

During the Pre-EFI Initialization (PEI) phase, modules use PEI Services tables and PPIs (PEIM-to-PEIM Interfaces) instead of Boot Services.

- **PEI Service Tables:** `[fwhunt_scan/uefi_tables.py:130-151]()` provides `EFI_PEI_SERVICES_32_BIT`, mapping 32-bit offsets to PEI services such as `InstallPpi`, `LocatePpi`, `GetHobList`, and `CreateHob`, along with expected argument counts (`arg_num`).
- **Argument Resolution via ESIL:** `UefiAnalyzer._pei_service_args_num()` in `[fwhunt_scan/uefi_analyzer.py:159-187]()` inspects rizin ESIL (Evaluable Strings Intermediate Language) representations of basic blocks to deduce the number of arguments pushed to the stack or placed in registers during PEI service calls.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:159-187]()`, `[fwhunt_scan/uefi_tables.py:130-151]()`

---

## Protocols and Protocol GUID Recovery

Protocols are identified by matching binary sequences of UEFI Globally Unique Identifiers (GUIDs) against a comprehensive internal dictionary of known interface GUIDs.

```mermaid
graph TD
    A["Firmware Binary / Blob"] --> B["UefiAnalyzer initialization (uefi_analyzer.py)"]
    B --> C["Scan memory/sections for GUID byte patterns"]
    C --> D["Match against PROTOCOLS_GUIDS (uefi_protocols.py)"]
    D --> E["Construct UefiProtocol / UefiProtocolGuid (uefi_types.py)"]
    E --> F["Return protocol list & metadata"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

- **GUID Database:** `[fwhunt_scan/uefi_protocols.py:13-150]()` defines `PROTOCOLS_GUIDS` using `UefiGuid` wrappers with names like `ACOUSTIC_SETUP_PROTOCOL_GUID`, `AMI_BOARD_INFO_PROTOCOL_GUID`, etc.
- **Type Definitions:** `[fwhunt_scan/uefi_types.py:47-106]()` defines base class `UefiGuid`, `UefiProtocol`, and `UefiProtocolGuid`, handling byte-swapped GUID representations (`uuid.UUID.bytes_le`) required for binary searching.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:113-115]()`, `[fwhunt_scan/uefi_protocols.py:13-150]()`, `[fwhunt_scan/uefi_types.py:47-106]()`

---

## NVRAM Variables Extraction

Non-Volatile RAM (NVRAM) variables are recovered by tracking runtime service calls associated with variable storage operations (such as `GetVariable` or `SetVariable`).

- **Data Model:** `[fwhunt_scan/uefi_types.py:108-129]()` defines the `NvramVariable` class, holding the variable `name`, associated `guid`, and the invoking `service` (`UefiService` instance containing service name and address).
- **Cache Storage:** `UefiAnalyzer` caches recovered NVRAM variables in `self._nvram_vars` (`[fwhunt_scan/uefi_analyzer.py:116]()`), which can be queried programmatically during deep static analysis.

**Sources:** `[fwhunt_scan/uefi_analyzer.py:116]()`, `[fwhunt_scan/uefi_types.py:108-129]()`

---

