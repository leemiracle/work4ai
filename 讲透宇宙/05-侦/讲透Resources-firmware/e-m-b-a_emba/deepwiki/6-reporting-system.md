<!-- source: DeepWiki mcp.deepwiki.com · repo e-m-b-a/emba · page 6 Reporting System · fetched 2026-11-16 -->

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

