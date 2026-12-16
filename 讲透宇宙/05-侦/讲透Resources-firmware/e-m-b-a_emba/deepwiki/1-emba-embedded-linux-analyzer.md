<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 1 EMBA - Embedded Linux Analyzer · fetched 2026-11-16 -->

# EMBA - Embedded Linux Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [check_project.sh](check_project.sh)
- [config/bin_version_strings_links.cfg](config/bin_version_strings_links.cfg)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [docker-compose.yml](docker-compose.yml)
- [emba](emba)
- [helpers/helpers_emba_defaults.sh](helpers/helpers_emba_defaults.sh)
- [helpers/helpers_emba_dependency_check.sh](helpers/helpers_emba_dependency_check.sh)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [installer.sh](installer.sh)
- [installer/I05_emba_docker_image_dl.sh](installer/I05_emba_docker_image_dl.sh)
- [installer/helpers.sh](installer/helpers.sh)
- [modules/P02_firmware_bin_file_check.sh](modules/P02_firmware_bin_file_check.sh)

</details>



EMBA (Embedded Linux Analyzer) is a comprehensive open-source firmware analysis framework designed for security testing of embedded device firmware. It combines automated static analysis, dynamic emulation, vulnerability scanning, and reporting capabilities to identify security weaknesses in firmware images. This page provides an overview of EMBA's architecture, components, and workflow to help users understand how the system operates.

