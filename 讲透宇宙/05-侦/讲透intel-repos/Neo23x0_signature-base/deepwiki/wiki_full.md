# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yara-assemble.yml](.github/workflows/yara-assemble.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build-rules.py](build-rules.py)
- [makefile](makefile)
- [sig-base-rules.csv](sig-base-rules.csv)
- [yara/crime_malware_set_oct16.yar](yara/crime_malware_set_oct16.yar)
- [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar](yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar)
- [yara/gen_fake_amsi_dll.yar](yara/gen_fake_amsi_dll.yar)
- [yara/gen_webshells_ext_vars.yar](yara/gen_webshells_ext_vars.yar)

</details>



Signature-Base is a comprehensive collection of threat detection signatures, primarily consisting of YARA rules and Indicators of Compromise (IOCs), designed for use with the malware scanners [LOKI](https://github.com/Neo23x0/Loki) and [THOR Lite](https://www.nextron-systems.com/thor-lite/). This repository serves as the detection knowledge base for these scanners, enabling them to identify various threats including malware, APT campaigns, webshells, exploit attempts, and hacking tools.

The repository follows a clear organizational structure with a focus on high-quality signatures that minimize false positives, consistent rule formats, and comprehensive threat coverage. For information about using these signatures with specific scanners, see [Integration and Usage](#6).

## Repository Architecture

```mermaid
graph TD
    A["Signature-Base Repository"] --> B["YARA Rules"]
    A --> C["IOC Files"]
    A --> D["ThreatIntel"]
    A --> E["Build System"]
    
    B --> B1["APT Detection\n(apt_*.yar)"]
    B --> B2["Malware Detection\n(gen_*.yar)"]
    B --> B3["Exploit Detection\n(expl_*.yar)"]
    B --> B4["Webshell Detection\n(*webshell*.yar)"]
    
    C --> C1["Filename IOCs\n(filename-iocs.txt)"]
    C --> C2["Hash IOCs\n(hash-iocs.txt)"]
    C --> C3["C2 Server IOCs\n(c2-iocs.txt)"]
    
    D --> D1["MISP Integration"]
    D --> D2["OTX Integration"]
    
    E --> E1["Makefile"]
    E --> E2["Build Scripts"]
    E --> E3["Rules Metadata\n(sig-base-rules.csv)"]
```

Sources: [README.md:4-20](), [makefile:1-40]()

## Directory Structure

The repository follows a logical organization to separate different types of detection mechanisms:

| Directory | Description | Content Types |
|-----------|-------------|---------------|
| `/yara` | YARA rule files | `.yar` files for various threat types |
| `/iocs` | Indicators of Compromise | CSV files with simple IOC data |
| `/threatintel` | Threat intelligence integrations | Scripts for MISP and OTX |
| `/misc` | Miscellaneous | Supporting files that aren't IOCs or signatures |

Sources: [README.md:14-19]()

## Key Components

### YARA Rules

The repository contains a large collection of YARA rules, the primary detection method used by the scanners. These rules follow a consistent naming convention:

- `apt_*.yar` - Rules for Advanced Persistent Threat detection
- `gen_*.yar` - Generic rules for malware detection
- `expl_*.yar` - Rules for exploits and vulnerabilities
- `crime_*.yar` - Rules for crimeware and financially motivated threats
- `webshell_*.yar` - Rules targeting web shells

YARA rules in the repository typically include comprehensive metadata such as description, author, date, reference links, and score values that indicate confidence levels.

```mermaid
graph TD
    A["YARA Rules\n/yara/"] --> B["APT Rules"]
    A --> C["Generic Malware Rules"]
    A --> D["Exploit Rules"]
    A --> E["Special Rules with\nExternal Variables"]
    
    B --> B1["apt_apt28.yar"]
    B --> B2["apt_turla.yar"]
    B --> B3["apt_lazarus.yar"]
    
    C --> C1["gen_malware.yar"]
    C --> C2["gen_webshells.yar"]
    C --> C3["gen_suspicious.yar"]
    
    D --> D1["expl_log4j.yar"]
    D --> D2["expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar"]
    
    E --> E1["generic_anomalies.yar"]
    E --> E2["gen_webshells_ext_vars.yar"]
    E --> E3["gen_fake_amsi_dll.yar"]
```

Sources: [README.md:21-34](), [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:1-103](), [yara/gen_fake_amsi_dll.yar:1-68](), [yara/gen_webshells_ext_vars.yar:1-103](), [yara/crime_malware_set_oct16.yar:1-167]()

### IOC Files

The repository contains several IOC (Indicators of Compromise) files in CSV format:

- **Filename IOCs**: Suspicious filenames and paths
- **Hash IOCs**: File hashes (MD5, SHA1, SHA256) of known malicious files
- **C2 Server IOCs**: Command and control server domains and IPs
- **OTX Hash IOCs**: Hashes obtained from AlienVault OTX

These IOCs are simple text files in standardized formats for easy integration with scanning tools.

### External Variables in YARA Rules

Some YARA rules in the repository use external variables to improve detection and reduce false positives. These variables (like `filename`, `filepath`, `extension`) need to be provided by the scanning tool. The following files use external variables and may cause errors if used directly with standard YARA tools:

| File | Purpose |
|------|---------|
| `generic_anomalies.yar` | Detects anomalies in files that might indicate malicious content |
| `general_cloaking.yar` | Identifies files using obfuscation techniques |
| `gen_webshells_ext_vars.yar` | Detects webshells with external variable dependencies |
| `thor_inverse_matches.yar` | Uses inverse logic for certain detections |
| `yara_mixed_ext_vars.yar` | Mixed rules requiring external variables |
| `configured_vulns_ext_vars.yar` | Vulnerability detection with configurable variables |
| `gen_fake_amsi_dll.yar` | Detects fake AMSI DLL files |
| `expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar` | Detects Citrix exploitation artifacts |
| `yara-rules_vuln_drivers_strict_renamed.yar` | Detects vulnerable drivers with strict matching |

Sources: [README.md:21-34](), [yara/gen_fake_amsi_dll.yar:1-68](), [yara/gen_webshells_ext_vars.yar:1-103]()

## Build System

The repository includes a build system that compiles YARA rules and extracts metadata to create ready-to-use signature files for the scanners.

```mermaid
graph TD
    A["Build Process"] --> B["Compile YARA Rules"]
    A --> C["Extract Metadata"]
    A --> D["Build Rule Packages"]
    
    B --> B1["yarac Compiler\n(YARA 3.8.1)"]
    B --> B2["Creates .compiled Files"]
    
    C --> C1["Extract Rule Information"]
    C --> C2["Generate sig-base-rules.csv"]
    
    D --> D1["Package for LOKI"]
    D --> D2["Package for THOR Lite"]
    
    subgraph "Build Tools"
    E1["Makefile"]
    E2["build-rules.py"]
    E3["yara-assemble.yml"]
    end
    
    E1 --> A
    E2 --> A
    E3 --> A
```

Sources: [makefile:1-40](), [build-rules.py:1-229](), [.github/workflows/yara-assemble.yml:1-32]()

### Build Process Components

1. **Makefile**: Defines the build targets, dependencies, and compilation commands
2. **build-rules.py**: Python script that validates and compiles YARA rules
3. **yara-assemble.yml**: GitHub workflow that assembles all YARA rules into a single file

The main build steps include:

1. Initializing the environment and dependencies
2. Compiling individual YARA rules using the `yarac` compiler
3. Extracting rule metadata to create `sig-base-rules.csv`
4. Creating compiled rule packages ready for use in scanning tools

### Rule Metadata Extraction

The build process extracts metadata from each YARA rule and compiles it into a single CSV file (`sig-base-rules.csv`), which contains:

- Rule name
- Description
- Author
- Date
- Score (indicating confidence/severity)
- Reference links
- Tags (categorizing the rule)
- Hash (for integrity verification)

This metadata helps users understand the purpose and reliability of each rule, facilitating more informed usage and customization of scanning profiles.

Sources: [makefile:20-23](), [sig-base-rules.csv:1-179]()

## License

The repository is licensed under the "Detection Rule License (DRL) 1.1", which allows for usage, sharing, and adaptation of the rules with proper attribution. The license conditions need to be reviewed for commercial usage.

Sources: [README.md:59-63]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yara-assemble.yml](.github/workflows/yara-assemble.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build-rules.py](build-rules.py)
- [makefile](makefile)
- [sig-base-rules.csv](sig-base-rules.csv)
- [yara/crime_malware_set_oct16.yar](yara/crime_malware_set_oct16.yar)
- [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar](yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar)
- [yara/gen_fake_amsi_dll.yar](yara/gen_fake_amsi_dll.yar)
- [yara/gen_webshells_ext_vars.yar](yara/gen_webshells_ext_vars.yar)

</details>



This page provides a detailed overview of the Neo23x0/signature-base repository structure, organization, and how its various components relate to each other. This document focuses on the physical organization of files and directories, the file naming conventions, and the relationships between different components. For information about the build system, see [Build System](#1.2).

## Overview

The signature-base repository is a comprehensive collection of threat detection signatures primarily designed for use with security scanning tools like [LOKI](https://github.com/Neo23x0/Loki) and [THOR Lite](https://www.nextron-systems.com/thor-lite/). The repository maintains a clear organizational structure with a focus on modularity and consistency.

### Top-level Directory Structure

```mermaid
graph TD
    A["signature-base/"] --> B["yara/"]
    A --> C["iocs/"]
    A --> D["threatintel/"]
    A --> E["misc/"]
    A --> F["build/"]
    
    B["yara/"] --> B1["YARA rules"]
    C["iocs/"] --> C1["IOC files (CSV)"]
    D["threatintel/"] --> D1["Threat Intel integrations"]
    E["misc/"] --> E1["Supporting files"]
    F["build/"] --> F1["Compiled rules"]
```

Sources: [README.md:14-19](), [.gitignore:1-13]()

## Core Directories

### YARA Rules Directory (`yara/`)

The `yara/` directory contains the primary detection signatures in YARA format. These rules are designed to identify various types of malicious code, suspicious behaviors, and known threat indicators.

```mermaid
graph TD
    Y["yara/"] --> A["apt_*.yar"]
    Y --> B["gen_*.yar"]
    Y --> C["expl_*.yar"]
    Y --> D["crime_*.yar"]
    Y --> E["webshell_*.yar"]
    Y --> F["thor_*.yar"]

    A["apt_*.yar"] --> A1["APT group detection"]
    B["gen_*.yar"] --> B1["Generic malware detection"]
    C["expl_*.yar"] --> C1["Exploit detection"]
    D["crime_*.yar"] --> D1["Cybercrime malware"]
    E["webshell_*.yar"] --> E1["Web shell detection"]
    F["thor_*.yar"] --> F1["THOR-specific rules"]
```

Sources: [yara/crime_malware_set_oct16.yar:1-168](), [README.md:25-33]()

The YARA rules follow a consistent naming convention that indicates their purpose:

| Prefix     | Description                                       | Example                           |
|------------|---------------------------------------------------|-----------------------------------|
| `apt_`     | Rules for detecting APT (Advanced Persistent Threat) groups | apt_apt28_dropper.yar           |
| `gen_`     | Generic malware detection                         | gen_malware_document_macros.yar   |
| `expl_`    | Exploit detection                                 | expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar |
| `crime_`   | Cybercrime malware                               | crime_malware_set_oct16.yar       |
| `webshell_`| Web shell detection                               | webshell_php_by_string_obfuscation |

Sources: [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:1-103](), [yara/gen_webshells_ext_vars.yar:1-104]()

#### External Variables in YARA Rules

Some YARA rules in the repository use external variables that need to be set by the scanning tool. These rules are separated into specific files to make it easier to exclude them if necessary:

```mermaid
graph TD
    E["External Variable Rules"] --> A["generic_anomalies.yar"]
    E --> B["general_cloaking.yar"]
    E --> C["gen_webshells_ext_vars.yar"]
    E --> D["thor_inverse_matches.yar"]
    E --> F["yara_mixed_ext_vars.yar"]
    E --> G["configured_vulns_ext_vars.yar"]
    E --> H["gen_fake_amsi_dll.yar"]
    E --> I["expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar"]
    E --> J["yara-rules_vuln_drivers_strict_renamed.yar"]
```

Sources: [README.md:21-35](), [.github/workflows/yara-assemble.yml:1-32]()

### IOC Files Directory (`iocs/`)

The `iocs/` directory contains Indicators of Compromise (IOCs) in CSV format that can be used to identify malicious activity based on static indicators.

```mermaid
graph TD
    I["iocs/"] --> A["filename-iocs.txt"]
    I --> B["hash-iocs.txt"]
    I --> C["c2-iocs.txt"]
    I --> D["otx-hash-iocs.txt"]
    
    A["filename-iocs.txt"] --> A1["Suspicious filenames"]
    B["hash-iocs.txt"] --> B1["Malicious file hashes"]
    C["c2-iocs.txt"] --> C1["Command & Control servers"]
    D["otx-hash-iocs.txt"] --> D1["OTX sourced indicators"]
```

Sources: [README.md:16]()

### Threat Intelligence Directory (`threatintel/`)

The `threatintel/` directory contains components for integrating with threat intelligence platforms like MISP and OTX.

```mermaid
graph TD
    T["threatintel/"] --> A["MISP Integration"]
    T --> B["OTX Integration"]
    
    A["MISP Integration"] --> A1["get-misp-iocs.py"]
    B["OTX Integration"] --> B1["get-otx-iocs.py"]
```

Sources: [README.md:18](), [.gitignore:2-4](), [.gitignore:8]()

### Miscellaneous Directory (`misc/`)

The `misc/` directory contains supporting files that don't fit into the other categories but are still necessary for the operation of the system.

### Build Directory (`build/`)

The `build/` directory is created during the build process and contains compiled YARA rules and other build artifacts. This directory is typically not included in the repository but is generated when building the project.

```mermaid
graph TD
    B["build/"] --> A["build/yara/"]
    A --> A1["Compiled YARA rules"]
```

Sources: [.gitignore:9-10](), [makefile:4]()

## File Structure and Naming Conventions

The repository follows consistent naming conventions that make it easy to understand the purpose of each file.

### YARA Rules

YARA rules use specific naming patterns to indicate their purpose:

```mermaid
graph LR
    A["YARA Rule Naming"] --> B["Category Prefix"]
    A --> C["Specific Identifier"]
    A --> D[".yar Extension"]
    
    B --> B1["apt_, gen_, expl_, crime_, etc."]
    C --> C1["target, malware family, CVE"]
    D --> D1["Standard YARA file extension"]
```

Sources: [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:1-103](), [yara/crime_malware_set_oct16.yar:1-168]()

### Rule Metadata

All YARA rules include standardized metadata fields that provide crucial information about the rule:

```mermaid
graph TD
    M["Metadata Fields"] --> A["description"]
    M --> B["author"]
    M --> C["reference"]
    M --> D["date"]
    M --> E["score"]
    M --> F["id"]
    M --> G["license"]
    
    A --> A1["Purpose of the rule"]
    B --> B1["Creator of the rule"]
    C --> C1["External references/reports"]
    D --> D1["Creation/modification date"]
    E --> E1["Severity score"]
    F --> F1["Unique identifier"]
    G --> G1["License information"]
```

Sources: [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:3-10](), [yara/crime_malware_set_oct16.yar:10-18]()

### IOC Files Format

The IOC files follow a specific format for easy parsing:

| Format Element | Description |
|----------------|-------------|
| Comments       | Lines starting with `#` are comments |
| Regex          | Regular expression patterns for matching |
| Score          | Severity score for the indicator |
| Description    | Description of what the indicator represents |
| FP Regex       | Optional regex for false positive filtering |

Sources: [build-rules.py:84-136]()

## Build System Components

The build system consists of several key components:

```mermaid
graph TD
    B["Build System"] --> A["makefile"]
    B --> C["build-rules.py"]
    B --> D["CI/CD Integration"]
    
    A["makefile"] --> A1["Defines build process"]
    C["build-rules.py"] --> C1["Rule validation"]
    D["CI/CD Integration"] --> D1[".travis.yml"]
    D --> D2[".github/workflows/yara-assemble.yml"]
    
    A --> E["clean"]
    A --> F["prereq"]
    A --> G["build"]
    A --> H["extractinfo"]
    
    E --> E1["Remove build artifacts"]
    F --> F1["Download YARA compiler"]
    G --> G1["Compile YARA rules"]
    H --> H1["Extract rule metadata"]
```

Sources: [makefile:1-40](), [.travis.yml:1-18](), [.github/workflows/yara-assemble.yml:1-32](), [build-rules.py:1-229]()

## Rule Metadata CSV Export

The build system generates a CSV file (`sig-base-rules.csv`) containing metadata from all YARA rules, which can be used for documentation and analysis.

Sample CSV format:

```
RuleName;Description;Author;Date;Score;Tags;FileType;MD5Hash
```

Sources: [sig-base-rules.csv:1-10](), [makefile:20-23]()

## Summary

The signature-base repository follows a clear and consistent organizational structure that separates different types of threat detection signatures and supporting components. This modular approach makes it easy to maintain, update, and use the signatures with various security tools.

The main components include:
- YARA rules for detecting malicious patterns
- IOC files for identifying known indicators
- Threat Intelligence integrations
- Build system for compiling and validating rules

This structured approach ensures that the repository can effectively serve its purpose as a comprehensive signature database for threat detection.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [build-rules.py](build-rules.py)
- [makefile](makefile)
- [sig-base-rules.csv](sig-base-rules.csv)
- [yara/crime_malware_set_oct16.yar](yara/crime_malware_set_oct16.yar)

</details>



This document describes the build system for the signature-base repository, focusing on how it compiles YARA rules and extracts metadata from them. The build system ensures that all signatures are properly formatted, compiles rules for efficient scanning, and generates metadata for use by scanning tools like THOR and LOKI.

## Overview

The signature-base build system is responsible for:

1. Compiling YARA rules into an optimized binary format
2. Validating rule syntax and structure
3. Extracting metadata for documentation and reference
4. Setting up the necessary build environment

```mermaid
graph TD
    A["Build System"] --> B["Prerequisites"]
    A --> C["Rule Compilation"]
    A --> D["Metadata Extraction"]
    
    B --> B1["YARA Installation"]
    B --> B2["Directory Setup"]
    
    C --> C1["YARA Rule Validation"]
    C --> C2["Binary Compilation"]
    
    D --> D1["Mjolnir Tool"]
    D --> D2["Metadata Export"]
    
    C2 --> E["Build Directory"]
    D2 --> F["sig-base-rules.csv"]
```

Sources: [makefile:1-41](), [.travis.yml:1-18]()

## Build Components

The build system consists of several key components that work together to create a production-ready set of detection signatures.

### Makefile

The Makefile serves as the central orchestration component that defines the build process. It contains several targets that handle different aspects of the build process.

```mermaid
graph TD
    A["Makefile"] --> B["all"]
    A --> C["sigs"]
    A --> D["clean/cleanbuild"]
    A --> E["extractinfo"]
    A --> F["prereq"]
    A --> G["build"]
    
    B --> F
    B --> G
    B --> D
    
    C --> D
    C --> G
    
    E --> H["sig-base-rules.csv"]
    
    F --> I["YARA Installation"]
    G --> J["Compiled Rules"]
```

Sources: [makefile:1-41]()

The main Makefile targets are:

| Target | Description | Dependencies |
|--------|-------------|--------------|
| `all` | Main build target | `clean`, `prereq`, `build` |
| `sigs` | Builds only the signatures | `cleanbuild`, `build` |
| `clean` | Removes build directories | `cleanbuild` |
| `cleanbuild` | Removes build output | None |
| `extractinfo` | Extracts metadata from rules | External tool (Mjolnir) |
| `prereq` | Sets up YARA environment | None |
| `build` | Compiles YARA rules | None |

Sources: [makefile:11-40]()

### YARA Compilation Process

The build system compiles YARA rules using the YARA compiler (`yarac`) with predefined external variables to ensure consistent compilation. This process transforms the textual YARA rules into binary formats for faster scanning.

```mermaid
graph LR
    A["YARA Rules (.yar)"] --> B["YARA Compiler (yarac)"]
    B --> C["Compiled Rules (.compiled)"]
    
    D["External Variables"] --> B
```

The YARA compiler uses external variables specified in the makefile:

```
YAR_COMP_VARS=-d filename="XXX" -d filepath="XXX" -d extension="XXX" -d filetype="XXX" -d filemode="0" -d md5="XXX" -d id="1" -d owner="XXX" -d group="XXX" -d unpack_parent="" -d unpack_source=""
```

These variables serve as placeholders during compilation and are replaced with actual values during rule execution by scanning tools.

Sources: [makefile:8-9](), [makefile:35-40]()

### Metadata Extraction

The `extractinfo` target uses a tool called Mjolnir to extract metadata from the YARA rules and create a CSV file (`sig-base-rules.csv`) containing rule information.

```mermaid
graph TD
    A["YARA Rules"] --> B["Mjolnir Tool"]
    B --> C["Temporary Metadata"]
    C --> D["Sorting"]
    D --> E["sig-base-rules.csv"]
```

The metadata includes:
- Rule name
- Description
- References
- Author information
- Date of creation
- Severity score
- Tags
- Hash values

This information provides documentation and helps scanning tools to categorize and prioritize findings.

Sources: [makefile:20-23](), [sig-base-rules.csv:1-31]()

## Build Validation

The repository includes a Python script (`build-rules.py`) that validates the YARA rules and IOC files before they are used for detection.

```mermaid
graph TD
    A["build-rules.py"] --> B["YARA Rule Validation"]
    A --> C["IOC File Validation"]
    
    B --> D["Individual Rule Testing"]
    B --> E["Combined Rules Testing"]
    
    C --> F["IOC Pattern Parsing"]
    C --> G["Regex Compilation"]
    
    D --> H["Error Detection"]
    E --> H
    F --> H
    G --> H
```

This validation ensures that:
1. All YARA rules have valid syntax
2. Rules can be compiled individually
3. Rules can be compiled together without conflicts
4. IOC patterns are properly formatted

Sources: [build-rules.py:1-229]()

## Continuous Integration

Travis CI is used for continuous integration, ensuring that all rules are validated and compiled whenever changes are pushed to the repository.

```mermaid
graph TD
    A["Git Repository"] --> B["Travis CI"]
    B --> C["Python Environment"]
    C --> D["build-rules.py"]
    C --> E["make all"]
    
    D --> F["Validation Results"]
    E --> G["Compiled Rules"]
```

The CI process:
1. Sets up a Python 2.7 environment
2. Installs the `yara-python` package
3. Runs `build-rules.py` to validate rules
4. Runs `make all` to compile rules

This ensures that the signature base remains reliable and usable at all times.

Sources: [.travis.yml:1-18]()

## Directory Structure

The build system works with and creates several directories during the build process:

| Directory | Description |
|-----------|-------------|
| `./yara` | Source directory for YARA rules |
| `./build` | Output directory for compiled rules |
| `./3rdparty` | Directory for third-party dependencies like YARA |
| `./iocs` | Directory containing IOC files |

These directories are referenced in the build scripts and are essential for the build process.

Sources: [makefile:2-5](), [build-rules.py:11-12](), [.gitignore:4-11]()

## Using the Build System

To use the build system, you can run the following commands:

1. To build everything (clean, download dependencies, compile rules):
   ```bash
   make all
   ```

2. To rebuild only the signatures:
   ```bash
   make sigs
   ```

3. To extract metadata from rules:
   ```bash
   make extractinfo
   ```

The compiled rules will be placed in the `./build` directory, and the metadata will be in `sig-base-rules.csv`.

Sources: [makefile:11-23]()

## Relationship with Scanning Tools

The compiled rules and extracted metadata are designed to be used with scanning tools like THOR and LOKI, which are part of the larger ecosystem around the signature-base repository.

```mermaid
graph LR
    A["Build System"] --> B["Compiled Rules"]
    A --> C["Metadata CSV"]
    
    B --> D["THOR Scanner"]
    B --> E["LOKI Scanner"]
    
    C --> D
    C --> E
```

These tools load the compiled rules and use the metadata to provide context for detected threats, making the build system an integral part of the threat detection workflow.

Sources: [makefile:20-23](), [sig-base-rules.csv:1-31]()

## Troubleshooting

Common issues with the build system include:

1. Missing dependencies - Ensure that Python and required packages are installed
2. YARA compilation errors - Validate rule syntax with `build-rules.py`
3. Directory permission issues - Make sure build directories are writable

If you encounter issues with specific YARA rules, examine the error output from `build-rules.py` or the YARA compiler for details on syntax problems or conflicting rules.

Sources: [build-rules.py:15-23](), [build-rules.py:178-181]()

---

# Page: Indicators of Compromise (IOCs)

# Indicators of Compromise (IOCs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iocs/c2-iocs.txt](iocs/c2-iocs.txt)
- [iocs/filename-iocs.txt](iocs/filename-iocs.txt)
- [iocs/hash-iocs.txt](iocs/hash-iocs.txt)
- [iocs/otx-hash-iocs.txt](iocs/otx-hash-iocs.txt)
- [yara/apt_nk_tradingtech_apr23.yar](yara/apt_nk_tradingtech_apr23.yar)
- [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](yara/apt_ransom_lockbit_citrixbleed_nov23.yar)
- [yara/apt_sofacy.yar](yara/apt_sofacy.yar)
- [yara/apt_turla_kazuar.yar](yara/apt_turla_kazuar.yar)
- [yara/expl_proxyshell.yar](yara/expl_proxyshell.yar)
- [yara/mal_lnx_implant_may22.yar](yara/mal_lnx_implant_may22.yar)
- [yara/thor_inverse_matches.yar](yara/thor_inverse_matches.yar)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Indicators of Compromise (IOCs) subsystem within the signature-base repository. IOCs are forensic artifacts found in systems or networks that indicate potential compromise or malicious activities. The signature-base repository maintains a collection of IOCs to assist security professionals in threat detection and forensic investigations.

This page focuses specifically on the structure, format, and usage of IOC files. For information about YARA rules, see [YARA Rules](#3).

## IOC Types and Structure

The signature-base repository supports multiple types of IOCs, each stored in a dedicated file format optimized for specific detection scenarios:

```mermaid
graph TD
    A["IOC Subsystem"] --> B["Filename IOCs<br>filename-iocs.txt"]
    A --> C["Hash IOCs<br>hash-iocs.txt"]
    A --> D["Command & Control IOCs<br>c2-iocs.txt"]
    A --> E["OTX Hash IOCs<br>otx-hash-iocs.txt"]
    
    B --> B1["File Name Patterns"]
    B --> B2["File Path Patterns"]
    
    C --> C1["MD5 Hashes"]
    C --> C2["SHA1 Hashes"]
    C --> C3["SHA256 Hashes"]
    
    D --> D1["Domain Names"]
    D --> D2["IP Addresses"]
    
    E --> E1["OTX Platform Hashes<br>with References"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt](), [iocs/c2-iocs.txt](), [iocs/otx-hash-iocs.txt]()

### Filename IOCs

Filename IOCs identify suspicious files based on their names or paths using regular expressions. These are particularly useful for detecting known malware, suspicious naming patterns, or files in unusual locations.

#### Format

```
# COMMENT
REGEX;SCORE[;EXCEPTION_PATTERN]
```

- **REGEX**: A case-sensitive regular expression to match file paths
- **SCORE**: Numerical value (0-100) indicating confidence level of maliciousness
- **EXCEPTION_PATTERN** (optional): Pattern to exclude false positives

#### Example

```
# Regin malware
\\usbclass\.sys;80
\\msrdc64\.dat;80
\\config\\SystemAudit\.Evt;80
```

This format allows for granular control over detection, with higher scores indicating higher confidence in maliciousness. Scores typically follow these ranges:
- 80-100: High confidence (known malware)
- 60-79: Medium confidence (suspicious)
- 40-59: Low confidence (potentially suspicious)

Sources: [iocs/filename-iocs.txt:1-25]()

### Hash IOCs

Hash IOCs contain cryptographic hashes of known malicious files, allowing for precise identification regardless of filename or location.

#### Format

```
# COMMENT
HASH;COMMENT
```

- Supports MD5, SHA1, and SHA256 hashes
- Comment typically includes malware family, campaign name, or reference

#### Example

```
ad61e8daeeba43e442514b177a1b41ad4b7c6727;Skeleton Key Malware
66da7ed621149975f6e643b4f9886cfd;Symantec Report http://goo.gl/9Tmq2e msuta64.dll
```

Sources: [iocs/hash-iocs.txt:1-16]()

### Command & Control (C2) IOCs

C2 IOCs list domain names and IP addresses used by threat actors for command and control communications.

#### Format

```
# COMMENT
domain.tld
ip-address
```

#### Example

```
# FireEye Operation Snowman https://goo.gl/x1v7mT
suroot.com
58.64.143.244
effers.com
```

Sources: [iocs/c2-iocs.txt:1-30]()

### OTX Hash IOCs

OTX hash IOCs are similar to regular hash IOCs but specifically sourced from the Open Threat Exchange platform, providing additional attribution and reference information.

#### Format

```
HASH;DESCRIPTION URL
```

Sources: [iocs/otx-hash-iocs.txt]()

## IOC Integration and Usage

The IOCs in the signature-base repository are designed to be consumed by security scanning tools, particularly THOR and LOKI (developed by the same author). The following diagram illustrates how IOCs are integrated into the scanning workflow:

```mermaid
graph TD
    A["Scanner<br>(THOR/LOKI)"] --> B["Load IOCs"]
    B --> C1["Parse Filename IOCs"]
    B --> C2["Parse Hash IOCs"]
    B --> C3["Parse C2 IOCs"]
    B --> C4["Load YARA Rules"]
    
    C1 --> D["Scan System"]
    C2 --> D
    C3 --> D
    C4 --> D
    
    D --> E1["File Scanning"]
    D --> E2["Memory Scanning"]
    D --> E3["Network Analysis"]
    
    E1 --> F["Match Against IOCs"]
    E2 --> F
    E3 --> F
    
    F --> G["Generate Alerts"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt](), [iocs/c2-iocs.txt](), [iocs/otx-hash-iocs.txt]()

## Detailed File Formats

### Filename IOCs Structure

The filename-iocs.txt file contains regex patterns for suspicious file names and paths:

```mermaid
graph LR
    A["filename-iocs.txt"] --> B["Header<br>Comments"]
    A --> C["Pattern<br>Definitions"]
    
    C --> D["REGEX;SCORE;MODIFIER"]
    
    D --> E1["\\svcsstat\.exe;70"]
    D --> E2["ProgramData\\Mail\\MailAg\\;80"]
    D --> E3["(TEMP|Temp)\\[^\\\\\"]+ \.(xmd|yls)$;80"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Filename IOCs are categorized in the file:
- APT group-specific indicators
- Malware family indicators
- Suspicious location/name patterns
- Hacktool indicators

Sources: [iocs/filename-iocs.txt]()

### Hash IOCs Structure

The hash-iocs.txt file organizes hashes by campaigns, threat actors, or malware families:

```mermaid
graph LR
    A["hash-iocs.txt"] --> B["Header<br>Comments"]
    A --> C["Hash<br>Definitions"]
    
    C --> D1["APT Group<br>Hashes"]
    C --> D2["Malware Family<br>Hashes"]
    C --> D3["Campaign<br>Hashes"]
    
    D1 --> E1["Five Eyes QUERTY"]
    D1 --> E2["Equation Group"]
    
    D2 --> F1["Regin"]
    D2 --> F2["Skeleton Key"]
    
    D3 --> G1["Carbanak APT"]
    D3 --> G2["Waterbug Attack"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/hash-iocs.txt]()

## Scoring System

The signature-base IOC system employs a scoring mechanism for filename IOCs to indicate the confidence level and assist in prioritization:

| Score Range | Confidence Level | Description |
|-------------|-----------------|-------------|
| 80-100      | High            | Known malware indicators, highly suspicious patterns |
| 60-79       | Medium          | Suspicious patterns, may indicate compromise |
| 45-59       | Low             | Former suspicious patterns, higher false positive rate |
| <45         | Informational   | Generic patterns, high false positive rate |

Sources: [iocs/filename-iocs.txt:124-228]()

## Example Use Cases

The IOC files in signature-base are particularly useful for:

1. **Threat Hunting**: Proactively searching for indicators of known threat actors across systems
2. **Incident Response**: Quickly identifying compromised systems during active breaches
3. **Forensic Analysis**: Examining systems for evidence of past compromise
4. **Vulnerability Response**: Identifying exploitation attempts for specific CVEs

Several IOC categories focus on specific threat actors or campaigns:

| Threat Actor/Campaign | IOC Types | Examples |
|-----------------------|-----------|----------|
| Regin | File paths, registry keys, hashes | `\\usbclass\.sys;80`, `\\msrdc64\.dat;80` |
| Equation Group | File paths, hashes | `ystem32\\ee\.dll;80`, `\\fanny\.bmp;80` |
| APT28/Sofacy | File paths, C2 domains | `\\msdeltemp\.dll;50`, `drivres-update.info` |
| Carbanak | Hashes, C2 domains | Multiple MD5 hashes, C2 domains |
| ProxyShell | YARA rules, file paths | Special YARA rules to detect exploitation |

Sources: [iocs/filename-iocs.txt:30-60](), [iocs/c2-iocs.txt:31-36](), [yara/expl_proxyshell.yar]()

## Relationship with YARA Rules

While the IOC files provide static indicators, YARA rules in the signature-base repository offer more complex pattern matching. YARA rules complement IOCs by providing:

1. Content-based detection regardless of filename or hash
2. Detection of previously unknown variants through pattern identification
3. Context-aware matching with condition logic

For exploitation vectors, specialized YARA rules are created to detect attempts and successful compromises, as seen in the ProxyShell exploit detection:

```mermaid
graph TD
    A["IOC Detection<br>Systems"] --> B["Static IOCs"]
    A --> C["YARA Rules"]
    
    B --> B1["Filename Patterns"]
    B --> B2["Hash Values"]
    B --> B3["C2 Indicators"]
    
    C --> C1["Content-Based<br>Detection"]
    C --> C2["Behavior Patterns"]
    C --> C3["Exploitation<br>Attempts"]
    
    C3 --> D1["ProxyShell<br>Exploitation"]
    C3 --> D2["LockBit<br>Indicators"]
    C3 --> D3["BPFDoor<br>Implants"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/expl_proxyshell.yar](), [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](), [yara/mal_lnx_implant_may22.yar]()

## Maintenance and Updates

The IOC files in signature-base are regularly updated to incorporate emerging threats. Updates typically include:

1. New campaigns and threat actors (e.g., recent additions for LockBit, BPFDoor)
2. CVE-specific indicators (e.g., ProxyShell, CitrixBleed)
3. Refinements to reduce false positives

The repository's collaborative nature allows security researchers to contribute new indicators as threats are discovered.

Sources: [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](), [yara/mal_lnx_implant_may22.yar](), [yara/expl_proxyshell.yar]()

## Conclusion

The IOC subsystem in signature-base provides a structured approach to identifying potential security compromises through various indicator types. By offering multiple detection methods (filenames, hashes, C2 servers) with confidence scoring, it allows for flexible and targeted threat hunting and incident response.

When used in conjunction with scanning tools like THOR and LOKI, and complemented by YARA rules, these IOCs form a comprehensive detection framework for a wide range of threats, from common malware to sophisticated APT campaigns.

---

# Page: Filename and Hash IOCs

# Filename and Hash IOCs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iocs/c2-iocs.txt](iocs/c2-iocs.txt)
- [iocs/filename-iocs.txt](iocs/filename-iocs.txt)
- [iocs/hash-iocs.txt](iocs/hash-iocs.txt)
- [yara/apt_nk_tradingtech_apr23.yar](yara/apt_nk_tradingtech_apr23.yar)
- [yara/apt_ransom_lockbit_citrixbleed_nov23.yar](yara/apt_ransom_lockbit_citrixbleed_nov23.yar)
- [yara/apt_sofacy.yar](yara/apt_sofacy.yar)
- [yara/apt_turla_kazuar.yar](yara/apt_turla_kazuar.yar)
- [yara/mal_lnx_implant_may22.yar](yara/mal_lnx_implant_may22.yar)
- [yara/thor_inverse_matches.yar](yara/thor_inverse_matches.yar)

</details>



## Overview

Filename and Hash Indicators of Compromise (IOCs) are fundamental detection mechanisms within the signature-base repository. These IOCs provide a lightweight, effective first-line defense for identifying malicious files based on either suspicious naming patterns or cryptographic hash values. This page describes the format, structure, and usage of these IOC types within the detection framework. For information about OTX and Command & Control (C2) server indicators, see [OTX and C2 IOCs](#2.2).

## File Structure and Organization

The repository maintains two primary IOC files for filename and hash-based detection:

```mermaid
graph TD
    A["IOC Files"] --> B["filename-iocs.txt"]
    A --> C["hash-iocs.txt"]
    
    B --> B1["Filename patterns"]
    B --> B2["Regex matching"]
    B --> B3["Confidence scores"]
    
    C --> C1["MD5 hashes"]
    C --> C2["SHA1 hashes"]
    C --> C3["SHA256 hashes"]
    C --> C4["Malware attribution"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt]()

## Filename IOCs

### Format and Structure

The filename-iocs.txt file contains filename-based indicators that use regular expressions to match suspicious file paths and names. Each entry follows this format:

```
REGEX;SCORE
```

Where:
- **REGEX**: A regular expression pattern that matches suspicious filenames or paths
- **SCORE**: A numeric value between 0-100 indicating confidence that matched files are malicious

Higher scores represent higher confidence in the malicious nature of matched files. The scoring system helps prioritize alerts and reduce false positives.

```mermaid
graph LR
    A["Filename IOC Entry"] --> B["Regular Expression Pattern"]
    A --> C["Confidence Score"]
    
    B --> D["\\msuta64\\.dll;80"]
    C --> E["80 = High Confidence"]
    
    F["Example: \\msuta64\\.dll;80"] --> G["Matches: msuta64.dll"]
    F --> H["Score: 80 (High)"]
    F --> I["Context: Skeleton Key Malware"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt:1-25]()

### Categories of Filename IOCs

The file includes patterns for various threat types:

| Category | Description | Score Range | Example Pattern |
|----------|-------------|-------------|----------------|
| APT Campaigns | Nation-state associated malware | 70-85 | `\\usbclass\.sys;80` (Regin) |
| Ransomware | File names associated with ransomware | 60-85 | `\\HELP_DECRYPT\.URL;60` (CryptoWall) |
| Webshells | Common webshell file patterns | 75-85 | `\\AfAMeA1\\index\.jsp;75` |
| Generic Malware | Common malicious file naming | 45-70 | `\\win\.exe$;45` |
| Suspicious Tools | Legitimate tools in suspicious locations | 45-65 | `\\nc\.exe;80` |
| Homoglyph Abuse | Files mimicking system files with character substitution | 45-55 | `\\csrs\.exe;45` |

Sources: [iocs/filename-iocs.txt:27-1226]()

### Implementation Details

The filename IOCs employ case-sensitive regular expressions. The system also supports exclusion patterns to reduce false positives on legitimate files. For example:

```
\\whatsapp\.exe;55;(\\WhatsApp|\\Prefetch\\|\\(Packages|WindowsApps)\\.{8}\.WhatsAppDesktop)
```

This pattern flags "whatsapp.exe" as suspicious (score 55) except when found in legitimate locations specified after the second semicolon.

Sources: [iocs/filename-iocs.txt:247]()

## Hash IOCs

### Format and Structure

The hash-iocs.txt file contains cryptographic hash values of known malicious files. Each entry follows one of these formats:

```
MD5;COMMENT
SHA1;COMMENT
SHA256;COMMENT
```

Where:
- **Hash value**: A cryptographic hash in MD5, SHA1, or SHA256 format
- **COMMENT**: Description providing context about the malware or threat actor

```mermaid
graph LR
    A["Hash IOC Entry"] --> B["Hash Value"]
    A --> C["Comment/Description"]
    
    B --> D["MD5/SHA1/SHA256"]
    C --> E["Threat Actor/Malware Family/Campaign"]
    
    F["Example Entry"] --> G["4fef5e34143e646dbf9907c4374276f5;securelist.com https://goo.gl/nkbFwv"]
    F --> H["Hash: 4fef5e34143e646dbf9907c4374276f5"]
    F --> I["Context: securelist.com reference"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/hash-iocs.txt:1-17]()

### Hash Types and Usage

The file supports three hash formats, each with its own characteristics:

| Hash Type | Length | Collision Resistance | Example |
|-----------|--------|----------------------|---------|
| MD5 | 32 characters | Lower | `0c2674c3a97c53082187d930efb645c2` |
| SHA1 | 40 characters | Medium | `ad61e8daeeba43e442514b177a1b41ad4b7c6727` |
| SHA256 | 64 characters | High | `225e9596de85ca7b1025d6e444f6a01aa6507feef213f4d2e20da9e7d5d8e430` |

Each hash provides a unique fingerprint of a malicious file, enabling precise identification regardless of filename. Hash IOCs offer high confidence detection with minimal false positives.

Sources: [iocs/hash-iocs.txt:14-16]()

### Organization of Hash IOCs

Hash entries are grouped by campaign, threat actor, or malware family, providing valuable context for investigation:

| Threat Group/Malware | Examples | Source |
|----------------------|----------|--------|
| Five Eyes QUERTY Malware | `5d853a8de18d844a9ab269f3d51e5072` | Lines 35-43 |
| Skeleton Key Malware | `ad61e8daeeba43e442514b177a1b41ad4b7c6727` | Lines 45-53 |
| Regin Malware | `20831e820af5f41353b5afab659f2ad42ec6df5d9692448872f3ed8bbb40ab92` | Lines 56-88 |
| Carbanak APT | `0022c1fe1d6b036de2a08d50ac5446a5` | Lines 133-237 |

Sources: [iocs/hash-iocs.txt:35-297]()

## Integration with Detection Tools

The filename and hash IOCs integrate with scanners like THOR and LOKI to provide comprehensive threat detection capabilities.

```mermaid
graph TD
    A["Signature-Base Repository"] --> B["filename-iocs.txt"]
    A --> C["hash-iocs.txt"]
    A --> D["YARA Rules"]
    
    B --> E["Scanner (THOR/LOKI)"]
    C --> E
    D --> E
    
    E --> F["File System Scan"]
    F --> G["Match Found?"]
    
    G -->|"Yes"| H["Alert Based on IOC Score/Type"]
    G -->|"No"| I["Continue Scanning"]
    
    H --> J["Investigation"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt]()

## Detection Process

During a system scan, detection tools:

1. Parse filename-iocs.txt and hash-iocs.txt into memory
2. For filename detection:
   - Compare each file path against regex patterns
   - Apply exclusion patterns if present
   - Alert if match found, based on confidence score
3. For hash detection:
   - Calculate cryptographic hash of scanned files
   - Compare against hash IOC database
   - Alert if exact match found

Filename IOCs provide broader coverage with higher false positive potential, while hash IOCs provide precise identification with near-zero false positives.

## Inverse Matching and Special Detection Techniques

The signature-base also supports inverse hash and filename matching used to detect manipulated system files. For instance, the Thor yara inverse matches identify anomalies in system files by alerting when expected strings are not found in critical system files.

This technique helps identify:
- System file manipulation by APT actors
- Backdoored system utilities
- File name or path abuse (e.g., malware masquerading as system files)

Sources: [yara/thor_inverse_matches.yar:3-130]()

## Considerations and Best Practices

When using filename and hash IOCs:

1. **Filename matches**: Consider the score value to determine priority
   - Scores 75+: High confidence indicators requiring immediate investigation
   - Scores 40-60: May require additional context or correlation with other indicators
  
2. **Hash matches**: Always investigate immediately as these are high-confidence indicators

3. **False positives**: Be aware that certain filename patterns may trigger on legitimate software
   - Review the exclusion patterns in the filename IOCs 
   - Consider implementing additional environment-specific exclusions

4. **Regular updates**: Ensure IOC databases are updated regularly to detect emerging threats

Sources: [iocs/filename-iocs.txt](), [iocs/hash-iocs.txt]()

## Conclusion

Filename and hash IOCs provide a fundamental detection mechanism within the signature-base framework. While filename-based detection offers broader coverage with variable confidence scores, hash-based detection provides precise identification of known malicious files. Used together, they form a robust first line of defense against known threats and suspicious files.

For related information on network-based indicators, see [OTX and C2 IOCs](#2.2).

---

# Page: OTX and C2 IOCs

# OTX and C2 IOCs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [iocs/otx-hash-iocs.txt](iocs/otx-hash-iocs.txt)
- [yara/expl_proxyshell.yar](yara/expl_proxyshell.yar)

</details>



## Purpose and Scope

This document describes the structure, format, and usage of Open Threat Exchange (OTX) Indicators of Compromise (IOCs) and Command and Control (C2) IOCs within the signature-base repository. These IOC collections provide critical threat intelligence for detecting malicious activity through hash-based identification and C2 communication patterns. For information about other types of IOCs such as filename-based indicators, see [Filename and Hash IOCs](#2.1).

## Overview

The signature-base repository includes curated lists of indicators that help security tools identify threats through different detection methods. OTX and C2 IOCs specifically focus on identifying malware samples through cryptographic hashes and detecting malicious network communications through command and control server indicators.

```mermaid
graph TD
    subgraph "IOC Infrastructure"
        OTX["Open Threat Exchange (OTX)"] --> |"Threat Intelligence"| OTX_HASH["OTX Hash IOCs"]
        THREAT_REPORTS["Security Research Reports"] --> |"C2 Indicators"| C2_IOCS["C2 Server IOCs"]
    end
    
    subgraph "Detection Systems"
        OTX_HASH --> |"Consumed by"| SCANNER["Scanner Systems<br>(THOR/LOKI)"]
        C2_IOCS --> |"Consumed by"| SCANNER
        SCANNER --> |"Triggers"| ALERTS["Threat Alerts"]
    end
```

Sources: [iocs/otx-hash-iocs.txt:1-540]()

## OTX Hash IOCs

### File Structure and Format

The OTX hash IOCs are stored in a text file with a simple delimited format. Each line represents a single indicator with its associated metadata:

```
HASH;DESCRIPTION SOURCE_URL
```

The file contains both SHA-256 (64 hexadecimal characters) and MD5 (32 hexadecimal characters) hashes, allowing for identification of malicious files regardless of which hash algorithm is used by scanning tools.

### Example Entries

```
176AD6129ECE312F128A3195BF5AFC130801F2E849F89BC97610C1CE8D730772;Flash Exploit, CVE-2018-4878, Spotted in The Wild...
05749F08EBD9762511C6DA92481E87D8;Drive-by download campaign targets Chinese websites...
```

The description field typically contains:
- The name or type of malware
- Associated CVE identifiers
- Campaign information
- Brief context about the threat

Sources: [iocs/otx-hash-iocs.txt:1-25]()

### Covered Threat Categories

The OTX hash IOCs cover a wide range of threat types:

| Threat Category | Examples | Typical Features |
|-----------------|----------|------------------|
| Exploits | CVE-2018-4878 (Flash), Oracle Server exploits | Typically target specific vulnerable software versions |
| Ransomware | WannaCry, SamSam | File encryption capabilities, ransom notes |
| APT Campaigns | Lazarus, Sofacy | Advanced persistent threats with nation-state connections |
| Cryptominers | Monero miners | CPU resource consumption, mining pool connections |
| Banking Trojans | AZORult | Credential theft, banking site targeting |
| Backdoors | Chaos | Persistent access, stealthy communication |

Sources: [iocs/otx-hash-iocs.txt:1-540]()

## C2 IOC Structure

Command and Control (C2) IOCs focus on the network infrastructure used by malware to communicate with attacker-controlled servers. These indicators help security teams detect infected systems by monitoring for suspicious network connections.

```mermaid
graph TD
    subgraph "C2 Infrastructure Detection"
        C2_SERVER["Command & Control Server"] --> |"Controls"| INFECTED["Infected Host"]
        C2_IOC["C2 IOC Indicators"] --> |"Identifies"| C2_SERVER
        C2_IOC --> |"Detects"| COMMS["Malicious Communications"]
    end
    
    subgraph "IOC Types"
        DOM["Domain Names"] --> C2_IOC
        IP["IP Addresses"] --> C2_IOC
        URL["URL Patterns"] --> C2_IOC
        HTTP["HTTP Headers"] --> C2_IOC
        TLS["TLS Certificates"] --> C2_IOC
    end
```

Sources: [iocs/otx-hash-iocs.txt:1-540]()

### C2 IOC Categories

The C2 IOCs are organized by malware family or campaign to facilitate targeted scanning based on threat intelligence priorities:

| Malware Family | C2 Communication Method | Notable Characteristics |
|----------------|-------------------------|-------------------------|
| WannaCry | SMB exploitation, hardcoded kill-switch domain | Worm-like spreading via MS17-010 |
| Lazarus Tools | Custom C2 protocols, HTTPS | Sophisticated obfuscation techniques |
| ProxyShell | Web shells, Exchange server backdoors | Exchange server targeting |
| Mirai Variants | IRC, Custom binary protocols | IoT device targeting, DDoS capability |
| AZORult | HTTP POST requests with encrypted data | Information stealing, loader capabilities |

Sources: [iocs/otx-hash-iocs.txt:24-30](), [yara/expl_proxyshell.yar:1-25]()

## Integration with Detection Systems

The OTX and C2 IOCs are designed to integrate seamlessly with security tools like THOR and LOKI scanners. These IOCs enable multiple detection mechanisms that work together to provide comprehensive threat coverage.

```mermaid
flowchart TD
    subgraph "IOC Sources"
        OTX["AlienVault OTX"] --> |"Contributes to"| OTX_HASHES["otx-hash-iocs.txt"]
        RESEARCH["Security Research"] --> |"Contributes to"| C2_INDICATORS["c2-iocs.txt"]
    end
    
    subgraph "Signature-Base Components"
        OTX_HASHES --> SCANNER["THOR/LOKI Scanner"]
        C2_INDICATORS --> SCANNER
        YARA["YARA Rules"] --> SCANNER
    end
    
    subgraph "Detection Methods"
        SCANNER --> HASH_MATCH["Hash-based Detection"]
        SCANNER --> NET_DETECT["Network Traffic Analysis"]
        SCANNER --> YARA_MATCH["YARA Pattern Matching"]
        
        HASH_MATCH --> |"Triggers on"| ALERT["Alert/Report"]
        NET_DETECT --> |"Triggers on"| ALERT
        YARA_MATCH --> |"Triggers on"| ALERT
    end
```

Sources: [iocs/otx-hash-iocs.txt:1-20](), [yara/expl_proxyshell.yar:1-35]()

## Threat Intelligence Sources

The OTX and C2 IOCs are sourced from various threat intelligence providers and security research organizations. Each indicator includes a reference to its original source, allowing users to obtain additional context about the threat.

Common sources include:
- Security blogs (e.g., Morphisec, TrendMicro, Malwarebytes)
- Threat research papers (e.g., Recorded Future)
- Vendor security advisories (e.g., Symantec)
- Open-source intelligence platforms (e.g., AlienVault OTX)

The diversity of sources ensures comprehensive coverage across various threat types and target industries.

Sources: [iocs/otx-hash-iocs.txt:1-540]()

## Example Usage Scenarios

### Scenario 1: WannaCry Detection

The signature-base includes numerous WannaCry indicators in the OTX hash and C2 IOCs. When scanning a potentially compromised system, tools like THOR and LOKI will:
1. Check file hashes against the WannaCry indicators
2. Look for evidence of C2 communication attempts
3. Apply relevant YARA rules to detect WannaCry variants

### Scenario 2: ProxyShell Exploit Detection

For ProxyShell exploits targeting Microsoft Exchange servers:
1. C2 IOCs help identify communication with attacker-controlled servers
2. OTX hash IOCs identify known malicious webshells dropped by ProxyShell
3. Specialized YARA rules detect exploitation patterns in log files and filesystem artifacts

Sources: [iocs/otx-hash-iocs.txt:217-540](), [yara/expl_proxyshell.yar:1-35]()

## Maintenance and Updates

The OTX and C2 IOC collections are regularly updated as new threat intelligence becomes available. Each indicator entry includes the source and context that helps maintainers and users understand the threat landscape evolution over time.

Updates typically occur when:
- New major vulnerabilities are exploited in the wild
- Significant malware campaigns are identified
- Threat research reveals new C2 infrastructure
- APT groups deploy new tools and techniques

This continuous update process ensures that the detection capabilities remain effective against evolving threats.

Sources: [iocs/otx-hash-iocs.txt:1-540]()

---

# Page: YARA Rules

# YARA Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yara-assemble.yml](.github/workflows/yara-assemble.yml)
- [README.md](README.md)
- [yara/apt_apt29_nobelium_may21.yar](yara/apt_apt29_nobelium_may21.yar)
- [yara/apt_apt37.yar](yara/apt_apt37.yar)
- [yara/apt_ncsc_report_04_2018.yar](yara/apt_ncsc_report_04_2018.yar)
- [yara/apt_ta18_074A.yar](yara/apt_ta18_074A.yar)
- [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar](yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar)
- [yara/expl_cve_2021_26084_confluence_log.yar](yara/expl_cve_2021_26084_confluence_log.yar)
- [yara/gen_fake_amsi_dll.yar](yara/gen_fake_amsi_dll.yar)
- [yara/gen_malware_MacOS_plist_suspicious.yar](yara/gen_malware_MacOS_plist_suspicious.yar)
- [yara/gen_susp_obfuscation.yar](yara/gen_susp_obfuscation.yar)
- [yara/gen_susp_svg_js_phish_mar25.yar](yara/gen_susp_svg_js_phish_mar25.yar)
- [yara/gen_suspicious_strings.yar](yara/gen_suspicious_strings.yar)
- [yara/gen_webshells.yar](yara/gen_webshells.yar)
- [yara/gen_webshells_ext_vars.yar](yara/gen_webshells_ext_vars.yar)
- [yara/mal_octowave_loader_mar25.yar](yara/mal_octowave_loader_mar25.yar)
- [yara/yara_mixed_ext_vars.yar](yara/yara_mixed_ext_vars.yar)

</details>



YARA rules form the core detection mechanism of the signature-base repository. They provide pattern-matching capabilities to identify malicious files, suspicious behaviors, and indicators of compromise across systems. This page covers the structure, organization, and usage of YARA rules within the repository. For information about Indicators of Compromise (IOCs), see [Indicators of Compromise (IOCs)](#2).

## YARA Rule Overview

YARA is a pattern matching tool designed to help malware researchers identify and classify malware samples. In the signature-base repository, YARA rules are used to detect various threats ranging from general malware to specific APT campaigns, web shells, and exploitation techniques.

The YARA rules in this repository follow a specific design philosophy:

1. High quality with minimal false positives
2. Clear structure and organization
3. Consistent rule format
4. Regular updates to address emerging threats

Sources: [README.md:8-13]()

## Rule Structure

A typical YARA rule consists of four main components:

```mermaid
graph TD
    A["YARA Rule"] --> B["Rule Header"]
    A --> C["Meta Section"]
    A --> D["Strings Section"]
    A --> E["Condition Section"]
    
    B --> B1["rule name modifier { ... }"]
    C --> C1["description, author, date, etc."]
    D --> D1["Pattern definitions ($string_name = ...)"]
    E --> E1["Logical conditions that trigger the rule"]
```

### Rule Header

The rule header defines the rule name and optional modifiers. The name should be unique and descriptive of what the rule detects.

### Meta Section

The meta section provides context about the rule, such as:

- Description of what the rule detects
- Author information
- References to related sources
- Creation and modification dates
- Hash values of known samples
- Severity score

Example:
```
meta:
    description = "Detects BoomBox malware used by APT29 / NOBELIUM"
    author = "Florian Roth (Nextron Systems)"
    reference = "https://www.microsoft.com/security/blog/2021/05/28/breaking-down-nobeliums-latest-early-stage-toolset/"
    date = "2021-05-29"
    hash1 = "0acb884f2f4cfa75b726cb8290b20328c8ddbcd49f95a1d761b7d131b95bafec"
```

Sources: [yara/apt_apt29_nobelium_may21.yar:206-215]()

### Strings Section

The strings section defines the patterns to search for within files. These can be:

- Text strings (ASCII or wide character)
- Hex patterns (raw bytes)
- Regular expressions

Example:
```
strings:
    $x1 = "\\Microsoft\\NativeCache\\NativeCacheSvc.dll" wide
    $x2 = "\\NativeCacheSvc.dll _configNativeCache" wide
    $a1 = "/content.dropboxapi.com" wide fullword
```

Sources: [yara/apt_apt29_nobelium_may21.yar:216-221]()

### Condition Section

The condition section defines the logical conditions that must be met for the rule to trigger. This can include:

- Logical operators (and, or, not)
- Count operators
- File properties (filesize, uint16, etc.)
- Position constraints

Example:
```
condition:
    uint16(0) == 0x5a4d and
    filesize < 40KB and
    3 of them or 4 of them
```

Sources: [yara/apt_apt29_nobelium_may21.yar:230-233]()

## Rule Categories

The YARA rules in the signature-base repository are organized into different categories based on their detection focus:

```mermaid
graph LR
    A["YARA Rules"] --> B["Malware Detection"]
    A --> C["APT Detection"]
    A --> D["Webshell Detection"]
    A --> E["Exploit Detection"]
    A --> F["Suspicious Behavior"]
    
    B --> B1["Generic malware patterns"]
    B --> B2["Specific malware families"]
    
    C --> C1["APT group-specific rules"]
    C --> C2["Campaign-specific rules"]
    
    D --> D1["PHP webshells"]
    D --> D2["ASP webshells"]
    D --> D3["JSP webshells"]
    
    E --> E1["Known vulnerability exploitation"]
    E --> E2["Zero-day detection"]
    
    F --> F1["Obfuscation techniques"]
    F --> F2["Suspicious strings"]
    F --> F3["Anomalous behavior"]
```

Sources: [mermaid diagram from core detection capabilities](), [yara/gen_webshells.yar:5-81](), [yara/apt_apt29_nobelium_may21.yar:1-323]()

### Malware Detection

Rules designed to detect generic malware patterns or specific malware families. These rules often look for characteristic code patterns, strings, or behaviors associated with known malware.

### APT Campaign Detection

Rules targeting Advanced Persistent Threats (APTs) and their campaigns. These rules are typically created in response to specific threat intelligence and are designed to detect tools, techniques, and procedures (TTPs) used by known threat actors.

Example: The APT29/NOBELIUM rules detect various components of their toolset including BoomBox, NativeZone, and EnvyScout.

Sources: [yara/apt_apt29_nobelium_may21.yar:56-323]()

### Webshell Detection

Rules for detecting web shells across different technologies. The repository has extensive coverage of web shell detection, particularly for PHP-based web shells.

The PHP webshell detection rules follow a specific approach:

1. Identify payload execution mechanisms (eval, exec, system, etc.)
2. Look for input methods (GET, POST, REQUEST parameters)
3. Check for obfuscation techniques
4. Add constraints to reduce false positives

Sources: [yara/gen_webshells.yar:5-26]()

### Exploit Detection

Rules for detecting exploitation attempts against known vulnerabilities. These rules often look for specific patterns in logs or forensic artifacts that indicate an exploitation attempt.

Example: Rules for detecting exploitation of Citrix NetScaler ADC vulnerability (CVE-2023-3519).

Sources: [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:1-102]()

### Suspicious Behavior Detection

Rules for flagging potentially suspicious behaviors, obfuscation techniques, or anomalies that may indicate malicious activity. These rules may have a lower confidence score but can help identify subtle indicators of compromise.

Sources: [yara/gen_suspicious_strings.yar:1-457](), [yara/gen_susp_obfuscation.yar:1-136]()

## Detection Methodologies

The YARA rules in the repository employ various detection methodologies to identify threats:

```mermaid
graph TD
    A["Detection Methodologies"] --> B["Signature-Based"]
    A --> C["Behavioral"]
    A --> D["Anomaly-Based"]
    
    B --> B1["String Matching"]
    B --> B2["Byte Pattern Matching"]
    B --> B3["Hash Matching"]
    
    C --> C1["Suspicious API Usage"]
    C --> C2["Command Sequences"]
    C --> C3["Process Activity"]
    
    D --> D1["File Size Anomalies"]
    D --> D2["Extension/Content Mismatch"]
    D --> D3["Entropy Analysis"]
    D --> D4["Obfuscation Detection"]
```

Sources: [mermaid diagram from threat detection methodologies]()

### Signature-Based Detection

This approach matches specific patterns or signatures known to be associated with malicious activity. Examples include:

- String matching: Looking for suspicious function names or command strings
- Byte pattern matching: Identifying specific byte sequences in executable files
- Hash matching: Comparing file hashes against known malicious files

### Behavioral Detection

This approach looks for suspicious behaviors rather than specific signatures. Examples include:

- Identifying suspicious API usage
- Detecting unusual command sequences
- Flagging abnormal process activity

### Anomaly-Based Detection

This approach identifies deviations from normal patterns. Examples include:

- File size anomalies
- Mismatches between file extension and content
- High entropy in file sections (indicating encryption or obfuscation)
- Use of obfuscation techniques

## External Variables in YARA Rules

Some YARA rules in the repository use external variables for context-aware scanning. These rules require scanning tools that support these variables, such as LOKI or THOR.

```mermaid
graph TB
    A["External Variables in YARA Rules"] --> B["filename"]
    A --> C["filepath"]
    A --> D["extension"]
    A --> E["filetype"]
    A --> F["owner"]
    
    B --> B1["Used for checking specific filenames"]
    C --> C1["Used for path-based checks"]
    D --> D1["Used for extension-based filtering"]
    E --> E1["Used for file type validation"]
    F --> F1["Used for file ownership checks"]
    
    G["Example Files"] --> H["generic_anomalies.yar"]
    G --> I["general_cloaking.yar"]
    G --> J["gen_webshells_ext_vars.yar"]
    G --> K["thor_inverse_matches.yar"]
    G --> L["yara_mixed_ext_vars.yar"]
    G --> M["configured_vulns_ext_vars.yar"]
    G --> N["gen_fake_amsi_dll.yar"]
```

Sources: [README.md:23-34](), [yara/yara_mixed_ext_vars.yar:1-557](), [yara/gen_webshells_ext_vars.yar:1-103]()

### Common External Variables

- **filename**: The name of the file being scanned (e.g., checking if a file named "amsi.dll" has abnormal characteristics)
- **filepath**: The complete path of the file (e.g., checking if a file is in a suspicious location)
- **extension**: The file extension (e.g., verifying that the extension matches the file content)
- **filetype**: The determined file type (e.g., ensuring an EXE file isn't pretending to be a document)
- **owner**: The file owner (e.g., detecting when critical system files have unexpected owners)

### Examples of External Variable Usage

```
condition:
    uint16(0) == 0x5a4d and filesize < 3000KB and all of them or 4 of them
    and not filename == "acrotray.exe" and not filename == "AcroTray.exe"
```

```
condition:
    filesize < 10MB and $sa1
    or (
        filepath == "/var/log"
        and filename matches /^(bash|sh)\.log/
        and 1 of ($sb*)
    )
```

Sources: [yara/yara_mixed_ext_vars.yar:23-26](), [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar:19-24]()

## Rule Development Techniques

The repository employs various techniques to create effective YARA rules:

### String Definition Techniques

- **Text strings**: Simple ASCII or wide-character strings
  ```
  $s1 = "suspicious string" ascii
  $s2 = "another string" wide
  ```

- **Hex patterns**: Raw byte sequences
  ```
  $h1 = { 4D 5A 90 00 }
  ```

- **Regular expressions**: Pattern matching with wildcards
  ```
  $r1 = /eval\s*\(\s*\$_POST\[\s*['"]/ nocase
  ```

### Condition Logic

- **Simple conditions**: Basic logical operations
  ```
  condition:
      $s1 and $s2
  ```

- **Counting conditions**: Threshold-based matching
  ```
  condition:
      3 of ($s*)
  ```

- **Complex conditions**: Multi-level logic with grouping
  ```
  condition:
      uint16(0) == 0x5a4d and
      filesize < 1000KB and
      ($x1 or (2 of ($s*) and 1 of ($a*)))
  ```

### False Positive Reduction

- **File properties checks**: Validating file type, size, or structure
  ```
  condition:
      uint16(0) == 0x5a4d and filesize < 100KB and all of ($s*)
  ```

- **Exclusion patterns**: Explicitly excluding known false positives
  ```
  $fp1 = "legitimate string"
  condition:
      all of ($s*) and not any of ($fp*)
  ```

- **Contextual constraints**: Ensuring patterns appear in specific contexts
  ```
  condition:
      $a at 0 and $b in (100..200) and #c > 5
  ```

Sources: [yara/gen_webshells.yar:83-411](), [yara/gen_suspicious_strings.yar:11-31]()

## Rule Organization in the Repository

The YARA rules in the repository are organized into files based on their purpose and focus:

### Naming Conventions

Files follow a consistent naming pattern:

- `apt_*.yar`: Rules for specific APT groups or campaigns
- `gen_*.yar`: Generic rules for various threat types
- `expl_*.yar`: Rules for specific exploits or vulnerabilities
- `mal_*.yar`: Rules for specific malware families

### Rule Assembly

The repository includes a GitHub workflow that assembles individual YARA rule files into a single combined file, excluding those that use external variables.

```
signature-base.yar = all individual .yar files EXCEPT:
- generic_anomalies.yar
- general_cloaking.yar
- gen_webshells_ext_vars.yar
- thor_inverse_matches.yar
- yara_mixed_ext_vars.yar
- configured_vulns_ext_vars.yar
- gen_fake_amsi_dll.yar
- expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar
- yara-rules_vuln_drivers_strict_renamed.yar
```

Sources: [.github/workflows/yara-assemble.yml:1-32]()

## Integration with Scanning Tools

The YARA rules in the signature-base repository are primarily designed for use with:

1. **LOKI**: An open-source scanner for detecting indicators of compromise
2. **THOR Lite**: A commercial endpoint scanner from Nextron Systems

Both tools support the external variables required by some of the rules and are designed to effectively handle and interpret the rule conditions.

## Conclusion

YARA rules in the signature-base repository provide a robust mechanism for detecting various threats, from general malware to specific APT campaigns and exploitation techniques. The rules are organized, well-documented, and designed to minimize false positives while maintaining high detection rates.

The repository continues to evolve, with new rules being added to address emerging threats and existing rules being updated to improve detection capabilities.

---

# Page: Webshell Detection

# Webshell Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_apt29_nobelium_may21.yar](yara/apt_apt29_nobelium_may21.yar)
- [yara/gen_malware_MacOS_plist_suspicious.yar](yara/gen_malware_MacOS_plist_suspicious.yar)
- [yara/gen_susp_obfuscation.yar](yara/gen_susp_obfuscation.yar)
- [yara/gen_susp_svg_js_phish_mar25.yar](yara/gen_susp_svg_js_phish_mar25.yar)
- [yara/gen_suspicious_strings.yar](yara/gen_suspicious_strings.yar)
- [yara/gen_webshells.yar](yara/gen_webshells.yar)
- [yara/mal_octowave_loader_mar25.yar](yara/mal_octowave_loader_mar25.yar)
- [yara/mixed_open_source_export.yar](yara/mixed_open_source_export.yar)
- [yara/thor-hacktools.yar](yara/thor-hacktools.yar)
- [yara/thor-webshells.yar](yara/thor-webshells.yar)

</details>



This page details the webshell detection mechanisms in the signature-base repository. Webshells are malicious scripts uploaded to web servers that allow attackers to remotely control and execute commands through a web interface. The repository contains a comprehensive collection of YARA rules specifically designed to detect various types of webshells across different web technologies.

## Overview of Webshell Detection Approach

The signature-base repository employs a methodical approach to detect webshells, focusing on their core characteristics rather than specific implementations. This approach makes the detection more robust against new and modified webshells.

```mermaid
graph TD
    A["Webshell Detection Methodology"] --> B["Input Detection"]
    A --> C["Payload Detection"]
    A --> D["Obfuscation Detection"]
    A --> E["Suspicious String Detection"]
    
    B --> B1["HTTP GET Parameters"]
    B --> B2["HTTP POST Parameters"]
    B --> B3["HTTP Input Streams"]
    B --> B4["HTTP Headers"]
    
    C --> C1["Direct Command Execution"]
    C --> C2["Indirect Code Evaluation"]
    
    C1 --> C1A["exec()"]
    C1 --> C1B["system()"]
    C1 --> C1C["shell_exec()"]
    C1 --> C1D["passthru()"]
    
    C2 --> C2A["eval()"]
    C2 --> C2B["create_function()"]
    C2 --> C2C["preg_replace /e"]
    C2 --> C2D["callback functions"]
    
    D --> D1["Base64 Encoding"]
    D --> D2["String Splitting"]
    D --> D3["Code Concatenation"]
    D --> D4["Custom Encoding"]
    
    E --> E1["'WebShell' String"]
    E --> E2["Hacker References"]
    E --> E3["Suspicious Functions"]
    E --> E4["Command Execution UI"]
```

Sources: [yara/gen_webshells.yar:5-81]()

### Core Detection Principles

The detection relies on two fundamental principles:

1. **Identifying the payload execution mechanism** - Webshells must have some way to execute commands or code on the server. This can be:
   - Direct: Using functions like `exec`, `system`, `shell_exec`, etc.
   - Indirect: Using `eval`, callbacks, `create_function`, etc.

2. **Identifying attacker input methods** - Webshells must have a way to receive commands from the attacker, such as:
   - GET parameters (`$_GET`)
   - POST parameters (`$_POST`)
   - HTTP input streams (`php://input`)
   - HTTP headers (`$_SERVER['HTTP_*']`)

The detection rules look for combinations of input methods and payload execution techniques to identify webshells with high confidence.

Sources: [yara/gen_webshells.yar:9-21]()

## Types of Webshells and Detection Rules

The signature-base repository contains rules for detecting various types of webshells, organized by language and detection techniques.

```mermaid
graph TD
    A["Webshell Detection Rules"] --> B["PHP Webshells"]
    A --> C["ASP Webshells"]
    A --> D["JSP Webshells"]
    
    B --> B1["WEBSHELL_PHP_Generic"]
    B --> B2["WEBSHELL_PHP_Generic_Callback"]
    B --> B3["WEBSHELL_PHP_Base64_Encoded_Payloads"]
    
    C --> C1["WEBSHELL_ASP_SHELL"]
    C --> C2["WEBSHELL_ASP_CMD"]
    C --> C3["WEBSHELL_ASPX"]
    
    D --> D1["WEBSHELL_JSP_Generic"]
    D --> D2["WEBSHELL_JSP_Upload"]
    D --> D3["WEBSHELL_JSP_Redirect"]
    
    A --> E["Known Webshell Families"]
    E --> E1["Weevely Webshell"]
    E --> E2["C99 Shell"]
    E --> E3["WSO WebShell"]
    E --> E4["R57 Shell"]
```

Sources: [yara/gen_webshells.yar:83-411](), [yara/thor-webshells.yar:14-30]()

### PHP Webshells

PHP is the most common language for webshells due to its widespread use in web development. The repository includes three main types of PHP webshell detection rules:

1. **WEBSHELL_PHP_Generic** - A general rule for detecting PHP webshells with suspicious input methods and payload execution functions.
   
   Key detection patterns:
   - PHP file identification (tags like `<?php`, `<?`, etc.)
   - Input method detection (`$_GET`, `$_POST`, etc.)
   - Payload function detection (`eval`, `exec`, `system`, etc.)
   - Suspicious string identification ("WebShell", "hacker", etc.)

2. **WEBSHELL_PHP_Generic_Callback** - A rule focused on PHP webshells that use callback functions to execute code.
   
   Key detection patterns:
   - Input method detection
   - Callback function detection (`array_map`, `array_filter`, etc.)
   - Size and suspicious string checks to reduce false positives

3. **WEBSHELL_PHP_Base64_Encoded_Payloads** - A rule targeting PHP webshells that use base64 encoding to hide their payloads.
   
   Key detection patterns:
   - Presence of `base64_decode` function
   - Encoded strings representing malicious functions
   - Combinations of decoding and execution functions

Sources: [yara/gen_webshells.yar:83-411](), [yara/gen_webshells.yar:720-810]()

### ASP and JSP Webshells

The repository also includes rules for detecting webshells in other common web technologies:

1. **ASP/ASP.NET Webshells** - Rules targeting webshells for Windows-based web servers.
   
   Key detection patterns:
   - Command execution (`cmd.exe`, `WScript.Shell`, etc.)
   - File operations
   - Suspicious strings and patterns specific to ASP

2. **JSP Webshells** - Rules for Java-based web servers.
   
   Key detection patterns:
   - Java-specific execution methods
   - JNI/Runtime calls
   - Common JSP webshell strings and functions

Sources: [yara/thor-webshells.yar:31-650]()

### Known Webshell Families

In addition to generic detection, the repository includes rules for specific, well-known webshell families:

- **Weevely** - A sophisticated PHP webshell with encryption
- **C99/R57** - Popular PHP webshells with extensive features
- **WSO/FilesMan** - PHP webshell with file management capabilities
- **China Chopper** - A minimal, highly obfuscated webshell

These rules target unique strings, functions, or patterns specific to each webshell family.

Sources: [yara/thor-webshells.yar:14-30](), [yara/thor-webshells.yar:47-63]()

## YARA Rule Structure for Webshell Detection

The YARA rules in the signature-base repository follow a structured approach to detect webshells while minimizing false positives.

```mermaid
graph TD
    A["YARA Rule Structure"] --> B["String Identification"]
    A --> C["Condition Logic"]
    A --> D["False Positive Reduction"]
    
    B --> B1["Payload Function Strings"]
    B --> B2["Input Method Strings"]
    B --> B3["Obfuscation Pattern Strings"]
    B --> B4["Suspicious String Indicators"]
    
    C --> C1["Input + Payload Validation"]
    C --> C2["Size-Based Conditions"]
    C --> C3["Content Type Verification"]
    C --> C4["Combined Suspicious Indicators"]
    
    D --> D1["False Positive Strings"]
    D --> D2["File Type Verification"]
    D --> D3["Content Context Analysis"]
    D --> D4["Multiple Condition Requirements"]
```

Sources: [yara/gen_webshells.yar:83-121](), [yara/gen_webshells.yar:339-411]()

### String Identification Components

The string identification section of the rules contains several categories of strings:

1. **Payload Function Strings** - Functions that can execute code or commands:
   - `eval`, `exec`, `system`, `shell_exec`, `passthru`, etc.
   - Regex patterns to match obfuscated usage of these functions

2. **Input Method Strings** - Ways for the attacker to provide input:
   - `$_GET`, `$_POST`, `$_REQUEST`, `php://input`
   - HTTP header accessors like `$_SERVER['HTTP_']`

3. **Obfuscation Pattern Strings** - Common obfuscation techniques:
   - Base64 encoding patterns
   - String splitting and concatenation
   - Character manipulation

4. **Suspicious String Indicators** - Strings commonly found in webshells:
   - "WebShell", "backdoor", "hacker", "exploit"
   - Upload functionality
   - Command execution UI elements

Sources: [yara/gen_webshells.yar:122-318]()

### Condition Logic

The condition section of the rules combines multiple checks to accurately identify webshells:

1. **File Type Verification** - Ensures the file is actually a web script:
   - PHP tag detection (`<?php`, `<?`)
   - ASP tag detection (`<%`, `<script language=`)
   - JSP tag detection (`<%@`, `<jsp:`)

2. **Input + Payload Verification** - Requires both input methods and payload execution:
   - Combinations of input strings and payload function strings
   - Proximity checks between input and execution

3. **Size-Based Conditions** - Uses file size to adjust detection sensitivity:
   - Smaller files require fewer suspicious indicators
   - Larger files require more suspicious indicators to reduce false positives

4. **Combined Suspicious Indicators** - Uses counts of suspicious strings:
   - More suspicious strings required for larger files
   - Highly suspicious strings have lower thresholds

Sources: [yara/gen_webshells.yar:339-411]()

### False Positive Reduction

The rules include multiple techniques to reduce false positives:

1. **False Positive String Exclusion** - Explicit checks for benign patterns:
   - Common legitimate code patterns
   - Known good library code

2. **File Type and Context Analysis** - Ensures detections are in proper context:
   - File extension checking
   - Content type verification
   - Code context analysis

3. **Multiple Condition Requirements** - Uses combined conditions to increase specificity:
   - Requiring multiple suspicious patterns
   - Adjusting thresholds based on file size and content

Sources: [yara/gen_webshells.yar:339-343]()

## Detection of Obfuscation Techniques

Webshells often employ various obfuscation techniques to evade detection. The signature-base rules specifically target these techniques.

### Common Obfuscation Methods

1. **String Encoding**
   - Base64 encoding (`base64_decode` + encoded strings)
   - Hexadecimal encoding (`\x` escape sequences)
   - Character rotation (e.g., `str_rot13`)

2. **String Splitting and Concatenation**
   - String concatenation (`"ev"."al"`)
   - Array joining (`join`/`implode` functions)
   - Character by character construction

3. **Dynamic Evaluation**
   - Variable functions (`$func = 'eval'; $func($code);`)
   - Callback functions (`array_map`, `preg_replace with /e modifier`)
   - Creating functions at runtime (`create_function`)

4. **Code Hiding**
   - Commenting techniques (e.g., `/**/` between characters)
   - Whitespace manipulation
   - Variable substitution (`$$var`)

Sources: [yara/gen_webshells.yar:720-794](), [yara/gen_susp_obfuscation.yar:2-137]()

### Specific Obfuscation Detection Rules

The repository includes specialized rules for detecting obfuscated code:

1. **Base64 Encoded Payloads Rule**
   - Detects common base64 encoded patterns for malicious functions
   - Looks for encoding/decoding patterns
   - Checks for execution after decoding

2. **String Concatenation Detection**
   - Identifies string splitting and reassembly
   - Targets character-by-character concatenation

3. **Custom Encoding Detection**
   - Identifies non-standard encoding schemes
   - Detects patterns that suggest encoding/decoding operations

Sources: [yara/gen_webshells.yar:180-194](), [yara/gen_susp_obfuscation.yar:19-62]()

## Integration with Scanning Tools

The webshell detection rules in the signature-base repository are designed to be used with scanning tools to detect webshells in potentially compromised environments.

```mermaid
graph TD
    A["Signature-Base Repository"] --> B["YARA Rules"]
    B --> B1["Webshell Detection Rules"]
    B --> B2["Other Detection Rules"]
    
    A --> C["IOC Files"]
    
    B1 --> D["THOR Scanner"]
    B1 --> E["LOKI Scanner"]
    
    D --> F["Enterprise Environments"]
    E --> G["Incident Response"]
    
    F --> H["Webshell Detections"]
    G --> H
```

Sources: [yara/thor-webshells.yar:1-12]()

### THOR Scanner Integration

THOR is a premium APT scanner that uses these webshell detection rules:

- Optimized for large-scale enterprise environments
- Provides context for detections
- Includes additional metadata and threat intelligence

### LOKI Scanner Integration

LOKI is a free IOC scanner that incorporates these webshell detection rules:

- Designed for incident response and compromise assessments
- Lightweight and portable
- Uses the same core detection rules as THOR

Both scanners use the rules to identify webshells based on their characteristics, with customizable sensitivity settings to balance detection rates and false positives.

Sources: [yara/thor-webshells.yar:1-12]()

## Conclusion

The webshell detection capabilities in the signature-base repository provide a robust approach to identifying various types of webshells. By focusing on the core characteristics of webshells—input methods and payload execution—rather than specific implementations, the detection remains effective against new and modified webshells.

The rules are continuously updated to address new obfuscation techniques and webshell variants, making them a valuable resource for security professionals defending against web server compromises.

---

# Page: Hacking Tools Detection

# Hacking Tools Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/configured_vulns_ext_vars.yar](yara/configured_vulns_ext_vars.yar)
- [yara/gen_github_net_redteam_tools_guids.yar](yara/gen_github_net_redteam_tools_guids.yar)
- [yara/gen_github_net_redteam_tools_names.yar](yara/gen_github_net_redteam_tools_names.yar)
- [yara/gen_python_encoded_adware.yar](yara/gen_python_encoded_adware.yar)
- [yara/gen_sign_anomalies.yar](yara/gen_sign_anomalies.yar)
- [yara/mixed_open_source_export.yar](yara/mixed_open_source_export.yar)
- [yara/thor-hacktools.yar](yara/thor-hacktools.yar)
- [yara/thor-webshells.yar](yara/thor-webshells.yar)

</details>



This page documents the Hacking Tools Detection subsystem in the signature-base repository, which provides detection capabilities for various penetration testing tools, red team frameworks, and other security-related utilities that may be used legitimately or maliciously depending on context.

For information about Webshell Detection, see [Webshell Detection](#3.1). For Credential Access Tools specifically, see [Credential Access Tools](#3.4).

## Overview

The Hacking Tools Detection subsystem contains YARA rules designed to identify security testing tools, penetration testing frameworks, network scanners, and other utilities commonly used during security assessments and potential intrusions. These rules are designed for use with scanners like THOR and LOKI to identify potential security incidents or policy violations on endpoints.

These detection rules focus on:
- Network scanning tools
- Port scanners
- Password recovery utilities
- Privilege escalation tools
- Remote access tools
- Security testing frameworks
- Command line utilities with dual use
- Lateral movement tools

The detection approach uses string matching, behavioral signatures, and other indicators in executable files to identify known tools.

Sources: [yara/thor-hacktools.yar:1-14]()

## Detection Methodology

The detection system primarily relies on YARA rules that look for specific strings, patterns, and characteristics in files. These rules are carefully crafted to minimize false positives while maintaining high detection rates.

### Rule Structure

Each YARA rule includes:
1. A unique identifier
2. Metadata describing the tool and detection intent
3. String definitions to match against
4. Condition logic determining when a match occurs

```mermaid
flowchart TD
    A["File for Analysis"] --> B["YARA Engine"]
    B --> C["Apply Hacktools Rules"]
    C --> D{"Matches?"}
    D -->|"Yes"| E["Report Detection"]
    D -->|"No"| F["Continue Scanning"]
    
    subgraph "Rule Components"
        G["Rule Metadata"]
        H["String Definitions"]
        I["Match Conditions"]
    end

    C -.-> G
    C -.-> H
    C -.-> I
```

Sources: [yara/thor-hacktools.yar:16-122]()

### Detection Approaches

The system uses multiple detection techniques, including:

1. **String Matching**: Identifying specific text strings unique to hacking tools
2. **Import Detection**: Examining library imports and API calls
3. **Code Patterns**: Recognizing code constructs common in hacking tools
4. **Behavioral Indicators**: Identifying behaviors associated with security tools

For example, the WindowsCredentialEditor rule looks for specific strings that indicate password extraction functionality:

```
rule WindowsCredentialEditor
{
    meta:
       description = "Windows Credential Editor"
      threat_level = 10
      score = 90
    strings:
      $a = "extract the TGT session key"
      $b = "Windows Credentials Editor"
    condition:
       all of them
}
```

Sources: [yara/thor-hacktools.yar:20-32]()

## Categories of Tools Detected

The detection system targets several categories of hacking tools and utilities:

```mermaid
graph TD
    A["Hacking Tools Detection"] --> B["Credential Dumping Tools"]
    A --> C["Port Scanners"]
    A --> D["Network Utilities"]
    A --> E["Privilege Escalation Tools"]
    A --> F["Remote Access Tools"]
    A --> G["Exploitation Frameworks"]
    A --> H["UAC Bypass Tools"]
    A --> I["Chinese Hacking Tools"]
    
    B --> B1["Windows Credential Editor"]
    B --> B2["PwDump"]
    B --> B3["Mimikatz-like tools"]
    
    C --> C1["PScan"]
    C --> C2["PortRacer"]
    C --> C3["SuperScan4"]
    C --> C4["Angry IP Scanner"]
    
    D --> D1["Beastdoor"]
    D --> D2["PowerShell Network Tools"]
    
    E --> E3["Task Scheduler exploits"]
    
    I --> I1["CN_GUI_Scanner"]
    I --> I2["CN_Packed_Scanner"]
    I --> I3["MilkT Scanner"]
```

Sources: [yara/thor-hacktools.yar:56-72](), [yara/thor-hacktools.yar:73-86](), [yara/thor-hacktools.yar:171-217]()

### Credential Access Tools

The subsystem includes rules for detecting tools that extract credentials:

- Windows Credential Editor (WCE)
- Amplia Security Tools
- PwDump variants
- Modified WCE versions

These tools typically extract passwords, hashes, or authentication tokens from Windows systems.

Sources: [yara/thor-hacktools.yar:20-72]()

### Network Scanning Tools

Multiple rules detect port scanners and network discovery tools:

- PScan
- PortRacer
- Various custom scanning tools
- Nmap detection
- Simple port scanners
- Chinese-origin network scanners

Sources: [yara/thor-hacktools.yar:73-86](), [yara/thor-hacktools.yar:171-217](), [yara/thor-hacktools.yar:620-650]()

### Remote Access & Backdoor Tools

Rules for detecting remote access tools include:

- Beastdoor Backdoor
- PowerShell-based remote access tools
- ToxicEye
- iKAT utilities
- CinaRAT

Sources: [yara/thor-hacktools.yar:547-566](), [yara/thor-hacktools.yar:413-428]()

### Privilege Escalation Tools

The system can identify tools used for privilege escalation:

- iKAT priv_esc_tasksch (Task Scheduler exploits)
- UAC bypass utilities 
- PSByPassCLM
- NoAmci (AMSI bypass)

Sources: [yara/thor-hacktools.yar:815-841](), [yara/gen_github_net_redteam_tools_guids.yar:218-232]()

### .NET-based Hacking Tools

A significant set of rules focuses on .NET-based red team tools identified by their type library GUIDs:

- SharpKatz
- ExternalC2
- SharpBlock
- Ladon
- SharpMiniDump
- LimeUSB

These tools are detected using their unique .NET assembly identifiers.

Sources: [yara/gen_github_net_redteam_tools_guids.yar:6-458]()

## Integration with Signature-Base

The Hacking Tools Detection subsystem is an integral part of the larger signature-base repository and works alongside other detection components.

```mermaid
graph TD
    A["Neo23x0/signature-base"] --> B["YARA Rules"]
    A --> C["IOC Files"]
    
    B --> D["Hacking Tools Detection"]
    B --> E["Webshell Detection"]
    B --> F["Exploit Detection"]
    B --> G["APT Detection"]
    
    D --> H["thor-hacktools.yar"]
    D --> I["gen_github_net_redteam_tools_guids.yar"]
    D --> J["gen_github_net_redteam_tools_names.yar"]
    
    H --> K["Scanners like THOR/LOKI"]
    I --> K
    J --> K
    
    K --> L["Endpoint Detection"]
```

The Hacking Tools Detection rules integrate with scanning tools like THOR and LOKI to identify potentially malicious tools on endpoints, supporting security monitoring and incident response activities.

Sources: [yara/thor-hacktools.yar:1-14](), [yara/gen_github_net_redteam_tools_guids.yar:1-4](), [yara/gen_github_net_redteam_tools_names.yar:1-3]()

## Detection Examples

The detection rules cover a variety of tools. Here are some examples of specific detection capabilities:

| Tool Type | Example Tools | Detection Method |
|-----------|---------------|------------------|
| Credential Access | Windows Credential Editor, PwDump | String matching for tool-specific outputs |
| Port Scanners | PScan, PortRacer, NetBIOS Scanner | Functionality-specific strings and patterns |
| Chinese Hacktool Suites | CN_Hacktool_BAT, CN_GUI_Scanner | Language-specific strings and interfaces |
| UAC Bypass | BypassUac utilities | DLL names and function patterns |
| .NET Security Tools | SharpKatz, SharpBlock, NoAmci | GUID-based identification |
| Proxy Tools | APT_Proxy_Malware | Combination of strings and packers |

Sources: [yara/thor-hacktools.yar:20-86](), [yara/thor-hacktools.yar:602-736](), [yara/thor-hacktools.yar:955-1027]()

## False Positive Mitigation

The rules include mechanisms to minimize false positives:

1. Specific string combinations requiring multiple matches
2. File size limitations
3. Context-specific conditions
4. Score-based assessment in metadata
5. Targeting specific file structures

For example, rule HKTL_NET_NAME_DotNetInject includes specific false positive exclusions:

```
$fp1 = "GetDotNetInjector" ascii
$fp2 = "JetBrains.TeamCity.Injector." wide
```

This prevents legitimate tools from triggering alerts.

Sources: [yara/gen_github_net_redteam_tools_names.yar:182-202]()

## Maintenance and Updates

The Hacking Tools Detection rules are regularly updated to include:

1. New tools discovered in the wild
2. Variants of existing tools
3. Improved detection techniques
4. False positive reduction

The revision history in the file headers shows ongoing maintenance to keep the detection capabilities current.

Sources: [yara/thor-hacktools.yar:12-13]()

---

# Page: Anomaly and Obfuscation Detection

# Anomaly and Obfuscation Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_apt27_rshell.yar](yara/apt_apt27_rshell.yar)
- [yara/apt_greyenergy.yar](yara/apt_greyenergy.yar)
- [yara/apt_nk_andariel_jul24.yar](yara/apt_nk_andariel_jul24.yar)
- [yara/apt_nobellium_rdp_phish.yar](yara/apt_nobellium_rdp_phish.yar)
- [yara/apt_volttyphoon_versamem.yar](yara/apt_volttyphoon_versamem.yar)
- [yara/expl_cleo_dec24.yar](yara/expl_cleo_dec24.yar)
- [yara/expl_cups_sep24.yar](yara/expl_cups_sep24.yar)
- [yara/gen_brooxml_dec24.yar](yara/gen_brooxml_dec24.yar)
- [yara/gen_kirbi_mimkatz.yar](yara/gen_kirbi_mimkatz.yar)
- [yara/gen_unspecified_malware.yar](yara/gen_unspecified_malware.yar)
- [yara/gen_xor_hunting.yar](yara/gen_xor_hunting.yar)
- [yara/general_cloaking.yar](yara/general_cloaking.yar)
- [yara/generic_anomalies.yar](yara/generic_anomalies.yar)
- [yara/mal_go_modbus.yar](yara/mal_go_modbus.yar)
- [yara/mal_inc_ransomware.yar](yara/mal_inc_ransomware.yar)
- [yara/mal_perfctl_oct24.yar](yara/mal_perfctl_oct24.yar)

</details>



This page describes the anomaly and obfuscation detection components in the signature-base repository. These detection mechanisms identify suspicious files based on unusual characteristics, obfuscation techniques, and file cloaking methods rather than relying on specific malware signatures. For information about explicit detection of specific exploits or malware families, see [Exploit Detection](#4) and [Advanced Persistent Threat (APT) Detection](#5).

## Overview

Anomaly and obfuscation detection serves as a foundational layer in the signature-base detection strategy, enabling the identification of potential threats that might evade traditional signature-based detection. These methods are particularly effective against previously unknown threats or modified malware variants.

```mermaid
flowchart TD
    A["Anomaly and Obfuscation Detection"] --> B["File Anomaly Detection"]
    A --> C["Obfuscation Detection"]
    A --> D["Cloaking Detection"]
    
    B --> B1["System File Size Anomalies"]
    B --> B2["File Structure Anomalies"]
    B --> B3["Header/Extension Mismatches"]
    
    C --> C1["XOR Encoded Content"]
    C --> C2["Base64 Encoded Executables"]
    C --> C3["Obfuscated Scripts"]
    
    D --> D1["Extension Cloaking"]
    D --> D2["Content Type Mismatch"]
    D --> D3["Embedded Executable Code"]
```

Sources: [yara/generic_anomalies.yar:1-85](), [yara/gen_xor_hunting.yar:1-26](), [yara/general_cloaking.yar:1-30]()

## File Anomaly Detection

### System File Size Anomalies

The signature-base repository includes numerous rules to detect Windows system files with abnormal sizes. These rules target critical system executables whose sizes rarely change between standard Windows installations, making size discrepancies a strong indicator of potential tampering or replacement.

#### System Files Monitored for Size Anomalies

| File Name | Expected Size Range | Detection Purpose |
|-----------|---------------------|-------------------|
| explorer.exe | 800KB - 6500KB | Core Windows UI process often targeted for persistence |
| chrome.exe | 500KB - 5000KB | Browser process commonly impersonated |
| csrss.exe | < 50KB | Critical Windows subsystem process |
| iexplore.exe | 75KB - 910KB | Internet Explorer process often spoofed |
| firefox.exe | 265KB - 910KB | Browser process commonly impersonated |
| java.exe | 30KB - 900KB | Runtime executable frequently abused |
| lsass.exe | 10KB - 100KB | Security process targeted for credential theft |
| svchost.exe | 14KB - 100KB | Service host process often impersonated |
| winlogon.exe | 279KB - 970KB | Windows logon process often targeted |
| igfxhk.exe | 200KB - 300KB | Intel graphics process commonly spoofed |
| rundll32.exe | 30KB - 120KB | Often abused for malicious code execution |
| taskhost.exe | 45KB - 200KB | Task host process frequently spoofed |
| spoolsv.exe | 50KB - 1500KB | Print spooler service targeted for exploits |
| smss.exe | 40KB - 5000KB | Session manager subsystem process |
| wininit.exe | 90KB - 800KB | Windows initialization process |

Sources: [yara/generic_anomalies.yar:120-378]()

The implementation uses YARA rules that check for the correct MZ header (to confirm it's a Windows executable) and then verify that the file size falls within expected ranges. For example:

```
rule Suspicious_Size_explorer_exe {
   meta:
      description = "Detects uncommon file size of explorer.exe"
      ...
   condition:
      uint16(0) == 0x5a4d
      and filename == "explorer.exe"
      and not filepath contains "teamviewer"
      and not filepath contains "/lib/wine/fakedlls"
      and ( filesize < 800KB or filesize > 6500KB )
      and not $fp
}
```

### Other File Anomaly Detections

Additional anomaly detection rules identify unusual characteristics in non-system files:

1. **Suspicious AutoIt Scripts with Microsoft Identification**: Detects AutoIt scripts that contain Microsoft Corporation identifiers, which may indicate impersonation attempts.

2. **ASUS Tuning Tool Size Anomalies**: Identifies ASUS tuning tools with suspicious sizes that differ from legitimate versions.

3. **Suspicious Large Scheduled Task XML Files**: Detects unusually large scheduled task XML files that may contain embedded code or obfuscated content.

4. **Putty Size Anomalies**: Identifies Putty executables with sizes that differ from official releases by Simon Tatham.

5. **Malformed RTF Headers**: Detects RTF files with incomplete headers that may be attempting to evade detection.

Sources: [yara/generic_anomalies.yar:380-511]()

## Obfuscation Detection

Obfuscation techniques are commonly used to hide malicious code. The signature-base repository includes several rules to detect various obfuscation methods.

### XOR Encoded Content Detection

XOR encoding is a simple but effective obfuscation technique. The repository includes rules to detect:

1. **XORed Mozilla User-Agent Strings**: Identifies XOR-encoded "Mozilla/5.0" strings, which are commonly used in web request functions.

2. **XORed MS-DOS Stub Messages**: Detects XOR-encoded MS-DOS stub messages like "This program cannot be run in DOS mode" that are often found in PE files.

```mermaid
flowchart TD
    A["XOR Obfuscation Detection"] --> B["Detect Common XORed Strings"]
    B --> B1["'Mozilla/5.0' User-Agent"]
    B --> B2["MS-DOS Stub Messages"]
    
    A --> C["Rule Implementation"]
    C --> C1["YARA XOR Modifier"]
    C --> C2["False Positive Filtering"]
    
    C1 --> D["$xo1 = 'Mozilla/5.0' xor ascii wide"]
    C2 --> E["Exclude AV Products and\nLegitimate Software"]
```

Sources: [yara/gen_xor_hunting.yar:1-56]()

### Base64 Encoded Executable Detection

The repository includes rules to detect Base64-encoded executable code, which might indicate attempts to hide malicious payloads:

1. **Base64-encoded MZ Headers**: Identifies common Base64 patterns that represent executable headers.

2. **Binary Drop via Certutil**: Detects attempts to decode Base64-encoded binaries using the certutil Windows utility.

```
rule Base64_encoded_Executable : FILE {
    meta:
        description = "Detects an base64 encoded executable (often embedded)"
        ...
    strings:
        $s1 = "TVpTAQEAAAAEAAAA//8AALgAAAA" // Base64 encoded MZ header with specific patterns
        $s2 = "TVoAAAAAAAAAAAAAAAAAAAAAAAA" // Another variant
        ...
    condition:
        1 of them
        and not filepath contains "Thunderbird"
        and not filepath contains "Internet Explorer"
        ...
}
```

Sources: [yara/general_cloaking.yar:47-69](), [yara/general_cloaking.yar:92-107]()

### Obfuscated Script Detection

Several rules detect obfuscated scripts, particularly focusing on:

1. **Obfuscated VBScript**: Detects VBS scripts using techniques like nested `unescape` functions.

2. **Obfuscated JavaScript**: Identifies JavaScript that uses character code conversion and dynamic function execution.

3. **StegoKatz**: Detects Mimikatz encoded and embedded within other file types.

Sources: [yara/general_cloaking.yar:109-153](), [yara/gen_kirbi_mimkatz.yar:1-23]()

## Cloaking Detection

Cloaking involves disguising malicious files to appear benign. The signature-base repository includes rules to detect various cloaking techniques.

### Extension and Type Cloaking

These rules identify files with manipulated extensions or disguised file types:

1. **EXE files with TXT extensions**: Detects executable files with .txt extensions.

2. **JPG Extension Mismatches**: Identifies non-JPEG files with .jpg extensions.

3. **RAR files with different extensions**: Detects RAR archive files hiding behind non-archive extensions.

```mermaid
flowchart TD
    A["Cloaking Detection"] --> B["Extension Cloaking"]
    A --> C["Content Cloaking"]
    
    B --> B1["EXE as TXT"]
    B --> B2["Hidden Extensions\n('.txt.exe')"]
    B --> B3["Non-JPG as JPG"]
    B --> B4["RAR with Non-Archive\nExtensions"]
    
    C --> C1["Embedded Executables\nin Non-EXE Files"]
    C --> C2["Malicious Office\nDocuments"]
    C --> C3["ProxyShell Exploits\nCloaked as ASPX"]
```

The implementation employs a combination of file header checking and extension verification:

```
rule SUSP_Known_Type_Cloaked_as_JPG {
   meta:
      description = "Detects a non-JPEG file type cloaked as .jpg"
      ...
   condition:
      ( extension == ".jpg" or extension == ".jpeg" ) and ( 
         filetype == "EXE" or
         filetype == "ELF" or
         filetype == "MACH-O" or
         filetype == "VBS" or
         ...
      )
}
```

Sources: [yara/general_cloaking.yar:12-45](), [yara/generic_anomalies.yar:85-111]()

### Specific Cloaking Techniques

The repository also includes detection for specific cloaking techniques often used in targeted attacks:

1. **WebShell Detection in ProxyShell Exploits**: Identifies webshells disguised as ASPX files with PST file headers, a technique observed in ProxyShell exploitation.

2. **Office Documents from Pirated Software**: Detects Office documents created with pirated versions of MS Office 2007, which are commonly used in malicious document creation.

3. **Brooxml Detection**: Identifies Microsoft OOXML files with prepended data or manipulated headers, a technique used in recent phishing campaigns.

Sources: [yara/generic_anomalies.yar:513-523](), [yara/generic_anomalies.yar:414-427](), [yara/gen_brooxml_dec24.yar:1-56]()

## Integration with THOR and LOKI Scanners

The anomaly and obfuscation detection rules are integrated into the THOR and LOKI scanners, where they complement signature-based detection approaches. These rules are particularly valuable for detecting zero-day threats or sophisticated attacks that might evade traditional signature detection.

### Scanner Configuration

Both THOR and LOKI scanners can be configured to adjust the sensitivity of anomaly detection. This can help balance detection rates against false positives:

1. **External Variables**: Some YARA rules use external variables to customize behavior, which can be set in the scanner configuration.

2. **Score-Based Prioritization**: Rules include a "score" meta attribute that indicates confidence level, allowing scanners to prioritize alerts.

3. **False Positive Filtering**: Extensive exclusion lists help minimize false positives while maintaining detection capabilities.

For detailed information on how to configure and use these scanners with the signature-base, see [Integration and Usage](#6).

Sources: [yara/generic_anomalies.yar:125-129](), [yara/gen_xor_hunting.yar:10-11]()

## Recent Applications

The anomaly and obfuscation detection capability has been instrumental in identifying several recent threat campaigns:

1. **Cleo Software Exploitation (December 2024)**: Detection of suspicious XML files and encoded PowerShell loaders through anomaly patterns.

2. **VersaMem Java WebShell (August 2024)**: Identification of the Volt Typhoon threat actor's Java-based backdoor through obfuscation patterns.

3. **XZ Utils Backdoor (CVE-2024-3094)**: Detection of tampered system files through size and content anomalies.

Sources: [yara/expl_cleo_dec24.yar:1-290](), [yara/apt_volttyphoon_versamem.yar:1-43]()

## Limitations and Considerations

While anomaly and obfuscation detection provides valuable capabilities, users should be aware of certain limitations:

1. **False Positives**: These detection mechanisms can generate false positives, particularly in environments with custom or modified software.

2. **Performance Impact**: Some rules, like the commented-out `Embedded_EXE_Cloaking` rule, have been disabled due to performance concerns.

3. **Evolving Techniques**: Attackers continuously develop new obfuscation methods, requiring regular updates to detection rules.

To address these limitations, the signature-base repository uses several techniques:

1. **Specific Exclusions**: Rules include detailed exclusions for known false positives.

2. **Tuned File Size Ranges**: System file size ranges are carefully calibrated based on known legitimate versions.

3. **Regular Updates**: The repository is frequently updated to address new obfuscation techniques.

Sources: [yara/generic_anomalies.yar:12-40](), [yara/generic_anomalies.yar:42-82]()

---

# Page: Credential Access Tools

# Credential Access Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vendor/yara/airbnb_binaryalert.yar](vendor/yara/airbnb_binaryalert.yar)
- [yara/apt_apt10.yar](yara/apt_apt10.yar)
- [yara/apt_unc3886_virtualpita.yar](yara/apt_unc3886_virtualpita.yar)
- [yara/exploit_shitrix.yar](yara/exploit_shitrix.yar)
- [yara/gen_imphash_detection.yar](yara/gen_imphash_detection.yar)
- [yara/gen_mimikatz.yar](yara/gen_mimikatz.yar)
- [yara/gen_p0wnshell.yar](yara/gen_p0wnshell.yar)
- [yara/gen_powershell_invocation.yar](yara/gen_powershell_invocation.yar)
- [yara/gen_rar_exfil.yar](yara/gen_rar_exfil.yar)
- [yara/gen_rats_malwareconfig.yar](yara/gen_rats_malwareconfig.yar)
- [yara/gen_susp_office_dropper.yar](yara/gen_susp_office_dropper.yar)
- [yara/gen_susp_strings_in_ole.yar](yara/gen_susp_strings_in_ole.yar)

</details>



This page documents the various credential access tools detected by the YARA rules in the signature-base repository. Credential access tools are programs used by threat actors to steal, dump, or otherwise extract authentication credentials from victim systems. These tools target credentials stored in memory, registries, files, or network traffic.

## Overview of Credential Access Tools

Credential access is a critical phase in the cyber kill chain where attackers attempt to obtain credentials that will help them move laterally within the network or escalate privileges. The signature-base repository contains numerous YARA rules designed to detect common and sophisticated credential access tools.

```mermaid
graph TD
    CredAccess["Credential Access Tools"] --> MemoryDumpers["Memory Dumping Tools"]
    CredAccess --> PasswordExtractors["Password Extraction Tools"]
    CredAccess --> RATs["Remote Access Trojans"]
    
    MemoryDumpers --> Mimikatz["Mimikatz"]
    MemoryDumpers --> NanoDump["NanoDump"]
    MemoryDumpers --> PPLDump["PPLDump"]
    MemoryDumpers --> DumpertTool["Dumpert"]
    
    PasswordExtractors --> Pwdump["Pwdump Family"]
    PasswordExtractors --> WCE["Windows Credential Editor"]
    PasswordExtractors --> HandleKatz["HandleKatz"]
    
    RATs --> DarkComet["DarkComet"]
    RATs --> PoisonIvy["PoisonIvy"]
    RATs --> njRAT["njRAT"]
```

Sources: [yara/gen_imphash_detection.yar:92-191](), [yara/gen_mimikatz.yar:1-238](), [yara/gen_rats_malwareconfig.yar:256-336]()

## Memory Dumping Tools

Memory dumping tools are designed to extract credentials directly from system memory. These tools typically target processes like Local Security Authority Subsystem Service (LSASS), which stores credentials in memory.

### Mimikatz

Mimikatz is one of the most powerful and widely used credential access tools. Created by Benjamin Delpy (@gentilkiwi), it can extract plaintext passwords, password hashes, PIN codes, and Kerberos tickets from memory.

Key capabilities of Mimikatz include:

- Extracting plaintext passwords from LSASS memory
- Performing pass-the-hash and pass-the-ticket attacks
- Kerberos ticket manipulation
- Credential dumping from Windows credential providers

The repository contains extensive detection rules for Mimikatz, with signatures for both memory and file-based detection.

```mermaid
graph TD
    Mimikatz["Mimikatz"] --> CommandModules["Command Modules"]
    
    CommandModules --> SekurLSA["sekurlsa::"]
    CommandModules --> Kerberos["kerberos::"]
    CommandModules --> Crypto["crypto::"]
    CommandModules --> Token["token::"]
    
    SekurLSA --> LogonPasswords["logonPasswords"]
    SekurLSA --> Wdigest["wdigest"]
    SekurLSA --> CredMan["credman"]
    SekurLSA --> MinidumpCmd["minidump"]
    
    Kerberos --> PTT["ptt (Pass-the-Ticket)"]
    Kerberos --> Golden["golden"]
    
    Token --> Elevate["elevate"]
    Token --> TokenImpersonation["impersonate"]
```

Sources: [yara/gen_mimikatz.yar:5-25](), [yara/gen_mimikatz.yar:48-74](), [yara/gen_mimikatz.yar:121-154]()

### Other Memory Dumpers

Several other memory dumping tools are detected by the repository's rules:

1. **NanoDump**: A tool designed to create minidumps of the LSASS process. It uses various evasion techniques to bypass security controls.

2. **PPLDump**: Specialized for dumping the memory of Protected Process Light (PPL) processes, which have additional protection in Windows.

3. **Dumpert**: Uses direct system calls to dump memory, helping evade security solutions that monitor Windows API calls.

4. **HandleKatz**: A variant or tool related to Mimikatz that likely uses handle manipulation techniques.

Sources: [yara/gen_imphash_detection.yar:149-165](), [yara/gen_imphash_detection.yar:147-148](), [yara/gen_imphash_detection.yar:185-187]()

## Password Extraction Tools

Password extraction tools focus on retrieving password hashes and other credentials from local storage, rather than from memory.

### Pwdump Family

The Pwdump family includes several tools designed to extract password hashes from Windows systems:

- **Pwdump**: Dumps Windows password hashes by accessing the SAM database
- **PwDumpX**: A variant with additional capabilities
- **CreateMiniDump**: Used to create minidumps that can later be parsed for credentials

These tools are detected primarily through their import hash signatures.

### Windows Credential Editor (WCE)

Windows Credential Editor is a security tool that can list logon sessions and add, change, list, and delete associated credentials. It can extract credentials from Windows authentication packages and perform pass-the-hash attacks.

```mermaid
graph TD
    CredentialExtraction["Credential Extraction Process"] --> TargetSelection["Target Selection"]
    TargetSelection --> MemoryAccess["Memory Access"]
    MemoryAccess --> CredentialParsing["Credential Parsing"]
    CredentialParsing --> CredentialOutput["Credential Output"]
    
    TargetSelection --> LSASS["LSASS Process"]
    TargetSelection --> SAM["SAM Database"]
    TargetSelection --> NTDS["NTDS.dit"]
    
    MemoryAccess --> DirectMemoryAccess["Direct Memory Access"]
    MemoryAccess --> APICalls["Windows API Calls"]
    MemoryAccess --> KernelModeAccess["Kernel Mode Access"]
    
    CredentialParsing --> HashExtraction["Hash Extraction"]
    CredentialParsing --> PlaintextExtraction["Plaintext Extraction"]
    CredentialParsing --> TicketExtraction["Ticket Extraction"]
```

Sources: [yara/gen_imphash_detection.yar:129-137](), [yara/gen_imphash_detection.yar:182-183](), [yara/gen_mimikatz.yar:76-89]()

## Remote Access Trojans with Credential Theft

Many Remote Access Trojans (RATs) include credential theft capabilities. The repository contains detection rules for several RATs known to steal credentials:

1. **DarkComet**: A RAT with a built-in password recovery module that can extract credentials from various applications.

2. **PoisonIvy**: A RAT that includes keylogging and credential stealing capabilities.

3. **njRAT**: Includes functionality to steal credentials from browsers, FTP clients, and other applications.

4. **Xtreme RAT**: Contains a keylogger and credential stealing functionality.

These RATs are particularly dangerous as they combine remote access capabilities with credential theft, allowing attackers to maintain persistence while gathering authentication information.

Sources: [yara/gen_rats_malwareconfig.yar:256-336](), [yara/gen_rats_malwareconfig.yar:651-672](), [yara/gen_rats_malwareconfig.yar:1014-1036](), [yara/gen_rats_malwareconfig.yar:969-990]()

## Detection Methods

The signature-base repository implements several detection methods for credential access tools:

### Import Hash (Imphash) Detection

Many credential access tools are detected through their import hash (imphash) values. An import hash is calculated based on the imported functions and libraries in a PE file. The repository contains comprehensive lists of known bad imphashes associated with credential access tools.

Example from the rules:

```
pe.imphash() == "0c106686a31bfe2ba931ae1cf6e9dbc6" or // Mimikatz
pe.imphash() == "9d68781980370e00e0bd939ee5e6c141" or // Pwdump
pe.imphash() == "a53a02b997935fd8eedcb5f7abab9b9f" or // WCE
```

Sources: [yara/gen_imphash_detection.yar:103-181]()

### String-Based Detection

String-based detection identifies credential access tools by looking for characteristic strings in memory or files. For example, Mimikatz is often detected by searching for command strings like `sekurlsa::logonPasswords` or `token::elevate`.

Sources: [yara/gen_mimikatz.yar:5-25](), [yara/gen_mimikatz.yar:121-154]()

### Binary Pattern Detection

Binary pattern detection looks for specific byte patterns in executable files that are characteristic of credential access tools. For example, Mimikatz is detected by looking for patterns like:

```
$exe_x86_1 = { 89 71 04 89 [0-3] 30 8d 04 bd }
$exe_x86_2 = { 8b 4d e? 8b 45 f4 89 75 e? 89 01 85 ff 74 }
```

Sources: [yara/gen_mimikatz.yar:56-60]()

## Table of Common Credential Access Tools

| Tool Name | Primary Function | Detection Method | Notable Features |
|-----------|------------------|------------------|------------------|
| Mimikatz | Memory credential extraction | String patterns, Binary patterns, Imphash | Pass-the-hash, Pass-the-ticket, Golden ticket |
| Pwdump | Password hash dumping | Imphash | SAM database extraction |
| NanoDump | LSASS memory dumping | Imphash | Evasion techniques |
| PPLDump | Protected process dumping | Imphash | Can dump protected processes |
| WCE | Credential editing | Imphash, Binary patterns | Pass-the-hash capabilities |
| HandleKatz | Memory credential extraction | Imphash | Handle manipulation |
| DarkComet RAT | Remote access with credential theft | String patterns | Password recovery, Keylogging |
| PoisonIvy RAT | Remote access with credential theft | String patterns | Keylogging, Screen capture |

Sources: [yara/gen_imphash_detection.yar:92-191](), [yara/gen_mimikatz.yar:1-238](), [yara/gen_rats_malwareconfig.yar:256-336]()

## Conclusion

Credential access tools represent a significant threat to organizational security. The signature-base repository includes comprehensive detection capabilities for the most common and sophisticated credential access tools, focusing on both memory-based and file-based detection methods.

For information about other types of malicious tools and exploits, see [YARA Rules](#3).

---

# Page: Malicious Script Detection

# Malicious Script Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_ta17_293A.yar](yara/apt_ta17_293A.yar)
- [yara/apt_turla_neuron.yar](yara/apt_turla_neuron.yar)
- [yara/apt_webshell_chinachopper.yar](yara/apt_webshell_chinachopper.yar)
- [yara/exploit_cve_2017_8759.yar](yara/exploit_cve_2017_8759.yar)
- [yara/gen_dde_in_office_docs.yar](yara/gen_dde_in_office_docs.yar)
- [yara/gen_mal_scripts.yar](yara/gen_mal_scripts.yar)
- [yara/gen_powershell_susp.yar](yara/gen_powershell_susp.yar)

</details>



## Purpose and Scope

This document describes the malicious script detection capabilities within the signature-base repository. The system focuses on detecting malicious scripts across multiple scripting languages including PowerShell, JavaScript, VBScript, and embedded scripts in Office documents. For webshell-specific detection methods, see [Webshell Detection](#3.1), and for exploitation scripts targeting specific vulnerabilities, see [Exploit Detection](#4).

## Detection Architecture Overview

The malicious script detection system uses a collection of YARA rules specifically designed to identify suspicious script patterns, obfuscation techniques, and known malicious behaviors.

```mermaid
flowchart TD
    A["Malicious Script Detection"] --> B["PowerShell Detection"]
    A --> C["JavaScript Detection"]
    A --> D["VBScript Detection"] 
    A --> E["Office Document Scripts"]
    
    B --> B1["Suspicious API Usage"]
    B --> B2["Obfuscation Techniques"]
    B --> B3["Execution Bypass Methods"]
    B --> B4["Download Mechanisms"]
    
    C --> C1["Suspicious JS Patterns"]
    C --> C2["Obfuscated Code"]
    C --> C3["MSHTA Abuse"]
    
    D --> D1["Obfuscated VBS"]
    D --> D2["Shell Integration"]
    
    E --> E1["DDE Abuse"]
    E --> E2["Embedded PowerShell"]
    E --> E3["OLE Objects"]
```

Sources: [yara/gen_powershell_susp.yar](), [yara/gen_mal_scripts.yar](), [yara/gen_dde_in_office_docs.yar]()

## PowerShell Detection Mechanisms

PowerShell is one of the most common scripting languages abused by threat actors due to its power and integration with Windows. The detection system focuses on several suspicious patterns and techniques.

### Suspicious PowerShell Patterns

The system identifies PowerShell scripts that exhibit behaviors commonly associated with malicious activity:

| Pattern Type | Description | Example Indicator |
|--------------|-------------|-------------------|
| Web Downloads | Scripts that download content from the internet | `System.Net.WebClient).DownloadString` |
| Process Creation | Creating new processes or executing commands | `powershell.exe -w hidden -ep bypass` |
| Registry Modification | Scripts that modify registry entries | `reg add HKCU\\software\\microsoft\\windows\\currentversion\\run` |
| Base64 Encoding | Use of encoded commands to evade detection | `FromBase64String(` followed by suspicious patterns |

Sources: [yara/gen_powershell_susp.yar:30-50](), [yara/gen_powershell_susp.yar:52-91]()

### PowerShell Obfuscation Detection

The system detects various obfuscation techniques used to hide malicious PowerShell code:

```mermaid
flowchart LR
    A["PowerShell Obfuscation Detection"] --> B["Base64 Encoded Payloads"]
    A --> C["Character Splitting"]
    A --> D["AMSI Bypass Attempts"]
    A --> E["String Concatenation"]
    
    B --> B1["FromBase64String() with\nsuspicious encoded content"]
    C --> C1["String splitting\nwith concatenation operators"]
    D --> D1["Reflection-based\nAMSI tampering"]
    E --> E1["Strings constructed\nchar-by-char"]
```

Sources: [yara/gen_powershell_susp.yar:217-231](), [yara/gen_powershell_susp.yar:233-284](), [yara/gen_mal_scripts.yar:4-17]()

### Specific PowerShell Detection Examples

1. **AMSI Bypass Detection**: Identifies attempts to disable or bypass the Antimalware Scan Interface.
   ```
   .GetField('amsiContext',[Reflection.BindingFlags]'NonPublic,Static').
   ```

2. **Web Download Detection**: Detects scripts downloading content from the internet.
   ```
   System.Net.WebClient).DownloadString("http
   ```

3. **Base64 Detection**: Identifies suspicious base64-encoded PowerShell strings.
   ```
   FromBase64String("JAB (indicates beginning of PowerShell code)
   ```

Sources: [yara/gen_mal_scripts.yar:4-17](), [yara/gen_powershell_susp.yar:52-91](), [yara/gen_powershell_susp.yar:233-284]()

## JavaScript and VBScript Detection

JavaScript and VBScript are commonly used in malicious documents and web-based attacks. The detection system identifies suspicious patterns and obfuscation techniques in these scripting languages.

### JavaScript Detection Techniques

```mermaid
flowchart TD
    A["JavaScript Detection"] --> B["Suspicious Objects"]
    A --> C["Obfuscation Techniques"]
    A --> D["Command Execution"]
    
    B --> B1["ActiveXObject Creation"]
    B --> B2["WScript.Shell Usage"]
    
    C --> C1["String Splitting"]
    C --> C2["Character Code Manipulation"]
    
    D --> D1["Shell.Run() Commands"]
    D --> D2["MSHTA Execution"]
    D --> D3["RegSvr32 Execution"]
```

Sources: [yara/gen_mal_scripts.yar:19-33](), [yara/gen_mal_scripts.yar:35-50](), [yara/gen_mal_scripts.yar:52-66](), [yara/gen_mal_scripts.yar:95-112]()

### VBScript Obfuscation Detection

The system detects VBScript files with obfuscation techniques such as:

1. Array manipulation to construct strings
2. Code execution through dynamic evaluation
3. Web-based payload retrieval

Example patterns:
```
.addcode(A( Array(
false:AA.send:Execute(AA.responsetext):end
```

Sources: [yara/gen_mal_scripts.yar:133-155]()

## Office Document Script Detection

Malicious scripts are often embedded in Office documents. The detection system identifies several techniques used to hide and execute malicious code in Office files.

### DDE Detection

Dynamic Data Exchange (DDE) is a legitimate feature in Office that can be abused for code execution. The system detects such abuse with rules that identify DDE and DDEAUTO in Office documents.

| DDE Pattern | Description |
|-------------|-------------|
| `\x13\s*DDEAUTO\b[^\x14]+` | Detects DDEAUTO fields in OLE-based Office documents |
| `\x13\s*DDE\b[^\x14]+` | Detects DDE fields in OLE-based Office documents |

Sources: [yara/gen_dde_in_office_docs.yar:34-63]()

### Office Document with Embedded Scripts

The system detects Office documents with embedded malicious scripts:

```mermaid
flowchart TD
    A["Office Document Script Detection"] --> B["PowerShell in Word"]
    A --> C["DDE Abuse"]
    A --> D["SOAP Exploitation"]
    
    B --> B1["POwErSHELl.ExE and BYPASS patterns"]
    B --> B2["URLDownloadToFile in Word"]
    
    C --> C1["OLE DDE Fields"]
    C --> C2["OLE DDEAUTO Fields"]
    
    D --> D1["SOAP WSDL exploitation"]
```

Sources: [yara/gen_powershell_susp.yar:10-30](), [yara/gen_powershell_susp.yar:104-119](), [yara/gen_dde_in_office_docs.yar:34-63](), [yara/exploit_cve_2017_8759.yar:26-45]()

## Specific Threat Script Detection

Beyond generic malicious script patterns, the system includes detection for specific threat actors' script-based techniques.

### APT Script Detection

The system contains rules to detect script-based tools used by advanced persistent threats (APTs):

1. **Turla Group**: Scripts used in Turla Neuron malware campaigns
2. **TA17-293A**: Scripts and techniques associated with the TA17-293A threat alert

Sources: [yara/apt_turla_neuron.yar](), [yara/apt_ta17_293A.yar:122-140]()

### Exploit-Specific Script Detection

The system includes rules to detect scripts targeting specific vulnerabilities:

| CVE | Description | Script Indicators |
|-----|-------------|-------------------|
| CVE-2017-8759 | .NET Framework vulnerability | `GetObject("soap:wsdl=https://` |
| | | `<soap:address location="http[s]?://[^"]{8,140}.hta"` |

Sources: [yara/exploit_cve_2017_8759.yar:47-61](), [yara/exploit_cve_2017_8759.yar:87-92]()

## Script Evasion Techniques

Malicious scripts often employ evasion techniques to avoid detection. The system identifies several common evasion methods:

1. **Base64 Encoding**: Encoding scripts to hide their content
2. **String Splitting**: Breaking strings into fragments that are later concatenated
3. **Execution Bypassing**: Using techniques to bypass script execution policies
4. **Certutil Abuse**: Using legitimate Windows tools for decoding or downloading malicious content

```mermaid
flowchart TD
    A["Script Evasion Techniques"] --> B["Encoding Methods"]
    A --> C["Execution Policy Bypass"]
    A --> D["Tool Abuse"]
    A --> E["String Manipulation"]
    
    B --> B1["Base64 Encoding"]
    B --> B2["Character Code Manipulation"]
    
    C --> C1["PowerShell -ExecutionPolicy Bypass"]
    C --> C2["PowerShell -NoProfile -WindowStyle hidden"]
    
    D --> D1["Certutil for Decoding"]
    D --> D2["MSHTA Abuse"]
    
    E --> E1["String Concatenation"]
    E --> E2["Variable Substitution"]
```

Sources: [yara/gen_powershell_susp.yar:233-284](), [yara/gen_mal_scripts.yar:70-93](), [yara/gen_mal_scripts.yar:19-33]()

## Integration With Scanning Tools

The malicious script detection rules are designed to be used with scanning tools like THOR and LOKI. These tools use the YARA rules to scan file systems for malicious scripts and provide reporting on detected threats.

These YARA rules use various techniques to balance detection capabilities with performance:

1. **Filesize Limits**: Many rules include filesize constraints to improve performance
2. **Specific String Detection**: Rules target specific string patterns rather than broad patterns
3. **False Positive Avoidance**: Rules include exceptions for known benign patterns

Sources: [yara/gen_powershell_susp.yar:52-91](), [yara/gen_mal_scripts.yar:70-93]()

## Common Detection Patterns Summary

| Script Type | Common Detection Patterns | Rule Files |
|-------------|--------------------------|-----------|
| PowerShell | Web downloads, Base64 encoding, AMSI bypass | gen_powershell_susp.yar, gen_mal_scripts.yar |
| JavaScript | ActiveXObject creation, WScript.Shell, string splitting | gen_mal_scripts.yar |
| VBScript | String array manipulation, Execute statements | gen_mal_scripts.yar |
| Office Documents | DDE fields, embedded PowerShell, SOAP exploitation | gen_dde_in_office_docs.yar, exploit_cve_2017_8759.yar |
| Web Shells | PHP eval statements, ASPX eval patterns | apt_webshell_chinachopper.yar |

---

# Page: Exploit Detection

# Exploit Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_lnx_linadoor_rootkit.yar](yara/apt_lnx_linadoor_rootkit.yar)
- [yara/apt_mal_ru_snake_may23.yar](yara/apt_mal_ru_snake_may23.yar)
- [yara/crime_socgholish.yar](yara/crime_socgholish.yar)
- [yara/expl_lnk_zdi_can_25373.yar](yara/expl_lnk_zdi_can_25373.yar)
- [yara/expl_log4j_cve_2021_44228.yar](yara/expl_log4j_cve_2021_44228.yar)
- [yara/exploit_cve_2022_22954_vmware_workspace_one.yar](yara/exploit_cve_2022_22954_vmware_workspace_one.yar)
- [yara/gen_doc_follina.yar](yara/gen_doc_follina.yar)
- [yara/gen_impacket_tools.yar](yara/gen_impacket_tools.yar)
- [yara/gen_nimpackt.yar](yara/gen_nimpackt.yar)
- [yara/gen_ps_osiris.yar](yara/gen_ps_osiris.yar)
- [yara/gen_url_persitence.yar](yara/gen_url_persitence.yar)
- [yara/spy_equation_fiveeyes.yar](yara/spy_equation_fiveeyes.yar)
- [yara/vuln_paloalto_cve_2024_3400_apr24.yar](yara/vuln_paloalto_cve_2024_3400_apr24.yar)

</details>



## Purpose and Scope

This document details the exploit detection capabilities in the signature-base repository. The purpose of exploit detection in this context is to identify attempted or successful exploitation of known vulnerabilities using YARA rules. These detection mechanisms focus on identifying artifacts, patterns, and behaviors associated with exploitation attempts against specific vulnerabilities (CVEs) as well as more generic exploitation techniques.

For information about detecting Advanced Persistent Threats (APTs), see [Advanced Persistent Threat (APT) Detection](#5).

## Detection Architecture

The exploit detection system within signature-base follows a layered approach with specialized detection for known vulnerabilities alongside generic detection patterns that can identify exploitation attempts even without specific CVE knowledge.

```mermaid
graph TD
    A["Exploit Detection System"] --> B["CVE-Specific Rules"]
    A --> C["Generic Exploitation Patterns"]
    
    B --> B1["Log4j<br>CVE-2021-44228"]
    B --> B2["ProxyShell<br>CVE-2021-34473"]
    B --> B3["Follina<br>CVE-2022-30190"]
    B --> B4["Hafnium<br>Exchange Vulnerabilities"]
    B --> B5["Citrix NetScaler<br>CVE-2023-3519"]
    B --> B6["ConnectWise<br>CVE-2024-1708"]
    B --> B7["XZ Utils<br>CVE-2024-3094"]
    B --> B8["Palo Alto<br>CVE-2024-3400"]
    
    C --> C1["Office Document Exploits"]
    C --> C2["Web Application Exploits"]
    C --> C3["Privilege Escalation"]
    C --> C4["Command Injection"]
    C --> C5["Persistence Mechanisms"]
```

Sources: [yara/expl_log4j_cve_2021_44228.yar](), [yara/gen_doc_follina.yar](), [yara/vuln_paloalto_cve_2024_3400_apr24.yar]()

## Detection Methodologies

The exploit detection system uses multiple approaches to identify exploitation attempts:

### Signature-Based Detection

Signature-based detection identifies known patterns associated with specific exploits. This includes:

- String matching for exploitation payloads
- Byte sequence identification for specific exploit code
- File structure analysis for malicious documents or files

```mermaid
graph LR
    A["Signature-Based<br>Detection"] --> B["String Patterns"]
    A --> C["Byte Sequences"]
    A --> D["File Structure Analysis"]
    
    B --> B1["JNDI Lookup Strings"]
    B --> B2["Command Execution Patterns"]
    
    C --> C1["Exploit Shellcode"]
    C --> C2["Malicious File Headers"]
    
    D --> D1["Malicious Office Documents"]
    D --> D2["Weaponized LNK Files"]
```

Sources: [yara/expl_log4j_cve_2021_44228.yar:91-92](), [yara/gen_doc_follina.yar:37-60](), [yara/expl_lnk_zdi_can_25373.yar]()

### Obfuscation Detection

Many exploits use obfuscation to evade detection. Our rules specifically target:

- Base64 encoded commands
- URL encoding of exploitation strings
- Character substitution and concatenation techniques

```mermaid
graph TD
    A["Obfuscation Detection"] --> B["Encoding Detection"]
    A --> C["Evasion Techniques"]
    
    B --> B1["Base64 Encoding"]
    B --> B2["URL/Percent Encoding"]
    B --> B3["Unicode Encoding"]
    
    C --> C1["String Fragmentation"]
    C --> C2["Template Manipulation"]
    C --> C3["Protocol Handler Abuse"]
```

Sources: [yara/expl_log4j_cve_2021_44228.yar:94-116](), [yara/vuln_paloalto_cve_2024_3400_apr24.yar:48-65]()

### Artifact Detection

Exploit detection also looks for artifacts that indicate successful exploitation:

- Error messages in logs
- Created files and directories
- Suspicious system modifications

## Major Vulnerability Coverage

### Log4j (CVE-2021-44228)

The signature-base includes comprehensive detection for Log4j (Log4Shell) exploitation attempts:

| Rule Type | Description | File |
|-----------|-------------|------|
| EXPL_Log4j_CallBackDomain_IOCs_Dec21_1 | Detects IOCs in Log4Shell incidents | [yara/expl_log4j_cve_2021_44228.yar:2-14]() |
| EXPL_JNDI_Exploit_Patterns_Dec21_1 | Detects JNDI Exploit Kit patterns | [yara/expl_log4j_cve_2021_44228.yar:16-49]() |
| EXPL_Log4j_CVE_2021_44228_JAVA_Exception_Dec21_1 | Detects exceptions indicating exploitation | [yara/expl_log4j_cve_2021_44228.yar:51-66]() |
| EXPL_Log4j_CVE_2021_44228_Dec21_Soft | Detects indicators in logs | [yara/expl_log4j_cve_2021_44228.yar:68-92]() |
| EXPL_Log4j_CVE_2021_44228_Dec21_OBFUSC | Detects obfuscated indicators | [yara/expl_log4j_cve_2021_44228.yar:94-116]() |
| EXPL_Log4j_CVE_2021_44228_Dec21_Hard | Detects exploitation indicators | [yara/expl_log4j_cve_2021_44228.yar:118-140]() |

Sources: [yara/expl_log4j_cve_2021_44228.yar]()

### Follina (CVE-2022-30190)

Follina vulnerability detection rules focus on:

1. Suspicious PowerShell executions using msdt.exe
2. Malicious document structures in docx and RTF files
3. Malicious usage of the ms-msdt protocol URI

| Rule Type | Description | File |
|-----------|-------------|------|
| SUSP_PS1_Msdt_Execution_May22 | Detects suspicious msdt.exe calls | [yara/gen_doc_follina.yar:2-36]() |
| SUSP_Doc_WordXMLRels_May22 | Detects suspicious patterns in docx files | [yara/gen_doc_follina.yar:38-60]() |
| SUSP_Doc_RTF_ExternalResource_May22 | Detects suspicious patterns in RTF files | [yara/gen_doc_follina.yar:62-78]() |
| EXPL_Follina_CVE_2022_30190_Msdt_MSProtocolURI_May22 | Detects malicious ms-msdt URI usage | [yara/gen_doc_follina.yar:80-98]() |

Sources: [yara/gen_doc_follina.yar]()

### Palo Alto (CVE-2024-3400)

Recent Palo Alto GlobalProtect vulnerability detection includes:

| Rule Type | Description | File |
|-----------|-------------|------|
| APT_UTA028_ForensicArtefacts_PaloAlto_CVE_2024_3400_Apr24_1 | Detects forensic artifacts left by UTA028 | [yara/vuln_paloalto_cve_2024_3400_apr24.yar:2-25]() |
| EXPL_PaloAlto_CVE_2024_3400_Apr24_1 | Detects exploit code characteristics | [yara/vuln_paloalto_cve_2024_3400_apr24.yar:27-46]() |
| SUSP_LNX_Base64_Download_Exec_Apr24 | Detects suspicious base64 commands | [yara/vuln_paloalto_cve_2024_3400_apr24.yar:48-65]() |

Sources: [yara/vuln_paloalto_cve_2024_3400_apr24.yar]()

## Exploit Detection Workflow

The following diagram illustrates how the exploit detection system processes files to identify exploitation attempts:

```mermaid
flowchart LR
    A["Input Data"] --> B["YARA Engine"]
    
    B --> C{"Detection Categories"}
    
    C --> D["CVE-Specific<br>Detection"]
    C --> E["Generic Exploit<br>Detection"]
    C --> F["Obfuscation<br>Detection"]
    C --> G["Artifact<br>Detection"]
    
    D --> H["Detailed Match<br>Information"]
    E --> H
    F --> H
    G --> H
    
    H --> I["Security Response"]
```

Sources: [yara/expl_log4j_cve_2021_44228.yar](), [yara/gen_doc_follina.yar](), [yara/vuln_paloalto_cve_2024_3400_apr24.yar]()

## Generic Exploitation Techniques

Beyond specific CVEs, the signature-base includes detection for generic exploitation techniques:

### Command Injection

Rules for detecting command injection focus on identifying:

- Suspicious command execution patterns
- Unusual code execution chains
- Command obfuscation techniques

### Persistence Mechanisms

Several rules detect exploitation that leads to persistence:

| Rule | Description | File |
|------|-------------|------|
| Methodology_Suspicious_Shortcut_Local_URL | Detects local script usage for URL persistence | [yara/gen_url_persitence.yar:2-19]() |
| Methodology_Suspicious_Shortcut_SMB_URL | Detects remote SMB path for URL persistence | [yara/gen_url_persitence.yar:21-39]() |

Sources: [yara/gen_url_persitence.yar]()

### Post-Exploitation Tools

The repository includes rules to detect common post-exploitation tools:

| Tool Category | Examples | File |
|---------------|----------|------|
| Impacket Tools | wmiexec, psexec, smbexec, secretsdump | [yara/gen_impacket_tools.yar]() |
| Rootkits | LinaDoor Linux Rootkit | [yara/apt_lnx_linadoor_rootkit.yar]() |

Sources: [yara/gen_impacket_tools.yar](), [yara/apt_lnx_linadoor_rootkit.yar]()

## Integration with Other Detection Systems

Exploit detection works alongside other detection systems in the signature-base repository:

```mermaid
graph TD
    A["signature-base<br>Detection Systems"] --> B["Exploit Detection"]
    A --> C["IOC-Based Detection"]
    A --> D["APT Detection"]
    A --> E["Generic Malware Detection"]
    
    B <--> C
    B <--> D
    B <--> E
    
    B --> F["CVE-Specific Rules"]
    B --> G["Generic Exploitation<br>Patterns"]
    
    C --> H["Hash IOCs"]
    C --> I["C2 Server IOCs"]
    C --> J["Filename IOCs"]
    
    D --> K["Nation-State Actors"]
    D --> L["APT Campaigns"]
    
    E --> M["Malware Families"]
    E --> N["Obfuscation Detection"]
```

Sources: System diagrams provided in the context

## YARA Rule Structure

Exploit detection YARA rules typically follow this structure:

1. **Metadata**: Contains information about the rule, including:
   - Description of the vulnerability/exploit
   - Author
   - Reference links
   - Date created/modified
   - Score (severity)
   - Sample hashes (when applicable)

2. **Strings**: Defines the patterns to match, including:
   - Exploitation payloads
   - Obfuscated variants
   - Post-exploitation artifacts

3. **Condition**: Specifies the logic for triggering the rule, often with:
   - File type checks
   - Size limitations
   - String match requirements
   - False positive reduction logic

Example structure from Log4j detection:

```
rule EXPL_Log4j_CVE_2021_44228_Dec21_Soft : FILE {
   meta:
      description = "Detects indicators in server logs that indicate an exploitation attempt of CVE-2021-44228"
      author = "Florian Roth (Nextron Systems)"
      reference = "https://twitter.com/h113sdx/status/1469010902183661568?s=20"
      date = "2021-12-10"
      modified = "2025-03-24"
      score = 50
   strings:
      $x01 = "${jndi:ldap:/"
      $x02 = "${jndi:rmi:/"
      [additional string definitions]
      $fp1 = "<html"
      $fp2 = "/nessus}"
   condition:
      1 of ($x*) and not 1 of ($fp*)
}
```

Sources: [yara/expl_log4j_cve_2021_44228.yar:68-92]()

## Conclusion

The Exploit Detection system in the signature-base repository provides comprehensive coverage for detecting exploitation attempts against known vulnerabilities, using a multi-layered approach that combines:

1. Signature-based detection of known exploitation patterns
2. Detection of obfuscation techniques used to evade security measures
3. Identification of post-exploitation artifacts and behaviors
4. Generic detection of exploitation techniques regardless of the specific vulnerability

The system is regularly updated to address new vulnerabilities and exploitation techniques, providing security professionals with valuable tools for identifying and responding to exploitation attempts.

---

# Page: Exchange Server Exploits

# Exchange Server Exploits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_hafnium.yar](yara/apt_hafnium.yar)
- [yara/apt_hafnium_log_sigs.yar](yara/apt_hafnium_log_sigs.yar)

</details>



This document provides technical details about the detection rules and signatures for Microsoft Exchange Server exploitation, with a particular focus on the HAFNIUM attack campaign discovered in early 2021. The rules covered in this document are designed to detect various aspects of Exchange Server exploitation, including webshells, forensic artifacts, and attacker tools.

For information about other exploit detection capabilities, see [Exploit Detection](#4) and for supply chain compromises, see [Supply Chain Compromises](#4.2).

## Vulnerability Chain Overview

The HAFNIUM attack campaign exploited a chain of vulnerabilities in Microsoft Exchange Server that allowed attackers to gain unauthorized access and maintain persistence on vulnerable systems. 

```mermaid
flowchart TD
    A["Initial Access"] --> B["CVE-2021-26855\n(ProxyLogon)"]
    B --> C["SSRF Access\nto Exchange Backend"]
    C --> D["CVE-2021-27065\n(Post-Auth Arbitrary Write)"]
    D --> E["Webshell Deployment"]
    E --> F["CVE-2021-26858\n(Post-Auth File Write)"]
    F --> G["Data Exfiltration"]
    E --> H["CVE-2021-26857\n(SYSTEM Privilege Escalation)"]
    H --> I["Lateral Movement"]
```

Sources: [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:67-90]()

## Attack Artifacts and Detection Rules

The signature-base repository contains multiple rules to detect various aspects of Exchange Server exploitation by HAFNIUM and other threat actors.

### Webshell Types and Detection

HAFNIUM and other attackers deployed several types of webshells on compromised Exchange servers. The repository contains rules to detect these different types of webshells.

```mermaid
graph TD
    A["Exchange Webshell Types"] --> B["ASP Embedded\nWebshells"]
    A --> C["ASPX Webshells"]
    A --> D["Compiled DLL\nWebshells"]
    
    B --> B1["Simple ASP\nWebshell"]
    B --> B2["Chopper-like\nASP Webshell"]
    
    C --> C1["SimpleSeeSharp"]
    C --> C2["SPORTSBALL"]
    C --> C3["reGeorg Tunnel"]
    C --> C4["SecChecker"]
    
    D --> D1["Compiled ASPX\nApp_Web_*.dll"]
```

Sources: [yara/apt_hafnium.yar:2-16](), [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:138-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:275-295]()

The most common webshell types identified include:

| Webshell Name | Description | Detection Rule |
|---------------|-------------|----------------|
| ASP Embedded | Simple embedded ASP webshell | `WEBSHELL_ASP_Embedded_Mar21_1` |
| SecChecker | Impersonates a security verification script | `APT_WEBSHELL_HAFNIUM_SecChecker_Mar21_1` |
| Chopper | Popular web shell with various variants | `APT_WEBSHELL_HAFNIUM_Chopper_WebShell` |
| SimpleSeeSharp | Simple ASPX webshell for file uploads | `WEBSHELL_ASPX_SimpleSeeSharp` |
| SPORTSBALL | Advanced webshell with command execution capabilities | `WEBSHELL_ASPX_SportsBall` |
| reGeorg Tunnel | Tunneling webshell for network access | `WEBSHELL_ASPX_reGeorgTunnel` |

Sources: [yara/apt_hafnium.yar:2-16](), [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:138-157](), [yara/apt_hafnium.yar:159-180]()

### Webshell Detection Pattern Examples

Key patterns used to detect these webshells include:

1. ASP embedded script patterns:
   ```
   <script runat="server">
   new System.IO.StreamWriter(Request.Form["...
   .Write(Request.Form["...
   ```
   
2. Chopper webshell distinctive features:
   ```
   <script language="JScript" runat="server">function Page_Load(){eval(Request["...
   protected void Page_Load(object sender, EventArgs e){System.IO.StreamWriter sw = new System.IO.StreamWriter(Request.Form["p"] , false, Encoding.Default);sw.Write(Request.Form["f"]);
   ```

3. ASPX evaluation patterns:
   ```
   <%@Page Language="Jscript"%>
   .FromBase64String(
   eval(System.Text.Encoding.
   ```

Sources: [yara/apt_hafnium.yar:10-13](), [yara/apt_hafnium.yar:60-62](), [yara/apt_hafnium.yar:227-229]()

### Post-Exploitation Tools

The HAFNIUM attackers used several tools for post-exploitation activities that are detected by the signature-base rules.

```mermaid
flowchart TD
    A["Post-Exploitation\nTools"] --> B["PowerCat\nCommand & Control"]
    A --> C["Nishang\nPowerShell Scripts"]
    A --> D["Memory Dumpers\n(lsass.exe dumping)"]
    
    B --> B1["DNS Tunneling"]
    B --> B2["Reverse Shell"]
    
    C --> C1["PowerShell\nTCP One-Liner"]
    
    D --> D1["Credential\nHarvesting"]
```

Sources: [yara/apt_hafnium.yar:84-103](), [yara/apt_hafnium.yar:105-119](), [yara/apt_hafnium.yar:35-48]()

## Log-Based Detection

The repository includes specialized signatures to detect exploitation attempts in various log files.

### Exchange Server Log Patterns

```mermaid
graph TD
    A["Exchange Log\nDetection"] --> B["HTTP Request\nLog Signatures"]
    A --> C["OAB Virtual Directory\nManipulation"]
    A --> D["Windows Error\nReporting (WER)"]
    
    B --> B1["POST Requests to\nUnusual Paths"]
    B --> B2["Suspicious\nUser-Agents"]
    B --> B3["ServerInfo~\nRequests"]
    
    C --> C1["Set-OabVirtualDirectory\nExternalUrl Modification"]
    
    D --> D1["w3wp.exe\nExchangeECPAppPool\nCrash Reports"]
```

Sources: [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:30-46](), [yara/apt_hafnium_log_sigs.yar:67-90](), [yara/apt_hafnium_log_sigs.yar:235-250]()

The key log detection patterns include:

1. OAB Virtual Directory modification:
   - `S:CMD=Set-OabVirtualDirectory.ExternalUrl='`

2. Suspicious POST requests:
   - POST requests to `/ecp/y.js`, `/ecp/main.css`, etc.
   - Unusual User-Agents impersonating search engine bots
   - POST requests with `ServerInfo~` parameter

3. Windows Error Reporting patterns:
   - `AppPath=c:\windows\system32\inetsrv\w3wp.exe`
   - `.Value=w3wp#MSExchangeECPAppPool`

Sources: [yara/apt_hafnium_log_sigs.yar:10](), [yara/apt_hafnium_log_sigs.yar:39](), [yara/apt_hafnium_log_sigs.yar:78](), [yara/apt_hafnium_log_sigs.yar:244-245]()

## Forensic Artifacts

The attack campaign left various forensic artifacts that can be detected to identify compromised systems.

```mermaid
flowchart TD
    A["Forensic\nArtifacts"] --> B["Suspicious Files\nand Paths"]
    A --> C["Command Execution\nTraces"]
    A --> D["CAB Files\nfor Reconnaissance"]
    
    B --> B1["c:\\ProgramData\\it.zip"]
    B --> B2["lsass Dump Files"]
    
    C --> C1["PowerCat\nExecution Traces"]
    C --> C2["Cleanup Activity\nin wwwroot"]
    
    D --> D1["CAB Files with\nRecon Commands\n(ip.txt, arp.txt)"]
```

Sources: [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:48-65](), [yara/apt_hafnium.yar:252-273]()

Common forensic artifacts include:

| Artifact Type | Description | Detection Rule |
|---------------|-------------|----------------|
| File Paths | Specific files dropped during attack | `APT_HAFNIUM_Forensic_Artefacts_Mar21_1` |
| Command Execution | Evidence of command execution | `LOG_Exchange_Forensic_Artefacts_CleanUp_Activity_Mar21_1` |
| CAB Files | Reconnaissance data collection | `APT_HAFNIUM_ForensicArtefacts_Cab_Recon_Mar21_1` |
| WER Files | Windows Error Reports after patch application | `APT_HAFNIUM_ForensicArtefacts_WER_Mar21_1` |

Sources: [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:48-65](), [yara/apt_hafnium.yar:252-273](), [yara/apt_hafnium.yar:235-250]()

## YARA Rule Structure

The YARA rules for detecting Exchange Server exploitation follow a consistent structure and methodology.

```mermaid
graph TD
    A["Exchange Exploit\nYARA Rules"] --> B["Webshell\nDetection Rules"]
    A --> C["Forensic Artifact\nRules"]
    A --> D["Tool Detection\nRules"]
    A --> E["Log Signature\nRules"]
    
    B --> B1["String-Based\nDetection"]
    B --> B2["Content-Type\nPatterns"]
    B --> B3["Size-Based\nFiltering"]
    
    C --> C1["Path and Filename\nPatterns"]
    C --> C2["Content\nPatterns"]
    
    D --> D1["Known Tool\nSignatures"]
    D --> D2["Behavior-Based\nDetection"]
    
    E --> E1["HTTP Request\nPatterns"]
    E --> E2["Command\nPatterns"]
```

Sources: [yara/apt_hafnium.yar](), [yara/apt_hafnium_log_sigs.yar]()

The YARA rules typically include:

1. Metadata:
   - Description of what the rule detects
   - Author information
   - References to additional information
   - Date the rule was created
   - Hash values of known samples (when applicable)

2. Detection strings:
   - Literal strings for specific webshell code
   - Regular expressions for variable patterns
   - Byte sequences for binary detection

3. Condition logic:
   - File size constraints
   - String occurrence requirements
   - File header checks

Sources: [yara/apt_hafnium.yar:3-9](), [yara/apt_hafnium.yar:20-25](), [yara/apt_hafnium.yar:300-310]()

## Integration with Scanning Tools

The Exchange Server exploit detection rules are designed to be used with scanning tools like THOR and LOKI. These tools can use the rules to scan systems for signs of compromise and exploitation.

```mermaid
flowchart TD
    A["Scanning\nIntegration"] --> B["THOR Scanner"]
    A --> C["LOKI Scanner"]
    
    B --> B1["Enterprise\nScanning"]
    B --> B2["Deep Forensic\nAnalysis"]
    
    C --> C1["Free IOC\nScanner"]
    C --> C2["Rapid Incident\nResponse"]
    
    B1 --> D["Exchange Server\nScanning"]
    C1 --> D
    
    D --> E["Webshell\nDetection"]
    D --> F["Forensic Artifact\nDiscovery"]
    D --> G["Log Analysis"]
```

Sources: Based on repository structure and purpose.

When integrating these rules with scanning tools, consider:

1. Performance optimization:
   - File size constraints in rules reduce processing time
   - Specific file extension targeting improves performance

2. Detection specificity:
   - Rules are designed to minimize false positives
   - Multiple detection criteria increase confidence

3. Coverage considerations:
   - Rules target both live webshells and forensic artifacts
   - Post-exploitation tool detection provides additional coverage

Sources: [yara/apt_hafnium.yar](), [yara/apt_hafnium_log_sigs.yar]()

---

# Page: Supply Chain Compromises

# Supply Chain Compromises

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_peach_sandstorm.yar](yara/apt_peach_sandstorm.yar)
- [yara/apt_report_ivanti_mandiant_jan24.yar](yara/apt_report_ivanti_mandiant_jan24.yar)
- [yara/bkdr_xz_util_cve_2024_3094.yar](yara/bkdr_xz_util_cve_2024_3094.yar)
- [yara/expl_connectwise_screenconnect_vuln_feb24.yar](yara/expl_connectwise_screenconnect_vuln_feb24.yar)
- [yara/expl_macos_switcharoo_dec22.yar](yara/expl_macos_switcharoo_dec22.yar)
- [yara/expl_outlook_cve_2024_21413.yar](yara/expl_outlook_cve_2024_21413.yar)
- [yara/gen_anydesk_compromised_cert_feb23.yar](yara/gen_anydesk_compromised_cert_feb23.yar)
- [yara/gen_mal_3cx_compromise_mar23.yar](yara/gen_mal_3cx_compromise_mar23.yar)
- [yara/mal_fake_document_software.yar](yara/mal_fake_document_software.yar)
- [yara/mal_fortinet_coathanger_feb24.yar](yara/mal_fortinet_coathanger_feb24.yar)
- [yara/mal_lockbit_lnx_macos_apr23.yar](yara/mal_lockbit_lnx_macos_apr23.yar)

</details>



## Purpose and Scope

This document details the detection capabilities within the signature-base repository for identifying compromised software supply chains. Supply chain compromises occur when threat actors compromise legitimate software distribution channels or development infrastructure to deliver malware to targets. This page focuses on recent notable supply chain compromises and the corresponding detection signatures implemented in the repository.

For information about specific vulnerability exploits that aren't related to supply chain attacks, see [Exploit Detection](#4) and [Recent Critical Vulnerabilities](#4.3).

## Introduction to Supply Chain Compromises

Supply chain compromises represent a sophisticated attack vector where adversaries target the software distribution ecosystem rather than end-users directly. By compromising a trusted vendor's infrastructure, code signing certificates, or development pipeline, attackers can distribute malicious code through legitimate update channels, effectively bypassing traditional security controls.

The signature-base repository contains specialized detection rules for identifying artifacts associated with major supply chain compromises, focusing on both Windows and macOS environments.

Sources: [yara/gen_mal_3cx_compromise_mar23.yar:1-429]()

## Recent Notable Supply Chain Compromises

### 3CX Desktop App Compromise (March 2023)

In March 2023, 3CX, a provider of enterprise communication solutions, experienced a significant supply chain compromise. Threat actors inserted malicious code into the official 3CX Desktop App, which was then distributed to customers through legitimate update channels. This attack has been attributed to a North Korean threat actor and is also referred to as "Operation Smooth" by some security researchers.

#### Attack Chain

```mermaid
flowchart TD
    A["Compromised 3CX Build System"] -->|"Signs with legitimate\n3CX certificate"| B["Trojanized 3CX Desktop App"]
    B -->|"Distributed via\nofficial channel"| C["Victim Downloads Update"]
    C -->|"Installation"| D["First-Stage DLL Execution"]
    D -->|"GitHub C2 Communication"| E["Second-Stage Downloader"]
    E -->|"Downloads from\nAttacker-Controlled Server"| F["ICONIC Stealer Deployment"]
    F -->|"Credential Theft"| G["Browser & System Data Exfiltration"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [yara/gen_mal_3cx_compromise_mar23.yar:1-429]()

#### Technical Details

The compromise involved multiple stages:

1. **Initial Payload**: The malicious code was embedded in legitimate 3CX MSI and DMG installers, signed with 3CX's valid code signing certificate.
2. **Communication**: The malware communicated with GitHub repositories serving as command and control infrastructure.
3. **Payload Delivery**: Additional payloads included the ICONIC stealer, designed to exfiltrate credentials and sensitive data.
4. **Cross-Platform**: The attack targeted both Windows and macOS systems with platform-specific malware variants.

The first-stage malware contained distinctive RC4 keys and markers that can be detected through static analysis.

```mermaid
flowchart LR
    subgraph "3CX Detection Signatures"
        A1["APT_MAL_NK_3CX_Malicious_Samples_Mar23_1"]
        A2["APT_MAL_NK_3CX_Malicious_Samples_Mar23_2"]
        A3["SUSP_APT_MAL_NK_3CX_Malicious_Samples_Mar23_1"]
        A4["APT_SUSP_NK_3CX_RC4_Key_Mar23_1"]
        A5["MAL_3CXDesktopApp_MacOS_Backdoor_Mar23"]
        A6["APT_MAL_NK_3CX_ICONIC_Stealer_Mar23_1"]
    end
    
    subgraph "Observed IOCs"
        B1["RC4 Key: '3jB(2bsG#@c7'"]
        B2["Marker Bytes: FE ED FA CE"]
        B3["GitHub C2 Domain: raw.githubusercontent.com/IconStorages"]
        B4["ICONIC Stealer Artifacts"]
        B5["VEILEDSIGNAL Backdoor"]
    end
    
    A1 -->|"detects"| B2
    A2 -->|"detects"| B3
    A3 -->|"detects"| B2
    A4 -->|"detects"| B1
    A5 -->|"detects"| B3
    A6 -->|"detects"| B4
    
    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
    style A4 fill:white,stroke:black
    style A5 fill:white,stroke:black
    style A6 fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style B4 fill:white,stroke:black
    style B5 fill:white,stroke:black
```

Sources: [yara/gen_mal_3cx_compromise_mar23.yar:1-429]()

#### Key Detection Signatures

The signature-base repository includes comprehensive detection capabilities for the 3CX compromise:

| Rule ID | Description | Target |
|---------|-------------|--------|
| APT_MAL_NK_3CX_Malicious_Samples_Mar23_1 | Detects malicious DLLs related to 3CX compromise | Windows DLLs |
| APT_MAL_NK_3CX_Malicious_Samples_Mar23_2 | Detects decrypted payload from 3CX compromise | Extracted Payloads |
| SUSP_APT_MAL_NK_3CX_Malicious_Samples_Mar23_1 | Detects markers found in malicious 3CX files | Any file |
| APT_SUSP_NK_3CX_RC4_Key_Mar23_1 | Detects specific RC4 key used in malicious 3CX binaries | Encrypted Payloads |
| SUSP_3CX_App_Signed_Binary_Mar23_1 | Detects suspiciously signed 3CX binaries | Signed Executables |
| APT_MAL_macOS_NK_3CX_Malicious_Samples_Mar23_1 | Detects macOS variants of the 3CX malware | macOS Applications |
| APT_MAL_NK_3CX_ICONIC_Stealer_Mar23_1 | Detects ICONIC stealer payload used in 3CX attack | Windows Executables |

Sources: [yara/gen_mal_3cx_compromise_mar23.yar:1-429]()

### ConnectWise ScreenConnect Vulnerability (February 2024)

In February 2024, critical vulnerabilities (CVE-2024-1708 and CVE-2024-1709) were discovered in ConnectWise ScreenConnect, a popular remote access tool. These vulnerabilities allowed attackers to bypass authentication and achieve remote code execution, leading to widespread exploitation.

#### Exploitation Pattern

```mermaid
flowchart TD
    A["Vulnerable ScreenConnect Server"] -->|"CVE-2024-1708\nAuthentication Bypass"| B["Attacker adds admin user"]
    A -->|"CVE-2024-1709\nRCE Vulnerability"| C["Remote Code Execution"]
    B -->|"Attacker logs in with\ncreated admin account"| D["Full Admin Access"]
    C -->|"Payload Execution"| E["Malware Deployment"]
    D -->|"Post-Exploitation Activity"| F["Credential Theft"]
    E -->|"Establish Persistence"| G["Ransomware Deployment\n(LockBit/Lazy Observed)"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [yara/expl_connectwise_screenconnect_vuln_feb24.yar:1-329]()

#### Detection Capabilities

The repository includes signatures to detect:

1. **Authentication bypass attempts** in IIS logs showing suspicious requests to `/SetupWizard.aspx/`
2. **Suspicious user creation** from POC exploitation
3. **Post-exploitation artifacts** including suspicious PowerShell commands and malware deployment
4. **Ransomware deployment** associated with the compromise

| Rule ID | Description | Target |
|---------|-------------|--------|
| ConnectWise_ScreenConnect_Authentication_Bypass_Feb_2024_Exploitation_IIS_Logs | Detects exploitation attempts in IIS logs | Log Files |
| SUSP_ScreenConnect_User_PoC_Com_Used_Feb24 | Detects suspicious users created via exploit | User Configuration |
| SUSP_ScreenConnect_Exploitation_Artefacts_Feb24 | Detects post-exploitation commands | Scripts/Command Lines |
| MAL_RANSOM_LockBit_Indicators_Feb24 | Detects LockBit ransomware deployed after compromise | Executable Files |

Sources: [yara/expl_connectwise_screenconnect_vuln_feb24.yar:1-329]()

### XZ Utils Backdoor (March 2024)

In March 2024, a sophisticated backdoor was discovered in the XZ Utils library (CVE-2024-3094), a compression utility widely used in Linux distributions. The backdoor was inserted into the development process and allowed remote attackers to compromise systems using SSH.

#### Backdoor Mechanisms

The compromised XZ Utils contained:

1. **Obfuscated backdoor code** hidden within legitimate functionality
2. **SSH credential theft capabilities**
3. **Covert communication channels**

```mermaid
flowchart TD
    A["Compromised XZ Utils Library"] -->|"Installed on system"| B["Backdoor Activation"]
    B -->|"SSH Authentication Interception"| C["Credential Theft"]
    C -->|"Covert Exfiltration"| D["Attacker-Controlled Server"]
    A -->|"Contains"| E["Detection Evasion\nTechniques"]
    E -->|"Includes"| F["Obfuscated Code"]
    E -->|"Includes"| G["Kill Switch Functionality"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
    style G fill:white,stroke:black
```

Sources: [yara/bkdr_xz_util_cve_2024_3094.yar:1-76]()

#### Detection Signatures

The repository includes signatures detecting:

| Rule ID | Description | Target |
|---------|-------------|--------|
| BKDR_XZUtil_Script_CVE_2024_3094_Mar24_1 | Detects script components of backdoored XZ Utils | Script Files |
| BKDR_XZUtil_Binary_CVE_2024_3094_Mar24_1 | Detects binary components with injected code | Executable Files |
| BKDR_XZUtil_KillSwitch_CVE_2024_3094_Mar24_1 | Detects kill switch code in backdoor | Any File |
| SUSP_OBFUSC_SH_Indicators_Mar24_1 | Detects obfuscation techniques used | Shell Scripts |

Sources: [yara/bkdr_xz_util_cve_2024_3094.yar:1-76]()

### AnyDesk Compromised Certificate (February 2024)

In early 2024, AnyDesk, a remote desktop application, disclosed that their signing certificate had been compromised. This allowed attackers to sign malicious binaries that would appear legitimate to security tools and users.

#### Detection Approach

The repository contains signatures for:

1. **Legitimate but outdated AnyDesk binaries** signed with the revoked certificate
2. **Malicious binaries** signed with the compromised certificate
3. **Time-based detection** identifying binaries signed after the certificate was revoked

```mermaid
flowchart TD
    A["AnyDesk Certificate Compromise"] -->|"Certificate Serial:\n0DBF152DEAF0B981A8A938D53F769DB8"| B["Signed Binaries"]
    B -->|"Legitimate AnyDesk\nApplications"| C["PUA_AnyDesk_Compromised_Certificate_Revoked_Jan24"]
    B -->|"Malicious Non-AnyDesk\nApplications"| D["SUSP_AnyDesk_Compromised_Certificate_Jan24_1"]
    B -->|"Post-Revocation\nSigned Binaries"| E["SUSP_AnyDesk_Compromised_Certificate_Jan24_3"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
```

Sources: [yara/gen_anydesk_compromised_cert_feb23.yar:1-77]()

## Common Detection Techniques for Supply Chain Compromises

The signature-base repository employs several consistent techniques for detecting supply chain compromises:

### 1. Certificate-Based Detection

Many rules target compromised or suspicious code signing certificates:

- Serial number matching (e.g., AnyDesk certificate serial `0DBF152DEAF0B981A8A938D53F769DB8`)
- Time-based validation (certificates used after revocation)
- Unexpected certificate usage (legitimate certificates signing unusual binaries)

### 2. Artifact Detection

Specific artifacts associated with compromised software:

- Unique markers in malicious code (3CX marker bytes `FE ED FA CE`)
- Fixed encryption keys (3CX RC4 key `3jB(2bsG#@c7`)
- Suspicious command-and-control URLs

### 3. Behavioral Indicators

Identifying suspicious behaviors common in supply chain attacks:

- Network communication to unusual domains
- Post-exploitation activities
- Credential theft operations

```mermaid
flowchart LR
    A["Supply Chain Compromise\nDetection Strategies"] --> B["Static Detection"]
    A --> C["Behavioral Detection"]
    A --> D["Contextual Detection"]
    
    B --> B1["Certificate Validation"]
    B --> B2["Binary Signature Analysis"]
    B --> B3["Known IOC Matching"]
    
    C --> C1["Suspicious Network Activity"]
    C --> C2["Credential Access Attempts"]
    C --> C3["Unusual Process Behavior"]
    
    D --> D1["Timestamp Analysis"]
    D --> D2["Origin Verification"]
    D --> D3["Software Component Analysis"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style B1 fill:white,stroke:black
    style B2 fill:white,stroke:black
    style B3 fill:white,stroke:black
    style C1 fill:white,stroke:black
    style C2 fill:white,stroke:black
    style C3 fill:white,stroke:black
    style D1 fill:white,stroke:black
    style D2 fill:white,stroke:black
    style D3 fill:white,stroke:black
```

Sources: [yara/gen_mal_3cx_compromise_mar23.yar:1-429](), [yara/expl_connectwise_screenconnect_vuln_feb24.yar:1-329](), [yara/bkdr_xz_util_cve_2024_3094.yar:1-76](), [yara/gen_anydesk_compromised_cert_feb23.yar:1-77]()

## Additional Supply Chain Compromises

The repository also contains detection capabilities for other supply chain compromises:

### Fortinet COATHANGER (February 2024)

Detection rules for the COATHANGER backdoor affecting Fortinet devices:

- Beaconing code detection in ELF files
- Suspicious file presence on compromised systems

Sources: [yara/mal_fortinet_coathanger_feb24.yar:1-39]()

### FalseFont Backdoor (January 2024)

Detection for the FalseFont backdoor associated with the Peach Sandstorm APT group:

- AES keys and suspicious indicators
- Credential harvesting capabilities

Sources: [yara/apt_peach_sandstorm.yar:1-31]()

## Conclusion

Supply chain compromises represent a significant threat vector that bypasses traditional security controls by leveraging trusted software distribution channels. The signature-base repository provides comprehensive detection capabilities for major supply chain incidents, leveraging a combination of static indicators, behavioral patterns, and contextual analysis.

The detection rules in this repository are designed to be used with scanning tools like THOR and LOKI to identify compromised software in both proactive threat hunting and incident response scenarios. For more information on integration with these scanners, see [Integration and Usage](#6).

---

# Page: Recent Critical Vulnerabilities

# Recent Critical Vulnerabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_peach_sandstorm.yar](yara/apt_peach_sandstorm.yar)
- [yara/apt_report_ivanti_mandiant_jan24.yar](yara/apt_report_ivanti_mandiant_jan24.yar)
- [yara/bkdr_xz_util_cve_2024_3094.yar](yara/bkdr_xz_util_cve_2024_3094.yar)
- [yara/expl_connectwise_screenconnect_vuln_feb24.yar](yara/expl_connectwise_screenconnect_vuln_feb24.yar)
- [yara/expl_lnk_zdi_can_25373.yar](yara/expl_lnk_zdi_can_25373.yar)
- [yara/expl_log4j_cve_2021_44228.yar](yara/expl_log4j_cve_2021_44228.yar)
- [yara/expl_outlook_cve_2024_21413.yar](yara/expl_outlook_cve_2024_21413.yar)
- [yara/exploit_cve_2022_22954_vmware_workspace_one.yar](yara/exploit_cve_2022_22954_vmware_workspace_one.yar)
- [yara/gen_anydesk_compromised_cert_feb23.yar](yara/gen_anydesk_compromised_cert_feb23.yar)
- [yara/gen_impacket_tools.yar](yara/gen_impacket_tools.yar)
- [yara/gen_ps_osiris.yar](yara/gen_ps_osiris.yar)
- [yara/mal_fake_document_software.yar](yara/mal_fake_document_software.yar)
- [yara/mal_fortinet_coathanger_feb24.yar](yara/mal_fortinet_coathanger_feb24.yar)
- [yara/spy_equation_fiveeyes.yar](yara/spy_equation_fiveeyes.yar)

</details>



This page documents the detection capabilities within the signature-base repository for recent critical vulnerabilities. It covers YARA rules and detection patterns for high-impact security issues that have emerged in the past few years, with a focus on zero-day vulnerabilities, supply chain attacks, and widely exploited security flaws. For information about APT-specific detection, see [Advanced Persistent Threat (APT) Detection](#5).

## Detection Methodology Overview

The signature-base repository implements several detection strategies for identifying recent critical vulnerabilities and their exploitation attempts. These approaches vary based on the nature of the vulnerability and the available indicators.

```mermaid
flowchart TD
    A["Detection Approaches"] --> B["Payload Pattern Detection"]
    A --> C["Post-Exploitation Artifact Detection"]
    A --> D["Obfuscation Technique Detection"]
    A --> E["Known IOC Matching"]
    
    B --> B1["String/Byte Pattern Matching"]
    B --> B2["Regular Expression Matching"]
    
    C --> C1["Backdoor Components"]
    C --> C2["Unauthorized User Creation"]
    C --> C3["System Modification Artifacts"]
    
    D --> D1["Base64 Encoded Commands"]
    D --> D2["URL Encoded Patterns"]
    D --> D3["String Obfuscation Methods"]
    
    E --> E1["Command & Control IPs/Domains"]
    E --> E2["Malicious File Hashes"]
    E --> E3["Certificate Information"]
```

Sources: [yara/expl_log4j_cve_2021_44228.yar](), [yara/expl_connectwise_screenconnect_vuln_feb24.yar](). [yara/bkdr_xz_util_cve_2024_3094.yar]()

## Log4j (CVE-2021-44228)

The Log4j vulnerability (CVE-2021-44228), also known as "Log4Shell," is a critical remote code execution vulnerability in the Apache Log4j logging library that emerged in December 2021. The vulnerability allows attackers to execute arbitrary code by sending specially crafted strings that are processed by the JNDI lookup feature.

### Detection Capabilities

The repository contains multiple YARA rules to detect Log4Shell exploitation attempts and related artifacts:

```mermaid
flowchart TD
    A["Log4j Detection Rules"] --> B["Exploitation Attempts"]
    A --> C["Obfuscation Patterns"]
    A --> D["Post-Exploitation Indicators"]
    
    B --> B1["JNDI Injection Patterns"]
    B --> B2["Callback Domain IOCs"]
    B --> B3["JNDI Exploit Kit Patterns"]
    
    C --> C1["URL Encoding Obfuscation"]
    C --> C2["String Manipulation Techniques"]
    C --> C3["Base64 Encoding"]
    
    D --> D1["Java Exceptions"]
    D --> D2["Base64 Encoded Payloads"]
    
    B1 --> B1_1["${jndi:ldap:/...}"]
    B1 --> B1_2["${jndi:rmi:/...}"]
    
    C1 --> C1_1["$%7Bjndi:"]
    C1 --> C1_2["%2524%257Bjndi"]
    
    C2 --> C2_1["${lower:j}${lower:n}${lower:d}${lower:i}"]
    C2 --> C2_2["${::-j}${::-n}${::-d}${::-i}"]
```

Sources: [yara/expl_log4j_cve_2021_44228.yar:2-116]()

The repository includes multiple rule patterns for detecting exploitation:

1. **Direct JNDI Exploit Detection**:
   - `EXPL_Log4j_CVE_2021_44228_Dec21_Soft` detects basic JNDI injection patterns
   - `EXPL_Log4j_CallBackDomain_IOCs_Dec21_1` identifies known callback domains
   - `EXPL_JNDI_Exploit_Patterns_Dec21_1` looks for JNDI Exploit Kit patterns

2. **Obfuscation Detection**:
   - `EXPL_Log4j_CVE_2021_44228_Dec21_OBFUSC` detects obfuscated payloads
   - `SUSP_EXPL_OBFUSC_Dec21_1` identifies obfuscation using string manipulation

3. **Exploitation Aftermath Detection**:
   - `EXPL_Log4j_CVE_2021_44228_JAVA_Exception_Dec21_1` identifies Java exceptions indicative of exploitation attempts
   - `SUSP_Base64_Encoded_Exploit_Indicators_Dec21` detects base64-encoded malicious commands

Notable patterns used for detection include:
- JNDI protocol handlers (`ldap`, `rmi`, `dns`, etc.)
- String obfuscation techniques like `${lower:j}` and `${::-j}`
- URL-encoded variants such as `$%7Bjndi:`
- Base64-encoded payloads containing curl or wget commands

Sources: [yara/expl_log4j_cve_2021_44228.yar:51-180]()

## ConnectWise ScreenConnect Vulnerability (CVE-2024-1708/1709)

In February 2024, critical vulnerabilities were discovered in ConnectWise ScreenConnect (versions prior to 23.9.8) that allow for authentication bypass (CVE-2024-1708) and remote code execution (CVE-2024-1709).

### Vulnerability Details and Detection

The repository contains multiple detection rules focusing on both initial exploitation and post-exploitation activities:

```mermaid
flowchart TD
    A["ScreenConnect Vulnerability Detection"] --> B["Exploitation Indicators"]
    A --> C["Post-Exploitation Artifacts"]
    A --> D["Malware Identification"]
    
    B --> B1["Authentication Bypass Detection"]
    B --> B2["Suspicious User Creation"]
    
    C --> C1["PowerShell Post-Exploitation"]
    C --> C2["System Modifications"]
    C --> C3["Persistence Mechanisms"]
    
    D --> D1["LockBit Ransomware"]
    D --> D2["Cobalt Strike Beacons"]
    D --> D3["Other Malicious Tools"]
    
    B1 --> B1_1["SetupWizard.aspx/ Path Traversal"]
    B2 --> B2_1["New Users with poc.com Emails"]
    B2 --> B2_2["Users Created in 2024 with No Logins"]
    
    C1 --> C1_1["Malicious PowerShell Commands"]
    C1 --> C1_2["Remote Access Tool Downloads"]
    
    D1 --> D1_1["LockBit Ransom Notes"]
    D2 --> D2_1["Cobalt Strike Beacon Indicators"]
```

Sources: [yara/expl_connectwise_screenconnect_vuln_feb24.yar:1-330]()

The key detection mechanisms include:

1. **Exploitation Detection**:
   - HTTP requests to `/SetupWizard.aspx/` with arbitrary paths (authentication bypass)
   - Creation of suspicious users with specific email patterns

2. **Post-Exploitation Indicators**:
   - PowerShell commands for disabling security features
   - System modifications like Windows Defender exclusions
   - Remote file downloads from suspicious domains
   - Reverse shell and remote access tool deployment

3. **Malware Recognition**:
   - LockBit ransomware artifacts (ransom notes, specific file patterns)
   - Cobalt Strike beacons (identified through specific patterns and hashes)
   - Other malicious tools and downloaders

Notable detection patterns include:
- IIS log entries with `GET /SetupWizard.aspx/` patterns
- User creation with `@poc.com` email addresses
- PowerShell commands with specific patterns like `-c foreach ($disk in Get-WmiObject Win32_Logicaldisk){Add-MpPreference -ExclusionPath $disk.deviceid}`
- Downloaded files from suspicious domains or transfer services

Sources: [yara/expl_connectwise_screenconnect_vuln_feb24.yar:11-328]()

## XZ Utils Backdoor (CVE-2024-3094)

In March 2024, a sophisticated backdoor was discovered in the XZ Utils compression library (CVE-2024-3094), affecting versions 5.6.0 and 5.6.1. This supply chain compromise could potentially affect numerous systems and applications.

### Backdoor Characteristics and Detection

```mermaid
flowchart TD
    A["XZ Utils Backdoor Detection"] --> B["Binary Indicators"]
    A --> C["Script Indicators"]
    A --> D["Kill Switch Detection"]
    
    B --> B1["Injected Code in xz Binary"]
    B --> B2["Suspicious Function Patterns"]
    
    C --> C1["Obfuscated Script Content"]
    C --> C2["Suspicious Evaluation Techniques"]
    
    D --> D1["Kill Switch String Detection"]
    
    B1 --> B1_1["Memory Operations Patterns"]
    B1 --> B1_2["Function Signature Pattern"]
    
    C1 --> C1_1["Encoded LZMA Data Usage"]
    C1 --> C1_2["Suspicious Character Evaluation"]
    
    C2 --> C2_1["eval $ at End of Files"]
    C2 --> C2_2["Variable Assignments with Evals"]
```

Sources: [yara/bkdr_xz_util_cve_2024_3094.yar:1-75]()

The repository contains several detection rules focused on identifying the XZ Utils backdoor:

1. **Binary Detection**:
   - `BKDR_XZUtil_Binary_CVE_2024_3094_Mar24_1` detects unique code patterns in the backdoored binary
   - Identifies specific function signatures and memory operation patterns

2. **Script Detection**:
   - `BKDR_XZUtil_Script_CVE_2024_3094_Mar24_1` identifies malicious script contents
   - Detects suspicious patterns in build scripts and makefiles

3. **Kill Switch Detection**:
   - `BKDR_XZUtil_KillSwitch_CVE_2024_3094_Mar24_1` finds a specific string that can be used to identify and disable the backdoor

4. **Obfuscation Detection**:
   - `SUSP_OBFUSC_SH_Indicators_Mar24_1` identifies obfuscation techniques used in shell scripts

Key detection patterns include:
- Specific binary code patterns (`F3 0F 1E FA 55 48 89 F5 4C 89 CE 53 89 FB 81 E7 00 00 00 80`)
- Suspicious script content containing patterns like `/bad-3-corrupt_lzma2.xz | tr`
- The kill switch string `yolAbejyiejuvnup=Evjtgvsh5okmkAvj`
- Obfuscated shell scripts with single-character variables and `eval $` at the end

Sources: [yara/bkdr_xz_util_cve_2024_3094.yar:19-75]()

## AnyDesk Compromised Certificate (January 2024)

In early 2024, AnyDesk reported that their code signing certificate was compromised. This allowed attackers to create malicious software signed with a legitimate AnyDesk certificate.

### Detection Capabilities

```mermaid
flowchart TD
    A["AnyDesk Certificate Compromise Detection"] --> B["Certificate Validation"]
    A --> C["Legitimate vs. Malicious Usage"]
    A --> D["Temporal Analysis"]
    
    B --> B1["Serial Number Verification"]
    B --> B2["Certificate Authority Validation"]
    
    C --> C1["AnyDesk Legitimate Binary Detection"]
    C --> C2["Non-AnyDesk Software Using Certificate"]
    
    D --> D1["Certificate Usage After Revocation"]
    
    B1 --> B1_1["0DBF152DEAF0B981A8A938D53F769DB8"]
    B2 --> B2_1["DigiCert Trusted G4 Code Signing RSA4096 SHA384 2021 CA1"]
    
    C1 --> C1_1["Contains 'AnyDesk Software GmbH'"]
    C2 --> C2_1["Lacks AnyDesk Identifiers"]
    
    D1 --> D1_1["Used After January 29, 2024"]
```

Sources: [yara/gen_anydesk_compromised_cert_feb23.yar:1-77]()

The repository includes several rules to detect both legitimate AnyDesk software signed with the compromised certificate and malicious software using the same certificate:

1. **Legitimate AnyDesk Detection**:
   - `PUA_AnyDesk_Compromised_Certificate_Revoked_Jan24` identifies legitimate but outdated AnyDesk software
   - This rule helps identify systems that need updates to versions with new certificates

2. **Malicious Software Detection**:
   - `SUSP_AnyDesk_Compromised_Certificate_Jan24_1` (strict version)
   - `SUSP_AnyDesk_Compromised_Certificate_Jan24_2` (permissive version)
   - These rules detect software signed with the AnyDesk certificate that is not legitimate AnyDesk software

3. **Post-Revocation Detection**:
   - `SUSP_AnyDesk_Compromised_Certificate_Jan24_3` identifies binaries signed after the certificate was revoked
   - Uses timestamp validation to determine when the certificate was used

Key detection indicators include:
- Certificate serial number: `0d:bf:15:2d:ea:f0:b9:81:a8:a9:38:d5:3f:76:9d:b8`
- Certificate issuer: `DigiCert Trusted G4 Code Signing RSA4096 SHA384 2021 CA1`
- Absence of legitimate AnyDesk strings such as `AnyDesk Software GmbH`
- PE file timestamps after January 29, 2024 (certificate revocation date)

Sources: [yara/gen_anydesk_compromised_cert_feb23.yar:3-77]()

## Other Recent Critical Vulnerabilities

### Microsoft Outlook RCE (CVE-2024-21413)

A remote code execution vulnerability in Microsoft Outlook was disclosed in February 2024, involving improper handling of specific file URLs.

**Detection Capabilities**:
- Rule `EXPL_CVE_2024_21413_Microsoft_Outlook_RCE_Feb24` identifies exploitation attempts
- Looks for malformed URLs in email content using patterns like `file:///\\\\[^"']{6,600}\\.(docx|txt|pdf|...)`
- Focuses on detecting the exploitation method rather than just the payload

Sources: [yara/expl_outlook_cve_2024_21413.yar:1-20]()

### Windows Shortcut Zero-Day (ZDI-CAN-25373)

A zero-day vulnerability in Windows shortcuts was discovered in March 2025, allowing for execution of arbitrary code.

**Detection Capabilities**:
- Rule `EXT_EXPL_ZTH_LNK_EXPLOIT_A` detects padded LNK files designed to exploit this vulnerability
- Identifies specific byte patterns used to trigger the vulnerability
- Focuses on the structural anomalies in the LNK files rather than payload content

Sources: [yara/expl_lnk_zdi_can_25373.yar:1-23]()

### VMWare Workspace ONE Access (CVE-2022-22954)

A server-side template injection vulnerability in VMWare Workspace ONE Access was identified in April 2022.

**Detection Capabilities**:
- Rules detect freemarker template injection exploitation attempts
- Patterns include `${\"freemarker.template.utility.Execute\"?new()(`
- Detects both direct exploitation and URL-encoded variants
- Includes specific detection for template execution commands that access system files

Sources: [yara/exploit_cve_2022_22954_vmware_workspace_one.yar:1-54]()

## Vulnerability Detection Process

The following diagram illustrates how the signature-base repository's rules are integrated into the detection workflow for critical vulnerabilities:

```mermaid
flowchart TD
    A["Data Sources"] --> A1["Log Files"]
    A --> A2["File Systems"]
    A --> A3["Network Traffic"]
    A --> A4["Memory Dumps"]
    
    B["Signature-Base Rules"] --> B1["YARA Rules"]
    B --> B2["IOC Lists"]
    
    C["Detection Tools"] --> C1["THOR Scanner"]
    C --> C2["LOKI Scanner"]
    C --> C3["Custom Tools"]
    
    A1 --> D["Detection Process"]
    A2 --> D
    A3 --> D
    A4 --> D
    
    B1 --> D
    B2 --> D
    
    D --> E["Detection Results"]
    
    E --> E1["Exploitation Attempts"]
    E --> E2["Compromised Systems"]
    E --> E3["Post-Exploitation Activity"]
    
    C1 --> D
    C2 --> D
    C3 --> D
```

Sources: [yara/expl_log4j_cve_2021_44228.yar](), [yara/expl_connectwise_screenconnect_vuln_feb24.yar](), [yara/bkdr_xz_util_cve_2024_3094.yar]()

## Comparison of Detection Approaches

This table summarizes the detection approaches used for each vulnerability:

| Vulnerability | Static Patterns | Behavioral Indicators | Obfuscation Detection | Post-Exploitation | IOC Matching |
|--------------|----------------|---------------------|----------------------|------------------|-------------|
| Log4j (CVE-2021-44228) | ✓ | ✓ | ✓ | ✓ | ✓ |
| ScreenConnect (CVE-2024-1708/1709) | ✓ | ✓ | ✓ | ✓ | ✓ |
| XZ Utils Backdoor (CVE-2024-3094) | ✓ | ✓ | ✓ | - | - |
| AnyDesk Certificate | ✓ | - | - | - | ✓ |
| Microsoft Outlook RCE | ✓ | - | - | - | - |
| Windows Shortcut Zero-Day | ✓ | - | - | - | - |
| VMWare Workspace ONE | ✓ | - | ✓ | - | - |

Sources: All YARA files referenced in this document

This comprehensive approach to vulnerability detection combines multiple detection methods to provide robust identification of exploitation attempts, even as attackers develop new evasion techniques.

---

# Page: Advanced Persistent Threat (APT) Detection

# Advanced Persistent Threat (APT) Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_apt37.yar](yara/apt_apt37.yar)
- [yara/apt_hafnium.yar](yara/apt_hafnium.yar)
- [yara/apt_hafnium_log_sigs.yar](yara/apt_hafnium_log_sigs.yar)
- [yara/apt_ncsc_report_04_2018.yar](yara/apt_ncsc_report_04_2018.yar)
- [yara/apt_ta18_074A.yar](yara/apt_ta18_074A.yar)
- [yara/expl_cve_2021_26084_confluence_log.yar](yara/expl_cve_2021_26084_confluence_log.yar)
- [yara/yara_mixed_ext_vars.yar](yara/yara_mixed_ext_vars.yar)

</details>



This page documents the Advanced Persistent Threat (APT) detection capabilities of the signature-base repository. It covers the YARA rules and other detection mechanisms specifically designed to identify and analyze APT activity. For more specific information about nation-state actors, see [Nation-State Actor Detection](#5.1), and for details on Turla and NOBELIUM APTs, see [Turla and NOBELIUM Detection](#5.2).

## Overview of APT Detection Approach

The signature-base repository employs a comprehensive approach to detecting Advanced Persistent Threats through carefully crafted YARA rules and Indicators of Compromise (IoCs). These detection mechanisms focus on identifying tools, techniques, and procedures (TTPs) commonly associated with sophisticated threat actors.

The APT detection capabilities are organized by:
- APT group/campaign identifiers
- Exploitation techniques
- Post-exploitation artifacts
- Persistence mechanisms
- Command and control (C2) infrastructure

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:30-46]()

## APT Detection Architecture

The diagram below illustrates the architecture of the APT detection system within the signature-base repository:

```mermaid
graph TD
    A["APT Detection System"] --> B["YARA Rule Detection"]
    A --> C["Forensic Artifact Analysis"]
    A --> D["Log Analysis"]
    
    B --> B1["APT-Specific Rules<br>apt_*.yar"]
    B --> B2["Exploitation Rules<br>expl_*.yar"]
    B --> B3["Webshell Detection<br>webshell_*.yar"]
    
    C --> C1["File Artifacts<br>APT_HAFNIUM_ForensicArtefacts"]
    C --> C2["Registry Artifacts"]
    C --> C3["Memory Artifacts"]
    
    D --> D1["HTTP Log Indicators<br>LOG_APT_HAFNIUM_Exchange_Log_Traces"]
    D --> D2["Application Logs<br>EXPL_LOG_CVE_*"]
    D --> D3["System Event Logs"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:35-48](), [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:30-46]()

## APT YARA Rule Structure

The APT detection YARA rules in the signature-base repository follow a consistent structure, as illustrated below:

```mermaid
graph TD
    A["APT YARA Rule"] --> B["Meta Information"]
    A --> C["String Definitions"]
    A --> D["Condition Logic"]
    
    B --> B1["description<br>Describes APT activity"]
    B --> B2["author<br>Rule creator"]
    B --> B3["reference<br>External documentation"]
    B --> B4["date<br>Creation/update date"]
    B --> B5["score<br>Confidence level"]
    
    C --> C1["$s* - ASCII/UTF strings"]
    C --> C2["$x* - High-confidence indicators"]
    C --> C3["$hex* - Byte patterns"]
    C --> C4["$re* - Regex patterns"]
    
    D --> D1["File Type Checks<br>uint16(0) == 0x5a4d"]
    D --> D2["String Presence Logic"]
    D --> D3["File Size Constraints"]
    D --> D4["External Variables<br>(filename, filepath)"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_ncsc_report_04_2018.yar:9-22]()

## APT Detection Categories

The signature-base contains rules for detecting various aspects of APT operations, organized into the following categories:

| Category | Description | Example Rule | Detection Focus |
|----------|-------------|-------------|-----------------|
| APT Campaign Specific | Rules tailored to specific APT groups | `APT_WEBSHELL_HAFNIUM_SecChecker_Mar21_1` | Tools, artifacts unique to specific threat actors |
| Exploitation | Detects exploitation of vulnerabilities | `EXPL_LOG_CVE_2021_27065_Exchange_Forensic_Artefacts_Mar21_1` | Exploitation patterns, payloads |
| Webshells | Identifies web-based backdoors | `WEBSHELL_ASPX_SportsBall` | Command execution, file upload capabilities |
| Post-Exploitation | Detects activities after initial compromise | `APT_HAFNIUM_Forensic_Artefacts_Mar21_1` | Lateral movement, credential theft |
| Lateral Movement | Identifies attempts to spread within network | `Batch_Script_To_Run_PsExec` | PsExec usage, network scanning |
| Credential Theft | Detects password stealing tools | `HKTL_PS1_PowerCat_Mar21` | PowerShell scripts, memory dumping |

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:139-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_ncsc_report_04_2018.yar:91-107](), [yara/apt_hafnium.yar:84-103]()

## HAFNIUM APT Detection

The signature-base repository includes extensive coverage for the HAFNIUM APT group, which targeted Microsoft Exchange servers. The detection mechanisms for HAFNIUM include:

```mermaid
graph TD
    A["HAFNIUM Detection<br>System"] --> B["Webshell Detection"]
    A --> C["Exchange Exploit Detection"]
    A --> D["Post-Exploitation Artifacts"]
    A --> E["Log-Based Detection"]
    
    B --> B1["APT_WEBSHELL_HAFNIUM_SecChecker"]
    B --> B2["APT_WEBSHELL_HAFNIUM_Chopper_WebShell"]
    B --> B3["WEBSHELL_ASPX_SportsBall"]
    B --> B4["WEBSHELL_ASP_Embedded"]
    
    C --> C1["EXPL_LOG_CVE_2021_27065"]
    C --> C2["EXPL_LOG_CVE_2021_26858"]
    C --> C3["WEBSHELL_CVE_2021_27065"]
    
    D --> D1["APT_HAFNIUM_ForensicArtefacts"]
    D --> D2["APT_HAFNIUM_ForensicArtefacts_WER"]
    D --> D3["APT_HAFNIUM_ForensicArtefacts_Cab_Recon"]
    
    E --> E1["LOG_APT_HAFNIUM_Exchange_Log_Traces"]
    E --> E2["LOG_Exchange_Forensic_Artefacts_CleanUp"]
    E --> E3["LOG_CVE_2021_27065"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:18-33](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:139-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:235-273](), [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:30-46](), [yara/apt_hafnium_log_sigs.yar:48-65]()

### Exchange Server APT TTPs

The repository contains specialized detection for Exchange Server-targeted APT techniques:

| APT Technique | Detection Mechanism | Indicators |
|---------------|---------------------|------------|
| ProxyLogon Exploitation | `EXPL_LOG_CVE_2021_27055_Exchange_Forensic_Artefacts` | Unique URL patterns, ServerInfo tokens |
| Webshell Deployment | `WEBSHELL_ASPX_SimpleSeeSharp`, `WEBSHELL_ASPX_reGeorgTunnel` | File upload capabilities, socket manipulation |
| Credential Theft | `HKTL_PS1_PowerCat_Mar21`, `APT_HAFNIUM_Forensic_Artefacts_Mar21_1` | PowerShell scripts, LSASS dumping |
| Reconnaissance | `APT_HAFNIUM_ForensicArtefacts_Cab_Recon_Mar21_1` | Network scanning, IP data collection |
| Post-Exploitation Cleanup | `LOG_Exchange_Forensic_Artefacts_CleanUp_Activity_Mar21_1` | Deletion of logs, hiding of artifacts |

Sources: [yara/apt_hafnium.yar:84-103](), [yara/apt_hafnium.yar:105-119](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:138-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:252-273](), [yara/apt_hafnium_log_sigs.yar:67-90](), [yara/apt_hafnium_log_sigs.yar:48-65]()

## Other APT Groups Detection

Beyond HAFNIUM, the signature-base repository includes detection capabilities for multiple APT groups:

| APT Group/Campaign | Detection Focus | Example Rules |
|-------------------|-----------------|---------------|
| APT37 (North Korea) | User-Agent patterns | `APT_NK_Methodology_Artificial_UserAgent_IE_Win7` |
| COZY BEAR / FANCY BEAR | Modified system utilities | `COZY_FANCY_BEAR_modified_VmUpgradeHelper` |
| NCSC Reported APTs | Byte patterns in AES key generation | `Bytes_used_in_AES_key_generation`, `Partial_Implant_ID` |
| Iron Tiger | RAT variants | `IronTiger_Gh0stRAT_variant` |
| TA18-074A | Screen capture utilities, scripts | `TA18_074A_screen`, `TA18_074A_scripts` |
| RU Snake Malware | Queue files | `APT_MAL_RU_Snake_Malware_Queue_File_May23_1` |

Sources: [yara/apt_apt37.yar:1-17](), [yara/yara_mixed_ext_vars.yar:29-45](), [yara/yara_mixed_ext_vars.yar:47-62](), [yara/apt_ncsc_report_04_2018.yar:9-22](), [yara/apt_ncsc_report_04_2018.yar:24-37](), [yara/apt_ta18_074A.yar:34-51](), [yara/apt_ta18_074A.yar:53-67](), [yara/yara_mixed_ext_vars.yar:486-501]()

## APT Webshell Detection

Webshells are a common tool used by APT actors. The signature-base repository includes specialized detection for APT-related webshells:

```mermaid
graph TD
    A["APT Webshell<br>Detection"] --> B["ASP/ASPX Webshells"]
    A --> C["JSP Webshells"]
    A --> D["PHP Webshells"]
    A --> E["Obfuscated Webshells"]
    
    B --> B1["WEBSHELL_ASP_Embedded_Mar21_1"]
    B --> B2["APT_WEBSHELL_HAFNIUM_Chopper_WebShell"]
    B --> B3["APT_WEBSHELL_Tiny_WebShell"]
    B --> B4["WEBSHELL_ASPX_SimpleSeeSharp"]
    B --> B5["WEBSHELL_ASPX_SportsBall"]
    
    C --> C1["JSP-Based Backdoors"]
    
    D --> D1["PHP Web Backdoors"]
    
    E --> E1["Encoded JavaScript<br>APT_WEBSHELL_HAFNIUM_Chopper_Mar21_4"]
    E --> E2["Base64 Encoded Payload"]
    E --> E3["GIF Cloaked Webshells<br>GIFCloaked_Webshell_A"]
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/apt_hafnium.yar:2-16](), [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:139-157](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:218-233](), [yara/yara_mixed_ext_vars.yar:180-201](), [yara/apt_ncsc_report_04_2018.yar:176-192](), [yara/apt_ta18_074A.yar:9-24]()

### Common APT Webshell Characteristics

APT webshells typically exhibit the following characteristics:

| Characteristic | Detection Pattern | Example in Code |
|----------------|------------------|----------------|
| Command Execution | Eval statements with request parameters | `eval(Request[\"` |
| File Upload | Stream writing capabilities | `System.IO.StreamWriter sw = new System.IO.StreamWriter(Request.Form[\"p\"]` |
| Obfuscation | Base64 encoding, character escaping | `.FromBase64String(` |
| Small Size | Minimalistic functionality, low file size | `filesize < 300 and all of ($s*) and $x1` |
| OGNL Injection | Object-Graph Navigation Library exploitation | `[util.velocity.debug.DebugReferenceInsertionEventHandler] referenceInsert` |
| HTTP Header Manipulation | Custom headers for C2 communication | `Request.Headers.Get` |

Sources: [yara/apt_hafnium.yar:50-65](), [yara/apt_hafnium.yar:67-82](), [yara/apt_hafnium.yar:121-136](), [yara/apt_hafnium.yar:159-180](), [yara/apt_hafnium.yar:218-233](), [yara/expl_cve_2021_26084_confluence_log.yar:2-24]()

## APT Log-Based Detection

The signature-base repository includes specialized YARA rules designed for log analysis to detect APT activities:

| Log Type | Rule | Detection Focus |
|----------|------|-----------------|
| HTTP Logs | `LOG_APT_HAFNIUM_Exchange_Log_Traces_Mar21_1` | Suspicious URL patterns, user agents |
| Exchange Server Logs | `EXPL_LOG_CVE_2021_27065_Exchange_Forensic_Artefacts_Mar21_1` | OAB virtual directory modifications |
| Cleanup Activity Logs | `LOG_Exchange_Forensic_Artefacts_CleanUp_Activity_Mar21_1` | Command patterns indicating artifact removal |
| Confluence Server Logs | `LOG_EXPL_Confluence_RCE_CVE_2021_26084_Sep21` | Exploitation of Confluence RCE vulnerability |
| Proxy Logs | `EXPL_LOG_CVE_2021_26858_Exchange_Forensic_Artefacts_Mar21_1` | Suspicious POST requests to specific Exchange paths |

Sources: [yara/apt_hafnium_log_sigs.yar:2-13](), [yara/apt_hafnium_log_sigs.yar:15-28](), [yara/apt_hafnium_log_sigs.yar:30-46](), [yara/apt_hafnium_log_sigs.yar:48-65](), [yara/apt_hafnium_log_sigs.yar:67-90](), [yara/apt_hafnium_log_sigs.yar:92-104](), [yara/expl_cve_2021_26084_confluence_log.yar:2-24]()

## Integration with Detection Tools

The APT detection rules integrate with scanning tools like THOR and LOKI through a standardized structure and external variables:

```mermaid
graph LR
    A["APT Detection<br>YARA Rules"] --> B["External<br>Variables"]
    A --> C["Rule<br>Structure"]
    
    B --> B1["filename"]
    B --> B2["filepath"]
    B --> B3["extension"]
    B --> B4["filetype"]
    B --> B5["owner"]
    
    C --> C1["Meta Section<br>ID & Score"]
    C --> C2["Strings Section"]
    C --> C3["Condition Logic"]
    
    D["THOR/LOKI<br>Scanners"] --> D1["Load Rules"]
    D --> D2["Set External Variables"]
    D --> D3["Execute Scans"]
    D --> D4["Report Matches"]
    
    A -.-> D
    
    style A fill:#f9f9f9,stroke:#333,stroke-width:1px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [yara/yara_mixed_ext_vars.yar:1-6](), [yara/yara_mixed_ext_vars.yar:11-27](), [yara/yara_mixed_ext_vars.yar:29-45](), [yara/yara_mixed_ext_vars.yar:134-151](), [yara/yara_mixed_ext_vars.yar:180-201](), [yara/yara_mixed_ext_vars.yar:486-501]()

### External Variables in APT Detection

The signature-base repository uses external variables to enhance APT detection capabilities:

| External Variable | Purpose | Example Usage |
|-------------------|---------|---------------|
| `filename` | Match against specific filenames | `filename == "VmUpgradeHelper.exe" and not all of ($s*)` |
| `filepath` | Check file location | `filepath contains "\\Registration\\"` |
| `extension` | Target specific file types | `extension == ".exe" and not uint16(0) == 0x5a4d and 1 of them` |
| `owner` | Check file ownership | `owner == "confluence" and not filepath contains "/confluence/"` |
| `filetype` | Check file type | `filetype == "EXE"` |

Sources: [yara/yara_mixed_ext_vars.yar:29-45](), [yara/yara_mixed_ext_vars.yar:47-62](), [yara/yara_mixed_ext_vars.yar:395-403](), [yara/yara_mixed_ext_vars.yar:486-501]()

## Conclusion

The signature-base repository provides comprehensive APT detection capabilities through carefully crafted YARA rules targeting various aspects of APT operations. From initial exploitation to post-exploitation activities, the detection mechanisms cover the full attack lifecycle with specialized rules for webshells, forensic artifacts, and log analysis.

For more specific information about nation-state actors, see [Nation-State Actor Detection](#5.1), and for details on Turla and NOBELIUM APTs, see [Turla and NOBELIUM Detection](#5.2).

---

# Page: Integration and Usage

# Integration and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/yara-assemble.yml](.github/workflows/yara-assemble.yml)
- [.gitignore](.gitignore)
- [.travis.yml](.travis.yml)
- [README.md](README.md)
- [build-rules.py](build-rules.py)
- [makefile](makefile)
- [sig-base-rules.csv](sig-base-rules.csv)
- [yara/crime_malware_set_oct16.yar](yara/crime_malware_set_oct16.yar)
- [yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar](yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar)
- [yara/gen_fake_amsi_dll.yar](yara/gen_fake_amsi_dll.yar)
- [yara/gen_webshells_ext_vars.yar](yara/gen_webshells_ext_vars.yar)

</details>



This document explains how to integrate and use the signature-base repository with security scanning tools, primarily [LOKI](https://github.com/Neo23x0/Loki) and [THOR Lite](https://www.nextron-systems.com/thor-lite/). It covers how to properly configure these scanners to use the signatures, how to handle external variables in YARA rules, and how to build and compile the rules for your specific environment.

For information about the repository structure, see [Repository Structure](#1.1). For details on external variables used in YARA rules, see [External Variables in YARA Rules](#6.1).

## Integration with LOKI and THOR Lite

The signature-base repository is designed primarily for use with LOKI and THOR Lite scanners. These tools are already configured to handle the external variables and special formats used in the signature-base rules.

### Integration Workflow

```mermaid
flowchart TD
    A["signature-base Repository"] --> B["YARA Rules"]
    A --> C["IOC Files"] 
    A --> D["ThreatIntel"]
    
    B --> E["LOKI Scanner"]
    B --> F["THOR Lite Scanner"]
    C --> E
    C --> F
    D --> E
    D --> F
    
    G["System to be Scanned"] --> E
    G --> F
    
    E --> H["Scan Results"]
    F --> H
```

Sources: [README.md:6-7]()

### Directory Structure for Integration

When integrating with LOKI or THOR Lite, you should maintain the following directory structure to ensure proper operation:

```mermaid
flowchart TD
    A["Root Directory"] --> B["loki.py/thor.exe"]
    A --> C["signature-base/"]
    
    C --> D["yara/"]
    C --> E["iocs/"]
    C --> F["threatintel/"]
    C --> G["misc/"]
    
    D --> D1["*.yar Files"]
    E --> E1["filename-iocs.txt"]
    E --> E2["hash-iocs.txt"]
    E --> E3["c2-iocs.txt"]
    F --> F1["get-otx-iocs.py"]
    F --> F2["get-misp-iocs.py"]
```

Sources: [README.md:14-19]()

### Setting Up LOKI with Signature-Base

1. Clone both repositories into the same parent directory:
   ```
   git clone https://github.com/Neo23x0/Loki.git
   git clone https://github.com/Neo23x0/signature-base.git
   ```

2. Ensure the signature-base directory is at the same level as the Loki directory or placed in the correct subfolder according to Loki's documentation.

3. Run Loki to perform a scan:
   ```
   python loki.py -p <path_to_scan>
   ```

Sources: [README.md:6]()

## Integration with Other Tools

While signature-base is optimized for LOKI and THOR Lite, you can use the YARA rules with other tools that support YARA. However, some rules use external variables that may cause errors in other tools.

### Handling External Variables

The following files use external variables and may cause errors with tools other than LOKI or THOR Lite:

```
- ./yara/generic_anomalies.yar
- ./yara/general_cloaking.yar
- ./yara/gen_webshells_ext_vars.yar
- ./yara/thor_inverse_matches.yar
- ./yara/yara_mixed_ext_vars.yar
- ./yara/configured_vulns_ext_vars.yar
- ./yara/gen_fake_amsi_dll.yar
- ./yara/expl_citrix_netscaler_adc_exploitation_cve_2023_3519.yar
- ./yara/yara-rules_vuln_drivers_strict_renamed.yar
```

When using these rules with other tools, you have two options:
1. Remove the files listed above
2. Define the required external variables in your YARA command

Sources: [README.md:21-35](), [gen_webshells_ext_vars.yar:1-3]()

### External Variables Used

The following external variables are commonly used in the signature-base YARA rules:

| Variable Name | Type | Description | Example Value |
|---------------|------|-------------|---------------|
| `filename`    | string | Base name of the scanned file | "suspicious.exe" |
| `filepath`    | string | Full path to the scanned file | "C:\\Users\\Admin\\suspicious.exe" |
| `extension`   | string | File extension | "exe" |
| `filetype`    | string | Type of file based on header analysis | "PE" |
| `filemode`    | integer | File mode/permissions | 0 |
| `md5`         | string | MD5 hash of the file | "d41d8cd98f00b204e9800998ecf8427e" |
| `owner`       | string | File owner | "Administrator" |
| `group`       | string | File group | "Administrators" |

Sources: [makefile:8](), [build-rules.py:169-175]()

### Command Line Example for Other Tools

To use these rules with standard YARA command line tools, provide the required external variables:

```
yara -d filename="file.exe" -d filepath="/path/to/file.exe" -d extension="exe" -d filetype="PE" rule.yar file.exe
```

## Building and Compiling Rules

The signature-base repository includes a build system to compile YARA rules for optimal performance.

### Build System Workflow

```mermaid
flowchart LR
    A["YARA Rules (*.yar)"] --> B["build-rules.py"]
    B --> C["Validation"]
    C --> D["makefile"]
    D --> E["Compiled Rules (*.compiled)"]
    D --> F["Rule Metadata (sig-base-rules.csv)"]
    
    G["External Variables"] --> B
    
    H["mjolnir.py"] --> I["extractinfo Target"]
    I --> F
```

Sources: [makefile:1-40](), [build-rules.py:1-229]()

### Building the Rules

To build and compile the YARA rules:

1. Ensure you have the necessary prerequisites:
   - Python 3 with yara-python module
   - YARA library installed

2. Run the makefile:
   ```
   make all
   ```

   This will:
   - Clean previous builds
   - Download and compile YARA if needed
   - Compile all YARA rules into the `build/yara` directory

3. To extract rule metadata:
   ```
   make extractinfo
   ```
   
   This generates `sig-base-rules.csv` with rule metadata.

Sources: [makefile:11-14](), [makefile:20-24](), [.travis.yml:8-10]()

## CI/CD Integration

The repository includes CI/CD workflows for automatic rule assembly and validation.

### GitHub Actions Workflow

```mermaid
flowchart TD
    A["Push to master branch"] --> B["GitHub Actions Trigger"]
    B --> C["yara-assemble.yml"]
    C --> D["Assembles all YARA rules"]
    D --> E["Excludes rules with external variables"]
    E --> F["Creates signature-base.yar"]
    F --> G["Uploads as artifact"]
```

Sources: [.github/workflows/yara-assemble.yml:1-32]()

### Travis CI Integration

The repository also uses Travis CI for continuous integration testing:

1. The Travis CI configuration runs `build-rules.py` to validate all rules
2. Then executes `make all` to verify the build process works correctly

Sources: [.travis.yml:1-18]()

## Practical Usage Examples

### Scanning a System with LOKI

1. Set up LOKI and signature-base as described above
2. Run a basic scan:
   ```
   python loki.py -p C:\
   ```

3. Run a more targeted scan with specific IOCs:
   ```
   python loki.py -p C:\ --noindicator --dontwait --intense
   ```

### Scanning Memory Dumps

Both LOKI and THOR Lite can scan memory dumps for indicators of compromise:

1. Create a memory dump of the suspicious system
2. Run the scanner against the dump file:
   ```
   python loki.py -p /path/to/memory.dmp --noindicator
   ```

### Customizing Scans

You can customize scans by modifying the IOC files or creating your own rules:

1. Add custom hash values to `iocs/hash-iocs.txt`
2. Add suspicious filenames to `iocs/filename-iocs.txt`
3. Add custom YARA rules to the `yara` directory

### Integration with Other Security Tools

To integrate signature-base with other security frameworks:

1. Export the compiled rules:
   ```
   make all
   ```

2. Copy the resulting compiled rules from `build/yara` to your security tool's rules directory

3. If your tool doesn't support external variables, modify the rules or provide the variables as shown in the "Command Line Example for Other Tools" section

## Troubleshooting Integration Issues

### Common Issues with External Variables

If you encounter errors like `undefined identifier` when using the YARA rules with other tools, this indicates an external variable issue. Solutions include:

1. Remove the files listed in the "Handling External Variables" section
2. Define the external variables in your YARA command
3. Modify the rules to remove the external variable dependencies (not recommended as it may reduce detection capabilities)

### Build System Issues

If you encounter build system errors:

1. Ensure you have installed all required dependencies:
   ```
   pip install yara-python
   ```

2. Check that YARA is installed and accessible
3. For permissions issues, ensure you have write access to the build directory

Sources: [build-rules.py:149-215]()

## Conclusion

The signature-base repository provides powerful detection capabilities when used with compatible scanners like LOKI and THOR Lite. While integration with other tools is possible, special care must be taken with rules that use external variables. The build system allows for efficient compilation and use of the rules in various environments.

For additional details on specific YARA rules or IOC formats, refer to the respective sections in this wiki.

---

# Page: External Variables in YARA Rules

# External Variables in YARA Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [yara/apt_apt37.yar](yara/apt_apt37.yar)
- [yara/apt_ncsc_report_04_2018.yar](yara/apt_ncsc_report_04_2018.yar)
- [yara/apt_ta18_074A.yar](yara/apt_ta18_074A.yar)
- [yara/expl_cve_2021_26084_confluence_log.yar](yara/expl_cve_2021_26084_confluence_log.yar)
- [yara/yara_mixed_ext_vars.yar](yara/yara_mixed_ext_vars.yar)

</details>



This page explains how external variables work in YARA rules within the signature-base repository. External variables are special contextual values provided by scanning tools rather than derived from file content itself, allowing for more sophisticated detection scenarios. This document covers their implementation, usage, and integration with scanners like THOR and LOKI.

## What Are External Variables?

External variables in YARA are contextual data points provided by the scanning engine to the YARA rule during evaluation. Unlike standard YARA conditions that primarily examine file content, external variables allow rules to consider metadata or environmental information about the file being scanned.

```mermaid
graph TD
    A["Scanner Engine<br>(THOR/LOKI/SPARK)"] -->|"Provides external variables"| B["YARA Engine"]
    B -->|"Evaluates rules with"| C["YARA Rules"]
    D["File Being Scanned"] -->|"Provides content"| B
    E["File Metadata<br>(filename, path, owner, etc)"] -->|"Extracted as<br>external variables"| A
```

Sources: [yara/yara_mixed_ext_vars.yar:1-5]()

## Common External Variables

The signature-base repository uses several external variables throughout its YARA rules:

| Variable | Description | Example Usage |
|----------|-------------|---------------|
| `filename` | Name of the file being scanned | `filename == "acrotray.exe"` |
| `filepath` | Full path to the file | `filepath contains "\\Registration\\"` |
| `extension` | File extension | `extension == ".exe"` |
| `filesize` | Size of the file in bytes | `filesize < 3000KB` |
| `owner` | Owner of the file (if available) | `owner == "confluence"` |

These variables serve as contextual qualifiers that help reduce false positives by applying rules only to files in specific locations or with specific names.

```mermaid
graph LR
    A["External Variable<br>Types"] --> B["File Identity"]
    A --> C["File Location"]
    A --> D["File Properties"]
    A --> E["System Context"]
    
    B --> B1["filename"]
    B --> B2["extension"]
    
    C --> C1["filepath"]
    C --> C2["filetype"]
    
    D --> D1["filesize"]
    D --> D2["owner"]
    
    E --> E1["md5"]
    E --> E2["hash"]
```

Sources: [yara/yara_mixed_ext_vars.yar:11-127]()

## Integration with Scanning Tools

External variables require specific support from the scanning engine. The primary tools designed to work with these rules include:

- THOR - Commercial scanner for enterprises
- LOKI - Free scanner for incident response
- SPARK - Scanner with specific feature set

These tools automatically extract file metadata and provide it to the YARA engine as external variables during scanning operations.

```mermaid
flowchart TD
    A["Scanner (THOR/LOKI/SPARK)"] --> B["File Discovery"]
    B --> C["Metadata Extraction"]
    C --> D["External Variable Creation"]
    D --> E["YARA Rule Evaluation"]
    E --> F["Match/No Match Decision"]
    
    G["File System"] -->|"Files to scan"| B
    H["YARA Rules with<br>External Variables"] -->|"Loaded into"| E
```

Sources: [yara/yara_mixed_ext_vars.yar:1-6]()

## External Variable Usage Patterns

### Filename-Based Detection

Using the `filename` variable is one of the most common patterns. It helps create rules that only apply to files with specific names, which is useful for detecting renamed system files or malware masquerading as legitimate tools.

```yara
rule Acrotray_Anomaly {
    meta:
        description = "Detects an acrotray.exe that does not contain the usual strings"
    condition:
        uint16(0) == 0x5a4d and filesize < 3000KB
        and ( filename == "acrotray.exe" or filename == "AcroTray.exe" )
        and not all of ($s*)
}
```

Sources: [yara/yara_mixed_ext_vars.yar:11-27]()

### Path-Based Detection

The `filepath` variable allows for targeting files in specific system locations, which is particularly useful for detecting malware that hides in expected directories.

```yara
rule APT_MAL_RU_Snake_Malware_Queue_File_May23_1 {
    condition:
        filename matches /(\{[0-9A-Fa-f]{8}\-([0-9A-Fa-f]{4}\-){3}[0-9A-Fa-f]{12}\}\.){2}crmlog/
        and math.entropy(0, 1024) >= 7.0
}
```

Sources: [yara/yara_mixed_ext_vars.yar:486-501]()

### Log Analysis Rules

Some rules are specifically designed to analyze log files rather than executable content, using the special `LOG` tag in the rule name:

```yara
rule LOG_EXPL_Confluence_RCE_CVE_2021_26084_Sep21 : LOG {
    condition:
        1 of ($x*) or ( $sa1 and 1 of ($sb*) ) or (all of ($sc*) and $re1)
}
```

Sources: [yara/expl_cve_2021_26084_confluence_log.yar:2-24]()

## Common Use Cases for External Variables

### 1. Detecting Renamed Malware

External variables help detect malware that uses legitimate filenames to evade detection:

```yara
rule OpCloudHopper_Cloaked_PSCP {
    condition:
        all of them and filename == "rundll32.exe"
}
```

Sources: [yara/yara_mixed_ext_vars.yar:64-78]()

### 2. Detecting Suspicious Locations

Identify legitimately-named files in unusual locations:

```yara
rule SUSP_EXPL_Confluence_RCE_CVE_2021_26084_Indicators_Sep21 {
    condition:
        uint32be(0) == 0x7f454c46 /* ELF binary */
        and owner == "confluence"
        and not filepath contains "/confluence/"
}
```

Sources: [yara/yara_mixed_ext_vars.yar:381-393]()

### 3. File Extension Analysis

Detecting mismatches between extension and content:

```yara
rule SUSP_Blocked_Download_Proxy_Replacement_Jan23_1 {
    condition:
        extension == ".exe" and not uint16(0) == 0x5a4d and 1 of them
        or (
            extension == ".rar" or 
            extension == ".ps1" or 
            extension == ".vbs" or
            extension == ".bat"
        )
        and 1 of ($x*)
}
```

Sources: [yara/yara_mixed_ext_vars.yar:394-457]()

### 4. Sensitive Information Detection

Identifying potentially insecure files containing sensitive information:

```yara
rule SUSP_Password_XLS_Unencrypted {
    condition:
        (
            filename istartswith "passwor" or        /* EN / DE */
            filename istartswith "contrase" or       /* ES */
            filename istartswith "mot de pass" or    /* FR */
            filename istartswith "mot_de_pass" or    /* FR */
            filename istartswith "motdepass" or      /* FR */
            filename istartswith "wachtwoord"        /* NL */
        )
        and (
            (
                filename iendswith ".xls"
                and uint32be(0) == 0xd0cf11e0 // xls
            )
            or
            (
                filename iendswith ".xlsx"
                and uint32be(0) == 0x504b0304 // unencrypted xlsx = pkzip
            )
        )
}
```

Sources: [yara/yara_mixed_ext_vars.yar:504-534]()

## Evaluation Flow for External Variables

When a YARA rule containing external variables is evaluated, the process follows this sequence:

```mermaid
sequenceDiagram
    participant Scanner as "Scanner (THOR/LOKI)"
    participant File as "File System"
    participant Rules as "YARA Rules"
    participant Engine as "YARA Engine"
    
    Scanner->>File: Discover files to scan
    File-->>Scanner: File handle
    Scanner->>Scanner: Extract metadata
    Scanner->>Engine: Initialize with external variables
    Scanner->>Rules: Load rules
    Rules-->>Engine: Rule conditions
    Engine->>Engine: Apply rule conditions with external variables
    Engine-->>Scanner: Match results
    Scanner->>Scanner: Take action based on matches
```

Sources: [yara/yara_mixed_ext_vars.yar:1-6](), [yara/yara_mixed_ext_vars.yar:131-133]()

## Limitations and Considerations

When working with external variables, consider the following:

1. **Scanner Dependency**: Rules with external variables only work with scanners that implement these variables (like THOR, LOKI, SPARK).

2. **Rule Portability**: Rules using external variables won't work in standard YARA implementations that don't provide these variables.

3. **Performance Impact**: Using `filepath contains` can be slower than direct string matching on the filename.

4. **Case Sensitivity**: Some variables like `filename` might be case-sensitive depending on the scanner implementation.

5. **Filesystem Dependency**: Access to metadata like `owner` depends on filesystem capabilities and scanner permissions.

Sources: [yara/yara_mixed_ext_vars.yar:1-6](), [yara/yara_mixed_ext_vars.yar:131-133]()

## Conclusion

External variables provide a powerful mechanism for creating context-aware detection rules that go beyond simple file content analysis. By leveraging file metadata, location, and other contextual information, security researchers can develop more precise and effective detection rules while reducing false positives.

For information about general YARA rule structure and writing, see the main YARA Rules page [YARA Rules](#3).