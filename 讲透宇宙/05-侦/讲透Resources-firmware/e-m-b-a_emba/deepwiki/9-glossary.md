<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 9 Glossary · fetched 2026-11-16 -->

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