For information about installing EMBA, see [Installation and Setup](#1.1). For details on using the command-line interface, see [Command Line Interface](#1.2).

## System Overview

EMBA follows a modular approach to firmware analysis, where each phase of analysis is handled by specialized modules organized by their function. The system is designed to be extensible, allowing users to add custom modules for specific analysis tasks.

```mermaid
flowchart TD
    subgraph "Input"
        fw["Firmware Image"]
    end

    subgraph "Core Systems"
        install["Installation System"]
        extract["Extraction System"]
        analyze["Static Analysis System"]
        emulate["Emulation System"]
        report["Reporting System"]
    end

    subgraph "Support Systems"
        deps["Dependency Management"]
        vuln_db["Vulnerability Databases"]
        logs["Logging and Output"]
    end

    fw --> extract
    extract --> analyze
    extract --> emulate
    analyze --> report
    emulate --> report
    
    install --> deps
    deps --> analyze
    deps --> emulate
    
    vuln_db --> analyze
    vuln_db --> emulate
    vuln_db --> report
    
    logs --> analyze
    logs --> emulate
    logs --> report
```

Sources: [installer.sh:1-180](), [helpers/helpers_emba_dependency_check.sh:1-210](), [helpers/helpers_emba_defaults.sh:19-160]()

## Module Architecture

EMBA organizes its analysis capabilities through a system of specialized modules, each prefixed with a letter indicating its role in the analysis workflow (P→S→L→F→Q):

```mermaid
flowchart LR
    start["Firmware Input"] --> P["P-modules\nPreparation"]
    P --> S["S-modules\nStatic Analysis"]
    S --> L["L-modules\nLive Emulation"]
    S --> F["F-modules\nResult Aggregation"]
    L --> F
    F --> Q["Q-modules\nAI Analysis"]
    F --> report["HTML Reports"]
    Q --> report
```

*   **P-modules (Preparation)**: Responsible for initial binary identification, entropy analysis, and extraction of the firmware filesystem. [modules/P02_firmware_bin_file_check.sh:21-60]()
*   **S-modules (Static Analysis)**: Analyze the extracted filesystem, scripts, and binaries without execution. This includes checking for weak functions and binary protections. [helpers/helpers_emba_defaults.sh:86-90]()
*   **L-modules (Live Emulation)**: Use QEMU to emulate the firmware environment for dynamic testing, such as network service discovery. [helpers/helpers_emba_defaults.sh:77-85]()
*   **F-modules (Final/Results)**: Aggregate results from previous phases, generate the SBOM (Software Bill of Materials), and correlate findings with CVE databases. [helpers/helpers_emba_defaults.sh:67-68]()
*   **Q-modules (AI Analysis)**: Provide advanced analysis using AI connectors (e.g., LocalAI) to prioritize and explain findings. [helpers/helpers_emba_defaults.sh:96-98]()

Sources: [emba:86-115](), [helpers/helpers_emba_defaults.sh:19-160]()

## Data Flow and Analysis Pipeline

The analysis pipeline is orchestrated by the `emba` entrypoint script, which imports helpers and runs module groups in sequence.

```mermaid
graph TD
    subgraph "Preparation Phase"
        P02["P02_firmware_bin_file_check.sh"]
        P05["P05_firmware_extractor.sh"]
        P99["P99_prepare_analyzer.sh"]
    end

    subgraph "Static Analysis Phase"
        S12["S12_binary_protection_check.sh"]
        S13["S13_weak_func_check.sh"]
        S20["S20_shell_script_analyzer.sh"]
        S115["S115_usermode_emulator.sh"]
    end

    subgraph "Emulation Phase"
        L10["L10_system_emulation.sh"]
        L15["L15_nmap_check.sh"]
    end

    subgraph "Results Phase"
        F15["F15_sbom_generator.sh"]
        F17["F17_cve_bin_analyzer.sh"]
        F50["F50_base_aggregator.sh"]
    end
    
    P02 --> P99
    P05 --> P99
    
    P99 --> S12
    P99 --> S13
    P99 --> S20
    P99 --> S115
    
    P99 --> L10
    L10 --> L15
    
    S12 --> F50
    S115 --> F17
    L15 --> F50
    
    F15 --> F50
    F17 --> F50
```

Sources: [emba:23-62](), [emba:86-160](), [modules/P02_firmware_bin_file_check.sh:21-60]()

## System Components

### Installation and Dependency Management
EMBA provides an `installer.sh` script that manages dependencies for both host and Docker environments. It uses specialized installation modules located in the `installer/` directory. [installer.sh:82-89]()

### Reporting and Output
The `helpers_emba_html_generator.sh` script transforms terminal output and CSV logs into a structured web report. It uses ANSI-to-HTML conversion and supports cross-linking between modules using `[REF]` and `[ANC]` tags. [helpers/helpers_emba_html_generator.sh:80-110]()

### Docker Integration
EMBA is primarily designed to run via Docker to ensure environment consistency. The `docker-compose.yml` file defines the `emba` and `emba_quest` services, mapping necessary volumes for firmware input and log output. [docker-compose.yml:1-85]()

## Command-line Interface

EMBA's command-line interface accepts various parameters to control the analysis process:

| Parameter | Description |
|-----------|-------------|
| `-f <path>` | Firmware image path |
| `-l <path>` | Log directory path |
| `-p <profile>` | Scan profile to use |
| `-E` | Enable user-mode emulation |
| `-Q` | Enable full system emulation |
| `-m <module>` | Select specific modules to run |
| `-c` | Enable extended binary analysis |
| `-F` | Force execution despite dependency issues |

Sources: [emba:1-100](), [helpers/helpers_emba_defaults.sh:39-105]()

## Execution Workflow

1.  **Initialization**: `emba` script loads default variables via `set_defaults`. [helpers/helpers_emba_defaults.sh:19]()
2.  **Parameter Parsing**: CLI arguments are processed to override defaults.
3.  **Preparation**: `log_folder` checks for existing logs and `P02` identifies the firmware type. [helpers/helpers_emba_prepare.sh:27-149]()
4.  **Analysis**: Modules are imported and run in their respective groups (`run_modules`). [emba:86-115]()
5.  **Reporting**: `F50` aggregates data and `run_web_reporter_mod_name` generates the HTML report. [helpers/helpers_emba_helpers.sh:23-43]()

For more detailed information about specific aspects of EMBA, refer to the other pages in this wiki:
- For installation instructions, see [Installation and Setup](#1.1)
- For usage details, see [Command Line Interface](#1.2)
- For architecture details, see [Architecture Overview](#2)
- For module system details, see [Module System](#2.1)

---

