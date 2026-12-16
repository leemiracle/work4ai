<!-- source: DeepWiki mcp.deepwiki.com · repo Neo23x0/signature-base · page 1 Overview · fetched 2026-11-19 -->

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

