<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 3 Firmware Analysis Process · fetched 2026-11-16 -->

# Firmware Analysis Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker-compose.yml](docker-compose.yml)
- [helpers/helpers_emba_defaults.sh](helpers/helpers_emba_defaults.sh)
- [helpers/helpers_emba_dependency_check.sh](helpers/helpers_emba_dependency_check.sh)
- [installer.sh](installer.sh)
- [installer/I05_emba_docker_image_dl.sh](installer/I05_emba_docker_image_dl.sh)
- [installer/helpers.sh](installer/helpers.sh)
- [modules/P02_firmware_bin_file_check.sh](modules/P02_firmware_bin_file_check.sh)
- [modules/P40_DJI_extractor.sh](modules/P40_DJI_extractor.sh)
- [modules/P50_binwalk_extractor.sh](modules/P50_binwalk_extractor.sh)
- [modules/P55_unblob_extractor.sh](modules/P55_unblob_extractor.sh)
- [modules/P60_deep_extractor.sh](modules/P60_deep_extractor.sh)
- [modules/P99_prepare_analyzer.sh](modules/P99_prepare_analyzer.sh)

</details>



The Firmware Analysis Process in EMBA (Embedded Linux Analyzer) describes the end-to-end workflow for analyzing embedded Linux firmware images. This document provides an overview of how EMBA systematically processes firmware - from initial identification and preparation through analysis and reporting. For details on specific stages, see [Firmware Preparation and Extraction](#3.1), [Static Analysis](#3.2), and [Dynamic Analysis through Emulation](#3.3).

## Analysis Workflow Overview

EMBA's firmware analysis process follows a structured pipeline approach, dividing the analysis into distinct phases handled by specialized module types (P, S, L, F, Q). Each phase builds upon the results of the previous phase to comprehensively analyze the firmware.

```mermaid
flowchart TD
    subgraph "1. Input & Preparation"
        fw["Firmware Image Input"] --> p02["P02_firmware_bin_file_check"]
        p02 --> extraction["Firmware Extraction\n(P20/P50/P55/P60)"]
        extraction --> p99["P99_prepare_analyzer"]
    end
    
    subgraph "2. Static Analysis"
        p99 --> static_modules["Static Analysis Modules\n(S-modules)"]
        static_modules --> version["Version Checks\n(S09)"]
        static_modules --> weak["Weak Functions\n(S13/S14)"]
        static_modules --> scripts["Script Analysis\n(S20-S23)"]
        static_modules --> yara["YARA Pattern Checking\n(S110)"]
        static_modules --> qemu["User-Mode Emulation\n(S115/S116)"]
    end
    
    subgraph "3. Emulation"
        p99 -.-> sys_emu["System Emulation\n(L10)"]
        sys_emu --> nmap["Network Scanning\n(L15)"]
        nmap --> web["Web Analysis\n(L25)"]
        nmap --> msf["Metasploit Checks\n(L35)"]
    end
    
    subgraph "4. Results & Reporting"
        static_modules --> cve["CVE Detection\n(F17)"]
        sys_emu --> cve
        cve --> vuln_agg["Vulnerability Aggregator\n(F20)"]
        version --> sbom["SBOM Generator\n(F15)"]
        vuln_agg --> base_agg["Base Aggregator\n(F50)"]
        sbom --> base_agg
        base_agg --> reports["HTML Reports"]
    end
```
Sources: [modules/P02_firmware_bin_file_check.sh:21-60](), [modules/P99_prepare_analyzer.sh:27-112](), [helpers/helpers_emba_defaults.sh:19-156]()

## Initial Firmware Identification

The analysis process begins with identifying the firmware type, which determines the appropriate extraction and analysis methods.

### Firmware Binary Analysis
The `P02_firmware_bin_file_check` module performs an initial analysis of the firmware binary to determine its type, structure, and potential extraction requirements. It calculates checksums (SHA512, SHA1, MD5) [modules/P02_firmware_bin_file_check.sh:73-78]() and measures entropy [modules/P02_firmware_bin_file_check.sh:81-83]().

```mermaid
flowchart LR
    input["Firmware Input"] --> p02["P02_firmware_bin_file_check"]
    p02 --> check_file["Basic File Analysis\n(file command, checksums)"]
    p02 --> entropy["Entropy Analysis"]
    
    check_file --> detect["fw_bin_detector()"]
    detect --> type_specific["Type-Specific Variables"]
    
    subgraph "Detected Firmware Types"
        uboot["U-Boot Image"]
        ubi["UBI Filesystem"]
        uefi["UEFI/BIOS Firmware"]
        dji["DJI Drone Firmware"]
        encrypted["Encrypted Firmware\n(D-Link, Buffalo, QNAP)"]
    end
    
    type_specific --> uboot
    type_specific --> ubi
    type_specific --> uefi
    type_specific --> dji
    type_specific --> encrypted
```
Sources: [modules/P02_firmware_bin_file_check.sh:160-250](), [modules/P02_firmware_bin_file_check.sh:113-142]()

## Firmware Preparation Phase

After identification, EMBA prepares the firmware for analysis through multi-stage extraction and environment setup.

### Extraction Pipeline
EMBA utilizes multiple extraction engines. The primary choice is between `unblob` (default) and `binwalk` [helpers/helpers_defaults.sh:36-38](). 
- **Deep Extraction**: The `P60_deep_extractor` module performs recursive extraction rounds (up to 4 by default) to uncover nested filesystems [modules/P60_deep_extractor.sh:138-170]().
- **Specialized Extractors**: Modules like `P40_DJI_extractor` handle specific vendor formats like DJI drone firmware [modules/P40_DJI_extractor.sh:21-77]().
- **Unblob**: The `P55_unblob_extractor` acts as a modern extraction engine for binary blobs [modules/P55_unblob_extractor.sh:24-165]().

### Analysis Preparation (P99)
The `P99_prepare_analyzer` is the final step in the preparation phase. It ensures all preliminary tasks are completed and global analysis variables are set.
- **Architecture Detection**: Invokes `architecture_check` to identify CPU architecture (ARM, MIPS, x86) [modules/P99_prepare_analyzer.sh:73-75]().
- **Root Directory Detection**: Uses `detect_root_dir_helper` to locate the primary filesystem root [modules/P99_prepare_analyzer.sh:82-84]().
- **Path Setup**: Configures `/etc` paths and verifies if the system is a Linux distribution or RTOS [modules/P99_prepare_analyzer.sh:38-50]().

Sources: [modules/P99_prepare_analyzer.sh:27-112](), [modules/P60_deep_extractor.sh:22-104](), [modules/P55_unblob_extractor.sh:24-165]()

## Static Analysis Phase

Once extracted, EMBA runs static analysis (S-modules) to identify vulnerabilities without execution.

```mermaid
flowchart TD
    subgraph "Static Analysis System"
        input["Prepared Firmware"] --> static["S-modules"]
        
        static --> s09["S09: Version Check"]
        static --> s13["S13: Weak Function Check"]
        static --> s20["S20-S23: Script Analysis"]
        static --> s110["S110: YARA Pattern Check"]
        static --> s115["S115: User-Mode Emulation"]
    end
```
Sources: [modules/S110_yara_check.sh:21-85](), [helpers/helpers_emba_defaults.sh:86-93]()

For detailed static analysis workflows, see [Static Analysis](#3.2).

## Dynamic Analysis Phase

Dynamic analysis is triggered via the `-Q` (Full System Emulation) or `-E` (User-mode Emulation) flags [helpers/helpers_emba_defaults.sh:77-78](). 
- **Full System Emulation**: Orchestrated by `L10`, using QEMU to boot the firmware and perform network-based security testing [helpers/helpers_emba_defaults.sh:82-85]().
- **User-Mode Emulation**: `S115` emulates individual binaries to identify version strings and basic behavior [helpers/helpers_emba_defaults.sh:78]().

For detailed emulation workflows, see [Dynamic Analysis through Emulation](#3.3).

## Key Analysis Variables

Throughout the analysis process, EMBA tracks state using global variables defined in `helpers_emba_defaults.sh`.

| Variable | Purpose | Set By |
|----------|---------|--------|
| `RTOS` | Flag for non-Linux OS (1 = RTOS, 0 = Linux) | `P99_prepare_analyzer` [modules/P99_prepare_analyzer.sh:107]() |
| `ARCH` | CPU Architecture (e.g., mips, arm) | `architecture_check` [modules/P99_prepare_analyzer.sh:73]() |
| `FIRMWARE_PATH` | Path to the current firmware working directory | `P99_prepare_analyzer` [modules/P99_prepare_analyzer.sh:45]() |
| `UEFI_VERIFIED` | Confirmed UEFI/BIOS firmware | `P02_firmware_bin_file_check` [modules/P02_firmware_bin_file_check.sh:138]() |
| `LINUX_PATH_COUNTER` | Metric to identify Linux filesystems | `linux_basic_identification` [modules/P50_binwalk_extractor.sh:116-132]() |

Sources: [helpers/helpers_emba_defaults.sh:19-156](), [modules/P99_prepare_analyzer.sh:38-50]()

## Reporting and Aggregation

The final phase involves aggregating findings from all modules into structured reports.
- **Vulnerability Aggregation**: Handled by `F20` and `F50` (Base Aggregator).
- **SBOM**: Generated by `F15` in CycloneDX format based on identified packages and versions.
- **HTML Report**: A visual summary of all findings, including entropy graphs and binary visualizations [modules/P02_firmware_bin_file_check.sh:99-111]().

Sources: [helpers/helpers_emba_defaults.sh:42-43](), [modules/P02_firmware_bin_file_check.sh:144-158]()

---

