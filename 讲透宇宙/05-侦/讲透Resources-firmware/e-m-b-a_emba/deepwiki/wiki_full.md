# Page: EMBA - Embedded Linux Analyzer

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [config/cve-blacklist.txt](config/cve-blacklist.txt)
- [config/cve-whitelist.txt](config/cve-whitelist.txt)
- [docker-compose.yml](docker-compose.yml)
- [helpers/helpers_emba_defaults.sh](helpers/helpers_emba_defaults.sh)
- [helpers/helpers_emba_dependency_check.sh](helpers/helpers_emba_dependency_check.sh)
- [installer.sh](installer.sh)
- [installer/I01_default_apps.sh](installer/I01_default_apps.sh)
- [installer/I01_default_apps_host.sh](installer/I01_default_apps_host.sh)
- [installer/I05_emba_docker_image_dl.sh](installer/I05_emba_docker_image_dl.sh)
- [installer/ID1_ubuntu_os.sh](installer/ID1_ubuntu_os.sh)
- [installer/IL16_legacy_ssl_curl.sh](installer/IL16_legacy_ssl_curl.sh)
- [installer/R00_emba_remove.sh](installer/R00_emba_remove.sh)
- [installer/helpers.sh](installer/helpers.sh)
- [modules/P02_firmware_bin_file_check.sh](modules/P02_firmware_bin_file_check.sh)

</details>



This page provides detailed instructions for installing and configuring EMBA (Embedded Linux Analyzer). It covers installation prerequisites, methods, and post-installation configuration for both direct installation and Docker-based deployment.

For information about using EMBA after installation, see [Command Line Interface]().

## System Requirements

Before installing EMBA, ensure your system meets the following requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Debian-based Linux distribution (Kali Linux recommended) [installer.sh:211-215]() |
| Architecture | x86_64 [installer.sh:221-225]() |
| CPU | SSSE3 support required [installer.sh:227-231]() |
| RAM | Minimum 4GB (8GB+ recommended) [installer.sh:247-251]() |
| Disk Space | Minimum 18GB for Docker image [installer.sh:237-241]() |
| Docker | Required for default installation mode [installer.sh:109-112]() |

The installer performs compatibility checks and will warn you if your system does not meet these requirements.

### Installation Logic Flow

The following diagram associates the installation phases with specific code entities and scripts.

**Installer Data Flow and Entity Mapping**
```mermaid
flowchart TD
    subgraph "Entry Point"
        cmd["installer.sh"]
    end
    
    subgraph "Logic & Helpers"
        strict["helpers_emba_load_strict_settings.sh"]
        inst_helpers["installer/helpers.sh"]
    end

    subgraph "Host OS Modules"
        I01_H["I01_default_apps_host.sh"]
        ID1_U["ID1_ubuntu_os.sh"]
    end

    subgraph "Docker Orchestration"
        I05_D["I05_emba_docker_image_dl.sh"]
        DC["docker-compose.yml"]
        DF["Dockerfile"]
    end
    
    cmd -->|source| strict
    cmd -->|source| inst_helpers
    cmd -->|OS Check| ID1_U
    cmd -->|Install Host Tools| I01_H
    cmd -->|Pull/Tag Image| I05_D
    I05_D -->|Updates| DC
    DF -->|Build Trigger| cmd
```

**Sources:** [installer.sh:29-45](), [installer.sh:81-89](), [installer/helpers.sh:1-19](), [installer/I05_emba_docker_image_dl.sh:19-130](), [Dockerfile:8-12]()

## Installation Methods

EMBA provides several installation options via `installer.sh` flags:

### Default Installation (Docker-based)
The recommended method for most users.
```bash
sudo ./installer.sh -d
```
- Sets `DOCKER_SETUP=1` and `CVE_SEARCH=0` [installer.sh:108-112]().
- Installs host dependencies like `jq`, `shellcheck`, and `docker-compose` [installer/I01_default_apps_host.sh:24-66]().
- Pulls the `embeddedanalyzer/emba` image and tags it as `latest` [installer/I05_emba_docker_image_dl.sh:109-110]().

### Docker Image Build Mode
Used primarily within the `Dockerfile` to build the environment.
```bash
sudo ./installer.sh -D
```
- Sets `IN_DOCKER=1` [installer.sh:113-118]().
- Installs the full suite of analysis tools (binwalk, qemu, john, etc.) directly into the container filesystem [installer/I01_default_apps.sh:22-78]().

### Developer Mode (Deprecated)
```bash
sudo ./installer.sh -F
```
- Sets `FULL=1` and `CVE_SEARCH=1` [installer.sh:123-128]().
- Note: This mode is no longer officially supported for host-based installs [installer.sh:127]().

### GitHub Actions Mode
```bash
sudo ./installer.sh -g
```
- Optimized for CI, skipping the heavy CVE database population [installer.sh:129-135]().

**Sources:** [installer.sh:106-163](), [installer/I01_default_apps_host.sh:19-70](), [installer/I01_default_apps.sh:19-138]()

## Docker Orchestration and Volumes

EMBA uses `docker-compose.yml` to manage analysis environments. The `emba` service is configured with `privileged: true` to allow P-modules to mount filesystems [docker-compose.yml:9]().

### Key Mounts and Permissions
- **Firmware Source**: `${FIRMWARE}/:/firmware:ro` [docker-compose.yml:36]()
- **Logs Output**: `${LOG}/:/logs` [docker-compose.yml:37]()
- **External Data**: `${EMBA}/external/nvd-json-data-feeds/:/external/nvd-json-data-feeds:ro` [docker-compose.yml:40]()
- **Devices**: `/dev/fuse` is passed for filesystem extraction [docker-compose.yml:48]().

### Writable Overlays (tmpfs)
Since the container is often run in a restricted mode, several paths are mounted as `tmpfs` to allow tools like `cwe_checker`, `semgrep`, and `ghidra` to write temporary data [docker-compose.yml:13-32]().

**Sources:** [docker-compose.yml:1-85](), [helpers/helpers_emba_dependency_check.sh:90-109]()

## The `external/` Directory and Dependencies

EMBA relies on an `external/` directory for tools not available via standard package managers.

### Dependency Verification
The script `helpers/helpers_emba_dependency_check.sh` contains logic to verify the environment before a scan:
- `check_dep_tool`: Checks if a command exists in `PATH` [helpers/helpers_emba_dependency_check.sh:39-54]().
- `check_dep_file`: Verifies existence of specific binaries in `external/` [helpers/helpers_emba_dependency_check.sh:24-35]().
- `check_docker_image`: Compares local image hash against remote to suggest updates [helpers/helpers_emba_dependency_check.sh:166-177]().

### Python and Rust Setup
The installer sets up a global Python environment and Rust toolchain:
- Installs `python3-pip` and `requests` [installer/I01_default_apps.sh:53-55]().
- Installs Rust via `rustup` for tools like `unblob` and `cwe_checker` [installer/I01_default_apps.sh:123-132]().

**Sources:** [helpers/helpers_emba_dependency_check.sh:1-203](), [installer/I01_default_apps.sh:123-135](), [helpers/helpers_emba_defaults.sh:114]()

## Host Kernel Requirements

For advanced analysis (e.g., L-modules), the host kernel must support specific modules.

### Kernel Module Check
On Ubuntu systems, the installer attempts to install `linux-modules-extra` to provide `ubi` and `nandsim` support [installer/ID1_ubuntu_os.sh:30-32]().

### Emulation Support
QEMU static binaries are required for user-mode emulation. The installer specifically handles `qemu-nios2` support by extracting it from legacy Debian snapshots if missing from the main distribution [installer/I01_default_apps.sh:91-106]().

**Sources:** [installer/ID1_ubuntu_os.sh:19-66](), [installer/I01_default_apps.sh:31-33](), [installer/I01_default_apps.sh:91-106]()

## Troubleshooting and Removal

### Removal Process
The `installer.sh -r` flag triggers `R00_emba_remove.sh`, which:
1. Stops `mongod` and `redis` services [installer/R00_emba_remove.sh:31-42]().
2. Purges database packages [installer/R00_emba_remove.sh:45-47]().
3. Removes the `embeddedanalyzer/emba` Docker image [installer/R00_emba_remove.sh:64]().
4. Deletes the `external/` directory [installer/R00_emba_remove.sh:65-68]().

### WSL Experimental Support
EMBA detects Windows Subsystem for Linux (WSL) and warns that it is experimental [installer.sh:197-206](). Users are advised to disable Docker integration from the Docker Desktop daemon to avoid conflict with the EMBA orchestration [installer.sh:201]().

**Sources:** [installer/R00_emba_remove.sh:17-70](), [installer.sh:197-207](), [installer/ID1_ubuntu_os.sh:52-64]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_project.sh](check_project.sh)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [emba](emba)
- [helpers/emba.svg](helpers/emba.svg)
- [helpers/embark.svg](helpers/embark.svg)
- [helpers/favicon.png](helpers/favicon.png)
- [helpers/firmware_map_base.html](helpers/firmware_map_base.html)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [helpers/l23_vnc_msf_check.rc](helpers/l23_vnc_msf_check.rc)
- [launcher](launcher)
- [modules/L23_vnc_checks.sh](modules/L23_vnc_checks.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_perl_cpan_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_perl_cpan_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_php_composer_lock.sh](modules/S08_main_package_sbom_modules/S08_submodule_php_composer_lock.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_pipfile_lock.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_pipfile_lock.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_sinamics_version_xml_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_sinamics_version_xml_parser.sh)
- [scan-profiles/default-sbom-vex.emba](scan-profiles/default-sbom-vex.emba)
- [scan-profiles/default-sbom.emba](scan-profiles/default-sbom.emba)
- [scan-profiles/default-scan-emulation.emba](scan-profiles/default-scan-emulation.emba)
- [scan-profiles/default-scan-long.emba](scan-profiles/default-scan-long.emba)
- [scan-profiles/default-scan-no-notify.emba](scan-profiles/default-scan-no-notify.emba)
- [scan-profiles/default-scan.emba](scan-profiles/default-scan.emba)
- [scan-profiles/example-disable-module.emba](scan-profiles/example-disable-module.emba)
- [scan-profiles/full-scan.emba](scan-profiles/full-scan.emba)
- [scan-profiles/quick-sbom.emba](scan-profiles/quick-sbom.emba)
- [scan-profiles/quick-scan.emba](scan-profiles/quick-scan.emba)

</details>



This page documents the command-line parameters, scan profiles, and usage examples for the EMBA (Embedded Linux Analyzer) tool. EMBA's command-line interface enables users to configure analysis settings, specify input firmware, select modules, and control how results are presented. For information about installation, see [Installation and Setup]().

## Overview

EMBA is primarily controlled through a command-line interface that accepts various parameters to customize the analysis process. The main entry point is the `emba` script, which processes command-line arguments to configure and execute the analysis workflow.

### Basic Syntax

The basic syntax for running EMBA is:

```bash
sudo ./emba -f <firmware_path> -l <log_directory> [options]
```

At minimum, you must specify a firmware input (`-f`) and a log directory (`-l`). Additional options can be provided to customize the analysis process.

## Parameter Processing

When you run EMBA, the command-line parameters are processed as follows:

### Analysis Entry Point Flow
```mermaid
graph TD
    User["User"] -->|"Invokes"| emba_command["./emba [parameters]"]
    emba_command --> emba_main["emba entrypoint script"]
    emba_main -->|"Calls"| import_helper["import_helper()"]
    emba_main -->|"Calls"| import_module["import_module()"]
    emba_main -->|"Calls"| emba_parameter_parsing["emba_parameter_parsing()"]
    emba_parameter_parsing -->|"Sources"| scan_profile["Scan Profile (.emba)"]
    emba_main -->|"Calls"| run_modules["run_modules()"]
    run_modules -->|"Executes"| P_Modules["P-Modules (Preparation)"]
    run_modules -->|"Executes"| S_Modules["S-Modules (Static)"]
    run_modules -->|"Executes"| L_Modules["L-Modules (Live)"]
    run_modules -->|"Executes"| F_Modules["F-Modules (Finalization)"]
```
Sources: [emba:23-37](), [emba:39-62](), [helpers/helpers_emba_parameter_parser.sh:19-226](), [emba:86-135]()

## Parameter Reference

The `emba_parameter_parsing` function in `helpers/helpers_emba_parameter_parser.sh` handles the logic for the `getopts` loop.

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `-a <arch>` | Set target architecture (e.g., MIPS, ARM) | [helpers/helpers_emba_parameter_parser.sh:22-26]() |
| `-A <arch>` | Set architecture and disable auto-detection | [helpers/helpers_emba_parameter_parser.sh:27-32]() |
| `-b` | Print banner and exit | [helpers/helpers_emba_parameter_parser.sh:33-36]() |
| `-B` | Enable status bar and silent mode | [helpers/helpers_emba_parameter_parser.sh:37-40]() |
| `-c` | Enable extended binary analysis (S16, S17) | [helpers/helpers_emba_parameter_parser.sh:49-51]() |
| `-d <1\|2>` | Dependency check only (1=host+container, 2=container) | [helpers/helpers_emba_parameter_parser.sh:52-64]() |
| `-D` | Developer mode (run without Docker) | [helpers/helpers_emba_parameter_parser.sh:65-70]() |
| `-e <path>` | Exclude path from testing | [helpers/helpers_emba_parameter_parser.sh:71-74]() |
| `-E` | Enable QEMU user-mode emulation | [helpers/helpers_emba_parameter_parser.sh:75-77]() |
| `-f <path>` | Path to firmware for analysis | [helpers/helpers_emba_parameter_parser.sh:78-86]() |
| `-k <path>` | Path to kernel configuration file | [helpers/helpers_emba_parameter_parser.sh:100-109]() |
| `-l <path>` | Log directory for output files | [helpers/helpers_emba_parameter_parser.sh:110-118]() |
| `-m <mod>` | Select specific module (e.g., -m S25) | [helpers/helpers_emba_parameter_parser.sh:119-122]() |
| `-p <prof>` | Use specified scan profile from `scan-profiles/` | [helpers/helpers_emba_parameter_parser.sh:136-146]() |
| `-Q` | Enable full system emulation | [helpers/helpers_emba_parameter_parser.sh:155-157]() |
| `-R` | Rescan SBOM (VEX mode) | [helpers/helpers_emba_parameter_parser.sh:158-162]() |
| `-W` | Generate HTML report | [helpers/helpers_emba_parameter_parser.sh:195-197]() |
| `-y` | Overwrite log directory without prompting | [helpers/helpers_emba_parameter_parser.sh:203-205]() |

Sources: [helpers/helpers_emba_parameter_parser.sh:20-225]()

## Scan Profiles

Scan profiles allow for pre-configured analysis environments. They are shell scripts sourced during parameter parsing that export specific EMBA environment variables.

### Core Profiles

| Profile | Purpose | Key Configurations |
|---------|---------|--------------------|
| `default-scan.emba` | Balanced analysis for standard firmware. | `THREADED=1`, `QEMULATION=1`, `BINARY_EXTENDED=1`, `YARA=0` [scan-profiles/default-scan.emba:18-30]() |
| `full-scan.emba` | Exhaustive analysis including deep binary checks. | `FULL_EMULATION=1`, `YARA=1`, `CWE_CHECKER_RUNTIME="240m"` [scan-profiles/full-scan.emba:23-29]() |
| `default-sbom.emba` | Optimized for Software Bill of Materials. | `SBOM_MINIMAL=1`, `DISABLE_DEEP=1`, `SELECT_MODULES+=(S06 S08 S09 S24 S25)` [scan-profiles/default-sbom.emba:22-39]() |
| `quick-scan.emba` | Fast assessment, skipping long-running modules. | Blacklists S10, S15, S99, S110. |

### Profile Logic
When a profile is selected via `-p`, EMBA searches for it in the `${INVOCATION_PATH}/scan-profiles/` directory [helpers/helpers_emba_parameter_parser.sh:140-141](). If found, the profile exports variables like `USE_DOCKER=1` to ensure the correct execution environment [scan-profiles/default-scan.emba:78]().

Sources: [scan-profiles/default-scan.emba:1-80](), [scan-profiles/full-scan.emba:1-50](), [scan-profiles/default-sbom.emba:1-108]()

## Module Selection and Threading

EMBA uses the `run_modules` function to execute analysis phases. Modules are identified by their group letter (P, S, L, F, Q).

### Threading Control
- **Global Threading**: Enabled via `THREADED=1` in profiles or `-t` (internal).
- **Module Prio**: The `sort_modules` function checks for `THREAD_PRIO=1` in module headers to move them to the front of the execution queue [emba:64-81]().
- **PID Protection**: The system limits parallel execution using `max_pids_protection` to prevent host exhaustion [helpers/helpers_emba_helpers.sh:104-135]().

### Data Flow: Parameters to Module Execution
```mermaid
graph LR
    subgraph "CLI Space"
        flag_m["-m S10"]
        flag_p["-p default.emba"]
    end

    subgraph "Code Entity Space"
        parser["emba_parameter_parsing()"]
        SELECT_MODULES["SELECT_MODULES array"]
        run_modules["run_modules()"]
        module_file["S10_binaries_basic_check.sh"]
    end

    flag_m --> parser
    flag_p --> parser
    parser --> SELECT_MODULES
    SELECT_MODULES --> run_modules
    run_modules -->|"Sources & Calls main"| module_file
```
Sources: [emba:86-114](), [helpers/helpers_emba_parameter_parser.sh:119-122](), [helpers/helpers_emba_helpers.sh:104-135]()

## Usage Examples

### 1. Standard Analysis with Web Report
Analyzes a firmware image, uses the default scan profile, and generates an HTML report.
```bash
sudo ./emba -f ./firmware.bin -l ./logs -p default-scan.emba -W
```

### 2. SBOM Generation (Minimal)
Generates an SBOM without deep extraction to save time.
```bash
sudo ./emba -f ./firmware.bin -l ./sbom_output -p default-sbom.emba
```

### 3. Restarting an Unfinished Scan
If a scan is interrupted, EMBA detects the existing log directory. If the firmware checksum matches the previous run, it offers to restart from the last finished module [helpers/helpers_emba_prepare.sh:47-81]().
```bash
sudo ./emba -f ./firmware.bin -l ./previous_logs -n
```

### 4. Developer Mode (No Docker)
Runs EMBA directly on the host system, bypassing the Docker container. This requires all dependencies to be manually installed via `installer.sh`.
```bash
sudo ./emba -f ./firmware.bin -l ./logs -D
```

Sources: [helpers/helpers_emba_parameter_parser.sh:65-70](), [helpers/helpers_emba_prepare.sh:27-128]()

---

# Page: Architecture Overview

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

# Page: Module System

# Module System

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
- [helpers/running_modules.sh](helpers/running_modules.sh)
- [modules/D02_firmware_diffing_bin_details.sh](modules/D02_firmware_diffing_bin_details.sh)
- [modules/D05_firmware_diffing_extractor.sh](modules/D05_firmware_diffing_extractor.sh)
- [modules/D10_firmware_diffing.sh](modules/D10_firmware_diffing.sh)
- [modules/template_module.sh](modules/template_module.sh)

</details>



The EMBA module system is the core architecture that enables firmware analysis through a series of specialized, sequential analysis stages. This document explains how the different module types (P, S, L, F, D, and Q) work together, their implementation lifecycle, and the threading and dependency models.

## Module Types and Analysis Flow

EMBA uses a staged approach to firmware analysis. Each module has a prefix indicating its role in the pipeline.

```mermaid
flowchart LR
    "Firmware Input" --> P["P-modules<br/>(Preparation)"]
    P --> S["S-modules<br/>(Static Analysis)"]
    P --> D["D-modules<br/>(Diffing)"]
    S --> L["L-modules<br/>(Live Emulation)"]
    L --> F["F-modules<br/>(Aggregation)"]
    S --> F
    F --> Q["Q-modules<br/>(AI Analysis)"]
    Q --> "HTML/SBOM Reports"

    subgraph "Core Pipeline"
    P
    S
    L
    F
    end
```
Sources: [emba:83-110](), [modules/D05_firmware_diffing_extractor.sh:25-27]()

### Module Definitions
*   **P-modules (Pre-checkers):** Identify the firmware type, extract filesystems, and detect architecture. Example: `P02` (Binary check), `P55` (Unblob extraction) [modules/D05_firmware_diffing_extractor.sh:50-51]().
*   **S-modules (Static Analysis):** Analyze the extracted filesystem for vulnerabilities, hardcoded credentials, and security features [helpers/helpers_emba_parameter_parser.sh:121]().
*   **L-modules (Live Emulation):** Perform dynamic analysis via usermode or full-system emulation. Example: `L10` (System emulation) [emba:143]().
*   **F-modules (Finalization/Aggregation):** Collate results into reports, SBOMs, and CVE mappings. Example: `F50` (Base aggregator) [emba:161]().
*   **D-modules (Diffing):** Compare two firmware versions to identify changes in binaries and scripts. Example: `D10` (Firmware diffing) [modules/D10_firmware_diffing.sh:22-24]().
*   **Q-modules (AI/Query):** Use AI connectors to analyze findings or provide context [helpers/helpers_emba_parameter_parser.sh:121]().

## Module Naming Conventions
Modules must follow the format `[P|S|L|F|D|Q][Number]_[description].sh`.
*   The filename must match the main function name within the script [emba:137-139]().
*   Numbers determine the default execution order within a group [emba:48-52]().

Sources: [emba:105-116](), [modules/template_module.sh:92-95]()

## Module Lifecycle

Every module follows a standardized lifecycle using helper functions from `helpers/helpers_emba_print.sh`.

### 1. Initialization (`module_log_init`)
This function sets up the environment for the module:
*   Defines `LOG_FILE` based on the module name [helpers/helpers_emba_print.sh:54-62]().
*   Creates a backup of old logs if they exist [helpers/helpers_emba_print.sh:64-69]().
*   Sends a start notification [helpers/helpers_emba_print.sh:73-75]().

### 2. Execution and Logging
Modules use `module_title` and `sub_module_title` to structure output [helpers/helpers_emba_print.sh:82-117](). All findings are printed via `print_output`, which handles both terminal display and logging to the module's text file [helpers/helpers_emba_print.sh:152-187]().

### 3. Finalization (`module_end_log`)
This marks the module as complete in the `emba.log`:
*   Logs the completion timestamp.
*   Reports the number of findings (the second argument) to the aggregator [modules/template_module.sh:140]().

```mermaid
sequenceDiagram
    participant E as emba (Main)
    participant M as Module (e.g., S10)
    participant H as helpers_emba_print.sh

    E->>M: Call S10_binary_check()
    M->>H: module_log_init("S10")
    H-->>M: Set LOG_FILE=S10.txt
    M->>H: module_title("Binary Analysis")
    M->>H: print_output("[+] Finding detected")
    H-->>M: Write to S10.txt & stdout
    M->>H: module_end_log("S10", 5)
    H-->>E: Return to main loop
```
Sources: [helpers/helpers_emba_print.sh:54-98](), [modules/template_module.sh:92-141]()

## Threading and Resource Protection

EMBA supports multi-threaded execution of modules within the same group (except for P-modules, which are often sequential) [emba:111-113]().

### `max_pids_protection`
To prevent system exhaustion, EMBA uses `max_pids_protection` to limit concurrent processes:
*   It monitors an array of PIDs [helpers/helpers_emba_helpers.sh:104-106]().
*   It cleans up finished PIDs and waits if the count exceeds `MAX_MOD_THREADS` [helpers/helpers_emba_helpers.sh:111-135]().
*   In emulation scenarios (S115/L10), it handles stale QEMU processes [helpers/helpers_emba_helpers.sh:122-125]().

### `wait_for_pid`
Used at the end of a module or module group to ensure all background tasks finish before proceeding to the next phase [helpers/helpers_emba_helpers.sh:82-102]().

Sources: [helpers/helpers_emba_helpers.sh:82-135](), [modules/D10_firmware_diffing.sh:84-107]()

## Inter-Module Dependencies

Modules communicate primarily through the filesystem and shared variables:
*   **CSV Logs:** Modules write findings to `${CSV_DIR}` (e.g., `p02_firmware_bin_file_check.csv`) which subsequent modules parse [helpers/helpers_emba_prepare.sh:67-68]().
*   **Variable Exports:** Critical paths like `OUTPUT_DIR_UNBLOB1` are exported to be available for diffing modules [modules/D05_firmware_diffing_extractor.sh:33-34]().
*   **Restart Logic:** The system checks `emba.log` to see if a module finished successfully, allowing for partial scan restarts [emba:141-148]().

Sources: [emba:141-165](), [helpers/helpers_emba_prepare.sh:67-81]()

## Development Guide: `template_module.sh`

The `modules/template_module.sh` file serves as the mandatory blueprint for new development.

