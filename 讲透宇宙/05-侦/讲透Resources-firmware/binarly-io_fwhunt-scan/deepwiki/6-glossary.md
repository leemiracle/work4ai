<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_extractor.py](fwhunt_scan/uefi_extractor.py)
- [fwhunt_scan/uefi_scanner.py](fwhunt_scan/uefi_scanner.py)

</details>



This page defines UEFI architectural terminology and project-specific concepts used throughout the `fwhunt-scan` codebase. Each entry details the theoretical definition, its role in firmware analysis or rule matching, and citations to the corresponding implementation files and classes.

---

## 1. UEFI Architecture and Firmware Terms

### Boot Services and Runtime Services
* **Boot Services (`g_bs`)**: UEFI system services available to drivers and applications only during the boot phase (prior to `ExitBootServices()`). These include memory allocation, protocol handling, and event management. In `fwhunt-scan`, boot services offsets and function tables are defined in `EFI_BOOT_SERVICES_64_BIT` and analyzed via `UefiAnalyzer`.
* **Runtime Services (`g_rt`)**: UEFI system services that remain accessible to the operating system after boot, such as variable access (`SetVariable`, `GetVariable`) and time management, defined in `EFI_RUNTIME_SERVICES_64_BIT`.

Sources: `[fwhunt_scan/uefi_tables.py:23-25]()`, `[fwhunt_scan/uefi_analyzer.py:109-123]()`

### DXE (Driver Execution Environment)
The central phase of UEFI boot where platform drivers, peripheral drivers, and security modules execute. DXE drivers discover hardware, install protocols, and build up the UEFI environment. In `fwhunt-scan`, DXE binaries are identified and extracted using `UefiExtractor` under specific file type classifications (`.dxe`, `.dxe.core`).

Sources: `[fwhunt_scan/uefi_extractor.py:12-14](), [fwhunt_scan/uefi_extractor.py:58-71]()`

### Firmware Volume (FV)
A contiguous region of flash memory structured according to the PI (Platform Initialization) specification. Firmware Volumes contain files, sections, and compressed blocks. The extractor locates FVs by searching for the `_FVH` signature and utilizing `uefi_firmware`.

Sources: `[fwhunt_scan/uefi_extractor.py:79-81](), [fwhunt_scan/uefi_extractor.py:136-141]()`

### GUID (Globally Unique Identifier)
A 128-bit integer used to uniquely identify UEFI protocols, PPIs, firmware files, and sections. In the codebase, GUIDs are parsed from byte streams into `UefiGuid`, `UefiProtocolGuid`, or string representations via `GUID_FROM_BYTES`.

Sources: `[fwhunt_scan/uefi_protocols.py:20](), [fwhunt_scan/uefi_types.py:33-35]()`

### NVRAM Variable
Non-volatile storage variables managed through runtime services (`GetVariable`, `SetVariable`). FwHunt rules can target specific NVRAM variables by name and GUID. They are represented in code via the `NvramVariable` class and parsed in rule variants.

Sources: `[fwhunt_scan/uefi_types.py:31](), [fwhunt_scan/uefi_scanner.py:152-176]()`

### PEI (Pre-EFI Initialization) and PPI
* **PEI**: The early boot phase responsible for initializing memory and preparing the CPU for DXE. PEI modules are called PEIMs (`.peim`).
* **PPI (Pei Program Interface)**: The PEI equivalent of a DXE protocol. PPIs are structures identified by GUIDs that allow PEIMs to communicate. PEI services and PPI lists are cached and parsed within `UefiAnalyzer`.

Sources: `[fwhunt_scan/uefi_extractor.py:64](), [fwhunt_scan/uefi_analyzer.py:112-113]()`

### SMM (System Management Mode), SMI, and SMST
* **SMM**: A highly privileged, isolated processor mode used for system-wide functions like power management and hardware control. SMM modules (`.smm`) contain SMI handlers.
* **SMI (System Management Interrupt)**: An interrupt that forces the CPU into SMM. Software SMIs (SwSmi) allow OS/firmware interaction with SMM handlers.
* **SMST (System Management System Table)**: The SMM counterpart to the UEFI System Table, providing boot/runtime services specific to SMM environment.
* **Analysis**: SMM handlers (`SmiHandler`, `ChildSwSmiHandler`) and SMST references are detected and unpacked in `uefi_smm.py`.

Sources: `[fwhunt_scan/uefi_smm.py]()`, `[fwhunt_scan/uefi_analyzer.py:19-132]()`

### TE (Terse Executable)
A stripped-down PE/COFF image format commonly used in UEFI PEI and DXE modules to reduce overhead by omitting standard PE headers. The `TerseExecutableParser` class parses TE headers, sections, and base addresses.

Sources: `[fwhunt_scan/uefi_te.py]()`, `[fwhunt_scan/uefi_analyzer.py:28-85]()`

---

