<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 2 Architecture Overview · fetched 2026-11-16 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_project.sh](check_project.sh)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [emba](emba)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [modules/F50_base_aggregator.sh](modules/F50_base_aggregator.sh)
- [modules/S115_usermode_emulator.sh](modules/S115_usermode_emulator.sh)

</details>



This document provides a technical overview of EMBA's (Embedded Linux Analyzer) architecture, explaining its modular design, component interactions, and analysis workflow. It covers the system's core components, module organization, analysis mechanisms, and extension capabilities. For installation instructions, see [Installation and Setup](#1.1). For command-line usage, see [Command Line Interface](#1.2).

## High-Level Architecture

EMBA implements a modular analysis pipeline that processes firmware through several sequential stages. The system comprises multiple interconnected components that work together to extract, analyze, emulate, and report on embedded Linux firmware images.

### EMBA Core Architecture

```mermaid
graph TD
    subgraph "Input System"
        fw["Firmware Image"]
    end

    subgraph "Core Systems" 
        install["installer.sh"]
        extract["P-Modules (Extraction)"]
        analyze["S-Modules (Static Analysis)"]
        emulate["L-Modules (Dynamic Analysis)"]
        report["F-Modules (Aggregation)"]
    end

    subgraph "Support Systems"
        helpers["Helper Functions"]
        vuln_db["config/msf_cve-db.txt"]
        logs["Logging System"]
    end

    fw --> extract
    extract --> analyze
    extract --> emulate
    analyze --> report
    emulate --> report
    
    install --> helpers
    helpers --> analyze
    helpers --> emulate
    
    vuln_db --> analyze
    vuln_db --> report
    
    logs --> analyze
    logs --> emulate
    logs --> report
```

Sources: [emba:23-62](), [modules/F50_base_aggregator.sh:20-42](), [config/msf_cve-db.txt:1-115]()

## Module System

EMBA uses a modular approach where analysis is divided into discrete modules executed in a specific sequence. The `emba` entry point orchestrates this by sourcing scripts from the `modules/` directory [emba:39-62]().

### Module Pipeline Phases
The analysis follows a strict phase order:
1.  **P (Preparation)**: Extraction and environment setup [emba:127-135]().
2.  **S (Static Analysis)**: File-based security checks and user-mode emulation [modules/S115_usermode_emulator.sh:24-31]().
3.  **L (Live Emulation)**: Full system dynamic analysis.
4.  **F (Finalization)**: Result aggregation and report generation [modules/F50_base_aggregator.sh:20-42]().
5.  **Q (Query)**: AI-based analysis and external integrations.

For details on the module lifecycle, naming conventions, and threading, see [Module System](#2.1).

## Inter-Module Communication

EMBA modules communicate primarily through two mechanisms: **CSV log files** and **Global Variables**.

### CSV and Log Files
Modules write their findings to structured CSV files in the `csv_logs` directory using the `write_csv_log` function [modules/F50_base_aggregator.sh:53-84](). The `F50_base_aggregator` later parses these files to generate the final summary [modules/F50_base_aggregator.sh:29-34]().

### Global Variable System
Key analysis data (like detected architecture or firmware version) is stored in global variables (e.g., `${ARCH}`, `${FW_VERSION}`) that are shared across the shell environment [modules/F50_base_aggregator.sh:51-66]().

## Threading and Resource Protection
EMBA supports multi-threaded module execution. To prevent system exhaustion, it uses `max_pids_protection` and `wait_for_pid` helpers to throttle background processes based on CPU core counts [helpers/helpers_emba_helpers.sh:82-135](). Modules like `S115` dynamically adjust thread counts based on the current system load and other running modules [modules/S115_usermode_emulator.sh:154-158]().

## Helper Function System

EMBA relies on a robust set of helper scripts located in the `helpers/` directory. These are automatically imported by the main script [emba:23-37]().

| Helper File | Core Responsibility |
| :--- | :--- |
| `helpers_emba_print.sh` | Terminal coloring, `module_log_init`, and `print_output` [helpers/helpers_emba_print.sh:54-152]() |
| `helpers_emba_helpers.sh` | Process cleanup (`cleaner`), threading, and markdown parsing [helpers/helpers_emba_helpers.sh:49-151]() |
| `helpers_emba_prepare.sh` | Log directory management (`log_folder`) and path exclusion [helpers/helpers_emba_prepare.sh:27-151]() |
| `helpers_emba_html_generator.sh` | ANSI-to-HTML conversion and report linking [helpers/helpers_emba_html_generator.sh:69-136]() |
| `helpers_emba_parameter_parser.sh` | Parsing CLI flags like `-f`, `-l`, and `-m` [helpers/helpers_emba_parameter_parser.sh:19-226]() |

For a detailed function reference, see [Helper Functions](#2.2).

## Analysis Workflow (Code View)

```mermaid
sequenceDiagram
    participant Main as emba
    participant Parser as helpers_emba_parameter_parser.sh
    participant Mod as modules/S115_usermode_emulator.sh
    participant Agg as modules/F50_base_aggregator.sh
    participant Print as helpers_emba_print.sh

    Main->>Parser: emba_parameter_parsing()
    Parser-->>Main: Sets $FIRMWARE_PATH, $LOG_DIR
    Main->>Print: module_log_init()
    Main->>Mod: S115_usermode_emulator()
    Mod->>Mod: copy_firmware()
    Mod->>Print: print_output()
    Main->>Agg: F50_base_aggregator()
    Agg->>Agg: get_data()
    Agg->>Print: write_csv_log()
    Main->>Main: cleaner()
```

Sources: [emba:23-62](), [helpers/helpers_emba_parameter_parser.sh:19-86](), [modules/S115_usermode_emulator.sh:24-71](), [modules/F50_base_aggregator.sh:20-34](), [helpers/helpers_emba_helpers.sh:151-189]()

## Development and Quality Control
EMBA includes developer tools to ensure architectural consistency. The `check_project.sh` script performs linting, tab-usage checks, and verifies correct comment formatting across all modules and helpers [check_project.sh:165-210]().

Sources: [check_project.sh:18-39]()

---