| Component | Purpose | Code Reference |
| :--- | :--- | :--- |
| **Header** | Documentation via POD (Plain Old Documentation) | [modules/template_module.sh:33-90]() |
| **Local Vars** | Prefixed with `l` (e.g., `lVARIABLE`) | [modules/template_module.sh:24-25]() |
| **Indentation** | Strictly 2 spaces, no tabs | [modules/template_module.sh:19]() |
| **Finding Tags** | `[+]` Finding, `[-]` No finding, `[*]` Info, `[!]` Warning | [modules/template_module.sh:164-174]() |
| **Path Handling** | Use `"${EXCL_FIND[@]}"` to respect user-defined exclusions | [modules/template_module.sh:135-136]() |

Sources: [modules/template_module.sh:1-203](), [check_project.sh:184-194]()

---

# Page: Helper Functions

# Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_project.sh](check_project.sh)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [emba](emba)
- [helpers/base.html](helpers/base.html)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_internet_access.sh](helpers/helpers_emba_internet_access.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_path.sh](helpers/helpers_emba_path.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [helpers/helpers_emba_status_bar.sh](helpers/helpers_emba_status_bar.sh)
- [helpers/style.css](helpers/style.css)
- [modules/F17_cve_bin_tool.sh](modules/F17_cve_bin_tool.sh)
- [modules/S118_busybox_verifier.sh](modules/S118_busybox_verifier.sh)
- [modules/S26_kernel_vuln_verifier.sh](modules/S26_kernel_vuln_verifier.sh)

</details>



## Purpose and Scope

The EMBA repository contains several helper modules that provide utility functions used throughout the entire codebase. These helper functions form the backbone of EMBA's operations, handling tasks such as terminal output formatting, logging, process management, firmware preparation, network access, and runtime status display.

This page documents these core helper functions, their purposes, and how they interact with other components of EMBA. For information about the modules that use these helpers, see [Module System](#2.1).

## Helper Function Categories

The helper functions in EMBA are organized into several categories based on their functionality:

```mermaid
graph TD
    A["EMBA Helper Functions"] --> B["Print and Logging Functions"]
    A --> C["Utility Functions"]
    A --> D["Firmware Preparation Functions"]
    A --> E["Internet Access Functions"]
    A --> F["Status Bar Functions"]
    
    B --> B1["Color and Formatting"]
    B --> B2["Output Functions"]
    B --> B3["Logging Functions"]
    B --> B4["Module Logging"]
    
    C --> C1["Process Management"]
    C --> C2["Error Handling"]
    C --> C3["File Operations"]
    
    D --> D1["Log Directory Management"]
    D --> D2["Path Exclusion"]
    D --> D3["Architecture Detection"]
    D --> D4["File Array Preparation"]
    D --> D5["Firmware Analysis"]
    
    E --> E1["Kernel Downloads"]
    
    F --> F1["Box Drawing"]
    F --> F2["Status Monitoring"]
    F --> F3["System Load Display"]
```

Sources: [helpers/helpers_emba_print.sh:17-18](), [helpers/helpers_emba_helpers.sh:17-18](), [helpers/helpers_emba_prepare.sh:17-25](), [helpers/helpers_emba_internet_access.sh:16-17](), [helpers/helpers_emba_status_bar.sh:18-19]()

## Print and Logging Functions

### Color and Formatting

EMBA uses ANSI color codes for terminal output formatting, defined in `helpers_emba_print.sh`:

```mermaid
graph TD
    A["Color Definitions"] --> B["RED (lines 20-21)"]
    A --> C["GREEN (lines 22-23)"]
    A --> D["ORANGE (lines 23-24)"]
    A --> E["BLUE (lines 24-25)"]
    A --> F["MAGENTA (lines 25-26)"]
    A --> G["CYAN (lines 26-27)"]
    
    H["Formatting Functions"] --> I["bold() (lines 588-599)"]
    H --> J["italic() (lines 602-612)"]
    H --> K["indent() (lines 614-625)"]
    H --> L["color_output() (lines 466-495)"]
    H --> M["format_log() (lines 627-640)"]
```

Key formatting functions:
- `bold()`: Wraps text in ANSI bold codes [helpers/helpers_emba_print.sh:588-599]().
- `italic()`: Wraps text in ANSI italic codes [helpers/helpers_emba_print.sh:602-612]().
- `indent()`: Adds four spaces before each line of text [helpers/helpers_emba_print.sh:614-625]().
- `color_output()`: Parses message types ([+], [-], [*], [!]) and applies appropriate colors [helpers/helpers_emba_print.sh:466-495]().
- `format_log()`: Strips ANSI color codes for plain file logging when needed [helpers/helpers_emba_print.sh:627-640]().

Sources: [helpers/helpers_emba_print.sh:20-37](), [helpers/helpers_emba_print.sh:466-640]()

### Output Functions

EMBA provides functions for printing formatted output to the terminal with consistent styling:

```mermaid
sequenceDiagram
    participant M as "Module"
    participant P as "print_output()"
    participant C as "color_output()"
    participant F as "format_log()"
    participant L as "Log File"
    
    M->>P: Call with message and log setting
    P->>C: Format with colors
    P->>F: Format for logging
    alt Log to file
        P->>L: Write to log file
    end
    P-->>M: Return formatted output
```

Key output functions:
- `print_output()`: Main output function that prints to terminal and optionally logs to file [helpers/helpers_emba_print.sh:152-215]().
- `print_error()`: Specialized function for error messages [helpers/helpers_emba_print.sh:119-136]().
- `print_ln()`: Prints an empty line [helpers/helpers_emba_print.sh:658-667]().
- `print_dot()`: Prints a dot (used for progress indication) [helpers/helpers_emba_print.sh:731-736]().
- `safe_echo()`: Safely echoes strings with proper handling of special characters [helpers/helpers_emba_print.sh:685-715]().
- `welcome()`: Displays the EMBA welcome banner [helpers/helpers_emba_print.sh:47-52]().
- `print_bar()`: Prints a horizontal separator line [helpers/helpers_emba_print.sh:669-683]().
- `print_help()`: Prints the command-line help message [helpers/helpers_emba_print.sh:876-888]().

Sources: [helpers/helpers_emba_print.sh:119-215](), [helpers/helpers_emba_print.sh:658-736](), [helpers/helpers_emba_print.sh:876-888]()

### Logging Functions

EMBA logs information in various formats for different use cases:

```mermaid
graph TD
    A["Logging Functions"] --> B["write_log() (lines 281-303)"]
    A --> C["write_csv_log() (lines 306-317)"]
    A --> D["write_json_module_log_entry() (lines 337-347)"]
    A --> E["write_json_module_log() (lines 350-384)"]
    A --> F["write_link() (lines 407-421)"]
    A --> G["write_anchor() (lines 444-458)"]
    A --> H["write_pid_log() (lines 393-405)"]
    A --> I["write_notification() (lines 894-913)"]
    
    B --> E
    C --> C1["CSV output files"]
    D --> E
    E --> E1["JSON output files"]
    F --> F1["HTML report links"]
    G --> G1["HTML anchors"]
```

Key logging functions:
- `write_log()`: Writes formatted text to a specific log file [helpers/helpers_emba_print.sh:281-303]().
- `write_csv_log()`: Writes structured data to CSV format logs [helpers/helpers_emba_print.sh:306-317]().
- `write_json_module_log_entry()`: Creates JSON entries for module results [helpers/helpers_emba_print.sh:337-347]().
- `write_json_module_log()`: Compiles JSON log entries into a complete log file [helpers/helpers_emba_print.sh:350-384]().
- `write_link()`: Creates HTML links in log files for web reports [helpers/helpers_emba_print.sh:407-421]().
- `write_anchor()`: Creates HTML anchors in log files for web reports [helpers/helpers_emba_print.sh:444-458]().
- `format_grep_log()`: Formats log data for grep-friendly output [helpers/helpers_emba_print.sh:642-656]().

Sources: [helpers/helpers_emba_print.sh:281-457]()

### Module Logging

Modules use specific logging functions to maintain consistent logging across the codebase:

```mermaid
graph TD
    A["Module Execution Flow"] --> B["module_log_init() (lines 54-76)"]
    B --> C["module_title() (lines 82-98)"]
    C --> D["sub_module_title() (lines 102-117)"]
    B --> E["module_start_log() (lines 778-797)"]
    E --> F["Processing..."]
    F --> G["module_end_log() (lines 819-870)"]
    
    B --> H["Creates module-specific log files"]
    E --> I["Logs start time to main log"]
    G --> J["Logs end time to main log"]
    G --> K["run_web_reporter_mod_name() (lines 23-43)"]
```

Key module logging functions:
- `module_log_init()`: Sets up logging for a specific module [helpers/helpers_emba_print.sh:54-76]().
- `module_title()`: Prints a formatted module title [helpers/helpers_emba_print.sh:82-98]().
- `sub_module_title()`: Prints a formatted sub-module title [helpers/helpers_emba_print.sh:102-117]().
- `module_start_log()`: Records the start of a module in the main log [helpers/helpers_emba_print.sh:778-797]().
- `module_end_log()`: Records the end of a module and generates HTML reports [helpers/helpers_emba_print.sh:819-870]().
- `run_web_reporter_mod_name()`: Triggers the HTML report generation for a module [helpers/helpers_emba_helpers.sh:23-43]().

Sources: [helpers/helpers_emba_print.sh:54-120](), [helpers/helpers_emba_print.sh:778-870](), [helpers/helpers_emba_helpers.sh:23-43]()

## Utility Functions

### Process Management

EMBA includes robust functions for managing concurrent processes:

```mermaid
graph TD
    A["Process Management"] --> B["wait_for_pid() (lines 82-102)"]
    A --> C["max_pids_protection() (lines 104-135)"]
    A --> D["check_emba_ended() (lines 137-147)"]
    A --> E["cleaner() (lines 151-237)"]
    A --> F["module_wait() (lines 328-355)"]
    
    B --> B1["Waits for specified PIDs"]
    C --> C1["Limits concurrent processes"]
    D --> D1["Checks if EMBA finished"]
    E --> E1["Cleanup resources"]
    F --> F1["Waits for module completion"]
```

Key process management functions:
- `wait_for_pid()`: Blocks until specified process IDs complete [helpers/helpers_emba_helpers.sh:82-102]().
- `max_pids_protection()`: Ensures the number of concurrent processes stays below limit [helpers/helpers_emba_helpers.sh:104-135]().
- `check_emba_ended()`: Checks if the main EMBA process has completed by inspecting the main log [helpers/helpers_emba_helpers.sh:137-147]().
- `cleaner()`: Performs thorough cleanup of containers, qemu processes, and status bars [helpers/helpers_emba_helpers.sh:151-237]().
- `module_wait()`: Blocks execution until a specific module is marked as finished in the main log [helpers/helpers_emba_helpers.sh:328-355]().

Sources: [helpers/helpers_emba_helpers.sh:82-102](), [helpers/helpers_emba_helpers.sh:104-135](), [helpers/helpers_emba_helpers.sh:137-147](), [helpers/helpers_emba_helpers.sh:151-237](), [helpers/helpers_emba_helpers.sh:328-355]()

### Error Handling and Validation

EMBA includes functions for input validation and monitoring:

Key functions:
- `check_int()`, `check_alnum()`, `check_vendor()`, `check_notes()`, `check_path_input()`, `check_version()`: Validate user input against expected formats [helpers/helpers_emba_print.sh:217-269]().
- `disk_space_monitor()`: Monitors disk space and terminates if usage exceeds safety thresholds [helpers/helpers_emba_helpers.sh:365-395]().

Sources: [helpers/helpers_emba_print.sh:217-269](), [helpers/helpers_emba_helpers.sh:365-395]()

### File Operations

EMBA includes utility functions for file operations:
- `safe_logging()`: Ensures proper UTF-8 encoding for logs [helpers/helpers_emba_helpers.sh:397-418]().
- `backup_var()`: Backs up variable values for later restoration [helpers/helpers_emba_helpers.sh:320-326]().
- `restore_permissions()`: Restores original file permissions [helpers/helpers_emba_helpers.sh:305-318]().
- `function_exists()`: Checks if a function is defined [helpers/helpers_emba_helpers.sh:287-291]().
- `emba_updater()`: Updates EMBA and its dependencies [helpers/helpers_emba_helpers.sh:239-283]().

Sources: [helpers/helpers_emba_helpers.sh:239-418]()

## Firmware Preparation Functions

### Firmware Preparation Process

The firmware preparation process involves several steps to prepare the firmware for analysis:

```mermaid
graph TD
    A["Firmware Preparation"] --> B["log_folder() (lines 27-149)"]
    A --> C["set_exclude() (lines 151-170)"]
    A --> D["set_etc_paths() (lines 517-526)"]
    A --> E["check_firmware() (lines 528-563)"]
    
    B --> B1["Manages log directory"]
    C --> C1["Sets excluded paths"]
    D --> D1["Detects etc paths"]
    E --> E1["Verifies firmware structure"]
```

Key firmware preparation functions:
- `log_folder()`: Manages the log directory, handling overwrites and restarts [helpers/helpers_emba_prepare.sh:27-149]().
- `set_exclude()`: Configures paths to exclude from analysis, such as `/proc` or `/sys` [helpers/helpers_emba_prepare.sh:151-170]().
- `set_etc_paths()`: Identifies and sets etc paths in the firmware [helpers/helpers_emba_prepare.sh:517-526]().
- `check_firmware()`: Verifies that the firmware has the expected structure [helpers/helpers_emba_prepare.sh:528-563]().
- `prepare_all_file_arrays()`: Orchestrates the creation of file and binary arrays [helpers/helpers_emba_prepare.sh:415-432]().
- `architecture_check()`: Determines the architecture of the firmware by analyzing binaries [helpers/helpers_emba_prepare.sh:216-413]().

Sources: [helpers/helpers_emba_prepare.sh:27-563]()

## Internet Access Functions

EMBA includes functions for downloading files from the internet:

```mermaid
graph TD
    A["kernel_downloader() (lines 21-148)"] --> B["Wait for S24 module"]
    B --> C["Extract kernel version"]
    C --> D["Check cached kernel source"]
    
    D -->|Not found| E["Download kernel source"]
    D -->|Found| F["Use cached source"]
```

The main internet access function is `kernel_downloader()`, which:
- Waits for the `S24_kernel_bin_identifier` module to complete [helpers/helpers_emba_internet_access.sh:30-46]().
- Checks if kernel sources are already available in `linux_kernel_sources` [helpers/helpers_emba_internet_access.sh:107-108]().
- Downloads missing kernel sources from `mirrors.edge.kernel.org` [helpers/helpers_emba_internet_access.sh:115]().
- Handles download failures by signaling modules via `linux_download_failed` [helpers/helpers_emba_internet_access.sh:126-133]().

Sources: [helpers/helpers_emba_internet_access.sh:21-148]()

## Status Bar Functions

EMBA includes a sophisticated terminal UI status bar that provides real-time analysis progress:

```mermaid
graph TD
    A["initial_status_bar() (lines 493-579)"] --> B["draw_box() (lines 30-47)"]
    A --> C["box_updaters() (lines 437-479)"]
    
    B --> B1["System Load Box"]
    B --> B2["Status Box"]
    B --> B3["Modules Box"]
    B --> B4["Status 2 Box"]
    
    C --> D["update_box_system_load() (lines 109-152)"]
    C --> E["update_box_status() (lines 174-222)"]
    C --> F["update_box_modules() (lines 244-311)"]
    C --> G["update_box_status_2() (lines 333-376)"]
```

The status bar displays four information boxes:
1. **SYSTEM LOAD**: Real-time CPU, memory, and disk usage bars [helpers/helpers_emba_status_bar.sh:64-104]().
2. **STATUS**: Analysis runtime, log directory size, and process count [helpers/helpers_emba_status_bar.sh:156-170]().
3. **MODULES**: Currently running modules, last finished module, and total progress [helpers/helpers_emba_status_bar.sh:224-242]().
4. **STATUS 2**: Current analysis phase, scan mode, and error count [helpers/helpers_emba_status_bar.sh:313-331]().

Key status bar functions:
- `initial_status_bar()`: Sets up the status bar terminal area [helpers/helpers_emba_status_bar.sh:493-579]().
- `draw_box()`: Creates the visual box structures using box-drawing characters [helpers/helpers_emba_status_bar.sh:30-47]().
- `update_box_system_load()`: Background loop updating system metrics [helpers/helpers_emba_status_bar.sh:109-152]().
- `remove_status_bar()`: Cleans up the terminal UI upon exit [helpers/helpers_emba_status_bar.sh:378-435]().

Sources: [helpers/helpers_emba_status_bar.sh:21-579]()

---

# Page: Firmware Analysis Process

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

# Page: Firmware Preparation and Extraction

# Firmware Preparation and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/report_templates/P07_windows_exe_extract-pre.sh](config/report_templates/P07_windows_exe_extract-pre.sh)
- [docker-compose.yml](docker-compose.yml)
- [helpers/helpers_emba_defaults.sh](helpers/helpers_emba_defaults.sh)
- [helpers/helpers_emba_dependency_check.sh](helpers/helpers_emba_dependency_check.sh)
- [helpers/helpers_emba_extractors.sh](helpers/helpers_emba_extractors.sh)
- [helpers/helpers_emba_load_strict_settings.sh](helpers/helpers_emba_load_strict_settings.sh)
- [installer.sh](installer.sh)
- [installer/I02_UEFI_fwhunt.sh](installer/I02_UEFI_fwhunt.sh)
- [installer/I05_emba_docker_image_dl.sh](installer/I05_emba_docker_image_dl.sh)
- [installer/I108_stacs_password_search.sh](installer/I108_stacs_password_search.sh)
- [installer/I120_cwe_checker.sh](installer/I120_cwe_checker.sh)
- [installer/I199_default_tools_github.sh](installer/I199_default_tools_github.sh)
- [installer/I20_sourcecode_check.sh](installer/I20_sourcecode_check.sh)
- [installer/I24_25_kernel_tools.sh](installer/I24_25_kernel_tools.sh)
- [installer/IF50_aggregator_common.sh](installer/IF50_aggregator_common.sh)
- [installer/IL10_system_emulator.sh](installer/IL10_system_emulator.sh)
- [installer/IL15_emulated_checks_init.sh](installer/IL15_emulated_checks_init.sh)
- [installer/IP00_extractors.sh](installer/IP00_extractors.sh)
- [installer/IP35_uefi_extraction.sh](installer/IP35_uefi_extraction.sh)
- [installer/IP61_unblob.sh](installer/IP61_unblob.sh)
- [installer/IP99_binwalk_default.sh](installer/IP99_binwalk_default.sh)
- [installer/helpers.sh](installer/helpers.sh)
- [modules/F10_license_summary.sh](modules/F10_license_summary.sh)
- [modules/P02_firmware_bin_file_check.sh](modules/P02_firmware_bin_file_check.sh)
- [modules/P07_windows_exe_extract.sh](modules/P07_windows_exe_extract.sh)
- [modules/P10_vmdk_extractor.sh](modules/P10_vmdk_extractor.sh)
- [modules/P14_ext_mounter.sh](modules/P14_ext_mounter.sh)
- [modules/P15_ubi_extractor.sh](modules/P15_ubi_extractor.sh)
- [modules/P17_gpg_decompress.sh](modules/P17_gpg_decompress.sh)
- [modules/P18_BMC_decryptor.sh](modules/P18_BMC_decryptor.sh)
- [modules/P19_bsd_ufs_mounter.sh](modules/P19_bsd_ufs_mounter.sh)
- [modules/P20_foscam_decryptor.sh](modules/P20_foscam_decryptor.sh)
- [modules/P21_buffalo_decryptor.sh](modules/P21_buffalo_decryptor.sh)
- [modules/P22_Zyxel_zip_decrypt.sh](modules/P22_Zyxel_zip_decrypt.sh)
- [modules/P23_qemu_qcow_mounter.sh](modules/P23_qemu_qcow_mounter.sh)
- [modules/P25_android_ota.sh](modules/P25_android_ota.sh)
- [modules/P35_UEFI_extractor.sh](modules/P35_UEFI_extractor.sh)
- [modules/P40_DJI_extractor.sh](modules/P40_DJI_extractor.sh)
- [modules/P50_binwalk_extractor.sh](modules/P50_binwalk_extractor.sh)
- [modules/P55_unblob_extractor.sh](modules/P55_unblob_extractor.sh)
- [modules/P60_deep_extractor.sh](modules/P60_deep_extractor.sh)
- [modules/P65_package_extractor.sh](modules/P65_package_extractor.sh)
- [modules/S02_UEFI_FwHunt.sh](modules/S02_UEFI_FwHunt.sh)
- [modules/S03_firmware_bin_base_analyzer.sh](modules/S03_firmware_bin_base_analyzer.sh)
- [modules/S85_ssh_check.sh](modules/S85_ssh_check.sh)
- [modules/S99_grepit.sh](modules/S99_grepit.sh)

</details>



This page documents how EMBA prepares and extracts firmware images for analysis. The preparation and extraction phase is the initial stage in EMBA's workflow and establishes the foundation for subsequent static analysis and dynamic emulation.

For information about the analysis performed after extraction, see [Static Analysis](#3.2) and [Dynamic Analysis through Emulation](#3.3).

## Overview of the Firmware Preparation Process

EMBA's firmware preparation and extraction process follows a systematic approach to handle a wide variety of firmware types:

```mermaid
flowchart LR
    fw["Firmware Input"] --> p02["P02: Firmware Binary Check"]
    p02 --> type["Firmware Type Detection"]
    type --> extract["Extraction Method Selection"]
    extract --> p35["P35: UEFI Extractor"]
    extract --> p60["P60: Deep Extractor"]
    p35 --> p99["P99: Prepare Analyzer"]
    p60 --> p99
    p99 --> arch["Architecture Detection"]
    p99 --> root["Root Directory Detection"]
    p99 --> files["File Array Preparation"]
    arch --> ready["Ready for Analysis"]
    root --> ready
    files --> ready
```

Sources: [helpers/helpers_emba_prepare.sh:1-20](), [modules/P02_firmware_bin_file_check.sh:21-60](), [modules/P99_prepare_analyzer.sh:27-94]()

## Firmware Binary Check (P02)

The initial step in analyzing firmware is performed by the `P02_firmware_bin_file_check` module, which:

1. Provides basic information about the firmware file [modules/P02_firmware_bin_file_check.sh:48-52]()
2. Calculates cryptographic checksums (SHA512, SHA1, MD5) [modules/P02_firmware_bin_file_check.sh:70-78]()
3. Measures entropy to detect compression or encryption [modules/P02_firmware_bin_file_check.sh:80-83]()
4. Generates visualizations of the firmware binary using `pixde` [modules/P02_firmware_bin_file_check.sh:99-111]()
5. Sets flags for the appropriate extraction method [modules/P02_firmware_bin_file_check.sh:113-142]()

### Entropy and Visualization
The module generates entropy graphs using `binwalk` and visual representations:

```bash
# Generate entropy graph with binwalk
"${BINWALK_BIN[@]}" --entropy --png "${lENTROPY_PIC_PATH}" "${lFIRMWARE_PATH_BIN}"
```
Sources: [modules/P02_firmware_bin_file_check.sh:144-158](), [modules/P02_firmware_bin_file_check.sh:99-111]()

## Firmware Type Detection

EMBA identifies numerous firmware types through pattern matching, magic bytes, and signature analysis. This detection determines which extraction module will be used.

### Supported Identifiers (P02)
The `fw_bin_detector` function uses `file`, `hexdump`, and `strings` to identify the image type:

| Firmware Type | Detection Logic | Code Pointer |
|---------------|------------------|--------------|
| UEFI/BIOS | `uefi-firmware-parser` volume magic | [modules/P02_firmware_bin_file_check.sh:194-203]() |
| QEMU QCOW | `file` output "QEMU QCOW2 Image" | [modules/P02_firmware_bin_file_check.sh:379-383]() |
| D-Link | Hex magic "SHRS" | [modules/P02_firmware_bin_file_check.sh:220-224]() |
| Android OTA | Magic "CrAU" | [modules/P02_firmware_bin_file_check.sh:337-341]() |
| Buffalo | Magic "kmtame" | [modules/P02_firmware_bin_file_check.sh:282-286]() |
| QNAP | Binwalk "qnap encrypted" | [modules/P02_firmware_bin_file_check.sh:189-192]() |

Sources: [modules/P02_firmware_bin_file_check.sh:160-401]()

## Firmware Extraction Methods

EMBA employs specialized extraction modules (`P` modules) based on the detected firmware type.

### Deep Extraction (P60)
The `P60_deep_extractor` module is a recursive engine that attempts multiple rounds of extraction (up to 4 rounds by default) using tools like `unblob` or `binwalk`.

```mermaid
flowchart TD
    P60["P60_deep_extractor"] --> check["check_disk_space"]
    check --> round1["Round 1: deeper_extractor_helper"]
    round1 --> round2["Round 2: deeper_extractor_helper"]
    round2 --> round3["Round 3: deeper_extractor_helper"]
    round3 --> round4["Round 4: unblob mode"]
    round4 --> p99_pop["Populate P99 backend data"]
```
Sources: [modules/P60_deep_extractor.sh:22-104](), [modules/P60_deep_extractor.sh:111-170]()

### UEFI Extraction (P35)
For UEFI/BIOS firmware, EMBA uses `uefi-firmware-parser` and `BIOSUtilities`.

*   **UEFITool**: Extracts volumes and sections [modules/P35_UEFI_extractor.sh:47-50]()
*   **AMI Extractor**: Specifically handles AMI capsules using `ami_pfat_extract.py` [modules/P35_UEFI_extractor.sh:51-54]()
*   **Matryoshka**: Recursive binwalk extraction for nested UEFI files [modules/P35_UEFI_extractor.sh:98-100]()

Sources: [modules/P35_UEFI_extractor.sh:21-149](), [installer/IP35_uefi_extraction.sh:1-56]()

### Vendor-Specific Extractors
EMBA includes targeted modules for proprietary formats:
*   **P15 UBI**: Handles Unsorted Block Images [modules/P15_ubi_extractor.sh]()
*   **P18 BMC**: Decrypts Baseboard Management Controller images [modules/P18_BMC_decryptor.sh]()
*   **P20 Foscam**: Decrypts Foscam IP camera firmware [modules/P20_foscam_decryptor.sh]()
*   **P21 Buffalo**: Handles Buffalo encrypted firmware [modules/P21_buffalo_decryptor.sh]()
*   **P22 Zyxel**: Decrypts Zyxel ZIP-based firmware [modules/P22_Zyxel_zip_decrypt.sh]()
*   **P23 QCOW**: Mounts QEMU disk images [modules/P23_qemu_qcow_mounter.sh]()
*   **P25 Android OTA**: Extracts Android Over-the-Air updates [modules/P25_android_ota.sh]()
*   **P65 Package Extractor**: Extracts software packages (deb, rpm, etc.) found within the image [modules/P65_package_extractor.sh]()

### Filesystem Mounters
For raw partition images, EMBA attempts to mount them using loop devices:
*   **P14 EXT**: Mounts ext2/3/4 filesystems [modules/P14_ext_mounter.sh]()
*   **P19 BSD UFS**: Mounts BSD Unix File Systems [modules/P19_bsd_ufs_mounter.sh]()

## Architecture Detection

After extraction, `helpers_emba_prepare.sh` analyzes the binaries to determine the target architecture. This is critical for selecting the correct emulator in later stages.

```mermaid
flowchart TD
    subgraph "helpers_emba_prepare.sh"
        ELF["binary_architecture_threader"] --> R["readelf -h"]
        R --> M["Extract Machine/Class/Data"]
        M --> C["Count occurrences in P99_CSV_LOG"]
        C --> D["architecture_check"]
        D --> Result["Set D_ARCH (ARM, MIPS, x86, etc.)"]
    end
```

The `architecture_check` function aggregates counts from the `P99_CSV_LOG` to make a majority-based decision on the firmware's architecture [helpers/helpers_emba_prepare.sh:158-413]().

Sources: [helpers/helpers_emba_prepare.sh:22-156]()

## Root Directory Detection

EMBA identifies the primary filesystem root to distinguish between the firmware's OS and temporary extraction artifacts.

1.  **linux_basic_identification**: Searches for `/bin/sh`, `/etc/init.d`, and standard Linux directory structures [helpers/helpers_emba_prepare.sh:528-563]().
2.  **detect_root_dir_helper**: Uses multiple heuristics, including binary interpreter paths (`ld-linux.so`) and Busybox locations, to pinpoint the `ROOT_PATH` [helpers/helpers_emba_prepare.sh:565-668]().

Sources: [helpers/helpers_emba_prepare.sh:565-668]()

## File Array Preparation

To optimize performance, EMBA categorizes extracted files into specific arrays:

*   **ALL_FILES_ARR**: Every file found during extraction [helpers/helpers_emba_prepare.sh:415-424]().
*   **FILE_ARR**: Unique files based on MD5 checksums [helpers/helpers_emba_prepare.sh:426-444]().
*   **BINARIES**: Executable files (ELF/PE) [helpers/helpers_emba_prepare.sh:463-487]().
*   **FILE_ARR_LIMITED**: Filtered set excluding common non-executable extensions (pdf, txt, doc) [helpers/helpers_emba_prepare.sh:489-513]().

Sources: [helpers/helpers_emba_prepare.sh:415-513]()

## P99 Prepare Analyzer

The `P99_prepare_analyzer` acts as the synchronization point. It waits for all background extraction tasks to finish and consolidates the metadata.

```mermaid
sequenceDiagram
    participant P99 as P99_prepare_analyzer
    participant H as helpers_emba_prepare.sh
    P99->>H: architecture_check()
    H-->>P99: Sets ARCH, D_ENDIAN
    P99->>H: detect_root_dir_helper()
    H-->>P99: Sets ROOT_PATH
    P99->>H: prepare_all_file_arrays()
    P99->>P99: module_end_log()
```

Sources: [modules/P99_prepare_analyzer.sh:27-94]()

---

# Page: Static Analysis

# Static Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers/firmware_map_builder.sh](helpers/firmware_map_builder.sh)
- [helpers/helpers_emba_extractors.sh](helpers/helpers_emba_extractors.sh)
- [helpers/helpers_emba_load_strict_settings.sh](helpers/helpers_emba_load_strict_settings.sh)
- [installer/IP35_uefi_extraction.sh](installer/IP35_uefi_extraction.sh)
- [modules/F10_license_summary.sh](modules/F10_license_summary.sh)
- [modules/P15_ubi_extractor.sh](modules/P15_ubi_extractor.sh)
- [modules/P17_gpg_decompress.sh](modules/P17_gpg_decompress.sh)
- [modules/P22_Zyxel_zip_decrypt.sh](modules/P22_Zyxel_zip_decrypt.sh)
- [modules/P35_UEFI_extractor.sh](modules/P35_UEFI_extractor.sh)
- [modules/Q03_localai_connector.sh](modules/Q03_localai_connector.sh)
- [modules/S02_UEFI_FwHunt.sh](modules/S02_UEFI_FwHunt.sh)
- [modules/S03_firmware_bin_base_analyzer.sh](modules/S03_firmware_bin_base_analyzer.sh)
- [modules/S04_windows_basic_analysis.sh](modules/S04_windows_basic_analysis.sh)
- [modules/S05_firmware_details.sh](modules/S05_firmware_details.sh)
- [modules/S100_command_inj_check.sh](modules/S100_command_inj_check.sh)
- [modules/S10_binaries_basic_check.sh](modules/S10_binaries_basic_check.sh)
- [modules/S12_binary_protection.sh](modules/S12_binary_protection.sh)
- [modules/S130_binary_map_builder.sh](modules/S130_binary_map_builder.sh)
- [modules/S19_apk_check.sh](modules/S19_apk_check.sh)
- [modules/S27_perl_check.sh](modules/S27_perl_check.sh)
- [modules/S28_java_check.sh](modules/S28_java_check.sh)
- [modules/S35_http_file_check.sh](modules/S35_http_file_check.sh)
- [modules/S40_weak_perm_check.sh](modules/S40_weak_perm_check.sh)
- [modules/S45_pass_file_check.sh](modules/S45_pass_file_check.sh)
- [modules/S50_authentication_check.sh](modules/S50_authentication_check.sh)
- [modules/S55_history_file_check.sh](modules/S55_history_file_check.sh)
- [modules/S65_config_file_check.sh](modules/S65_config_file_check.sh)
- [modules/S75_network_check.sh](modules/S75_network_check.sh)
- [modules/S80_cronjob_check.sh](modules/S80_cronjob_check.sh)
- [modules/S85_ssh_check.sh](modules/S85_ssh_check.sh)
- [modules/S90_mail_check.sh](modules/S90_mail_check.sh)
- [modules/S99_grepit.sh](modules/S99_grepit.sh)

</details>



Static Analysis in EMBA is a comprehensive set of modules and processes that examine firmware components without execution. This system identifies software versions, vulnerabilities, security misconfigurations, and weak functions in binaries and script files. Static analysis serves as a critical first step in understanding firmware composition and identifying potential security issues before dynamic analysis occurs.

For information about dynamic analysis through emulation, see [3.3 Dynamic Analysis through Emulation]().

## Architecture Overview

The Static Analysis system consists of specialized modules (S-modules) that analyze different aspects of the firmware after extraction. Each module performs targeted analysis on specific components or for specific vulnerability types.

```mermaid
graph TD
    subgraph "Static Analysis System"
        direction TB
        subgraph "Binary Analysis"
            binary_version["Version Detection"]
            binary_weakfunc["Weak Function Analysis"]
            binary_decompile["Decompilation Analysis"]
            kernel_analysis["Kernel Analysis"]
            bin_map["S130: Binary Map Builder"]
        end

        subgraph "Script Analysis"
            script_shell["Shell Script Analysis"]
            script_php["PHP Analysis"]
            script_python["Python Analysis"] 
            script_java["S28: Java Decompiler"]
        end

        subgraph "Identification Analysis"
            id_distro["S06: Distribution ID"]
            id_firmware["S03: Base OS Identification"]
            id_uefi["S02: UEFI FwHunt"]
        end
    end

    binary_files[/"Binary Files"/] --> binary_version
    binary_files --> binary_weakfunc
    binary_files --> binary_decompile
    binary_files --> kernel_analysis
    binary_files --> bin_map
    
    script_files[/"Script Files"/] --> script_shell
    script_files --> script_php
    script_files --> script_python
    script_files --> script_java
    
    all_files[/"All Extracted Files"/] --> id_distro
    all_files --> id_firmware
    all_files --> id_uefi
    
    binary_version --> results[("Analysis Results")]
    binary_weakfunc --> results
    binary_decompile --> results
    kernel_analysis --> results
    script_shell --> results
    script_php --> results
    script_python --> results
    script_java --> results
    id_distro --> results
    id_firmware --> results
    id_uefi --> results
```

Sources: [modules/S03_firmware_bin_base_analyzer.sh:24-27](), [modules/S06_distribution_identification.sh:19-25](), [modules/S28_java_check.sh:21-23](), [modules/S130_binary_map_builder.sh:16-18](), [modules/S02_UEFI_FwHunt.sh:22-25]()

## Static Analysis Workflow

The static analysis workflow follows a logical sequence of operations on the extracted firmware components:

```mermaid
flowchart TD
    p99["P99: Preparation Module"] --> s03["S03: Base OS Identification"]
    p99 --> s06["S06: Distribution ID"]
    p99 --> s05["S05: Firmware Details"]
    p99 --> s10["S10: Basic Binary Check"]
    p99 --> s12["S12: Binary Protection Check"]
    p99 --> s99["S99: Grepit Pattern Search"]
    
    s12 --> s13["S13: Weak Function Check"]
    s12 --> s130["S130: Binary Map Builder"]
    
    subgraph "Identification & Discovery"
        s03
        s06
        s05
        s99
    end
    
    subgraph "Binary Security"
        s10
        s12
        s13
    end
    
    subgraph "System Config"
        s50["S50: Auth Check"]
        s85["S85: SSH Check"]
    end
    
    s03 --> f10["F10: License Summary"]
    s06 --> f10
    s130 --> f50["F50: Report Aggregator"]
```

Sources: [modules/S03_firmware_bin_base_analyzer.sh:24-73](), [modules/S05_firmware_details.sh:20-47](), [modules/S12_binary_protection.sh:22-58](), [modules/S99_grepit.sh:37-103](), [modules/S130_binary_map_builder.sh:16-75]()

## Key Static Analysis Modules

| Module | Function | Key Dependencies | Output |
|--------|----------|-----------------|--------|
| **S03** | Identifies target OS (VxWorks, Linux, UEFI, etc.) | `FIRMWARE_PATH` | `RTOS` flag, OS identification log |
| **S05** | Counts files/directories and prints filesystem tree | `P99_CSV_LOG` | `filesystem_tree.log`, statistics |
| **S06** | Identifies Linux distribution via release files | `release_files.cfg` | Distro name/version for SBOM |
| **S10** | Basic binary check (strings, file type) | `P99_CSV_LOG` | Binary overview |
| **S12** | Checks protection (NX, Canary, RELRO, PIE) | `checksec` | Hardening CSV/JSON logs |
| **S28** | Decompiles Java files and runs Semgrep | `vineflower`, `semgrep` | Decompiled source, vulnerability list |
| **S50** | Checks users, groups, and PAM config | `/etc/passwd`, `/etc/shadow` | UID 0 accounts, weak auth configs |
| **S85** | SSH and Squid configuration check | `sshdcc`, `ssh_files.cfg` | Backdoor detection (CVE-2024-3094) |
| **S99** | Pattern search for interesting spots | `STANDARD_GREP_ARGUMENTS` | Grepit results log |
| **S130** | Builds binary dependency maps (SVG/HTML) | `S115_usermode_emulator` | `EMBA-dependency-map.svg` |

Sources: [modules/S03_firmware_bin_base_analyzer.sh:17-19](), [modules/S05_firmware_details.sh:17-19](), [modules/S12_binary_protection.sh:17-18](), [modules/S28_java_check.sh:21-24](), [modules/S50_authentication_check.sh:17-22](), [modules/S85_ssh_check.sh:17-19](), [modules/S99_grepit.sh:28-34](), [modules/S130_binary_map_builder.sh:16-19]()

## OS and Component Identification

### Base OS Identification (S03)
`S03_firmware_bin_base_analyzer` performs initial OS guessing by searching for strings related to RTOS (VxWorks, FreeRTOS, eCos) and Linux [modules/S03_firmware_bin_base_analyzer.sh:75-131](). It uses `strings` on the entire firmware and individual files, then counts occurrences to provide a confidence rating [modules/S03_firmware_bin_base_analyzer.sh:133-171]().

### UEFI Analysis (S02 & P35)
For UEFI firmware, EMBA uses a specialized pipeline:
1. **P35_UEFI_extractor**: Uses `uefi-firmware-parser` and `BIOSUtilities` to extract files from UEFI images [modules/P35_UEFI_extractor.sh:21-50]().
2. **S02_UEFI_FwHunt**: Utilizes Binarly's `fwhunt-scan` to identify vulnerabilities and specific BRLY/CVE IDs within UEFI components [modules/S02_UEFI_FwHunt.sh:22-61]().

Sources: [modules/S03_firmware_bin_base_analyzer.sh:75-131](), [modules/P35_UEFI_extractor.sh:21-50](), [modules/S02_UEFI_FwHunt.sh:22-61]()

## Binary Analysis and Hardening

### Binary Protection (S12)
The `S12_binary_protection` module iterates through all ELF files found in `P99_CSV_LOG` [modules/S12_binary_protection.sh:39-45](). It wraps the `checksec` tool to extract security features:
* **RELRO**: No/Partial/Full RELRO [modules/S12_binary_protection.sh:86-88]()
* **Canary**: Stack protection presence [modules/S12_binary_protection.sh:103-107]()
* **NX**: Non-executable stack [modules/S12_binary_protection.sh:90-91]()
* **PIE**: Position Independent Executable [modules/S12_binary_protection.sh:93-101]()

### Binary Dependency Mapping (S130)
`S130_binary_map_builder` creates a visual representation of how binaries interact. It uses multiple detection mechanisms:
* **FUZZY-STR/STRICT-STR**: String-based dependency detection [modules/S130_binary_map_builder.sh:92-94]()
* **QEMU-USER**: Captures runtime dependencies via usermode emulation (requires `S115`) [modules/S130_binary_map_builder.sh:96-101]()
* **OBJDUMP-LIB**: Static library dependency analysis [modules/S130_binary_map_builder.sh:94]()

Sources: [modules/S12_binary_protection.sh:30-58](), [modules/S130_binary_map_builder.sh:16-75]()

## Advanced Script and Config Analysis

### Java Decompilation (S28)
`S28_java_check` targets `.jar`, `.war`, and `.class` files [modules/S28_java_check.sh:38](). It uses the `vineflower` decompiler to revert bytecode to source [modules/S28_java_check.sh:130-141](), then applies `semgrep` rules to identify Java-specific vulnerabilities [modules/S28_java_check.sh:118-128]().

### Authentication & SSH Checks (S50, S85)
* **S50**: Scans for shadow files and identifies hash types (MD5, Blowfish, SHA-256/512) [modules/S50_authentication_check.sh:84-127](). It also checks for non-unique UIDs and accounts with UID 0 [modules/S50_authentication_check.sh:129-184]().
* **S85**: Performs targeted checks for the XZ backdoor (CVE-2024-3094) by analyzing `liblzma` versions in SSH-related ELF files [modules/S85_ssh_check.sh:43-108](). It also validates SSH configurations using `sshdcc` [modules/S85_ssh_check.sh:110-157]().

Sources: [modules/S28_java_check.sh:21-116](), [modules/S50_authentication_check.sh:22-82](), [modules/S85_ssh_check.sh:20-41]()

## Grepit Pattern Search (S99)

The `S99_grepit` module is an "intelligent" grepper that searches the firmware for security-relevant patterns. It loads multiple sub-modules [modules/S99_grepit.sh:75-76]() and executes them in parallel if `THREADED` is enabled [modules/S99_grepit.sh:80-87]().

Key features:
* **Memory Limits**: Sets `ulimit` based on `TOTAL_MEMORY` to prevent system exhaustion during large greps [modules/S99_grepit.sh:55]().
* **Wildcards**: Supports short (20 chars) and long (200 chars) wildcards for composite word detection [modules/S99_grepit.sh:60-61]().
* **Rating System**: Can skip less likely results (rating 6-9) unless `ENABLE_LEAST_LIKELY` is set [modules/S99_grepit.sh:145-148]().

Sources: [modules/S99_grepit.sh:37-103](), [modules/S99_grepit.sh:129-165]()

## Integration with AI Analysis

Static analysis findings are often piped to AI modules for deeper context. `Q03_localai_connector` acts as a bridge:
1. It monitors `ai_question.csv.tmp` for new questions generated by S-modules [modules/Q03_localai_connector.sh:62-66]().
2. It prioritizes questions based on a priority field (1-5) [modules/Q03_localai_connector.sh:130-132]().
3. It sends decompiled code (from `S16` Ghidra, `S28` Java, etc.) to a LocalAI instance for automated vulnerability explanation [modules/Q03_localai_connector.sh:154-175]().

Sources: [modules/Q03_localai_connector.sh:25-87](), [modules/Q03_localai_connector.sh:106-178]()

---

# Page: Dynamic Analysis through Emulation

# Dynamic Analysis through Emulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/bin_version_identifiers/busybox.json](config/bin_version_identifiers/busybox.json)
- [config/bin_version_identifiers/lua.json](config/bin_version_identifiers/lua.json)
- [config/bin_version_identifiers/minidlna.json](config/bin_version_identifiers/minidlna.json)
- [config/bin_version_identifiers/smbd.json](config/bin_version_identifiers/smbd.json)
- [config/bin_version_identifiers/upnp_sdk.json](config/bin_version_identifiers/upnp_sdk.json)
- [config/bin_version_identifiers/vsftpd.json](config/bin_version_identifiers/vsftpd.json)
- [helpers/fixImage_user_mode_emulation.sh](helpers/fixImage_user_mode_emulation.sh)
- [helpers/fix_bins_lnk_emulation.sh](helpers/fix_bins_lnk_emulation.sh)
- [installer/IL10_system_emulator.sh](installer/IL10_system_emulator.sh)
- [installer/IL15_emulated_checks_init.sh](installer/IL15_emulated_checks_init.sh)
- [modules/F50_base_aggregator.sh](modules/F50_base_aggregator.sh)
- [modules/L10_system_emulation.sh](modules/L10_system_emulation.sh)
- [modules/L10_system_emulation/filesystem_mounter.sh](modules/L10_system_emulation/filesystem_mounter.sh)
- [modules/L10_system_emulation/fixImage.sh](modules/L10_system_emulation/fixImage.sh)
- [modules/L10_system_emulation/inferFile.sh](modules/L10_system_emulation/inferFile.sh)
- [modules/L10_system_emulation/inferService.sh](modules/L10_system_emulation/inferService.sh)
- [modules/L10_system_emulation/init_service.sh](modules/L10_system_emulation/init_service.sh)
- [modules/L10_system_emulation/network.sh](modules/L10_system_emulation/network.sh)
- [modules/L10_system_emulation/preInit.sh](modules/L10_system_emulation/preInit.sh)
- [modules/L10_system_emulation/run_service.sh](modules/L10_system_emulation/run_service.sh)
- [modules/P10_vmdk_extractor.sh](modules/P10_vmdk_extractor.sh)
- [modules/P14_ext_mounter.sh](modules/P14_ext_mounter.sh)
- [modules/P19_bsd_ufs_mounter.sh](modules/P19_bsd_ufs_mounter.sh)
- [modules/P20_foscam_decryptor.sh](modules/P20_foscam_decryptor.sh)
- [modules/P21_buffalo_decryptor.sh](modules/P21_buffalo_decryptor.sh)
- [modules/P23_qemu_qcow_mounter.sh](modules/P23_qemu_qcow_mounter.sh)
- [modules/P25_android_ota.sh](modules/P25_android_ota.sh)
- [modules/S115_usermode_emulator.sh](modules/S115_usermode_emulator.sh)

</details>



Dynamic analysis in EMBA allows for the execution and real-world testing of embedded Linux firmware. This is achieved through two primary methods: **S115 Usermode Emulation** for targeted binary version discovery and **L10 Full System Emulation** for comprehensive runtime analysis of the entire firmware environment.

## 1. Usermode Emulation (S115)

The `S115_usermode_emulator` module emulates individual executables using QEMU's user-mode emulation. This is primarily used to extract version information from binaries that do not yield clear versions via static analysis.

### Implementation Details
- **Environment Isolation**: Uses `jchroot` or standard `chroot` to isolate the emulation environment within a copy of the firmware filesystem [modules/S115_usermode_emulator.sh:38-47]().
- **CPU Discovery**: Automatically detects the host CPU count to scale parallel emulation threads [modules/S115_usermode_emulator.sh:132-133]().
- **Blacklisting**: Skips binaries defined in `emulation_blacklist.cfg` that are known to cause hangs or host instability [modules/S115_usermode_emulator.sh:65-66]().
- **Strace-based Fixup**: Uses `strace` to identify missing files, libraries, or directories required by a binary. The helper `fixImage_user_mode_emulation.sh` then creates these missing components to allow the binary to run successfully [modules/S115_usermode_emulator.sh:220-230]().

### Usermode Emulation Data Flow
```mermaid
graph TD
    subgraph "S115 Usermode Logic"
        S115["S115_usermode_emulator"]
        copy["copy_firmware()"]
        det_root["detect_root_dir_helper()"]
        emu_loop["Emulation Loop (per binary)"]
    end

    subgraph "Execution & Fixup"
        qemu_user["qemu-<arch>-static"]
        strace["strace logs"]
        fix_script["fixImage_user_mode_emulation.sh"]
    end

    S115 --> copy
    copy --> det_root
    det_root --> emu_loop
    emu_loop --> qemu_user
    qemu_user -- "Missing Files" --> strace
    strace --> fix_script
    fix_script -- "Create Dirs/Files" --> emu_loop
```
Sources: [modules/S115_usermode_emulator.sh:24-153](), [helpers/fixImage_user_mode_emulation.sh:1-50]()

---

## 2. Full System Emulation (L10)

The `L10_system_emulation` module orchestrates a full system boot using QEMU, based on techniques from Firmadyne and FirmAE. It attempts to bring the firmware into a state where network services are reachable for active scanning.

### The Emulation Lifecycle
1. **Preparation**: Creates a disk image from the extracted firmware using `qemu-img` and `guestfish` [modules/L10_system_emulation.sh:276-350]().
2. **Identification**:
    - `inferFile.sh`: Searches for boot files like `init`, `preinit`, and `rcS` [modules/L10_system_emulation/inferFile.sh:37-41]().
    - `inferService.sh`: Scans for network service binaries (e.g., `httpd`, `boa`, `telnetd`) and init scripts [modules/L10_system_emulation/inferService.sh:59-100]().
3. **Execution**: Launches QEMU with architecture-specific kernels (v4.1.52 or v4.14.336) [installer/IL10_system_emulator.sh:64-72]().
4. **Guest-Side Orchestration**:
    - `preInit.sh`: Mounts `/proc`, `/sys`, and `/dev` inside the guest.
    - `network.sh`: Configures network interfaces (bridge, interface, or normal modes) [modules/L10_system_emulation/network.sh:31-154]().
    - `run_service.sh`: Starts the identified services in a loop, ensuring they remain active [modules/L10_system_emulation/run_service.sh:52-157]().

### System Emulation Component Mapping
```mermaid
graph LR
    subgraph "Host (EMBA)"
        L10["L10_system_emulation.sh"]
        QEMU_BIN["qemu-system-<arch>"]
    end

    subgraph "Guest (Firmware Image)"
        INIT["/firmadyne/preInit.sh"]
        NET["/firmadyne/network.sh"]
        SRV_MGR["/firmadyne/run_service.sh"]
        INF_SRV["/firmadyne/inferService.sh"]
    end

    L10 -- "Starts" --> QEMU_BIN
    QEMU_BIN -- "Executes" --> INIT
    INIT -- "Calls" --> NET
    INIT -- "Calls" --> SRV_MGR
    SRV_MGR -- "Uses Output From" --> INF_SRV
```
Sources: [modules/L10_system_emulation.sh:154-165](), [modules/L10_system_emulation/run_service.sh:1-158](), [modules/L10_system_emulation/network.sh:1-154]()

### Network Configuration Modes
| Mode | Implementation in `network.sh` | Description |
| :--- | :--- | :--- |
| **Default** | `brctl addbr br0` [modules/L10_system_emulation/network.sh:51]() | Standard bridge setup for eth0. |
| **Normal** | `ifconfig ${NET_INTERFACE} ${IP} up` [modules/L10_system_emulation/network.sh:100]() | Direct interface configuration using identified bridge IP. |
| **Interface** | `ifconfig ${NET_INTERFACE} ${IP} up` [modules/L10_system_emulation/network.sh:113]() | Fallback mode setting IP directly on the physical interface. |
| **Bridge** | `brctl delif ${WAN_BRIDGE} eth0` [modules/L10_system_emulation/network.sh:126]() | Advanced mode handling pre-existing firmware bridges. |

---

## 3. Emulation Maintenance and Cleanup

EMBA includes mechanisms to handle long-running or stalled emulation processes.

- **Recovery**: `restart_emulation` attempts to recover previous emulation states from logs if a scan is restarted [modules/L10_system_emulation.sh:76-108]().
- **Health Checks**: `system_online_check` uses `ping` or `hping3` to verify guest reachability [modules/L10_system_emulation.sh:95-98]().
- **Killer Thread**: `kill_qemu_threader` monitors and terminates QEMU processes that exceed timeout limits or become unresponsive [modules/S115_usermode_emulator.sh:75-77]().
- **Cleanup**: `pre_cleanup_emulator` ensures TAP devices and temporary mounts are cleared before a new attempt [modules/L10_system_emulation.sh:152]().

### Dynamic Analysis Toolchain
The following tools are installed via `IL15_emulated_checks_init.sh` and `IL10_system_emulator.sh` to support dynamic analysis:
- **Scanners**: `nmap`, `snmpcheck`, `nikto`, `testssl.sh` [installer/IL15_emulated_checks_init.sh:24-34]().
- **Utilities**: `busybox-static`, `qemu-utils`, `hping3`, `uml-utilities` (tunctl) [installer/IL10_system_emulator.sh:29-50]().
- **Guest Binaries**: Pre-compiled `strace`, `gdbserver`, and `libnvram` for multiple architectures [installer/IL10_system_emulator.sh:64-72]().

Sources: [installer/IL15_emulated_checks_init.sh:18-111](), [installer/IL10_system_emulator.sh:19-115](), [modules/L10_system_emulation.sh:29-165]()

---

# Page: Vulnerability Analysis

# Vulnerability Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers/helpers_emba_internet_access.sh](helpers/helpers_emba_internet_access.sh)
- [helpers/helpers_emba_status_bar.sh](helpers/helpers_emba_status_bar.sh)
- [modules/F17_cve_bin_tool.sh](modules/F17_cve_bin_tool.sh)
- [modules/F50_base_aggregator.sh](modules/F50_base_aggregator.sh)
- [modules/S115_usermode_emulator.sh](modules/S115_usermode_emulator.sh)
- [modules/S118_busybox_verifier.sh](modules/S118_busybox_verifier.sh)
- [modules/S26_kernel_vuln_verifier.sh](modules/S26_kernel_vuln_verifier.sh)

</details>



## Purpose and Scope

This page documents EMBA's vulnerability analysis system, which identifies and verifies security vulnerabilities in firmware components. The vulnerability analysis process leverages a multi-layer approach to detect vulnerabilities based on version identification, binary analysis, configuration analysis, and verification through symbol analysis and compilation checks.

For detailed information about specific analysis domains, see the following child pages:
- [Script Analysis](#4.1) — Vulnerability detection in PHP, Shell, Python, Lua, Perl, and Java scripts.
- [Binary Analysis](#4.2) — Identification of weak functions, binary protections, and password cracking.
- [Network Service Analysis](#4.3) — Testing of emulated network services (Nmap, SNMP, UPnP, Web, Metasploit).
- [Credential and Configuration Checks](#4.4) — Detection of hardcoded credentials, weak permissions, and sensitive configurations.

## Vulnerability Analysis Overview

EMBA's vulnerability analysis system identifies vulnerabilities across different firmware components and provides verification to reduce false positives. The process combines version-based identification with deep-dive verification of specific high-impact components like the Linux kernel and BusyBox.

### Vulnerability Analysis Workflow

```mermaid
flowchart TD
    subgraph "Component Identification"
        fw["Firmware"]
        extract["Component Extraction"]
        version["Version Identification"]
        sbom["SBOM Generation"]
    end

    subgraph "Vulnerability Detection"
        cve_bin["F17_cve_bin_tool Analysis"]
        kernel_verify["S26_kernel_vuln_verifier"]
        busybox_verify["S118_busybox_verifier"]
        web_analysis["S36_lighttpd Analysis"]
    end

    subgraph "Vulnerability Enhancement"
        exploit_check["Exploit Availability Check"]
        epss_enrichment["EPSS Score Enrichment"]
        kev_check["Known Exploited Vuln Check"]
    end

    subgraph "Vulnerability Reporting"
        aggregator["F50_base_aggregator"]
        vex_gen["VEX JSON Generation"]
        html_report["HTML Report Integration"]
    end

    fw --> extract
    extract --> version
    version --> sbom
    sbom --> cve_bin
    
    sbom -.-> kernel_verify
    sbom -.-> busybox_verify
    sbom -.-> web_analysis
    
    cve_bin --> exploit_check
    kernel_verify --> exploit_check
    busybox_verify --> exploit_check
    web_analysis --> exploit_check
    
    exploit_check --> epss_enrichment
    exploit_check --> kev_check
    
    epss_enrichment --> aggregator
    kev_check --> aggregator
    
    aggregator --> vex_gen
    vex_gen --> html_report
```
Sources: [modules/F17_cve_bin_tool.sh:20-53](), [modules/S26_kernel_vuln_verifier.sh:24-60](), [modules/S118_busybox_verifier.sh:20-43](), [modules/F50_base_aggregator.sh:20-42]()

### Key Vulnerability Analysis Modules

EMBA uses several specialized modules for vulnerability analysis:

| Module ID | Description | Primary Function |
|-----------|-------------|------------------|
| `F17` | `cve-bin-tool` analyzer | Processes SBOM to identify vulnerabilities in all components [modules/F17_cve_bin_tool.sh:20-22]() |
| `S26` | Kernel vulnerability verifier | Verifies kernel vulnerabilities via symbol and config analysis [modules/S26_kernel_vuln_verifier.sh:16-21]() |
| `S118` | BusyBox vulnerability verifier | Verifies BusyBox vulnerabilities by checking enabled applets [modules/S118_busybox_verifier.sh:16-18]() |
| `S36` | Lighttpd analysis | Analyzes web server configuration for security issues |
| `F50` | Base aggregator | Synthesizes all findings into a unified vulnerability overview [modules/F50_base_aggregator.sh:17-17]() |

## Component-Specific Vulnerability Analysis

### Kernel Vulnerability Verification (`S26`)

The kernel vulnerability verification process performs a detailed analysis to verify if identified CVEs actually affect the specific kernel in the firmware. It waits for results from `S24_kernel_bin_identifier` [modules/S26_kernel_vuln_verifier.sh:42-42]() and then:

1. Identifies the kernel version and architecture [modules/S26_kernel_vuln_verifier.sh:53-53]().
2. Extracts kernel symbols from the binary if available [modules/S26_kernel_vuln_verifier.sh:167-169]().
3. Uses `kernel_downloader` to fetch corresponding source code [helpers/helpers_emba_internet_access.sh:21-56]().
4. Performs symbol verification and compilation path verification to confirm exploitability.

### BusyBox Vulnerability Verification (`S118`)

BusyBox vulnerability verification focuses on reducing false positives by checking if the vulnerable code (applets) is actually compiled into the binary. It waits for `S116_qemu_version_detection` [modules/S118_busybox_verifier.sh:33-33]() and then:

1. Extracts the list of enabled applets through static analysis and emulation [modules/S118_busybox_verifier.sh:154-155]().
2. Cross-references identified CVEs against the list of verified applets [modules/S118_busybox_verifier.sh:147-147]().
3. Identifies the BusyBox version using `bin_version_identifiers/busybox.json` [modules/S118_busybox_verifier.sh:54-54]().

### Software Inventory Analysis (`F17`)

Module `F17` acts as the primary vulnerability aggregator based on the generated SBOM. It loads the `EMBA_SBOM_JSON` [modules/F17_cve_bin_tool.sh:29-52]() and processes components to find known vulnerabilities. It includes logic to avoid duplicate testing and integrates results from specialized modules like `S118` [modules/F17_cve_bin_tool.sh:131-151]().

## Vulnerability Reporting and Status Monitoring

EMBA provides real-time status monitoring during the vulnerability analysis phase via the terminal status bar.

```mermaid
flowchart LR
    subgraph "helpers_emba_status_bar.sh"
        draw_box["draw_box()"]
        update_load["update_box_system_load()"]
        update_status["update_box_status()"]
    end

    subgraph "Code Entities"
        cpu_log["vmstat 1 2"]
        mem_log["free"]
        disk_log["df"]
        proc_count["docker exec (if DOCKER)"]
    end

    update_load --> cpu_log
    update_load --> mem_log
    update_load --> disk_log
    update_status --> proc_count
    draw_box -.-> update_load
```
Sources: [helpers/helpers_emba_status_bar.sh:114-118](), [helpers/helpers_emba_status_bar.sh:133-135](), [helpers/helpers_emba_status_bar.sh:205-206]()

### Aggregated Results (`F50`)

The final report is generated by `F50_base_aggregator`, which synthesizes:
- Firmware details (Vendor, Version, Device) [modules/F50_base_aggregator.sh:51-66]().
- Architecture verification (verified via `P99` or `S24`) [modules/F50_base_aggregator.sh:103-130]().
- CVE and exploit summaries [modules/F50_base_aggregator.sh:34-34]().

For more details on the final output, see the [Reporting System](#6) page.

Sources: [modules/F50_base_aggregator.sh:20-42](), [modules/F17_cve_bin_tool.sh:20-95](), [modules/S26_kernel_vuln_verifier.sh:24-183](), [modules/S118_busybox_verifier.sh:20-161](), [helpers/helpers_emba_status_bar.sh:109-206]()

---

# Page: Script Analysis

# Script Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/gpt_template.json](config/gpt_template.json)
- [modules/F05_qs_resolver.sh](modules/F05_qs_resolver.sh)
- [modules/Q03_localai_connector.sh](modules/Q03_localai_connector.sh)
- [modules/S04_windows_basic_analysis.sh](modules/S04_windows_basic_analysis.sh)
- [modules/S12_binary_protection.sh](modules/S12_binary_protection.sh)
- [modules/S20_shell_check.sh](modules/S20_shell_check.sh)
- [modules/S21_python_check.sh](modules/S21_python_check.sh)
- [modules/S22_php_check.sh](modules/S22_php_check.sh)
- [modules/S23_lua_check.sh](modules/S23_lua_check.sh)
- [modules/S27_perl_check.sh](modules/S27_perl_check.sh)
- [modules/S28_java_check.sh](modules/S28_java_check.sh)
- [scan-profiles/default-scan-AI.emba](scan-profiles/default-scan-AI.emba)

</details>



## Overview

EMBA performs comprehensive static analysis of script files found within firmware images to identify security vulnerabilities, coding issues, and potential weaknesses. This page documents how EMBA analyzes scripts written in Shell, Python, PHP, Lua, Perl, and Java using a combination of specialized analysis tools and AI-assisted techniques.

For information about binary file analysis, see [Binary Analysis](#4.2). For information about network service analysis, see [Network Service Analysis](#4.3).

## Architecture

Script analysis in EMBA is performed by specialized S-modules. These modules are part of EMBA's static analysis system and work in conjunction with the AI pipeline (`Q03` and `F05`) to identify potential vulnerabilities.

### Analysis Pipeline and AI Integration

The following diagram illustrates the data flow from script identification to the final AI-enhanced reporting.

Title: Script Analysis Pipeline and AI Integration
```mermaid
flowchart TD
    subgraph "Preparation Phase"
        p99["P99_prepare_analyzer"]
        csv_log["P99_CSV_LOG"]
    end

    subgraph "Script Analysis Modules (S-Modules)"
        s20["S20_shell_check
        (shellcheck/semgrep)"]
        s21["S21_python_check
        (bandit)"]
        s22["S22_php_check
        (semgrep/iniscan)"]
        s23["S23_lua_check
        (luacheck/custom)"]
        s27["S27_perl_check
        (zarn)"]
        s28["S28_java_check
        (vineflower/semgrep)"]
    end

    subgraph "AI Pipeline"
        ai_tmp["ai_question.csv.tmp"]
        q03["Q03_localai_connector"]
        f05["F05_qs_resolver"]
    end

    subgraph "Reporting"
        html["HTML Reports"]
    end

    p99 --> csv_log
    csv_log --> s20 & s21 & s22 & s23 & s27 & s28
    
    s20 & s21 & s22 & s23 & s27 & s28 -- "write_csv_AI_tmp" --> ai_tmp
    ai_tmp -- "ask_localai" --> q03
    q03 -- "gpt_resolver_csv" --> f05
    f05 --> html
```
Sources: [modules/S20_shell_check.sh:19-21](), [modules/S21_python_check.sh:20-22](), [modules/S22_php_check.sh:21-23](), [modules/S23_lua_check.sh:18-20](), [modules/S27_perl_check.sh:19-21](), [modules/S28_java_check.sh:21-23](), [modules/Q03_localai_connector.sh:25-30](), [modules/F05_qs_resolver.sh:19-21]()

### Code Entity Space: AI Anchor System

EMBA uses an "Anchor" system to bridge static analysis logs with AI results.

Title: AI Anchor and Priority System Mapping
```mermaid
flowchart LR
    subgraph "S-Module Logic"
        func_csv["write_csv_AI_tmp()"]
        func_anc["write_anchor_AI()"]
        var_prio["lGPT_PRIO_"]
        var_anc["lAI_ANCHOR"]
    end

    subgraph "Data Storage"
        csv_file["ai_question.csv.tmp"]
    end

    subgraph "F05 Resolver Logic"
        func_res["gpt_resolver_csv()"]
        tag["[ASK_AI] AnchorID"]
    end

    func_csv -- "Saves Metadata" --> csv_file
    func_anc -- "Injects into Log" --> tag
    var_prio -- "Determines Order" --> csv_file
    csv_file -- "Reads for Linking" --> func_res
    tag -- "Replaced by Link" --> func_res
```
Sources: [modules/S20_shell_check.sh:146-149](), [modules/S21_python_check.sh:144-149](), [modules/S22_php_check.sh:143-153](), [modules/F05_qs_resolver.sh:45-61](), [modules/F05_qs_resolver.sh:127-147]()

## Shell Script Analysis (S20)

The `S20_shell_check` module analyzes shell scripts using `shellcheck` and `semgrep`.

- **Shellcheck Integration**: Iterates through scripts found in `P99_CSV_LOG` and runs `shellcheck -C`. It extracts issue codes (e.g., SC2001) to provide a summary of issue types [modules/S20_shell_check.sh:38-74]().
- **Semgrep Bash Rules**: Runs semgrep using the bash-specific ruleset located in `${EXT_DIR}/semgrep-rules/bash` [modules/S20_shell_check.sh:85-97]().
- **Eval Check**: A specialized function `s20_eval_script_check` searches for un-commented `eval` usage, which is a common source of command injection [modules/S20_shell_check.sh:115-156]().

Sources: [modules/S20_shell_check.sh:19-156]()

## Python Script Analysis (S21)

The `S21_python_check` module utilizes `bandit` for security linting.

- **Filtering**: By default, it skips known "base Linux" files to focus on vendor-specific code [modules/S21_python_check.sh:43-50]().
- **Bandit Configuration**: Uses `${CONFIG_DIR}/bandit.yaml` to define check parameters [modules/S21_python_check.sh:100]().
- **AI Priority**: Scripts in `dist-packages` or `site-packages` receive a lower AI priority [modules/S21_python_check.sh:136-137]().

Sources: [modules/S21_python_check.sh:20-153]()

## PHP Script Analysis (S22)

The `S22_php_check` module performs multi-stage analysis:

- **Semgrep PHP**: Scans for vulnerabilities using `${EXT_DIR}/semgrep-rules/php`. It generates a pretty-printed XML log for easier parsing of line numbers [modules/S22_php_check.sh:81-109]().
- **PHPInfo & Obfuscation Detection**: Specifically checks for `phpinfo()` calls and the presence of protectors like `ionCube` or `SourceGuardian` [modules/S22_php_check.sh:53-72]().
- **Configuration Check**: `s22_check_php_ini` (referenced) analyzes `php.ini` files for security misconfigurations [modules/S22_php_check.sh:40]().

Sources: [modules/S22_php_check.sh:21-155]()

## Lua Script Analysis (S23)

The `S23_lua_check` module focuses on CGI-related vulnerabilities.

- **Script Discovery**: Searches for files containing `cgilua.` or having `.lua` extensions [modules/S23_lua_check.sh:34-41]().
- **Security Heuristics**: `s23_luaseccheck` looks for `cgilua.QUERY` parameters being passed into dangerous sinks like `io.popen` (file access) or `os.execute` (command execution) [modules/S23_lua_check.sh:106-123]().

Sources: [modules/S23_lua_check.sh:18-163]()

## Perl Script Analysis (S27)

The `S27_perl_check` module uses `zarn` for static analysis.

- **CGI Handling**: Since `zarn` does not natively support `.cgi` files, EMBA temporarily renames them to `.pl` for analysis [modules/S27_perl_check.sh:90-99]().
- **SARIF Parsing**: It uses `jq` to parse `zarn`'s SARIF output to extract vulnerability titles, messages, and line numbers [modules/S27_perl_check.sh:128-143]().

Sources: [modules/S27_perl_check.sh:19-155]()

## Java Script Analysis (S28)

The `S28_java_check` module handles compiled Java archives.

- **Decompilation**: Uses the `vineflower` decompiler (`vineflower-1.11.2.jar`) to extract source code from `.jar`, `.war`, and `.class` files [modules/S28_java_check.sh:35-38](), [modules/S28_java_check.sh:130-141]().
- **Semgrep Java**: Runs semgrep on the decompiled sources using `${EXT_DIR}/semgrep-rules/java` [modules/S28_java_check.sh:118-128]().

Sources: [modules/S28_java_check.sh:21-141]()

## AI Integration System

### Q03 LocalAI Connector
The `Q03_localai_connector` is a long-running module that monitors `ai_question.csv.tmp` for new analysis tasks [modules/Q03_localai_connector.sh:63-66](). It identifies the model via `identify_ai_model` and processes questions based on the priority (`lAI_PRIO`) assigned by the S-modules [modules/Q03_localai_connector.sh:38-45](), [modules/Q03_localai_connector.sh:132-145]().

### F05 AI Resolver
The `F05_qs_resolver` module runs after the analysis modules to finalize the reports.
- **Anchor Resolution**: It searches HTML files for the `[ASK_AI]` string followed by a specific `lAI_ANCHOR` ID [modules/F05_qs_resolver.sh:127-129]().
- **Dynamic Linking**: It replaces the anchor text with a functional HTML link to the AI's response, often located in the `q03_localai_connector` subdirectory [modules/F05_qs_resolver.sh:141-147]().

Sources: [modules/Q03_localai_connector.sh:25-150](), [modules/F05_qs_resolver.sh:19-153]()

---

# Page: Binary Analysis

# Binary Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [installer/I13_disasm.sh](installer/I13_disasm.sh)
- [modules/S07_bootloader_check.sh](modules/S07_bootloader_check.sh)
- [modules/S109_jtr_local_pw_cracking.sh](modules/S109_jtr_local_pw_cracking.sh)
- [modules/S110_yara_check.sh](modules/S110_yara_check.sh)
- [modules/S13_weak_func_check.sh](modules/S13_weak_func_check.sh)
- [modules/S14_weak_func_radare_check.sh](modules/S14_weak_func_radare_check.sh)
- [modules/S15_radare_decompile_checks.sh](modules/S15_radare_decompile_checks.sh)
- [modules/S16_ghidra_decompile_checks.sh](modules/S16_ghidra_decompile_checks.sh)
- [modules/S17_cwe_checker.sh](modules/S17_cwe_checker.sh)
- [modules/S18_capa_checker.sh](modules/S18_capa_checker.sh)
- [modules/S36_lighttpd.sh](modules/S36_lighttpd.sh)
- [modules/S95_interesting_files_check.sh](modules/S95_interesting_files_check.sh)

</details>



This document describes how EMBA analyzes binary files for security vulnerabilities across various CPU architectures. Binary analysis focuses on identifying potentially unsafe function usage patterns, weak protections, and exploitation vectors in ELF executables found in firmware images.

## Overview

EMBA employs multiple complementary approaches to binary analysis, with a focus on identifying unsafe functions and patterns that could lead to memory corruption, command injection, or other security vulnerabilities. The system analyzes binary files across various architectures by examining their use of potentially dangerous C functions such as `strcpy`, `system`, `sprintf`, and others.

```mermaid
flowchart TD
    subgraph "Binary Analysis Pipeline"
        fw["Firmware ELF Files"]
        s13["S13: Objdump Analysis"]
        s14["S14: Radare2 Analysis"]
        s15["S15: Radare2 Decompilation"]
        s16["S16: Ghidra Decompilation"]
        s17["S17: CWE Checker"]
        s18["S18: CAPA Checker"]
        
        fw --> s13
        fw --> s14
        fw --> s15
        fw --> s16
        fw --> s17
        fw --> s18
    end
```

Sources: [modules/S13_weak_func_check.sh:25-165](), [modules/S14_weak_func_radare_check.sh:26-168](), [modules/S15_radare_decompile_checks.sh:24-94](), [modules/S16_ghidra_decompile_checks.sh:21-142](), [modules/S17_cwe_checker.sh:26-56](), [modules/S18_capa_checker.sh:19-86]()

## Analysis Modules

EMBA employs several complementary modules to analyze binary files for vulnerabilities:

| Module | Tool | Description |
|--------|------|-------------|
| **S13** | `objdump` | Primary disassembly analysis to identify vulnerable function calls [modules/S13_weak_func_check.sh:17-20](). |
| **S14** | `radare2` | Secondary analysis used as a fallback or for specific architectures like Hexagon [modules/S14_weak_func_radare_check.sh:18-21](). |
| **S15** | `r2dec` | Radare2-based decompilation and analysis [modules/S15_radare_decompile_checks.sh:16-18](). |
| **S16** | `Ghidra` | High-level decompilation followed by `semgrep` analysis of the C source [modules/S16_ghidra_decompile_checks.sh:16-19](). |
| **S17** | `cwe-checker` | Uses Ghidra to find bug classes like integer overflows or vicious functions [modules/S17_cwe_checker.sh:18-21](). |
| **S18** | `capa` | Identifies binary capabilities (e.g., "executes shell", "opens socket") [modules/S18_capa_checker.sh:16-18](). |

```mermaid
sequenceDiagram
    participant S13 as "S13: Objdump"
    participant S14 as "S14: Radare2"
    participant S16 as "S16: Ghidra/Semgrep"
    
    Note over S13: Primary analysis
    S13->>S14: Falls back if objdump fails
    S14->>S16: Wait for S13/S14 results
    Note over S16: Decompiles top risky binaries
```

Sources: [modules/S13_weak_func_check.sh:40-44](), [modules/S14_weak_func_radare_check.sh:40-44](), [modules/S16_ghidra_decompile_checks.sh:51-55]()

## Vulnerable Function Detection

EMBA analyzes binaries for calls to potentially dangerous functions defined in `functions.cfg` [modules/S13_weak_func_check.sh:51-52]().

### Architecture-Specific Patterns
EMBA uses specific assembly patterns to detect function calls across different architectures:
- **x86/x86-64**: `call <function>` [modules/S13_weak_func_check.sh:469-514]()
- **ARM**: `bl <function>` [modules/S13_weak_func_check.sh:76-84]()
- **MIPS**: `l[wd] <function>(gp)` [modules/S13_weak_func_check.sh:85-89]()
- **PowerPC**: `bl <function>` [modules/S13_weak_func_check.sh:90-93]()

### Detailed Function Analysis Logic
For functions like `strcpy`, EMBA doesn't just count hits; it checks for safety patterns:
1. **Safety Checks**: Searches for `strlen` calls near `strcpy` to see if the developer attempted to check buffer sizes [modules/S15_radare_decompile_checks.sh:122-125]().
2. **Error Handling**: For `mmap`, it checks if the return value is compared against `MAP_FAILED` (`0xffffffff` or `0xffffffffffffffff`) [modules/S13_weak_func_check.sh:153-154]().
3. **Networking Context**: Uses `readelf` to check if the binary imports networking functions like `bind`, `socket`, or `accept` [modules/S15_radare_decompile_checks.sh:104-104]().

Sources: [modules/S13_weak_func_check.sh:62-117](), [modules/S14_weak_func_radare_check.sh:61-120](), [modules/S15_radare_decompile_checks.sh:57-71]()

## Advanced Decompilation Analysis

### S16: Ghidra and Semgrep
This module takes the analysis to a higher level by decompiling binaries and running `semgrep` on the resulting pseudo-C code.
- **Haruspex Integration**: Uses the `Haruspex.java` Ghidra script to automate decompilation [modules/S16_ghidra_decompile_checks.sh:16-19]().
- **Filtering**: To save time, it targets binaries identified as "interesting" by S13/S14 (those using `strcpy` or `system`) and avoids standard Linux files found in `base_linux_files.cfg` [modules/S16_ghidra_decompile_checks.sh:73-100]().
- **Runtime Limits**: Since decompilation is slow, it uses `S16_MIN_RUNTIME` and `MAX_EXT_CHECK_BINS` to prevent the scan from stalling [modules/S16_ghidra_decompile_checks.sh:60-62]().

### S17: cwe-checker
`S17_cwe_checker` runs a specialized tool to find specific CWE patterns (e.g., Integer Overflows, Null Pointer Dereferences).
- **Architecture Support**: Focuses on ELF binaries [modules/S17_cwe_checker.sh:90-91]().
- **Memory Throttling**: Limits memory usage to half of `TOTAL_MEMORY` to prevent system crashes during intensive Ghidra operations [modules/S17_cwe_checker.sh:163-163]().

Sources: [modules/S16_ghidra_decompile_checks.sh:119-141](), [modules/S17_cwe_checker.sh:127-135]()

## Behavior and Pattern Matching

### S18: CAPA Checker
`capa` detects capabilities in executable files. While originally a Windows-centric tool, EMBA applies it to Linux ELF binaries.
- **ATT&CK Mapping**: EMBA parses `capa` output to identify MITRE ATT&CK techniques and injects direct links to the framework [modules/S18_capa_checker.sh:122-126]().
- **Architecture Throttling**: Currently restricted to x86-based architectures [modules/S18_capa_checker.sh:16-17]().

### S110: YARA Rules
EMBA scans the entire extracted firmware directory with a combined set of YARA rules located in `external/yara/`.
- **Implementation**: It combines all `.yar` files into a single `dir-combined.yara` for efficiency [modules/S110_yara_check.sh:44-46]().
- **Parallelism**: Uses `yara -p` to leverage multiple CPU cores [modules/S110_yara_check.sh:49-49]().

Sources: [modules/S18_capa_checker.sh:88-129](), [modules/S110_yara_check.sh:41-50]()

## Password Cracking (S109)

EMBA attempts to crack identified password hashes using John the Ripper (JTR).
- **Data Flow**: It aggregates hashes found by `S107` (deep search) and `S108` (STACS) [modules/S109_jtr_local_pw_cracking.sh:48-52]().
- **Execution**: Runs `john` with a default timeout of 3600 seconds [modules/S109_jtr_local_pw_cracking.sh:39-39]().
- **Wordlist**: Uses a custom wordlist from `CONFIG_DIR/jtr_wordlist.txt` if available [modules/S109_jtr_local_pw_cracking.sh:41-41]().

Sources: [modules/S109_jtr_local_pw_cracking.sh:101-129]()

## Configuration and Dependencies

Binary analysis relies on several key configuration files and external tools:

| Configuration File | Purpose |
|--------------------|---------|
| `functions.cfg` | List of vulnerable C functions to search for [modules/S13_weak_func_check.sh:51](). |
| `interesting_binaries.cfg` | List of binaries (like `gcc`, `gdb`) that indicate a development environment [modules/S95_interesting_files_check.sh:140-140](). |
| `interesting_post_binaries.cfg` | Tools useful for post-exploitation (e.g., `wget`, `nc`) [modules/S95_interesting_files_check.sh:176-176](). |

### Tool Installation
The `I13_disasm.sh` installer script manages the setup of `binutils` (for `objdump`), `radare2`, `r2dec`, and `capa` [installer/I13_disasm.sh:17-136]().

Sources: [modules/S95_interesting_files_check.sh:17-18](), [installer/I13_disasm.sh:17-18]()

## Performance and Resource Management

Binary analysis is the most resource-intensive phase of an EMBA scan. To manage this:
- **Max PIDs Protection**: All modules use `max_pids_protection` to limit the number of concurrent background processes [modules/S13_weak_func_check.sh:116-116]().
- **Wait Mechanisms**: Modules like S14 and S16 wait for earlier results to avoid redundant work [modules/S14_weak_func_radare_check.sh:43-44]().
- **Memory Limits**: Intensive tools like `yara` and `cwe-checker` have `ulimit` or internal memory constraints applied [modules/S110_yara_check.sh:48-50](), [modules/S17_cwe_checker.sh:163-163]().

Sources: [modules/S13_weak_func_check.sh:116-119](), [modules/S14_weak_func_radare_check.sh:119-122](), [modules/S17_cwe_checker.sh:135-135]()

---

# Page: Network Service Analysis

# Network Service Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [helpers/emba.svg](helpers/emba.svg)
- [helpers/embark.svg](helpers/embark.svg)
- [helpers/favicon.png](helpers/favicon.png)
- [helpers/firmware_map_base.html](helpers/firmware_map_base.html)
- [helpers/helpers_emba_system_emulation.sh](helpers/helpers_emba_system_emulation.sh)
- [helpers/l23_vnc_msf_check.rc](helpers/l23_vnc_msf_check.rc)
- [helpers/l35_msf_check.rc](helpers/l35_msf_check.rc)
- [launcher](launcher)
- [modules/L15_emulated_checks_nmap.sh](modules/L15_emulated_checks_nmap.sh)
- [modules/L20_snmp_checks.sh](modules/L20_snmp_checks.sh)
- [modules/L22_upnp_hnap_checks.sh](modules/L22_upnp_hnap_checks.sh)
- [modules/L23_vnc_checks.sh](modules/L23_vnc_checks.sh)
- [modules/L25_web_checks.sh](modules/L25_web_checks.sh)
- [modules/L35_metasploit_check.sh](modules/L35_metasploit_check.sh)
- [modules/L99_cleanup.sh](modules/L99_cleanup.sh)

</details>



## Purpose and Scope

This document describes EMBA's network service analysis capabilities, which test network services in emulated firmware environments. The analysis identifies open network services, performs basic enumeration, and conducts vulnerability tests against discovered services. This functionality is implemented primarily through the live emulation ("L") modules that operate on running firmware in QEMU-based emulation.

For information about the emulation process itself, see [Dynamic Analysis through Emulation](3.3). For details on binary vulnerability analysis, see [Binary Analysis](4.2).

## Overview

Network service analysis in EMBA builds upon the system emulation module (L10) which creates a running instance of the firmware. Once the firmware is successfully emulated with network connectivity, EMBA performs a series of automated tests against network services detected on the device.

The network service analysis workflow consists of the following steps:

1. Confirm the emulated system is online and responsive.
2. Scan for open network ports and identify services (L15).
3. Perform protocol-specific testing based on discovered services (L20, L22, L23, L25).
4. Test for vulnerabilities in each identified service using automated frameworks (L35).
5. Correlate findings with static analysis results for comprehensive reporting.

### System Orchestration Diagram

The following diagram bridges the high-level analysis phases to the specific shell script entities responsible for execution.

Title: Network Analysis Module Orchestration
```mermaid
flowchart TB
    subgraph "Phase 1: Environment Setup"
        L10["L10_system_emulation.sh"]
    end
    
    subgraph "Phase 2: Discovery"
        L15["L15_emulated_checks_nmap.sh"]
    end
    
    subgraph "Phase 3: Specialized Testing"
        L20["L20_snmp_checks.sh"]
        L22["L22_upnp_hnap_checks.sh"]
        L23["L23_vnc_checks.sh"]
        L25["L25_web_checks.sh"]
        L35["L35_metasploit_check.sh"]
    end
    
    subgraph "Phase 4: Teardown"
        L99["L99_cleanup.sh"]
    end
    
    L10 -->|"SYS_ONLINE=1"| L15
    L15 -->|"NMAP_PORTS_SERVICES_ARR"| L20
    L15 -->|"NMAP_PORTS_SERVICES_ARR"| L22
    L15 -->|"NMAP_PORTS_SERVICES_ARR"| L23
    L15 -->|"NMAP_PORTS_SERVICES_ARR"| L25
    L15 -->|"NMAP_PORTS_SERVICES_ARR"| L35
    L35 --> L99
```
Sources: [modules/L15_emulated_checks_nmap.sh:20-41](), [modules/L25_web_checks.sh:20-47](), [modules/L35_metasploit_check.sh:20-57](), [modules/L22_upnp_hnap_checks.sh:20-57](), [modules/L20_snmp_checks.sh:20-55](), [modules/L99_cleanup.sh:18-29]()

## Service Discovery with Nmap (L15)

The service discovery phase is handled by the `L15_emulated_checks_nmap` module. It uses Nmap to identify open ports and running services on the emulated device's IP address (`IP_ADDRESS_`).

### Key Features:
- **Port and Service Discovery**: Identifies open TCP/UDP ports and determines service names [modules/L15_emulated_checks_nmap.sh:84-90]().
- **Result Correlation**: Cross-references discovered services with static analysis results from `S09_CSV_LOG` [modules/L15_emulated_checks_nmap.sh:136-148]() and user-mode emulation logs from `S116_CSV_LOG` [modules/L15_emulated_checks_nmap.sh:150-161]().
- **CPE Detection**: Extracts Common Platform Enumeration (CPE) strings to identify hardware and OS details [modules/L15_emulated_checks_nmap.sh:97-122]().

The primary output of this module is the `NMAP_PORTS_SERVICES_ARR` array, which stores the discovered service mapping for use by subsequent L-modules [modules/L15_emulated_checks_nmap.sh:60-60]().

Sources: [modules/L15_emulated_checks_nmap.sh:44-163]()

## Web Service Analysis (L25)

The `L25_web_checks` module performs detailed testing of web servers. It is an experimental module activated via the `-Q` switch [modules/L25_web_checks.sh:17-18]().

### Analysis Components:
- **Screenshots**: Uses `chrome-headless-shell` to capture visual evidence of the web interface [modules/L25_web_checks.sh:38-39](), [modules/L25_web_checks.sh:170-209]().
- **SSL/TLS Security**: Invokes `testssl_check` to analyze certificate and protocol security [modules/L25_web_checks.sh:100-107]().
- **Vulnerability Scanning**: Runs `Nikto` with a 600-second timeout to find common misconfigurations [modules/L25_web_checks.sh:122-134]().
- **Web Access Crawler**: The `web_access_crawler` function attempts to access files identified during extraction (`ROOT_PATH`) to find unauthenticated resources [modules/L25_web_checks.sh:267-330]().

Sources: [modules/L25_web_checks.sh:20-48](), [modules/L25_web_checks.sh:50-168]()

## Specialized Service Checks (L20, L22, L23)

EMBA includes targeted modules for common embedded services:

| Module | Service | Key Tools/Functions | Description |
| :--- | :--- | :--- | :--- |
| **L20** | SNMP | `snmpwalk`, `snmp-check` | Tests "public"/"private" communities and checks for Firmadyne disclosure vulnerabilities (CVE-2016-1557/1559) [modules/L20_snmp_checks.sh:57-144](). |
| **L22** | UPnP/HNAP | `upnpc`, `curl` | Enumerates UPnP IGD devices and HNAP/JNAP endpoints for unauthenticated access [modules/L22_upnp_hnap_checks.sh:59-225](). |
| **L23** | VNC | `nmap --script=*vnc*` | Checks for VNC services and runs Metasploit VNC authentication scanners [modules/L23_vnc_checks.sh:20-99](). |

Sources: [modules/L20_snmp_checks.sh:20-55](), [modules/L22_upnp_hnap_checks.sh:20-57](), [modules/L23_vnc_checks.sh:20-59]()

## Automated Exploitation with Metasploit (L35)

The `L35_metasploit_check` module uses the Metasploit Framework to automate vulnerability verification.

### Execution Flow:
1. **Target Selection**: Extracts open ports from Nmap XML results in `ARCHIVE_PATH` [modules/L35_metasploit_check.sh:71-76]().
2. **Resource Script**: Executes `msfconsole` using `l35_msf_check.rc` [modules/L35_metasploit_check.sh:96-96]().
3. **Ruby Orchestration**: The RC script filters modules by category (Linux, Unix, Multi) [helpers/l35_msf_check.rc:79-84](), selects compatible payloads (e.g., `linux/mipsle/shell_bind_tcp`) [helpers/l35_msf_check.rc:36-63](), and performs `mod.check_simple` followed by `mod.exploit_simple` [helpers/l35_msf_check.rc:114-158]().
4. **Result Logging**: Verified vulnerabilities are logged to `metasploit-check-IP.txt` and correlated with the Metasploit CVE database (`MSF_DB_PATH`) [modules/L35_metasploit_check.sh:101-124]().

Sources: [modules/L35_metasploit_check.sh:60-151](), [helpers/l35_msf_check.rc:1-176]()

## Emulation Maintenance and Restart Mechanism

Network analysis is prone to crashing the emulated system. EMBA implements an auto-maintenance mechanism in `helpers_emba_system_emulation.sh`.

### Key Functions:
- **`restart_emulation`**: Checks if the IP is responsive via ping; if not, it kills the existing QEMU process, resets the network, and executes the `run.sh` script in the `ARCHIVE_PATH` [helpers/helpers_emba_system_emulation.sh:18-81]().
- **`reset_network_emulation`**: Flushes routes on `HOSTNETDEV_0`, brings down `TAPDEV_0`, and deletes the virtual interfaces to ensure a clean state [helpers/helpers_emba_system_emulation.sh:86-155]().
- **`stopping_emulation_process`**: Uses `pkill` to terminate `qemu-system-*` instances associated with the current `IMAGE_NAME` [helpers/helpers_emba_system_emulation.sh:103-103]().

Title: Emulation Recovery Logic
```mermaid
flowchart TD
    subgraph "Network Module Loop"
        L_MOD["L-Module execution"]
        ONLINE_CHECK["system_online_check()"]
    end
    
    subgraph "helpers_emba_system_emulation.sh"
        RESTART["restart_emulation()"]
        STOP["stopping_emulation_process()"]
        NET_RESET["reset_network_emulation()"]
        RUN_SH["./run.sh &"]
    end
    
    L_MOD --> ONLINE_CHECK
    ONLINE_CHECK -- "Failed" --> RESTART
    RESTART --> STOP
    STOP --> NET_RESET
    NET_RESET --> RUN_SH
    RUN_SH --> ONLINE_CHECK
    ONLINE_CHECK -- "Success" --> L_MOD
```
Sources: [helpers/helpers_emba_system_emulation.sh:18-51](), [helpers/helpers_emba_system_emulation.sh:52-81](), [helpers/helpers_emba_system_emulation.sh:86-104]()

---

# Page: Credential and Configuration Checks

# Credential and Configuration Checks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/deep_key_search.cfg](config/deep_key_search.cfg)
- [config/password_regex.cfg](config/password_regex.cfg)
- [modules/S05_firmware_details.sh](modules/S05_firmware_details.sh)
- [modules/S100_command_inj_check.sh](modules/S100_command_inj_check.sh)
- [modules/S106_deep_key_search.sh](modules/S106_deep_key_search.sh)
- [modules/S107_deep_password_search.sh](modules/S107_deep_password_search.sh)
- [modules/S108_stacs_password_search.sh](modules/S108_stacs_password_search.sh)
- [modules/S35_http_file_check.sh](modules/S35_http_file_check.sh)
- [modules/S40_weak_perm_check.sh](modules/S40_weak_perm_check.sh)
- [modules/S45_pass_file_check.sh](modules/S45_pass_file_check.sh)
- [modules/S50_authentication_check.sh](modules/S50_authentication_check.sh)
- [modules/S55_history_file_check.sh](modules/S55_history_file_check.sh)
- [modules/S60_cert_file_check.sh](modules/S60_cert_file_check.sh)
- [modules/S65_config_file_check.sh](modules/S65_config_file_check.sh)
- [modules/S75_network_check.sh](modules/S75_network_check.sh)
- [modules/S80_cronjob_check.sh](modules/S80_cronjob_check.sh)
- [modules/S90_mail_check.sh](modules/S90_mail_check.sh)

</details>



The credential and configuration check modules in EMBA are designed to identify sensitive data, hardcoded secrets, weak system configurations, and authentication flaws within the extracted firmware filesystem. These modules leverage pattern matching, configuration file scanning, and external security tools to detect risks that could lead to unauthorized access or privilege escalation.

## Overview of Check Modules

EMBA employs a series of `S` (Static) modules to scan the filesystem for various classes of sensitive information.

### Authentication and User Management
*   **`S45_pass_file_check`**: Scans for password-related files (e.g., `passwd`, `shadow`) using `pass_files.cfg` [modules/S45_pass_file_check.sh:31-35](). It extracts root accounts and identifies entries that contain plaintext passwords or weak configurations [modules/S45_pass_file_check.sh:57-87](). It also analyzes `sudoers` files and identifies users who have successfully used `sudo` in the past [modules/S45_pass_file_check.sh:41-48]().
*   **`S50_authentication_check`**: A comprehensive module based on `lynis` that checks for:
    *   Accounts with UID 0 (root privileges) [modules/S50_authentication_check.sh:129-155]().
    *   Non-unique UIDs or group names [modules/S50_authentication_check.sh:157-210]().
    *   Shadow file hash types (MD5, Blowfish, SHA-256, SHA-512) [modules/S50_authentication_check.sh:98-120]().
    *   PAM (Pluggable Authentication Modules) configurations and sudoer permissions [modules/S50_authentication_check.sh:46-57]().

### Permission and System Hardening
*   **`S40_weak_perm_check`**: Identifies files with dangerous permissions, specifically focusing on `setuid` and `setgid` binaries [modules/S40_weak_perm_check.sh:39-40](). It cross-references `setuid` binaries against the **GTFOBins** database to highlight potential privilege escalation vectors [modules/S40_weak_perm_check.sh:56-61](). It also flags world-writable files and weak permissions on `init.d`/`rc.d` scripts [modules/S40_weak_perm_check.sh:41-51]().

### Secret and Key Discovery
*   **`S60_cert_file_check`**: Searches for certificates and private keys using `cert_files.cfg`. It uses `openssl` to parse certificate metadata, specifically checking for expired certificates or those expiring within a 2-year window [modules/S60_cert_file_check.sh:49-58]().
*   **`S106_deep_key_search`**: Performs a recursive grep across the firmware for high-interest strings defined in `deep_key_search.cfg` [modules/S106_deep_key_search.sh:27-38](). It generates detailed logs for each file containing matches, including context lines [modules/S106_deep_key_search.sh:65-71]().
*   **`S107_deep_password_search`**: Searches for password hash patterns using regex defined in `password_regex.cfg` [modules/S107_deep_password_search.sh:23-29]().
*   **`S108_stacs_password_search`**: Integrates the **STACS** (Static Token and Credential Scanner) engine to find credentials using community rulesets [modules/S108_stacs_password_search.sh:20-36]().

### Service and Application Configurations
*   **`S35_http_file_check`**: Scans for web server configurations (Apache, Nginx, Lighttpd) and PHP settings (`php.ini`) [modules/S35_http_file_check.sh:125-180]().
*   **`S65_config_file_check`**: General scan for configuration files (`*.cfg`, `*.conf`) and specific analysis of `fstab` to find hardcoded credentials used for mounting filesystems [modules/S65_config_file_check.sh:55-86]().
*   **`S55_history_file_check`**: Locates shell history files (e.g., `.bash_history`) which may contain sensitive commands or passwords entered in the CLI [modules/S55_history_file_check.sh:19-38]().

Sources: [modules/S50_authentication_check.sh:22-82](), [modules/S40_weak_perm_check.sh:20-130](), [modules/S106_deep_key_search.sh:20-42](), [modules/S60_cert_file_check.sh:19-117](), [modules/S45_pass_file_check.sh:19-109]()

## Data Flow: Credential Extraction

The following diagram illustrates how EMBA moves from raw firmware files to identified security issues.

**Credential Analysis Pipeline**
```mermaid
graph TD
    subgraph "Filesystem Space"
        F["Firmware Root"] --> P["/etc/passwd"]
        F --> S["/etc/shadow"]
        F --> C["Config Files (.cfg, .ini)"]
    end

    subgraph "Code Entity Space"
        P -->|"mod_path"| S45["S45_pass_file_check"]
        S -->|"grep hashes"| S50["S50_authentication_check::search_shadow"]
        C -->|"config_find"| S65["S65_config_file_check::scan_config"]
        F -->|"grep -r"| S106["S106_deep_key_search::deep_key_search"]
    end

    subgraph "Output Space"
        S45 -->|"write_csv_log"| CSV["Module CSV Logs"]
        S50 -->|"print_output"| LOG["Main Log File"]
        S106 -->|"write_link"| HTML["HTML Report (Links)"]
    end
```
Sources: [modules/S45_pass_file_check.sh:39-55](), [modules/S50_authentication_check.sh:95-120](), [modules/S106_deep_key_search.sh:56-71](), [modules/S65_config_file_check.sh:37-53]()

## Implementation Details

### Configuration-Driven Discovery
Many modules rely on external configuration files to define their search scope. This allows EMBA to be easily updated without modifying the core logic.

| Module | Config File | Purpose |
| :--- | :--- | :--- |
| `S05` | `release_files.cfg` | Identify OS/Vendor release info [modules/S05_firmware_details.sh:77]() |
| `S45` | `pass_files.cfg` | List of sensitive password files [modules/S45_pass_file_check.sh:31]() |
| `S60` | `cert_files.cfg` | Patterns for certificate/key files [modules/S60_cert_file_check.sh:25]() |
| `S106` | `deep_key_search.cfg` | Strings for deep recursive grep [modules/S106_deep_key_search.sh:27]() |
| `S107` | `password_regex.cfg` | Regex patterns for hash types [modules/S107_deep_password_search.sh:23]() |

### Threading and Performance
EMBA utilizes multi-processing to handle large filesystems efficiently.
1.  **Module Level**: `S50_authentication_check` can run its sub-functions (e.g., `user_zero`, `search_shadow`) in parallel using the `&` operator and `wait_for_pid` when `THREADED` is enabled [modules/S50_authentication_check.sh:31-74]().
2.  **Command Level**: Modules like `S40` and `S107` use `xargs -P 16` to parallelize file operations like `md5sum` or `grep` across 16 CPU cores [modules/S40_weak_perm_check.sh:39-51](), [modules/S107_deep_password_search.sh:29]().

### Deep Key Search Logic
The `S106_deep_key_search` module is particularly intensive. It builds a complex `grep` command using multiple `-e` patterns from the config file [modules/S106_deep_key_search.sh:52-54](). For every matching file, it generates a standalone log file in `${LOG_PATH_MODULE}` containing the matched lines and their line numbers [modules/S106_deep_key_search.sh:65-83]().

**Deep Key Search Logic Flow**
```mermaid
flowchart TD
    Start["S106_deep_key_search"] --> Load["Load deep_key_search.cfg"]
    Load --> BuildGrep["Build lGREP_PATTERN_COMMAND_ARR"]
    BuildGrep --> RunGrep["grep -r -l (Find matching files)"]
    RunGrep --> LoopFiles{"For each file?"}
    LoopFiles -- Yes --> Extract["Extract context (grep -A 2)"]
    Extract --> WriteLog["Write to deep_key_search_FILENAME.txt"]
    WriteLog --> LoopFiles
    LoopFiles -- No --> Reporter["deep_key_reporter (Summarize counts)"]
    Reporter --> End["Module End"]
```
Sources: [modules/S106_deep_key_search.sh:20-42](), [modules/S106_deep_key_search.sh:44-85](), [modules/S106_deep_key_search.sh:87-111]()

## Key Functions and Entities

| Function | File | Description |
| :--- | :--- | :--- |
| `search_shadow` | `S50_authentication_check.sh` | Identifies hash algorithms in shadow files [modules/S50_authentication_check.sh:84-127]() |
| `user_zero` | `S50_authentication_check.sh` | Searches for non-root users with UID 0 [modules/S50_authentication_check.sh:129-155]() |
| `release_info` | `S05_firmware_details.sh` | Prints OS version details from release files [modules/S05_firmware_details.sh:71-99]() |
| `check_fstab` | `S65_config_file_check.sh` | Scans fstab for `username` or `password` strings [modules/S65_config_file_check.sh:55-86]() |
| `web_file_search` | `S35_http_file_check.sh` | Searches for web assets (html, php, cgi) via `P99_CSV_LOG` [modules/S35_http_file_check.sh:87-105]() |

Sources: [modules/S50_authentication_check.sh:22-155](), [modules/S05_firmware_details.sh:71-99](), [modules/S65_config_file_check.sh:55-86](), [modules/S35_http_file_check.sh:87-105]()

---

# Page: SBOM Generation

# SBOM Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/banner/ICS-Edt-v1.4.0.txt](config/banner/ICS-Edt-v1.4.0.txt)
- [config/banner/Summertime-v1.4.2.txt](config/banner/Summertime-v1.4.2.txt)
- [config/banner/White_rabbit-v1.4.1.txt](config/banner/White_rabbit-v1.4.1.txt)
- [config/bin_version_identifiers/README.md](config/bin_version_identifiers/README.md)
- [config/bin_version_identifiers/log4j-core.json](config/bin_version_identifiers/log4j-core.json)
- [config/dependencytrack.env.template](config/dependencytrack.env.template)
- [config/distri_id.cfg](config/distri_id.cfg)
- [helpers/helpers_emba_sbom_helpers.sh](helpers/helpers_emba_sbom_helpers.sh)
- [modules/F14_tag_builder.sh](modules/F14_tag_builder.sh)
- [modules/F15_cyclonedx_sbom.sh](modules/F15_cyclonedx_sbom.sh)
- [modules/Q20_dependency_track_connector.sh](modules/Q20_dependency_track_connector.sh)
- [modules/S06_distribution_identification.sh](modules/S06_distribution_identification.sh)
- [modules/S08_main_package_sbom.sh](modules/S08_main_package_sbom.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_alpine_apk_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_alpine_apk_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_bsd_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_bsd_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_c_conanfile_txt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_c_conanfile_txt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_deb_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_deb_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_debian_pkg_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_debian_pkg_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_java_archives_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_java_archives_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_nodejs_pcklockparser.sh](modules/S08_main_package_sbom_modules/S08_submodule_nodejs_pcklockparser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_openwrt_ipk_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_openwrt_ipk_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_openwrt_pkg_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_openwrt_pkg_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_perl_cpan_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_perl_cpan_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_php_composer_lock.sh](modules/S08_main_package_sbom_modules/S08_submodule_php_composer_lock.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_pip_package_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_pip_package_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_pipfile_lock.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_pipfile_lock.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_poetry_lock_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_poetry_lock_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_python_requirements_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_python_requirements_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_rpm_package_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_rpm_package_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_rpm_pkg_mgmt_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_rpm_pkg_mgmt_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_ruby_gem_archive_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_ruby_gem_archive_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_rust_cargo_lock_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_rust_cargo_lock_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_sinamics_version_xml_parser.sh](modules/S08_main_package_sbom_modules/S08_submodule_sinamics_version_xml_parser.sh)
- [modules/S08_main_package_sbom_modules/S08_submodule_windows_exifparser.sh](modules/S08_main_package_sbom_modules/S08_submodule_windows_exifparser.sh)
- [modules/S09_firmware_base_version_check.sh](modules/S09_firmware_base_version_check.sh)
- [modules/S116_qemu_version_detection.sh](modules/S116_qemu_version_detection.sh)
- [modules/S24_kernel_bin_identifier.sh](modules/S24_kernel_bin_identifier.sh)
- [modules/S25_kernel_check.sh](modules/S25_kernel_check.sh)
- [scan-profiles/default-sbom-vex.emba](scan-profiles/default-sbom-vex.emba)
- [scan-profiles/default-sbom.emba](scan-profiles/default-sbom.emba)
- [scan-profiles/quick-sbom.emba](scan-profiles/quick-sbom.emba)

</details>



## Purpose and Scope

This document explains how EMBA generates Software Bill of Materials (SBOM) for analyzed firmware. An SBOM is a formal, machine-readable inventory of software components and dependencies used in building the firmware. EMBA automatically identifies software components through various detection mechanisms—including package managers, static binary analysis, and emulation-based identification—and compiles this information into standardized formats like CycloneDX and SPDX.

## Overview of SBOM Generation

EMBA builds SBOMs by collecting component information across multiple analysis modules and consolidating it into a comprehensive CycloneDX SBOM using the `F15` module. The process handles component identification, metadata extraction, de-duplication, and format conversion.

```mermaid
flowchart TD
    subgraph "Detection Phase"
        S06["S06_distribution_identification\nOS distribution detection"]
        S08["S08_main_package_sbom\nPackage manager parsers"]
        S09["S09_firmware_base_version_check\nStatic binary analysis"]
        S24["S24_kernel_bin_identifier\nKernel identification"]
        S116["S116_qemu_version_detection\nEmulation-based detection"]
    end

    subgraph "Processing & Helpers"
        helpers["helpers_emba_sbom_helpers.sh\nCPE/PURL generation & Deduplication"]
        json_files["JSON Component Files\nIndividual component records"]
    end

    subgraph "Aggregation & Output"
        F15["F15_cyclonedx_sbom\nSBOM generator"]
        F21["F21_sbom_post_processing\nCleanup & Enrichment"]
        Q20["Q20_dependency_track_connector\nExternal Upload"]
    end

    S06 --> helpers
    S08 --> helpers
    S09 --> helpers
    S24 --> helpers
    S116 --> helpers
    
    helpers --> json_files
    json_files --> F15
    F15 --> F21
    F21 --> Q20
```

Sources: [modules/F15_cyclonedx_sbom.sh:20-50](), [helpers/helpers_emba_sbom_helpers.sh:1-15](), [modules/S08_main_package_sbom.sh:19-37](), [modules/Q20_dependency_track_connector.sh:19-54]()

## Component Detection Methods

EMBA uses multiple detection techniques to identify software components, with each technique contributing to a consolidated inventory.

### OS Distribution Identification
The `S06_distribution_identification.sh` module identifies the base Linux distribution (e.g., Debian, OpenWRT, Alpine) by examining files like `/etc/os-release`, `/etc/banner`, or `/etc/lsb-release` [modules/S06_distribution_identification.sh:52-60](). It uses patterns defined in `distri_id.cfg` to extract names and versions [config/distri_id.cfg:1-27]().

### Package Manager Parsers (S08)
The `S08_main_package_sbom.sh` module acts as a central environment that loads specialized sub-modules for various package managers [modules/S08_main_package_sbom.sh:27-37]().

| Sub-module | Target Technology |
|---|---|
| `S08_submodule_debian_pkg_mgmt_parser` | Debian/Ubuntu `dpkg` status files |
| `S08_submodule_rpm_package_parser` | RedHat/CentOS RPM databases |
| `S08_submodule_java_archives_parser` | Java `.jar`/`.war` (Manifest/POM) [modules/S08_main_package_sbom_modules/S08_submodule_java_archives_parser.sh:19-41]() |
| `S08_submodule_python_pip_package_mgmt_parser` | Python `pip`, `requirements.txt`, `Poetry` |
| `S08_submodule_node_js_package_lock_parser` | Node.js `package-lock.json` |
| `S08_submodule_rust_cargo_lock_parser` | Rust `Cargo.lock` |

Sources: [scan-profiles/default-sbom.emba:56-79](), [modules/S08_main_package_sbom.sh:47-58]()

### Static Binary Analysis (S09)
`S09_firmware_base_version_check.sh` performs static analysis on binaries that were not identified by package managers [modules/S09_firmware_base_version_check.sh:117-124](). It uses JSON-based rule files in `config/bin_version_identifiers/` to grep for version strings within binary files [modules/S09_firmware_base_version_check.sh:48-51]().

### Kernel Identification (S24 & S25)
`S24_kernel_bin_identifier.sh` locates the Linux kernel binary and extracts version information using `vmlinux-to-elf` [modules/S24_kernel_bin_identifier.sh:155-157](). `S25_kernel_check.sh` then analyzes kernel modules (`.ko` files) to determine version strings and license info [modules/S25_kernel_check.sh:98-115]().

### Emulation-Based Detection (S116)
`S116_qemu_version_detection.sh` analyzes logs from `S115_usermode_emulator`. It identifies components that only reveal version information when executed (e.g., running `busybox --help`) [modules/S116_qemu_version_detection.sh:130-143]().

## SBOM Data Structure and Helpers

The `helpers_emba_sbom_helpers.sh` script provides the core logic for building standardized component records.

### Metadata and Identifiers
EMBA generates both CPE and PURL identifiers for every component:
- **CPE Generation**: `build_cpe_identifier` constructs CPE 2.3 strings [helpers/helpers_emba_sbom_helpers.sh:656-681]().
- **PURL Generation**: `build_generic_purl` creates Package URLs based on the packaging system and architecture [helpers/helpers_emba_sbom_helpers.sh:303-332]().

### Deduplication and Merging
The `build_sbom_json_hashes_arr` function handles deduplication [helpers/helpers_emba_sbom_helpers.sh:72-88]().
1. **Hash Check**: If a component with the same SHA-512 hash, name, and version exists, it is skipped [helpers/helpers_emba_sbom_helpers.sh:127-138]().
2. **Merge Logic**: If the name and version match but the hash differs (e.g., the same library in two different paths), the paths are merged into a single component entry [helpers/helpers_emba_sbom_helpers.sh:143-155]().

### Confidence Levels
EMBA assigns a `CONFIDENCE_LEVEL` to detections (1=very-low to 4=high) [modules/S09_firmware_base_version_check.sh:66-67](). Emulation-based results typically default to level 3 [modules/S116_qemu_version_detection.sh:24]().

Sources: [helpers/helpers_emba_sbom_helpers.sh:27-66](), [helpers/helpers_emba_sbom_helpers.sh:72-187]()

## SBOM Compilation (F15)

The `F15_cyclonedx_sbom.sh` module is the final aggregator. It performs the following steps:
1. **Metadata Generation**: Sets BOM format (CycloneDX), spec version (1.5), and tool info [modules/F15_cyclonedx_sbom.sh:32-86]().
2. **Component Collection**: Aggregates all individual JSON files generated by detection modules [modules/F15_cyclonedx_sbom.sh:111-120]().
3. **Dependency Tree**: Integrates the dependency tree built in `S08` [modules/S08_main_package_sbom.sh:60-90](), [modules/F15_cyclonedx_sbom.sh:153-169]().
4. **Format Conversion**: Uses the `cyclonedx` CLI tool to convert the primary JSON output into XML, SPDX, and Protobuf formats [modules/F15_cyclonedx_sbom.sh:196-198]().

```mermaid
classDiagram
    class F15_cyclonedx_sbom {
        +lSBOM_SPEC_VERS: 1.5
        +lSBOM_FORMAT: CycloneDX
        +generate_metadata()
        +aggregate_components()
        +aggregate_dependencies()
    }
    class helpers_emba_sbom_helpers {
        +build_sbom_json_properties_arr()
        +build_sbom_json_hashes_arr()
        +build_generic_purl()
        +build_cpe_identifier()
    }
    F15_cyclonedx_sbom ..> helpers_emba_sbom_helpers : uses for normalization
```

Sources: [modules/F15_cyclonedx_sbom.sh:172-198](), [helpers/helpers_emba_sbom_helpers.sh:27-66]()

## Dependency Track Integration (Q20)

The `Q20_dependency_track_connector.sh` module allows for automated uploading of the generated SBOM to a Dependency Track instance [modules/Q20_dependency_track_connector.sh:19-25]().

- **Workflow**: It waits for `F15_cyclonedx_sbom` to finish [modules/Q20_dependency_track_connector.sh:40-45]().
- **Upload**: Uses `curl` to POST the SBOM to the Dependency Track API [modules/Q20_dependency_track_connector.sh:77-85]().
- **Enrichment**: It maps EMBA tags (from `F14_tag_builder.sh`) to Dependency Track project tags [modules/Q20_dependency_track_connector.sh:70-74]().
- **Feedback**: Provides a direct link to the project in the Dependency Track UI upon successful upload [modules/Q20_dependency_track_connector.sh:97-105]().

Sources: [modules/Q20_dependency_track_connector.sh:56-111]()

---

# Page: Reporting System

# Reporting System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_project.sh](check_project.sh)
- [config/banner/ICS-Edt-v1.4.0.txt](config/banner/ICS-Edt-v1.4.0.txt)
- [config/banner/Summertime-v1.4.2.txt](config/banner/Summertime-v1.4.2.txt)
- [config/banner/White_rabbit-v1.4.1.txt](config/banner/White_rabbit-v1.4.1.txt)
- [config/dependencytrack.env.template](config/dependencytrack.env.template)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [emba](emba)
- [helpers/base.html](helpers/base.html)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [helpers/style.css](helpers/style.css)
- [modules/F02_toolchain.sh](modules/F02_toolchain.sh)
- [modules/F14_tag_builder.sh](modules/F14_tag_builder.sh)
- [modules/F50_base_aggregator.sh](modules/F50_base_aggregator.sh)
- [modules/Q20_dependency_track_connector.sh](modules/Q20_dependency_track_connector.sh)
- [modules/S115_usermode_emulator.sh](modules/S115_usermode_emulator.sh)

</details>



The Reporting System in EMBA is responsible for collecting, aggregating, and presenting the results of all analyses performed on firmware images. This system consolidates findings from static analysis, emulation, and vulnerability scanning into comprehensive reports. It provides detailed logs for in-depth analysis, machine-readable CSV files, and interactive HTML reports for quick assessment of firmware security posture.

For information about vulnerability databases used by EMBA, see [Vulnerability Databases](#6.1).

## Reporting System Overview

The Reporting System takes inputs from other EMBA systems, aggregates results, and generates structured reports. The system consists of three main components:

1.  **Base Aggregator (F50)**: The central synthesis point for all module findings [modules/F50_base_aggregator.sh:20-42]().
2.  **HTML Report Pipeline**: A transformation engine that converts ANSI-colored terminal output into structured web reports [helpers/helpers_emba_html_generator.sh:64-73]().
3.  **Terminal UI (Status Bar)**: Real-time progress and status reporting during the analysis [helpers/helpers_emba_status_bar.sh]().

```mermaid
flowchart TD
    subgraph "Analysis Modules"
        P["P-Modules (Prep)"]
        S["S-Modules (Static)"]
        L["L-Modules (Live)"]
    end

    subgraph "Aggregators"
        F50["F50: Base Aggregator"]
        F02["F02: Toolchain Report"]
        F10["F10: License Summary"]
        F14["F14: Tag Builder"]
    end

    subgraph "Reporting Pipeline"
        ansi_conv["ANSI-to-HTML Converter"]
        ref_gen["REF/ANC Anchor Generator"]
        web_gen["Web Report Generator"]
    end

    P & S & L --> F50
    P & S & L --> F02
    P & S & L --> F10
    
    F50 & F02 & F10 --> ansi_conv
    ansi_conv --> ref_gen
    ref_gen --> web_gen

    subgraph "Final Outputs"
        html["index.html & Module HTMLs"]
        csv["CSV Summary Logs"]
        term["Terminal Status Bar"]
    end

    web_gen --> html
    F50 --> csv
    P & S & L --> term
```
Sources: [modules/F50_base_aggregator.sh:20-42](), [helpers/helpers_emba_html_generator.sh:19-62](), [helpers/helpers_emba_status_bar.sh]()

## Data Synthesis (F50 Base Aggregator)

The `F50_base_aggregator` function serves as the final data synthesis engine. It runs after analysis modules have completed, reading their logs and CSV outputs to build a high-level summary [modules/F50_base_aggregator.sh:20-42]().

### Aggregation Components
- **Firmware Overview**: Synthesizes vendor, version, and device notes, along with verified architecture and endianness detections [modules/F50_base_aggregator.sh:48-148]().
- **Hardening Summary**: Aggregates binary protection metrics (NX, Canary, RELRO, PIE) and identifies dangerous function usage [modules/F50_base_aggregator.sh:386-473]().
- **Configuration Issues**: Synthesizes findings related to weak permissions, authentication bypasses, SSH risks, and kernel security settings [modules/F50_base_aggregator.sh:299-380]().
- **Vulnerability Mapping**: Consolidates CVE and CWE counts identified across the filesystem [modules/F50_base_aggregator.sh:34-35]().

Sources: [modules/F50_base_aggregator.sh:20-473]()

## Toolchain and License Reporting

Beyond security vulnerabilities, EMBA provides specialized reports for forensic and compliance purposes:

- **F02 Toolchain Report**: Collects details useful for identifying or building a working toolchain for the firmware. It extracts kernel versions, GCC version strings from binaries, and identifies library versions (e.g., `libstdc++.so.6.*`) [modules/F02_toolchain.sh:19-67]().
- **F10 License Summary**: Aggregates license information found across the firmware to assist in legal compliance audits.
- **F14 Tag Builder**: Generates descriptive tags for the analysis run, facilitating categorization in the `EMBArk` frontend [modules/F14_tag_builder.sh]().

Sources: [modules/F02_toolchain.sh:19-67](), [modules/F14_tag_builder.sh]()

## HTML Report Generation Pipeline

EMBA features a sophisticated pipeline to turn standard terminal logs into a searchable, cross-linked web report.

### ANSI-to-HTML Conversion
The `add_color_tags` function uses `sed` to replace standard ANSI escape codes (e.g., `\x1b[31m` for red) with HTML `<span>` elements using CSS classes defined in `style.css` [helpers/helpers_emba_html_generator.sh:69-77](), [helpers/style.css:261-283]().

### Anchors and References
To allow deep-linking between different analysis modules, the system uses a tagging mechanism:
- **[REF] Tags**: The `add_link_tags` function parses logs for `[REF]` markers to create hyperlinks to other log files or external resources like CVE entries on NVD [helpers/helpers_emba_html_generator.sh:80-103](), [helpers/helpers_emba_html_generator.sh:54-55]().
- **[ANC] Anchors**: Used to mark specific locations within a log file for direct navigation [helpers/helpers_emba_html_generator.sh:64-65]().

### Web Report Structure
The report is built from `base.html`, which provides the navigation sidebar, logo, and search functionality [helpers/base.html:29-49](). Individual module logs are converted into separate HTML files and linked via the `index.html` dashboard [helpers/helpers_emba_html_generator.sh:23-25]().

Sources: [helpers/helpers_emba_html_generator.sh:64-184](), [helpers/style.css:16-300](), [helpers/base.html:1-97]()

## Terminal Status Bar

For real-time feedback, EMBA implements a terminal-based status bar UI. This component runs in the background, monitoring the analysis progress and displaying:
- Currently active modules.
- Elapsed time.
- Completion percentage based on the selected scan profile.
- System resource usage (via `max_pids_protection` logic) [helpers/helpers_emba_helpers.sh:104-135]().

Sources: [helpers/helpers_emba_status_bar.sh](), [helpers/helpers_emba_helpers.sh:104-135]()

## Code Entity Mapping

| System Name | Code Entity (Function/File) | Role |
| :--- | :--- | :--- |
| **Aggregator Entry** | `F50_base_aggregator()` | Entry point for result synthesis [modules/F50_base_aggregator.sh:20]() |
| **Report Pipeline** | `generate_report_file()` | Converts a single `.txt` log to `.html` [helpers/helpers_emba_html_generator.sh]() |
| **Toolchain ID** | `F02_toolchain()` | Collects build-environment metadata [modules/F02_toolchain.sh:19]() |
| **ANSI Parser** | `add_color_tags()` | Maps `\x1b` codes to `<span>` tags [helpers/helpers_emba_html_generator.sh:69]() |
| **Ref Resolver** | `add_link_tags()` | Creates hyperlinks for `[REF]` and `[ANC]` [helpers/helpers_emba_html_generator.sh:80]() |
| **Cleanup** | `cleaner()` | Final cleanup and status bar removal [helpers/helpers_emba_helpers.sh:151]() |

Sources: [modules/F50_base_aggregator.sh:20](), [helpers/helpers_emba_html_generator.sh:69-80](), [modules/F02_toolchain.sh:19](), [helpers/helpers_emba_helpers.sh:151]()

---

# Page: Vulnerability Databases

# Vulnerability Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/gcc_data_update.yml](.github/workflows/gcc_data_update.yml)
- [.github/workflows/known_exploited.yml](.github/workflows/known_exploited.yml)
- [.github/workflows/linux_kernel_data_update.yml](.github/workflows/linux_kernel_data_update.yml)
- [.github/workflows/metasploit_update.yml](.github/workflows/metasploit_update.yml)
- [.github/workflows/routersploit_update.yml](.github/workflows/routersploit_update.yml)
- [.github/workflows/snyk_update.yml](.github/workflows/snyk_update.yml)
- [.github/workflows/update_version.yml](.github/workflows/update_version.yml)
- [config/PS_PoC_results.csv](config/PS_PoC_results.csv)
- [config/Snyk_PoC_results.csv](config/Snyk_PoC_results.csv)
- [config/cve-blacklist.txt](config/cve-blacklist.txt)
- [config/cve-whitelist.txt](config/cve-whitelist.txt)
- [config/known_exploited_vulnerabilities.csv](config/known_exploited_vulnerabilities.csv)
- [config/pss_blacklist.txt](config/pss_blacklist.txt)
- [config/routersploit_cve-db.txt](config/routersploit_cve-db.txt)
- [config/routersploit_exploit-db.txt](config/routersploit_exploit-db.txt)
- [helpers/helpers_emba_internet_access.sh](helpers/helpers_emba_internet_access.sh)
- [helpers/helpers_emba_status_bar.sh](helpers/helpers_emba_status_bar.sh)
- [helpers/snyk_crawler.sh](helpers/snyk_crawler.sh)
- [installer/IF17_cve_bin_tool.sh](installer/IF17_cve_bin_tool.sh)
- [installer/IF20_nvd_feed.sh](installer/IF20_nvd_feed.sh)
- [installer/R00_emba_remove.sh](installer/R00_emba_remove.sh)
- [modules/F17_cve_bin_tool.sh](modules/F17_cve_bin_tool.sh)
- [modules/S118_busybox_verifier.sh](modules/S118_busybox_verifier.sh)
- [modules/S26_kernel_vuln_verifier.sh](modules/S26_kernel_vuln_verifier.sh)

</details>



This page documents the vulnerability databases used by EMBA for firmware security analysis. These databases provide critical information about known vulnerabilities, exploits, and proof of concept (PoC) code that EMBA uses during the analysis process to identify potential security issues in firmware.

## Database Overview

EMBA maintains several specialized vulnerability databases from different sources, each offering unique information to enhance the firmware security assessment process.

### Code to System Entity Mapping

The following diagram bridges the natural language concepts of vulnerability databases to the specific scripts and files within the EMBA codebase.

**Vulnerability Database Architecture**
```mermaid
flowchart TD
    subgraph "External Sources"
        msf["Metasploit Framework"]
        snyk["Snyk.io"]
        cisa["CISA KEV Catalog"]
        ps["Packet Storm Security"]
        nvd["NVD / EPSS"]
    end
    
    subgraph "EMBA Config & DB Files"
        msf_db["config/msf_cve-db.txt"]
        snyk_db["config/Snyk_PoC_results.csv"]
        cisa_db["config/known_exploited_vulnerabilities.csv"]
        ps_db["config/PS_PoC_results.csv"]
        nvd_db["external/nvd-json-data-feeds/"]
        epss_db["external/EPSS-data/"]
    end
    
    subgraph "Update & Install Logic"
        msf_update["helpers/metasploit_db_update.sh"]
        snyk_crawler["helpers/snyk_crawler.sh"]
        nvd_inst["installer/IF20_nvd_feed.sh"]
        cve_bin_inst["installer/IF17_cve_bin_tool.sh"]
    end
    
    msf --> msf_update --> msf_db
    snyk --> snyk_crawler --> snyk_db
    nvd --> nvd_inst --> nvd_db
    nvd --> nvd_inst --> epss_db
    
    subgraph "Analysis Modules"
        F17["F17_cve_bin_tool"]
        S26["S26_kernel_vuln_verifier"]
        S118["S118_busybox_verifier"]
    end
    
    msf_db & snyk_db & cisa_db & ps_db --> F17
    nvd_db --> F17
    nvd_db --> S26
    nvd_db --> S118
```

Sources:
- [helpers/snyk_crawler.sh:17-22]()
- [installer/IF20_nvd_feed.sh:18-25]()
- [modules/F17_cve_bin_tool.sh:20-25]()
- [modules/S26_kernel_vuln_verifier.sh:16-20]()

## Database Content and Formats

### Metasploit CVE Database
This database maps Metasploit modules to CVE identifiers, enabling EMBA to identify if a detected vulnerability has an available exploit in the Metasploit Framework.

*   **File**: `config/msf_cve-db.txt`
*   **Format**: Module path followed by associated CVE.
*   **Update Mechanism**: Automated via `.github/workflows/metasploit_update.yml` [1-51]().

### Snyk Proof of Concept Database
This database contains CVEs for which Snyk has identified proof of concept exploits. It is generated by crawling the Snyk vulnerability database.

*   **File**: `config/Snyk_PoC_results.csv` [1-10]()
*   **Format**: `CVE;advisory name;advisory URL;unknown PoC;Github PoC;Curl PoC;XML PoC;`
*   **Update Mechanism**: `helpers/snyk_crawler.sh` downloads advisories using `lynx` and parses them for PoC indicators like "GitHub PoC" or "curl http" [86-161]().

### CISA Known Exploited Vulnerabilities (KEV)
This database contains vulnerabilities that CISA has determined are actively exploited in the wild.

*   **File**: `config/known_exploited_vulnerabilities.csv` [1-8]()
*   **Format**: CSV including `cveID`, `product`, `vulnerabilityName`, and `cwes`.
*   **Integration**: Used to prioritize findings in the final reporting phase.

### PacketStorm Proof of Concept Database
Maps CVEs to exploits hosted on PacketStorm Security.

*   **File**: `config/PS_PoC_results.csv` [1-10]()
*   **Format**: `CVE;advisory name;advisory URL;exploit type (local/remote)`

### NVD and EPSS Data Feeds
EMBA utilizes the NVD JSON data feeds for general CVE metadata and the EPSS (Exploit Prediction Scoring System) for risk assessment.

*   **Location**: `external/nvd-json-data-feeds` and `external/EPSS-data` [53-66]().
*   **Installer**: `installer/IF20_nvd_feed.sh` clones these repositories and handles updates via `git pull` [44-63]().

Sources:
- [config/Snyk_PoC_results.csv:1-10]()
- [config/known_exploited_vulnerabilities.csv:1-8]()
- [config/PS_PoC_results.csv:1-10]()
- [helpers/snyk_crawler.sh:102-161]()
- [installer/IF20_nvd_feed.sh:44-66]()

## Integration with Analysis Modules

Vulnerability databases are not just static files; they are actively queried by various EMBA modules.

### F17: cve-bin-tool Integration
The `F17_cve_bin_tool` module is the primary aggregator for software vulnerabilities based on the generated SBOM.

*   **Logic**: It iterates through SBOM components, extracts vendor/product names, and queries the local CVE database [96-130]().
*   **Database Sync**: The module waits for the CVE database to be prepared via `tmp_state_data.log` before proceeding [84-93]().
*   **VEX Output**: Supports generating Vulnerability Exploitability eXchange (VEX) data for modern security workflows [33-35]().

### S26: Kernel Vulnerability Verifier
Specifically targets the Linux kernel by matching identified versions against the CVE database.

*   **Logic**: After `S24_kernel_bin_identifier` finishes [42](), `S26` extracts the kernel version and looks up specific CVE details [157-165]().
*   **Verification**: It attempts to verify vulnerabilities by checking kernel configurations and symbols [18-20]().

### S118: BusyBox Verifier
Identifies vulnerabilities in BusyBox by comparing the identified version and enabled applets against known CVEs.

*   **Logic**: It extracts BusyBox applets via emulation or static analysis [154-155]() and correlates them with the CVE database results stored in `CVE_DETAILS_PATH` [145-152]().

Sources:
- [modules/F17_cve_bin_tool.sh:51-130]()
- [modules/S26_kernel_vuln_verifier.sh:42-165]()
- [modules/S118_busybox_verifier.sh:145-155]()

## Database Maintenance and Workflows

### GitHub Actions for Automated Updates
EMBA maintains database currency through several GitHub Action workflows that run on schedules (typically weekly).

| Workflow File | Target Database | Frequency |
| :--- | :--- | :--- |
| `metasploit_update.yml` | `msf_cve-db.txt` | Weekly [5]() |
| `snyk_update.yml` | `Snyk_PoC_results.csv` | Scheduled |
| `known_exploited.yml` | `known_exploited_vulnerabilities.csv` | Scheduled |
| `linux_kernel_data_update.yml` | Kernel CVE mappings | Scheduled |

**Data Flow in Update Workflows**
```mermaid
sequenceDiagram
    participant GHA as GitHub Actions
    participant Ext as External Repo/API
    participant Helper as Update Script (e.g., snyk_crawler.sh)
    participant Repo as EMBA Repository
    
    GHA->>GHA: Trigger Schedule
    GHA->>Ext: Fetch Latest Data
    GHA->>Helper: Process & Format Data
    Helper->>Repo: Update config/*.csv
    GHA->>Repo: Create Automated Pull Request
```

### cve-bin-tool Maintenance
The `installer/IF17_cve_bin_tool.sh` script manages the installation and health of the `cve-bin-tool` database.

*   **Health Check**: It runs a "health check" query against a dummy CSV to ensure the database is populated correctly [51-77]().
*   **Import/Export**: Supports importing a pre-built `cve-database.db` from the installer directory to speed up setup [65-70]().
*   **Offline Support**: Configures `cve-bin-tool` for offline operation by populating the local cache [83-87]().

Sources:
- [.github/workflows/metasploit_update.yml:1-51]()
- [installer/IF17_cve_bin_tool.sh:51-100]()
- [helpers/helpers_emba_internet_access.sh:21-148]()

## Status and Reporting Integration
Vulnerability statistics are tracked in real-time and displayed in the EMBA status bar and final reports.

*   **Status Bar**: The `helpers/helpers_emba_status_bar.sh` module displays the progress of analysis and system load [18-104]().
*   **HTML Generation**: The `helpers/helpers_emba_html_generator.sh` script takes the aggregated CVE data and generates the "Vulnerability Overview" section of the report, including links to PoCs and Metasploit modules.

Sources:
- [helpers/helpers_emba_status_bar.sh:64-104]()

---

# Page: Extending EMBA

# Extending EMBA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [check_project.sh](check_project.sh)
- [config/ai_config.env.template](config/ai_config.env.template)
- [config/bin_version_identifiers/README.md](config/bin_version_identifiers/README.md)
- [config/bin_version_identifiers/log4j-core.json](config/bin_version_identifiers/log4j-core.json)
- [config/gpt_template.json](config/gpt_template.json)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [emba](emba)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [modules/F05_qs_resolver.sh](modules/F05_qs_resolver.sh)
- [modules/Q03_localai_connector.sh](modules/Q03_localai_connector.sh)
- [modules/S04_windows_basic_analysis.sh](modules/S04_windows_basic_analysis.sh)
- [modules/S12_binary_protection.sh](modules/S12_binary_protection.sh)
- [modules/S20_shell_check.sh](modules/S20_shell_check.sh)
- [modules/S21_python_check.sh](modules/S21_python_check.sh)
- [modules/S22_php_check.sh](modules/S22_php_check.sh)
- [modules/S23_lua_check.sh](modules/S23_lua_check.sh)
- [modules/S27_perl_check.sh](modules/S27_perl_check.sh)
- [modules/S28_java_check.sh](modules/S28_java_check.sh)
- [modules/template_module.sh](modules/template_module.sh)
- [scan-profiles/default-scan-AI.emba](scan-profiles/default-scan-AI.emba)

</details>



This page provides a comprehensive guide for developers who want to extend EMBA (Embedded Linux Analyzer) with new modules or functionality. It covers the module system architecture, how to create new modules, the AI integration pattern, and the linting workflow for developers.

## Module System Architecture

EMBA's modular architecture allows for easy extension with new functionality. The system consists of several module types that work together in a pipeline to analyze firmware images.

### Module Types

EMBA organizes modules into five distinct categories, each with a specific role in the analysis workflow:

```mermaid
flowchart LR
    subgraph "Module Types"
        P["P-modules\n(Preparation)"]
        S["S-modules\n(Static Analysis)"]
        L["L-modules\n(Live Emulation)"]
        F["F-modules\n(Result Aggregation)"]
        Q["Q-modules\n(AI Analysis)"]
    end
    
    P --> S
    S --> L
    S --> F
    L --> F
    F --> Q

    classDef moduleType stroke:#333,stroke-width:1px;
    class P,S,L,F,Q moduleType;
```

Sources: `[emba:83-109]()`, `[helpers/helpers_emba_print.sh:54-76]()`

- **P-modules**: Prepare the environment and extract firmware for analysis.
- **S-modules**: Perform static analysis on extracted firmware.
- **L-modules**: Execute dynamic analysis through emulation.
- **F-modules**: Aggregate results from various analyses.
- **Q-modules**: Apply AI techniques to analyze results.

## Creating New Modules

### Module Template and Conventions

New modules should be based on `modules/template_module.sh`. The following conventions are mandatory:

1.  **Naming**: Files must follow the pattern `[Type][Number]_[description].sh` (e.g., `S22_php_check.sh`). The main function must match the filename `[modules/S22_php_check.sh:21-21]()`.
2.  **Lifecycle**: Modules must call `module_log_init` at the start `[modules/S22_php_check.sh:22-22]()` and `module_end_log` at the end `[modules/S22_php_check.sh:50-50]()`.
3.  **Variable Prefixes**: Local variables must be prefixed with `l` (e.g., `local lPHP_SCRIPTS_ARR=()`) `[modules/S22_php_check.sh:26-26]()`.
4.  **Logging**: Use `module_title` and `sub_module_title` to organize output `[helpers/helpers_emba_print.sh:82-117]()`.

### Data Flow for New Modules

```mermaid
flowchart TD
    Init["module_log_init()"] --> Title["module_title()"]
    Title --> Dep["Dependency Check"]
    Dep --> Sub["sub_module_title()"]
    Sub --> Core["Core Logic (grep/tool)"]
    Core --> CSV["write_csv_log()"]
    CSV --> AI["write_csv_AI_tmp() (Optional)"]
    AI --> End["module_end_log()"]
```

Sources: `[modules/S22_php_check.sh:21-51]()`, `[helpers/helpers_emba_print.sh:54-117]()`

## Binary Version Identification

If extending EMBA's SBOM capabilities, you can add new identifiers in `config/bin_version_identifiers/`. These are JSON files used to detect software versions in binaries.

**JSON Format:**
- `grep_commands`: Array of strings to find the version in the binary.
- `version_extraction`: Regex to extract the version string.
- `parsing_mode`: Defines how the extracted string is handled.

Sources: `[config/bin_version_identifiers/README.md]()`, `[config/bin_version_identifiers/log4j-core.json]()`

## AI Integration Pattern

EMBA supports AI-assisted analysis (e.g., GPT-4 or LocalAI). To extend a module with AI support:

1.  **Generate Anchor**: Use `openssl rand -hex 8` to create a unique `lAI_ANCHOR` `[modules/S20_shell_check.sh:138-138]()`.
2.  **Priority System**: Assign a priority (`lGPT_PRIO_`). Higher numbers (e.g., 5) indicate more reliable findings, while common files (e.g., busybox) should have lower priority `[modules/S22_php_check.sh:117-154]()`.
3.  **Queue for AI**: Call `write_csv_AI_tmp` to add the finding to the AI processing queue `[modules/S20_shell_check.sh:146-146]()`.
4.  **HTML Anchors**: Use `write_anchor_AI` to insert a placeholder in the logs that `F05_qs_resolver.sh` will later replace with the AI response `[modules/S20_shell_check.sh:149-149]()`.

### AI Resolver Workflow

The `F05_qs_resolver.sh` module acts as the bridge between analysis results and AI responses.

```mermaid
flowchart TD
    S_Mod["S-Module finding"] -- "write_csv_AI_tmp" --> CSV["ai_question.csv.tmp"]
    CSV -- "F05_qs_resolver" --> Q03["Q03_localai_connector"]
    Q03 -- "AI Analysis" --> Response["AI Response File"]
    Response -- "gpt_resolver_csv" --> HTML["Final HTML Report"]
```

Sources: `[modules/F05_qs_resolver.sh:19-64]()`, `[modules/Q03_localai_connector.sh]()`

## Developer Tools and Linting

Before submitting code, developers must use `check_project.sh`. This script performs several checks:

- **Shellcheck**: Validates bash syntax and common errors `[check_project.sh:165-182]()`.
- **Formatting**: Checks for correct tab usage (no tabs allowed) and trailing spaces `[check_project.sh:184-213]()`.
- **Docker**: Validates `docker-compose.yml` configurations `[check_project.sh:150-163]()`.
- **JSON**: Validates the syntax of all JSON configuration files `[check_project.sh:102-111]()`.

### Strict Mode
EMBA supports a strict mode (`-S`) which uses `helpers/helpers_emba_load_strict_settings.sh` to catch unset variables and failed commands immediately `[check_project.sh:31-39]()`.

Sources: `[check_project.sh:1-222]()`, `[helpers/helpers_emba_load_strict_settings.sh]()`

## Adding New Installers
To add a new tool dependency, create a script in `installer/` and register it. The `installer.sh` script orchestrates these sub-installers to set up the environment `[check_project.sh:128-137]()`.

Sources: `[check_project.sh:23-23]()`, `[emba:141-141]()`

---

# Page: CI/CD and Testing

# CI/CD and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bash_syntax.yml](.github/workflows/bash_syntax.yml)
- [.github/workflows/check_project.yml](.github/workflows/check_project.yml)
- [.github/workflows/codacy.yml](.github/workflows/codacy.yml)
- [.github/workflows/default_install.yml](.github/workflows/default_install.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/link_checker.yml](.github/workflows/link_checker.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/shellcheck.yml](.github/workflows/shellcheck.yml)
- [.github/workflows/shfmt_checker.yml](.github/workflows/shfmt_checker.yml)
- [.github/workflows/trivy.yml](.github/workflows/trivy.yml)
- [.gitignore](.gitignore)
- [.lycheeignore](.lycheeignore)
- [AGENTS.md](AGENTS.md)
- [helpers/bash_syntax_checker.sh](helpers/bash_syntax_checker.sh)
- [tests/fixtures/test_config.cfg](tests/fixtures/test_config.cfg)
- [tests/helpers/defaults_helpers.bats](tests/helpers/defaults_helpers.bats)
- [tests/helpers/dependency_helpers.bats](tests/helpers/dependency_helpers.bats)
- [tests/helpers/helpers_helpers.bats](tests/helpers/helpers_helpers.bats)
- [tests/helpers/html_helpers.bats](tests/helpers/html_helpers.bats)
- [tests/helpers/path_helpers.bats](tests/helpers/path_helpers.bats)
- [tests/helpers/prepare_helpers.bats](tests/helpers/prepare_helpers.bats)
- [tests/helpers/print_helpers.bats](tests/helpers/print_helpers.bats)
- [tests/helpers/sbom_helpers.bats](tests/helpers/sbom_helpers.bats)
- [tests/helpers/status_bar_helpers.bats](tests/helpers/status_bar_helpers.bats)
- [tests/helpers/strict_settings_helpers.bats](tests/helpers/strict_settings_helpers.bats)
- [tests/mocks/mock_firmware.sh](tests/mocks/mock_firmware.sh)
- [tests/modules/module_logging.bats](tests/modules/module_logging.bats)
- [tests/run.sh](tests/run.sh)
- [tests/setup.bash](tests/setup.bash)

</details>



The EMBA project maintains high code quality and security standards through an extensive automated testing and continuous integration infrastructure. This system ensures that the complex Bash-based pipeline remains stable, modules interact correctly, and the codebase adheres to strict security and formatting guidelines.

The testing ecosystem is divided into three primary layers:
1.  **Local Linting**: Tools like `check_project.sh` for developer-side validation.
2.  **Unit Testing**: A `bats`-based framework for verifying helper functions and module logic.
3.  **GitHub Actions**: A comprehensive CI pipeline covering container builds, security scanning, and automated database updates.

### System Integration Overview

The following diagram illustrates how the different testing and CI components interact with the EMBA codebase and external environments.

**EMBA CI/CD Pipeline Flow**

```mermaid
graph TD
    subgraph "Developer Environment"
        DEV["Developer Code"]
        CP["check_project.sh"]
        RUN["tests/run.sh"]
        DEV --> CP
        DEV --> RUN
    end

    subgraph "GitHub Actions CI"
        direction TB
        SC["shellcheck.yml"]
        SF["shfmt_checker.yml"]
        SG["semgrep.yml"]
        BT["bash_syntax.yml"]
        TR["trivy.yml"]
        CD["codacy.yml"]
    end

    subgraph "Build & Integration"
        DI["docker-image.yml"]
        DI_BUILD["docker-compose build"]
        INST["default_install.yml"]
        EMBA_BIN["emba entrypoint"]
    end

    DEV -- "Push/PR" --> SC
    DEV -- "Push/PR" --> SF
    DEV -- "Push/PR" --> SG
    SC --> DI
    SF --> DI
    SG --> DI
    DI --> DI_BUILD
    DI_BUILD --> INST
    INST --> EMBA_BIN
```

**Sources:**
- `check_project.sh`
- `tests/run.sh`
- `.github/workflows/docker-image.yml` [1-49]()
- `.github/workflows/default_install.yml` [1-56]()

---

## Unit Testing with Bats

EMBA uses the **Bash Automated Testing System (bats)** to perform unit tests on its extensive library of helper functions and core logic. The framework is designed to mock firmware environments and verify that functions like path manipulation, version parsing, and SBOM generation behave as expected.

Key components of the unit test suite include:
*   **Test Runner**: `tests/run.sh` discovers and executes all `.bats` files [tests/run.sh:36-45]().
*   **Environment Setup**: `tests/setup.bash` provides `setup_emba_test_env` and `teardown_emba_test_env` to prepare the execution context [tests/helpers/dependency_helpers.bats:17-25]().
*   **Mocking**: `tests/mocks/mock_firmware.sh` contains the `create_mock_firmware` function to generate a safe, temporary filesystem structure for testing [tests/mocks/mock_firmware.sh:15-29]().

For details on writing and running unit tests, see [Unit Testing with Bats](#8.1).

**Sources:**
- `tests/run.sh` [1-52]()
- `tests/setup.bash`
- `tests/mocks/mock_firmware.sh` [1-30]()
- `tests/helpers/dependency_helpers.bats` [1-91]()

---

## GitHub Actions Workflows

EMBA leverages GitHub Actions for a wide array of automated tasks, ranging from code quality enforcement to daily security data updates.

### Code Quality and Linting
The CI pipeline enforces strict coding standards:
*   **ShellCheck**: Validates shell script best practices and identifies common bugs.
*   **shfmt**: Enforces a consistent 2-space indentation and formatting style [AGENTS.md:25-26]().
*   **Semgrep**: Performs Static Analysis Security Testing (SAST) to find potential vulnerabilities in the code [AGENTS.md:21-22]().
*   **Codacy**: Provides an additional layer of security analysis and integrates results into the GitHub Security tab [.github/workflows/codacy.yml:43-52]().

### Container and Security Scanning
*   **Docker Build**: Automatically builds the EMBA container image to ensure the `Dockerfile` and `docker-compose.yml` remain functional [.github/workflows/docker-image.yml:35-46]().
*   **Trivy**: Scans the resulting Docker image for container vulnerabilities every Monday [.github/workflows/trivy.yml:6-17]().

### Automated Updates
EMBA maintains several workflows that keep its internal vulnerability databases current, including updates for **Snyk**, **Metasploit**, **CISA KEV**, and **RouterSploit**.

For details on specific workflows, see [GitHub Actions Workflows](#8.2).

**Sources:**
- `.github/workflows/shfmt_checker.yml`
- `.github/workflows/semgrep.yml` [1-54]()
- `.github/workflows/trivy.yml` [1-57]()
- `.github/workflows/codacy.yml` [1-65]()
- `AGENTS.md` [16-33]()

---

## Developer Tools

To streamline the development process and ensure PRs pass CI, EMBA provides local validation tools.

### check_project.sh
This is the primary linting tool for developers. It runs **ShellCheck** and **Semgrep** across all `.sh` files in the repository. It supports a `--fast` flag for quicker iterations during active development [AGENTS.md:21-23]().

### strict_settings_helpers.sh
EMBA implements a "strict mode" that can be toggled via the `-S` flag. This ensures that modules fail early if they encounter unset variables or unhandled command failures, facilitating more robust testing during development [AGENTS.md:31-33]().

**Sources:**
- `check_project.sh`
- `AGENTS.md` [4-15]()
- `helpers/helpers_emba_strict_settings.sh`

---

## Mapping Testing Entities to Code

The following diagram maps high-level testing concepts to the specific scripts and files that implement them.

**Testing Entity Mapping**

```mermaid
classDiagram
    class UnitTestFramework {
        +tests/run.sh
        +tests/setup.bash
        +tests/mocks/mock_firmware.sh
    }
    class LintingTools {
        +check_project.sh
        +helpers/bash_syntax_checker.sh
        +shfmt
    }
    class GitHubWorkflows {
        +.github/workflows/shellcheck.yml
        +.github/workflows/semgrep.yml
        +.github/workflows/trivy.yml
        +.github/workflows/docker-image.yml
    }
    class CodeConventions {
        +AGENTS.md
        +installer/wickStrictModeFail.sh
    }

    UnitTestFramework --|> CodeConventions : enforces
    LintingTools --|> CodeConventions : enforces
    GitHubWorkflows ..> UnitTestFramework : triggers
    GitHubWorkflows ..> LintingTools : triggers
```

**Sources:**
- `tests/run.sh` [1-52]()
- `check_project.sh`
- `.github/workflows/semgrep.yml` [11-24]()
- `AGENTS.md` [49-57]()

---

# Page: Unit Testing with Bats

# Unit Testing with Bats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/helpers/defaults_helpers.bats](tests/helpers/defaults_helpers.bats)
- [tests/helpers/dependency_helpers.bats](tests/helpers/dependency_helpers.bats)
- [tests/helpers/helpers_helpers.bats](tests/helpers/helpers_helpers.bats)
- [tests/helpers/html_helpers.bats](tests/helpers/html_helpers.bats)
- [tests/helpers/path_helpers.bats](tests/helpers/path_helpers.bats)
- [tests/helpers/prepare_helpers.bats](tests/helpers/prepare_helpers.bats)
- [tests/helpers/print_helpers.bats](tests/helpers/print_helpers.bats)
- [tests/helpers/sbom_helpers.bats](tests/helpers/sbom_helpers.bats)
- [tests/helpers/status_bar_helpers.bats](tests/helpers/status_bar_helpers.bats)
- [tests/helpers/strict_settings_helpers.bats](tests/helpers/strict_settings_helpers.bats)
- [tests/mocks/mock_firmware.sh](tests/mocks/mock_firmware.sh)
- [tests/modules/module_logging.bats](tests/modules/module_logging.bats)
- [tests/run.sh](tests/run.sh)
- [tests/setup.bash](tests/setup.bash)

</details>



EMBA utilizes the **Bats (Bash Automated Testing System)** framework to perform unit testing on its extensive collection of helper functions and module logic. This framework ensures that core utilities—such as version parsing, path manipulation, and SBOM generation—remain stable across updates. The test suite is located in the `tests/` directory and is designed to run in an isolated environment using mock firmware and temporary log structures.

### Test Environment and Lifecycle

The testing infrastructure relies on a standardized setup and teardown process defined in `tests/setup.bash`. Every `.bats` test file loads this configuration to ensure a consistent environment that does not interfere with the host system or actual EMBA analysis runs.

#### Setup and Teardown Logic
The `setup_emba_test_env` function initializes the necessary global variables and directory structures required by EMBA's helper scripts.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `INVOCATION_PATH` | The root directory of the EMBA repository. | [tests/setup.bash:20-20]() |
| `LOG_DIR` | A temporary directory created via `mktemp` for test outputs. | [tests/setup.bash:28-28]() |
| `TMP_DIR` | Internal temporary path within the test log directory. | [tests/setup.bash:29-29]() |
| `CSV_DIR` | Directory for testing CSV log generation. | [tests/setup.bash:30-30]() |
| `HELP_DIR` | Path to the EMBA `helpers/` directory. | [tests/setup.bash:21-21]() |

The `teardown_emba_test_env` function ensures that all temporary directories created during the test (specifically those matching `/tmp/emba_test_*`) are recursively removed to prevent disk clutter [tests/setup.bash:57-61]().

#### Mock Firmware Generation
To test modules and helpers that interact with filesystem structures, the `create_mock_firmware` utility in `tests/mocks/mock_firmware.sh` generates a minimal Linux-like directory tree.

*   **Structure:** Creates `bin/`, `etc/`, `lib/`, and `usr/bin/` [tests/mocks/mock_firmware.sh:22-22]().
*   **Files:** Generates a mock `busybox` binary, a basic `etc/passwd` file, and a `test_script.sh` [tests/mocks/mock_firmware.sh:23-25]().
*   **Safety:** The function refuses to operate on unsafe directories like `/` or `/tmp` to prevent accidental data loss [tests/mocks/mock_firmware.sh:17-20]().

**Sources:** [tests/setup.bash:15-55](), [tests/mocks/mock_firmware.sh:15-29]()

### Test Suite Execution

Tests are executed via the `tests/run.sh` entry point. This script orchestrates the discovery and execution of all `.bats` files within the `tests/` subdirectories while excluding the `bats-core` source directory itself.

#### Test Execution Flow
The following diagram illustrates how `tests/run.sh` interacts with the Bats binary and the test files.

**Test Runner Orchestration**
```mermaid
graph TD
    subgraph "Execution Layer"
        RUN["tests/run.sh"]
        BATS_BIN["bats-core/bin/bats"]
    end

    subgraph "Test Space"
        DEPS["helpers/dependency_helpers.bats"]
        LOGS["modules/module_logging.bats"]
        HTML["helpers/html_helpers.bats"]
    end

    RUN -->|"Locates"| BATS_BIN
    RUN -->|"Discovers (*.bats)"| DEPS
    RUN -->|"Discovers (*.bats)"| LOGS
    RUN -->|"Discovers (*.bats)"| HTML
    
    BATS_BIN -->|"Loads"| SETUP["tests/setup.bash"]
    SETUP -->|"Exports"| ENV["LOG_DIR / TMP_DIR"]
    
    BATS_BIN -->|"Executes"| DEPS
    BATS_BIN -->|"Executes"| LOGS
    BATS_BIN -->|"Executes"| HTML
```
**Sources:** [tests/run.sh:36-45](), [tests/setup.bash:15-35]()

### Core Helper Tests

The unit tests focus heavily on the `helpers/` directory, verifying the logic of functions that form the backbone of the EMBA pipeline.

#### Dependency and Versioning
The `tests/helpers/dependency_helpers.bats` file tests the `version` function from `helpers_emba_dependency_check.sh`. This function normalizes version strings into a sortable integer format.

*   **Normalization:** `1.2` becomes `1002000000` [tests/helpers/dependency_helpers.bats:33-34]().
*   **Sorting:** Ensures that version `2.1.0` is mathematically less than `10.0.0` [tests/helpers/dependency_helpers.bats:57-62]().
*   **Update Detection:** Validates `check_emba_version` by mocking `EMBA_VERSION` and comparing it against target strings [tests/helpers/dependency_helpers.bats:71-85]().

#### SBOM and PURL Generation
The `tests/helpers/sbom_helpers.bats` file verifies the construction of Package URLs (PURL) used in CycloneDX reports.

*   **PURL Construction:** Tests `build_purl_identifier` to ensure correct formatting of `pkg:deb/generic/curl@7.68.0` [tests/helpers/sbom_helpers.bats:29-31]().
*   **Confidence Mapping:** Verifies that confidence levels (1-4) correctly map to strings like `very-low` or `high` [tests/helpers/sbom_helpers.bats:64-82]().
*   **XML Validation:** The `validate_xml` function is tested to ensure it rejects malicious or malformed XML containing `DOCTYPE` or `ENTITY` tags [tests/helpers/sbom_helpers.bats:124-136]().

#### Module Logging Lifecycle
The `tests/modules/module_logging.bats` file ensures that the standard module lifecycle functions behave correctly.

*   **Initialization:** `module_log_init` must create a log file named after the module (e.g., `S01_test_module` -> `s01_test_module.txt`) [tests/modules/module_logging.bats:29-32]().
*   **Persistence:** `write_csv_log` is verified to append semicolon-separated values to the correct CSV file in `CSV_DIR` [tests/modules/module_logging.bats:85-91]().
*   **Backups:** Ensures that calling `module_log_init` multiple times for the same module creates a `.bak` file of the previous log [tests/modules/module_logging.bats:93-101]().

**Sources:** [tests/helpers/dependency_helpers.bats:27-90](), [tests/helpers/sbom_helpers.bats:29-148](), [tests/modules/module_logging.bats:29-106]()

### Implementation Details

The following table maps natural language test requirements to the specific Bats test entities and the functions they validate.

| System Component | Bats Test File | Function Validated |
| :--- | :--- | :--- |
| **ANSI Stripping** | `html_helpers.bats` | `strip_color_tags` [tests/helpers/html_helpers.bats:27-30]() |
| **Process Protection** | `helpers_helpers.bats` | `max_pids_protection` [tests/helpers/helpers.bats:66-71]() |
| **Time Conversion** | `prepare_helpers.bats` | `convert_timeformat` [tests/helpers/prepare_helpers.bats:27-30]() |
| **Variable Backup** | `helpers_helpers.bats` | `backup_var` [tests/helpers/helpers.bats:39-42]() |
| **UI Status Bar** | `status_bar_helpers.bats` | `repeat_char` [tests/helpers/status_bar_helpers.bats:27-30]() |
| **Strict Mode** | `strict_settings_helpers.bats` | `load_strict_mode_settings` [tests/helpers/strict_settings_helpers.bats:28-31]() |

**Mapping: Test Logic to Code Entities**
```mermaid
graph LR
    subgraph "Bats Test Files"
        DEP_BATS["dependency_helpers.bats"]
        HELP_BATS["helpers_helpers.bats"]
        PREP_BATS["prepare_helpers.bats"]
    end

    subgraph "Code Entity Space (helpers/)"
        V_FUNC["version()"]
        C_EV_FUNC["check_emba_version()"]
        B_VAR_FUNC["backup_var()"]
        M_PID_FUNC["max_pids_protection()"]
        C_TIME_FUNC["convert_timeformat()"]
    end

    DEP_BATS --> V_FUNC
    DEP_BATS --> C_EV_FUNC
    HELP_BATS --> B_VAR_FUNC
    HELP_BATS --> M_PID_FUNC
    PREP_BATS --> C_TIME_FUNC
```

**Sources:** [tests/helpers/html_helpers.bats:27-56](), [tests/helpers/helpers.bats:29-72](), [tests/helpers/prepare_helpers.bats:27-65](), [tests/helpers/status_bar_helpers.bats:27-51]()

---

# Page: GitHub Actions Workflows

# GitHub Actions Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/bash_syntax.yml](.github/workflows/bash_syntax.yml)
- [.github/workflows/check_project.yml](.github/workflows/check_project.yml)
- [.github/workflows/codacy.yml](.github/workflows/codacy.yml)
- [.github/workflows/default_install.yml](.github/workflows/default_install.yml)
- [.github/workflows/docker-image.yml](.github/workflows/docker-image.yml)
- [.github/workflows/first_interaction.yml](.github/workflows/first_interaction.yml)
- [.github/workflows/gcc_data_update.yml](.github/workflows/gcc_data_update.yml)
- [.github/workflows/inactive_issues.yml](.github/workflows/inactive_issues.yml)
- [.github/workflows/known_exploited.yml](.github/workflows/known_exploited.yml)
- [.github/workflows/link_checker.yml](.github/workflows/link_checker.yml)
- [.github/workflows/linux_kernel_data_update.yml](.github/workflows/linux_kernel_data_update.yml)
- [.github/workflows/metasploit_update.yml](.github/workflows/metasploit_update.yml)
- [.github/workflows/routersploit_update.yml](.github/workflows/routersploit_update.yml)
- [.github/workflows/semgrep.yml](.github/workflows/semgrep.yml)
- [.github/workflows/shellcheck.yml](.github/workflows/shellcheck.yml)
- [.github/workflows/shfmt_checker.yml](.github/workflows/shfmt_checker.yml)
- [.github/workflows/snyk_update.yml](.github/workflows/snyk_update.yml)
- [.github/workflows/trivy.yml](.github/workflows/trivy.yml)
- [.github/workflows/update_version.yml](.github/workflows/update_version.yml)
- [.lycheeignore](.lycheeignore)
- [config/PS_PoC_results.csv](config/PS_PoC_results.csv)
- [config/Snyk_PoC_results.csv](config/Snyk_PoC_results.csv)
- [config/known_exploited_vulnerabilities.csv](config/known_exploited_vulnerabilities.csv)
- [config/pss_blacklist.txt](config/pss_blacklist.txt)
- [helpers/bash_syntax_checker.sh](helpers/bash_syntax_checker.sh)
- [helpers/snyk_crawler.sh](helpers/snyk_crawler.sh)

</details>



This page documents the GitHub Actions CI/CD infrastructure used by the EMBA project. These workflows handle automated testing, container image building, security linting, and the periodic synchronization of vulnerability databases.

## CI/CD Pipeline Overview

EMBA utilizes GitHub Actions to ensure code quality and security across every contribution. The pipeline is divided into three main categories:
1.  **Build and Validation:** Ensuring the codebase installs and runs correctly in Docker and bare-metal environments.
2.  **Security and Linting:** Static Analysis (SAST), linting for shell scripts, and container vulnerability scanning.
3.  **Automated Database Updates:** Periodic jobs that crawl external sources (Snyk, Metasploit, CISA KEV) to keep EMBA's internal vulnerability mappings current.

### Core Workflow Integration Diagram

This diagram shows how GitHub Actions interact with the EMBA codebase and external services.

Title: GitHub Actions Integration Flow
```mermaid
graph TD
    subgraph "GitHub Actions Runners"
        A["docker-image.yml"] --> B["docker-compose build"]
        C["default_install.yml"] --> D["installer.sh -g"]
        E["trivy.yml"] --> F["aquasecurity/trivy-action"]
        G["semgrep.yml"] --> H["returntocorp/semgrep-action"]
    end

    subgraph "Code Entities"
        B --> I["Dockerfile"]
        D --> J["installer.sh"]
        J --> K["./external/emba_venv"]
    end

    subgraph "External Data Sync"
        L["snyk_update.yml"] --> M["snyk_crawler.sh"]
        N["metasploit_update.yml"] --> O["metasploit_db_update.sh"]
        P["known_exploited.yml"] --> Q["CISA KEV Feed"]
    end

    M --> R["config/Snyk_PoC_results.csv"]
    O --> S["config/msf_cve-db.txt"]
    Q --> T["config/known_exploited_vulnerabilities.csv"]
```
Sources: [.github/workflows/docker-image.yml:1-49](), [.github/workflows/default_install.yml:1-56](), [.github/workflows/snyk_update.yml:1-50](), [.github/workflows/metasploit_update.yml:1-51]()

---

## Build and Deployment Workflows

### Docker Image Build
The `docker-image.yml` workflow builds the EMBA Docker image every two days or on manual dispatch [.github/workflows/docker-image.yml:11-13](). It performs a full `docker-compose build` to ensure that all dependencies in the `Dockerfile` are still resolvable [.github/workflows/docker-image.yml:46](). To save space on the runner, it uses `jlumbroso/free-disk-space` to remove unnecessary pre-installed tools like Android and .NET [.github/workflows/docker-image.yml:26-34]().

### Default Installation Check
The `default_install.yml` workflow validates the bare-metal installation process on Ubuntu 22.04 [.github/workflows/default_install.yml:15](). It executes `installer.sh -g` to perform a global installation [.github/workflows/default_install.yml:36]() and then runs a sample analysis on a D-Link firmware image to verify the integrity of the `logs_emba/` output, specifically checking for `f50_base_aggregator.csv` and `index.html` [.github/workflows/default_install.yml:45-50]().

Sources: [.github/workflows/docker-image.yml:1-49](), [.github/workflows/default_install.yml:1-56]()

---

## Code Quality and Security SAST

EMBA employs a multi-layered linting strategy to maintain shell script quality and security.

| Workflow | Tool | Purpose |
| :--- | :--- | :--- |
| `trivy.yml` | Trivy | Scans the `embeddedanalyzer/emba:latest` container for OS-level vulnerabilities [.github/workflows/trivy.yml:42-51](). |
| `semgrep.yml` | Semgrep | SAST scanning for insecure patterns in shell and Python code [.github/workflows/semgrep.yml:1-40](). |
| `shellcheck.yml` | Shellcheck | Static analysis for shell scripts to catch syntax errors and bad practices [.github/workflows/shellcheck.yml:1-30](). |
| `shfmt_checker.yml` | shfmt | Ensures consistent formatting across all `.sh` files [.github/workflows/shfmt_checker.yml:1-25](). |
| `bash_syntax.yml` | `bash_syntax_checker.sh` | Custom script to validate bash syntax across the project [.github/workflows/bash_syntax.yml:1-25](). |
| `codacy.yml` | Codacy CLI | External security and quality analysis integrated into GitHub Security tab [.github/workflows/codacy.yml:43-57](). |
| `link_checker.yml` | Lychee | Validates that all documentation and code links are active, excluding internal templates [.github/workflows/link_checker.yml:29-34](). |

Sources: [.github/workflows/trivy.yml:1-57](), [.github/workflows/semgrep.yml:1-40](), [.github/workflows/shellcheck.yml:1-30](), [.github/workflows/link_checker.yml:1-34]()

---

## Automated Database Updates

A critical part of EMBA's value is its up-to-date vulnerability mapping. Several workflows run weekly to update configuration files.

### Snyk Exploit Crawler
The `snyk_update.yml` workflow triggers `helpers/snyk_crawler.sh` [.github/workflows/snyk_update.yml:28](). This script uses `lynx` to scrape the Snyk vulnerability database for Proof-of-Concept (PoC) code references [helpers/snyk_crawler.sh:50-66](). It parses findings into `config/Snyk_PoC_results.csv` [helpers/snyk_crawler.sh:102-161]().

### Metasploit Mapping
The `metasploit_update.yml` workflow clones the Metasploit Framework repository and runs `helpers/metasploit_db_update.sh` [.github/workflows/metasploit_update.yml:27-30](). This generates a mapping between CVEs and Metasploit modules, stored in the `config/` directory.

### Other Data Updates
- **Known Exploited Vulnerabilities (KEV):** `known_exploited.yml` fetches the latest CISA KEV feed and updates `config/known_exploited_vulnerabilities.csv`.
- **RouterSploit:** `routersploit_update.yml` synchronizes the `config/routersploit_cve-db.txt` mapping.
- **Kernel & GCC Data:** `linux_kernel_data_update.yml` and `gcc_data_update.yml` keep version-specific hardening data current.

### Database Update Mechanism

Title: Automated Database Sync Implementation
```mermaid
sequenceDiagram
    participant GHA as GitHub Action (e.g., snyk_update.yml)
    participant SCR as Helper Script (e.g., snyk_crawler.sh)
    participant EXT as External API/Web
    participant CFG as config/*.csv

    GHA->>SCR: Execute update script
    SCR->>EXT: Fetch latest vulnerability data
    EXT-->>SCR: Raw Data (HTML/JSON/CSV)
    SCR->>SCR: Parse and validate (e.g., grep CVE IDs)
    SCR->>CFG: Update local CSV file
    GHA->>GHA: Create Automated Pull Request
```
Sources: [helpers/snyk_crawler.sh:19-175](), [.github/workflows/metasploit_update.yml:31-50](), [.github/workflows/known_exploited.yml:1-40]()

---

## Community and Management Workflows

EMBA uses automated workflows to manage community interactions:
- **First Interaction:** Greets new contributors on their first Issue or Pull Request with links to guidelines and the Wiki [.github/workflows/first_interaction.yml:21-52]().
- **Inactive Issues:** Automatically labels and eventually closes issues that have seen no activity for a defined period [.github/workflows/inactive_issues.yml:1-35]().

Sources: [.github/workflows/first_interaction.yml:1-53](), [.github/workflows/inactive_issues.yml:1-35]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snyk_update.yml](.github/workflows/snyk_update.yml)
- [check_project.sh](check_project.sh)
- [config/PS_PoC_results.csv](config/PS_PoC_results.csv)
- [config/Snyk_PoC_results.csv](config/Snyk_PoC_results.csv)
- [config/distri_id.cfg](config/distri_id.cfg)
- [config/known_exploited_vulnerabilities.csv](config/known_exploited_vulnerabilities.csv)
- [config/msf_cve-db.txt](config/msf_cve-db.txt)
- [config/pss_blacklist.txt](config/pss_blacklist.txt)
- [docker-compose.yml](docker-compose.yml)
- [emba](emba)
- [helpers/fix_bins_lnk_emulation.sh](helpers/fix_bins_lnk_emulation.sh)
- [helpers/helpers_emba_defaults.sh](helpers/helpers_emba_defaults.sh)
- [helpers/helpers_emba_dependency_check.sh](helpers/helpers_emba_dependency_check.sh)
- [helpers/helpers_emba_helpers.sh](helpers/helpers_emba_helpers.sh)
- [helpers/helpers_emba_html_generator.sh](helpers/helpers_emba_html_generator.sh)
- [helpers/helpers_emba_internet_access.sh](helpers/helpers_emba_internet_access.sh)
- [helpers/helpers_emba_parameter_parser.sh](helpers/helpers_emba_parameter_parser.sh)
- [helpers/helpers_emba_prepare.sh](helpers/helpers_emba_prepare.sh)
- [helpers/helpers_emba_print.sh](helpers/helpers_emba_print.sh)
- [helpers/helpers_emba_sbom_helpers.sh](helpers/helpers_emba_sbom_helpers.sh)
- [helpers/helpers_emba_status_bar.sh](helpers/helpers_emba_status_bar.sh)
- [helpers/snyk_crawler.sh](helpers/snyk_crawler.sh)
- [installer.sh](installer.sh)
- [installer/I05_emba_docker_image_dl.sh](installer/I05_emba_docker_image_dl.sh)
- [installer/helpers.sh](installer/helpers.sh)
- [modules/F05_qs_resolver.sh](modules/F05_qs_resolver.sh)
- [modules/F15_cyclonedx_sbom.sh](modules/F15_cyclonedx_sbom.sh)
- [modules/F17_cve_bin_tool.sh](modules/F17_cve_bin_tool.sh)
- [modules/F50_base_aggregator.sh](modules/F50_base_aggregator.sh)
- [modules/L10_system_emulation.sh](modules/L10_system_emulation.sh)
- [modules/L10_system_emulation/fixImage.sh](modules/L10_system_emulation/fixImage.sh)
- [modules/L10_system_emulation/inferFile.sh](modules/L10_system_emulation/inferFile.sh)
- [modules/L10_system_emulation/inferService.sh](modules/L10_system_emulation/inferService.sh)
- [modules/L10_system_emulation/network.sh](modules/L10_system_emulation/network.sh)
- [modules/L10_system_emulation/preInit.sh](modules/L10_system_emulation/preInit.sh)
- [modules/L10_system_emulation/run_service.sh](modules/L10_system_emulation/run_service.sh)
- [modules/P02_firmware_bin_file_check.sh](modules/P02_firmware_bin_file_check.sh)
- [modules/S06_distribution_identification.sh](modules/S06_distribution_identification.sh)
- [modules/S09_firmware_base_version_check.sh](modules/S09_firmware_base_version_check.sh)
- [modules/S115_usermode_emulator.sh](modules/S115_usermode_emulator.sh)
- [modules/S116_qemu_version_detection.sh](modules/S116_qemu_version_detection.sh)
- [modules/S118_busybox_verifier.sh](modules/S118_busybox_verifier.sh)
- [modules/S20_shell_check.sh](modules/S20_shell_check.sh)
- [modules/S21_python_check.sh](modules/S21_python_check.sh)
- [modules/S22_php_check.sh](modules/S22_php_check.sh)
- [modules/S23_lua_check.sh](modules/S23_lua_check.sh)
- [modules/S24_kernel_bin_identifier.sh](modules/S24_kernel_bin_identifier.sh)
- [modules/S25_kernel_check.sh](modules/S25_kernel_check.sh)
- [modules/S26_kernel_vuln_verifier.sh](modules/S26_kernel_vuln_verifier.sh)
- [scan-profiles/default-scan-AI.emba](scan-profiles/default-scan-AI.emba)

</details>



This page provides a comprehensive reference for terms, acronyms, and technical concepts specific to the **EMBA** codebase. It is designed to assist onboarding engineers in navigating the domain-specific language used throughout the analysis pipeline and reporting system.

## System Architecture and Pipeline Phases

EMBA organizes its analysis into discrete phases, represented by a single-letter prefix in module filenames. This modular approach allows for flexible scan profiles and clear data flow.

| Phase | Prefix | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **Pre-Check** | `P` | Initial identification, extraction, and environment preparation. | `modules/P*.sh` |
| **Static Analysis** | `S` | Analysis of the extracted filesystem, binaries, and scripts without execution. | `modules/S*.sh` |
| **Live Analysis** | `L` | Dynamic analysis using emulation (user-mode or full-system). | `modules/L*.sh` |
| **Finalization** | `F` | Aggregation of results, SBOM generation, and report formatting. | `modules/F*.sh` |
| **Quality/Quest** | `Q` | External integrations (e.g., Dependency-Track) and quality checks. | `modules/Q*.sh` |

### Pipeline Data Flow

The following diagram illustrates how data flows from the initial firmware image through the module phases to the final reporting entities.

**Diagram: Natural Language to Code Entity Space (Pipeline)**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Input["Firmware Image"]
        Extract["Extracted Filesystem"]
        Results["Vulnerability Findings"]
        Report["HTML Report"]
    end

    subgraph "Code Entity Space"
        P02["P02_firmware_bin_file_check.sh"]
        P99["P99_prepare_analyzer.sh"]
        S09["S09_firmware_base_version_check.sh"]
        L10["L10_system_emulation.sh"]
        F50["F50_base_aggregator.sh"]
        HTML["helpers_emba_html_generator.sh"]
    end

    Input --> P02
    P02 --> P99
    P99 --> Extract
    Extract --> S09
    Extract --> L10
    S09 --> F50
    L10 --> F50
    F50 --> HTML
    HTML --> Report
```

**Sources:** [emba:86-114](), [modules/P02_firmware_bin_file_check.sh:1-30](), [modules/F50_base_aggregator.sh:20-42]()

---

## Domain Terminology

### Emulation Concepts

EMBA distinguishes between two primary types of emulation to balance speed and depth.

*   **User-mode Emulation (QEMU):** Emulating individual binaries using `qemu-<arch>-static` within a `chroot` or `jchroot` environment. This is primarily used for version extraction.
    *   *Implementation:* `S115_usermode_emulator.sh` [modules/S115_usermode_emulator.sh:24-31]()
*   **Full System Emulation:** Emulating the entire OS, including the kernel and hardware peripherals, often based on Firmadyne/FirmAE logic.
    *   *Implementation:* `L10_system_emulation.sh` [modules/L10_system_emulation.sh:29-45]()
*   **jchroot:** A modified version of `chroot` that provides better isolation and environment control for user-mode emulation. [modules/S115_usermode_emulator.sh:38-40]()

### SBOM and Vulnerability Data

*   **SBOM (Software Bill of Materials):** A structured list of components, libraries, and modules. EMBA uses the CycloneDX standard.
    *   *Code Pointer:* `modules/F15_cyclonedx_sbom.sh` [modules/F15_cyclonedx_sbom.sh:1-20]()
*   **VEX (Vulnerability Exploitability eXchange):** A companion to SBOM that clarifies whether a product is affected by a specific vulnerability.
*   **CISA KEV:** Known Exploited Vulnerabilities catalog. EMBA matches detected CVEs against this list to prioritize risks.
    *   *Data Source:* `config/known_exploited_vulnerabilities.csv` [config/known_exploited_vulnerabilities.csv:1-8]()
*   **EPSS (Exploit Prediction Scoring System):** A data-driven effort to estimate the probability that a software vulnerability will be exploited in the wild. [helpers/helpers_emba_dependency_check.sh:137-149]()

---

## EMBA-Specific Variables and Functions

### Global Path Variables
Defined in `helpers_emba_defaults.sh` and used throughout the pipeline to maintain state.

| Variable | Description | Source |
| :--- | :--- | :--- |
| `${LOG_DIR}` | The root directory for the current scan's output. | [helpers/helpers_emba_defaults.sh:1-50]() |
| `${EXT_DIR}` | Path to external tools and vulnerability databases. | [installer.sh:27-29]() |
| `${MOD_DIR}` | The directory containing core EMBA modules. | [emba:48-52]() |
| `${P99_CSV_LOG}` | The primary CSV file containing metadata for all identified files in the firmware. | [modules/S09_firmware_base_version_check.sh:34-38]() |

### Core Helper Functions

*   **`module_log_init`**: Initializes the logging environment for a module, creating the specific `.txt` log file in `${LOG_DIR}`. [helpers/helpers_emba_print.sh:54-76]()
*   **`print_output`**: The standard function for writing to both the terminal and the module-specific log file. Supports different log levels and color coding. [helpers/helpers_emba_print.sh:152-168]()
*   **`write_csv_log`**: Writes structured data to the module's CSV output, which is later consumed by the `F50` aggregator. [modules/F50_base_aggregator.sh:53-65]()

**Diagram: Module Lifecycle and Variable State**

```mermaid
sequenceDiagram
    participant E as emba (Launcher)
    participant M as Module (e.g., S09)
    participant H as helpers_emba_print.sh

    E->>M: source module script
    M->>H: module_log_init("${FUNCNAME[0]}")
    H-->>M: Set ${LOG_FILE} = "${LOG_DIR}/s09_...txt"
    M->>H: module_title "Static version detection"
    M->>M: Processing...
    M->>H: print_output "[*] Version detected"
    H-->>M: Write to ${LOG_FILE} and stdout
    M->>E: module_end_log
```

**Sources:** [helpers/helpers_emba_print.sh:54-98](), [emba:114-140]()

---

## Vulnerability Database Mappings

EMBA relies on several flat-file databases to map tool outputs to CVEs.

*   **`msf_cve-db.txt`**: Maps Metasploit modules to their corresponding CVE identifiers. [config/msf_cve-db.txt:1-20]()
*   **`Snyk_PoC_results.csv`**: Contains mappings of CVEs to available Proof-of-Concept exploits found via Snyk. [config/Snyk_PoC_results.csv:1-10]()
*   **`bin_version_identifiers`**: A directory of JSON files containing regex patterns used to identify software versions in binary strings. [modules/S09_firmware_base_version_check.sh:48-52]()

**Sources:** [config/msf_cve-db.txt:1-20](), [config/Snyk_PoC_results.csv:1-10](), [modules/S09_firmware_base_version_check.sh:48-52]()