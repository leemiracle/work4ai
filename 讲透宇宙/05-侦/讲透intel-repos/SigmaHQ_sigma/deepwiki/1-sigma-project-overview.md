<!-- source: DeepWiki mcp.deepwiki.com · repo SigmaHQ/sigma · page 1 Sigma Project Overview · fetched 2026-11-19 -->

# Sigma Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matchgrep.sh](.github/workflows/matchgrep.sh)
- [.github/workflows/sigma-test.yml](.github/workflows/sigma-test.yml)
- [README.md](README.md)
- [deprecated/windows/proc_creation_win_lolbin_office.yml](deprecated/windows/proc_creation_win_lolbin_office.yml)
- [deprecated/windows/registry_set_disable_microsoft_office_security_features.yml](deprecated/windows/registry_set_disable_microsoft_office_security_features.yml)
- [deprecated/windows/registry_set_office_security.yml](deprecated/windows/registry_set_office_security.yml)
- [images/Problem_OSI_v01.png](images/Problem_OSI_v01.png)
- [images/Sigma_description_dark.png](images/Sigma_description_dark.png)
- [images/Sigma_description_light.png](images/Sigma_description_light.png)
- [images/Sigma_rule_example1.png](images/Sigma_rule_example1.png)
- [images/Sigma_rule_example2.png](images/Sigma_rule_example2.png)
- [images/Sigma_rule_example3.png](images/Sigma_rule_example3.png)
- [images/Sigma_rule_example4.png](images/Sigma_rule_example4.png)
- [images/Sigma_rule_example5.png](images/Sigma_rule_example5.png)
- [rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml](rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml)
- [rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml](rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing.yml](rules/windows/builtin/security/win_security_disable_event_auditing.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml](rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml)
- [rules/windows/file/file_event/file_event_win_office_startup_persistence.yml](rules/windows/file/file_event/file_event_win_office_startup_persistence.yml)
- [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml](rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml](rules/windows/registry/registry_set/registry_set_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml](rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml)
- [tests/check-baseline-local.sh](tests/check-baseline-local.sh)
- [tests/sigma_cli_conf.yml](tests/sigma_cli_conf.yml)
- [tests/test_rules.py](tests/test_rules.py)

</details>



This document provides an introduction to the Sigma project, its purpose, and high-level architecture. It offers a technical overview of the Sigma framework, the structure of rules, and the testing framework used to validate rules.

## What is Sigma?

Sigma is a generic and open signature format for SIEM (Security Information and Event Management) systems. It provides a structured way for security practitioners to describe relevant log events in a standardized format that can be shared and converted to various SIEM query languages.

The main purpose of Sigma is to:
- Provide a common format for writing detection rules
- Enable sharing of detection methods across organizations and tools
- Allow conversion of rules to different SIEM query languages
- Create a community-driven repository of detection rules for common threats

Sigma is to log files what Snort is for network traffic and YARA is for files.

Sources: [README.md:35-52]()

## Core Architecture

The Sigma project is organized around a central repository of detection rules with several supporting components:

```mermaid
graph TD
    A["Sigma Rules Repository"] --> B["Rule Definition"]
    A --> C["Rule Testing Framework"]
    A --> D["CI/CD Pipeline"]
    A --> E["Contribution Management"]
    
    B --> B1["Windows Detection Rules"]
    B --> B2["Linux Detection Rules"]
    B --> B3["Cloud Platform Rules"]
    B --> B4["Web Application Rules"]
    B --> B5["Network Rules"]
    
    C --> C1["Rule Syntax Validation"]
    C --> C2["Log Source Validation"]
    C --> C3["Reference Management"]
    C --> C4["False Positive Management"]
    
    D --> D1["GitHub Actions"]
    D --> D2["Rule Release Packaging"]
    
    E --> E1["PR Templates"]
    E --> E2["Issue Templates"]
```

The Sigma repository contains:

- Over 3,000 detection rules across different categories
- A testing framework to validate rule syntax and functionality
- CI/CD pipelines for automated testing and quality control
- Tools and templates for rule management and contribution

Sources: [README.md:23-29](), [.github/workflows/sigma-test.yml:4-87]()

## Rule Types and Categories

Sigma rules are organized into three primary categories:

| Rule Type | Description | Location |
|-----------|-------------|----------|
| Generic Detection Rules | Threat-agnostic rules that detect behaviors or techniques that could be used by threat actors | `/rules/` |
| Threat Hunting Rules | Broader rules that provide starting points for hunting suspicious activities | `/rules-threat-hunting/` |
| Emerging Threat Rules | Rules for specific current threats like APT campaigns, zero-day exploits, or ongoing attacks | `/rules-emerging-threats/` |

Rules are further organized by target system (Windows, Linux, Cloud) and detection techniques (process creation, registry changes, network connections, etc.).

```mermaid
graph TD
    A["Detection Techniques by Attack Phase"] --> B["Initial Access"]
    A --> C["Execution"]
    A --> D["Persistence"]
    A --> E["Privilege Escalation"]
    A --> F["Defense Evasion"]
    A --> G["Credential Access"]
    A --> H["Lateral Movement"]
    
    B --> B1["Web Shell Detection"]
    B --> B2["Suspicious Office Documents"]
    
    C --> C1["PowerShell Execution"]
    C --> C2["Command Line Execution"]
    C --> C3["Suspicious Process Creation"]
    
    D --> D1["Registry ASEP Modification"]
    D --> D2["Scheduled Task Creation"]
    D --> D3["Startup Folder Usage"]
    
    E --> E1["UAC Bypass"]
    E --> E2["Named Pipe Privilege Escalation"]
    E --> E3["Vulnerable Driver Loading"]
    
    F --> F1["AMSI Bypass"]
    F --> F2["Defender Exclusion"]
    F --> F3["Event Log Clearing"]
    
    G --> G1["LSASS Access"]
    G --> G2["Mimikatz Usage"]
    G --> G3["Credential Dumping"]
    
    H --> H1["Remote PowerShell"]
    H --> H2["WMI Usage"]
    H --> H3["PsExec Usage"]
```

Sources: [README.md:25-29](), [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml:1-55](), [rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml:1-26]()

## Rule Structure and Format

Sigma rules are written in YAML format and follow a specific structure with mandatory and optional fields. Here's an example of a rule structure:

```mermaid
graph TD
    A["Sigma Rule YAML"] --> B["Metadata"]
    A --> C["Logsource"]
    A --> D["Detection"]
    A --> E["Condition"]
    
    B --> B1["title: Rule name"]
    B --> B2["id: Unique identifier"]
    B --> B3["status: Condition"]
    B --> B4["description: Details"]
    B --> B5["references: URLs"]
    B --> B6["tags: MITRE ATT&CK"]
    B --> B7["author: Creator"]
    B --> B8["date: Creation date"]
    
    C --> C1["product: Windows/Linux/etc."]
    C --> C2["service: Optional service"]
    C --> C3["category: Event category"]
    
    D --> D1["selection: Search criteria"]
    D --> D2["filter: Exclusion criteria"]
    
    E --> E1["Boolean expression"]
```

A typical Sigma rule includes:

1. **Metadata Section** - Information about the rule itself:
   - Title, ID, Status, Author
   - Description of what the rule detects
   - References to external documentation 
   - Tags (often MITRE ATT&CK techniques)

2. **Logsource Section** - Specifies where to look for events:
   - Product (Windows, Linux, etc.)
   - Service (optional, e.g., sysmon)
   - Category (e.g., process_creation)

3. **Detection Section** - Defines what to look for:
   - Named search identifiers with field-value pairs
   - Filter conditions to exclude false positives

4. **Condition** - Boolean expression combining search identifiers

Example rule showing detection of registry changes:

```yaml
title: Potentially Suspicious Desktop Background Change Via Registry
id: 85b88e05-dadc-430b-8a9e-53ff1cd30aae
status: test
description: |
    Detects registry value settings that would replace the user's desktop background.
    This is a common technique used by malware to change the desktop background to a ransom note or other image.
logsource:
    product: windows
    category: registry_set
detection:
    selection_keys:
        TargetObject|contains:
            - 'Control Panel\Desktop'
            - 'CurrentVersion\Policies\ActiveDesktop'
            - 'CurrentVersion\Policies\System'
    selection_values_1:
        TargetObject|endswith: 'NoChangingWallpaper'
        Details: 'DWORD (0x00000001)' # Prevent changing desktop background
    condition: selection_keys and 1 of selection_values_* and not 1 of filter_main_*
```

