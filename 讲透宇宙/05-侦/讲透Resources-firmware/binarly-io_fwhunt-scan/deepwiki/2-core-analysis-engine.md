<!-- source: DeepWiki mcp.deepwiki.com · repo binarly-io/fwhunt-scan · page 2 Core Analysis Engine · fetched 2026-11-16 -->

# Core Analysis Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [fwhunt_scan/uefi_analyzer.py](fwhunt_scan/uefi_analyzer.py)
- [fwhunt_scan/uefi_extractor.py](fwhunt_scan/uefi_extractor.py)

</details>



The Core Analysis Engine is responsible for processing UEFI firmware binaries, parsing their internal structure, disassembling code via `rizin`, and extracting high-level semantic information such as Boot Services, Runtime Services, Protocols, NVRAM variables, and SMM handlers. The pipeline bridges raw firmware images or binary blobs into structured program representations used by the rule-scanning subsystem [fwhunt_scan/uefi_analyzer.py:58-107](), [fwhunt_scan/uefi_extractor.py:57-87]().

## Pipeline Architecture Overview

```mermaid
graph TD
    sub-image["Firmware Image / Blob"] --> extractor["UefiExtractor\nfwhunt_scan/uefi_extractor.py"]
    extractor -->|UefiBinary objects| analyzer["UefiAnalyzer\nfwhunt_scan/uefi_analyzer.py"]
    analyzer -->|Disassembly & Parsing| rizin["Rzin / rzpipe Engine"]
    analyzer -->|TE Headers| teParser["TerseExecutableParser\nfwhunt_scan/uefi_te.py"]
    analyzer -->|Service Tables| tables["Service Offset Tables\nfwhunt_scan/uefi_tables.py"]
    analyzer -->|SMM Analysis| smm["SMM / SMI Analysis\nfwhunt_scan/uefi_smm.py"]
```
Sources: [fwhunt_scan/uefi_analyzer.py:58-102](), [fwhunt_scan/uefi_extractor.py:57-87]()

## Data Flow and Code Entity Mapping

```mermaid
graph LR
    input["Firmware Binary"] -->|uefi_firmware.search_firmware_volumes| extractor[UefiExtractor]
    extractor -->|UefiBinary.content| analyzer[UefiAnalyzer]
    analyzer -->|rzpipe.open| rz[Rzin Engine]
    analyzer -->|TerseExecutableParser| te[uefi_te.py]
    analyzer -->|uefi_smm.py| smmi[SmiHandler Detection]
```
Sources: [fwhunt_scan/uefi_analyzer.py:61-106](), [fwhunt_scan/uefi_extractor.py:135-150]()

## 2.1. UefiAnalyzer

The `UefiAnalyzer` class (`fwhunt_scan/uefi_analyzer.py`) serves as the primary interface for binary analysis, utilizing `rzpipe` to interact with the `rizin` reverse engineering framework. It accepts either a filesystem path (`image_path`) or an in-memory byte `blob` (leveraging Python's `multiprocessing.shared_memory` on Linux). Through properties such as `info`, `strings`, `sections`, `functions`, and `insns`, it exposes binary characteristics and disassembly metadata [fwhunt_scan/uefi_analyzer.py:58-107]().

For a comprehensive deep dive into `rzpipe` integration, shared memory blobs, and analyzer properties, see [UefiAnalyzer](#2.1).

### 2.1.1. Services, Protocols and NVRAM Extraction
`UefiAnalyzer` reconstructs UEFI architectural constructs by analyzing ESIL (Evaluable Strings Intermediate Language) expressions and instruction streams. It recovers Boot Services (`g_bs`), Runtime Services (`g_rt`), PEI services, PPIs, protocols, protocol GUIDs, and NVRAM variables by inspecting service table offsets and cross-references [fwhunt_scan/uefi_analyzer.py:109-133]().

For details on service recovery mechanisms, see [UefiAnalyzer](#2.1).

### 2.1.2. SMM / SMI Handler Analysis
System Management Mode (SMM) and Software SMI (System Management Interrupt) handlers are analyzed via helper modules like `uefi_smm.py`. The engine detects System Management Save State (SMST) pointers, root software SMI handlers, and nested child SW SMI handlers to uncover potential SMM privilege escalation vectors [fwhunt_scan/uefi_analyzer.py:19-37]().

For details on SMM analysis routines, see [UefiAnalyzer](#2.1).

Sources: [fwhunt_scan/uefi_analyzer.py:19-133]()

## 2.2. UefiExtractor and Firmware Image Parsing

The `UefiExtractor` class (`fwhunt_scan/uefi_extractor.py`) parses UEFI firmware volumes using the `uefi_firmware` library. It searches for firmware volume headers (`_FVH`), parses volume components recursively, handles compressed sections, and extracts individual UEFI modules into `UefiBinary` objects based on target file GUIDs and type classifications (`.sec`, `.pei.core`, `.dxe`, `.smm`, etc.) [fwhunt_scan/uefi_extractor.py:8-168]().

For detailed coverage of firmware volume parsing, `UefiBinary` attributes, volume GUID mapping, and module extraction workflows, see [UefiExtractor and Firmware Image Parsing](#2.2).

Sources: [fwhunt_scan/uefi_extractor.py:8-168]()

## 2.3. Binary Formats, Tables and Utilities

UEFI modules frequently employ Terse Executable (`.te`) headers instead of standard PE/COFF. The engine implements a specialized TE parser (`TerseExecutableParser` in `uefi_te.py`) to handle section alignments and header translations. Additionally, `uefi_tables.py` and `uefi_types.py` supply service offset tables (e.g., `EFI_BOOT_SERVICES_64_BIT`, `OFFSET_TO_SERVICE`) and structured type definitions (`UefiProtocol`, `NvramVariable`, `SmiHandler`), while `uefi_utils.py` provides shared utility helpers [fwhunt_scan/uefi_analyzer.py:21-38](), [fwhunt_scan/uefi_te.py]().

For full specifications on TE parsing, service offset mappings, and utility functions, see [Binary Formats, Tables and Utilities](#2.3).

Sources: [fwhunt_scan/uefi_analyzer.py:21-38](), [fwhunt_scan/uefi_te.py]()

---
Sources: [fwhunt_scan/uefi_analyzer.py:1-133](), [fwhunt_scan/uefi_extractor.py:1-168]()

---