Diagram: UEFI Conceptual Bridge to Code Entities
```mermaid
graph TD
    FV["FirmwareVolume"] -->|parsed_by| UE["UefiExtractor"]
    UE -->|extracts| UB["UefiBinary"]
    UB -->|type_.smm| SMM["SMM Module"]
    UB -->|type_.dxe| DXE["DXE Module"]
    UB -->|type_.peim| PEI["PEI Module"]
    SMM -->|analyzed_by| US["uefi_smm.py"]
    US -->|detects| SMST["SmstList / SmiHandler"]
    DXE -->|analyzed_by| UA["UefiAnalyzer"]
    UA -->|extracts| BS["EFI_BOOT_SERVICES_64_BIT"]
    UA -->|extracts| RT["EFI_RUNTIME_SERVICES_64_BIT"]
    PEI -->|extracts| PPI["_ppi_list"]
```
Sources: `[fwhunt_scan/uefi_extractor.py:57-168]()`, `[fwhunt_scan/uefi_analyzer.py:58-133]()`, `[fwhunt_scan/uefi_smm.py]()`

---

## 2. Analysis and Disassembly Engine Terms

### rizin and rzpipe
* **rizin**: An open-source reverse engineering framework and command-line tool used as the underlying disassembly and analysis engine. `fwhunt-scan` requires rizin `v0.6.2`.
* **rzpipe**: Python bindings that communicate with rizin via pipes or shared memory (`shm://`), used in `UefiAnalyzer` to execute commands (`aaaa`, `pdbj`, `izzj`) and query analysis results.

Sources: `[fwhunt_scan/uefi_analyzer.py:17-119]()`, `[README.md:15]()`

### ESIL (Evaluable Strings Intermediate Language)
A register-transfer language used by rizin to describe instruction semantics. `fwhunt-scan` parses ESIL expressions in `_pei_service_args_num` to trace stack pointer modifications and extract argument counts for PEI service invocations.

Sources: `[fwhunt_scan/uefi_analyzer.py:175-186]()`, `[fwhunt_scan/uefi_utils.py]()`

---

Diagram: Disassembly Engine Integration Bridge
```mermaid
graph TD
    Blob["BinaryBlob / FilePath"] -->|passed_to| UA["UefiAnalyzer"]
    UA -->|opens_via| RP["rzpipe.open"]
    RP -->|communicates_with| RZ["rizin Engine"]
    RZ -->|runs_analysis| AAAA["aaaa command"]
    RZ -->|returns_disassembly| PDBJ["pdbj json parser"]
    PDBJ -->|evaluates| ESIL["esil expressions"]
    ESIL -->|computes_args| PEI["_pei_service_args_num"]
```
Sources: `[fwhunt_scan/uefi_analyzer.py:61-102](), [fwhunt_scan/uefi_analyzer.py:163-186]()`

---

## 3. FwHunt Rule Model Terms

### FwHunt Rule (`UefiRule`)
A structured YAML document defining metadata, targets, volume GUIDs, and detection criteria (variants) for vulnerable UEFI modules.

Sources: `[fwhunt_scan/uefi_scanner.py]()`

### Variant (`UefiRuleVariant`)
An alternative detection path or sub-rule within a `UefiRule`. Each variant encapsulates distinct match collections for strings, wide strings, hex strings, NVRAM variables, protocols, and code patterns.

Sources: `[fwhunt_scan/uefi_scanner.py:45-185]()`

### Code Pattern (`CodePattern`)
A rule element representing specific assembly instruction patterns or byte sequences to be matched within binary code, optionally constrained to a specific function or section (`place`).

Sources: `[fwhunt_scan/uefi_scanner.py:26-43]()`

### Universal Rule
A rule that does not specify target volume GUIDs or module types, or leaves code pattern execution places unspecified (`unspecified = True`), causing the scanner to evaluate the rule across all modules or the entire binary.

Sources: `[fwhunt_scan/uefi_scanner.py:33]()`

---

Diagram: Rule Model Bridge to Code Entities
```mermaid
graph TD
    YAML["FwHunt YAML Rule"] -->|instantiates| UR["UefiRule"]
    UR -->|contains| URV["UefiRuleVariant"]
    URV -->|defines| CP["CodePattern"]
    CP -->|checks| Unspecified["unspecified: bool"]
    URV -->|defines| NV["NvramVariable"]
    URV -->|defines| ST["strings / wide_strings"]
    URV -->|defines| PR["protocols"]
    URV -->|evaluated_by| US["UefiScanner"]
```
Sources: `[fwhunt_scan/uefi_scanner.py:26-185]()`

---
Sources: `[README.md]()`, `[fwhunt_scan/uefi_analyzer.py]()`, `[fwhunt_scan/uefi_scanner.py](), [fwhunt_scan/uefi_extractor.py]()`, `[fwhunt_scan/uefi_smm.py](), [fwhunt_scan/uefi_te.py]()`, `[fwhunt_scan/uefi_tables.py](), [fwhunt_scan/uefi_types.py]()`