Sources: [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml:1-47](), [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml:1-55]()

## Rule Conversion Process

One of the key features of Sigma is the ability to convert rules to different SIEM query languages. This is done through conversion tools like Sigma CLI and pySigma.

```mermaid
flowchart TD
    A["Sigma Rule YAML"] --> B{"Rule Type?"}
    
    B -->|"Windows Rules"| C["Windows Detection Logic"]
    B -->|"Linux Rules"| D["Linux Detection Logic"]
    B -->|"Cloud Rules"| E["Cloud Platform Detection"]
    B -->|"Network/Web"| F["Network/Web Detection"]
    
    C --> G["Process Creation"]
    C --> H["Registry Activity"]
    C --> I["File Events"]
    C --> J["Network Connections"]
    
    A --> P["Rule Conversion"]
    P --> Q["Sigma CLI"]
    P --> R["pySigma"]
    
    Q --> S["SIEM Queries"]
    R --> S
    
    S --> T["Splunk"]
    S --> U["Elasticsearch"]
    S --> V["QRadar"]
    S --> W["Other SIEMs"]
```

The conversion process:
1. A Sigma rule is written in YAML format
2. The rule specifies the log source and detection logic
3. Conversion tools process the rule and generate queries
4. The resulting queries can be used in the target SIEM platform

Sigma rules are written once but can be used across multiple SIEM platforms, making them highly portable and shareable.

Sources: [README.md:43-46](), [README.md:75-79]()

## Testing and Quality Control

Sigma rules undergo rigorous testing to ensure quality and reliability before being accepted into the repository:

```mermaid
flowchart LR
    A["Sigma Rules"] --> B{"Testing Framework"}
    
    B --> C["Rule Syntax Testing"]
    C --> C1["YAML Lint"]
    C --> C2["Rule Structure Checks"]
    
    B --> D["LogSource Validation"]
    D --> D1["Field Name Checks"]
    D --> D2["Product/Category Checks"]
    
    B --> E["Reference Management"]
    E --> E1["URL Archiving"]
    E --> E2["Reference Checks"]
    
    B --> F["False Positive Management"]
    F --> F1["Known FPs Database"]
    F --> F2["Filter Logic Testing"]
    
    G["GitHub Actions"] --> B
    G --> H["Release Generation"]
    
    I["Pull Request"] --> J{"PR Tests"}
    J --> B
    J --> K["Manual Review"]
```

The testing framework includes:

1. **Rule Syntax Testing**:
   - YAML syntax validation
   - Checking for required fields
   - Structure validation

2. **LogSource Validation**:
   - Ensuring field names are valid
   - Checking product/category combinations

3. **Reference Management**:
   - Validating external references
   - Archiving URLs

4. **False Positive Management**:
   - Testing against known false positives
   - Verifying filter conditions

These tests are automated through GitHub Actions workflows that run whenever changes are made to the rules.

Sources: [tests/test_rules.py:8-737](), [.github/workflows/sigma-test.yml:4-87](), [tests/sigma_cli_conf.yml:1-63]()

## Contribution and Usage

The Sigma project is community-driven, with contributions from security practitioners worldwide. Rules are published under the Detection Rule License (DRL) 1.1.

To use Sigma rules:
1. Download rule packages from the release page
2. Convert them to your SIEM format using Sigma CLI or sigconverter.io
3. Implement them in your detection systems

To contribute new rules:
1. Follow the rule creation guidelines
2. Submit a pull request with your new or modified rules
3. Ensure your rules pass the automated tests

For more detailed information about rule creation, see [Rule Creation Guide and Key Concepts](#1.1).

Sources: [README.md:60-83](), [README.md:127-130]()

## Integration with Security Tools

Many security tools and platforms have integrated Sigma rules into their workflows:

| Product/Project | Integration Type |
|-----------------|-----------------|
| IBM QRadar | Native support for Sigma rules |
| LimaCharlie | Rule integration |
| MISP | Supports Sigma since 2017 |
| Security Onion | Built-in support |
| Nextron's THOR Scanner | Endpoint scanning with Sigma rules |
| SOC Prime | Rule conversion and sharing |
| TimeSketch | Rule integration |

This wide adoption demonstrates the value of Sigma as a standardized detection rule format across the security industry.

Sources: [README.md:91-114]()

---

