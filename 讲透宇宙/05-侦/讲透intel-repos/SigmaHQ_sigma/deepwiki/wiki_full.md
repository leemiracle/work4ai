# Page: Sigma Project Overview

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

# Page: Key Concepts and Terminology

# Key Concepts and Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/Problem_OSI_v01.png](images/Problem_OSI_v01.png)
- [images/Sigma_description_dark.png](images/Sigma_description_dark.png)
- [images/Sigma_description_light.png](images/Sigma_description_light.png)
- [images/Sigma_rule_example1.png](images/Sigma_rule_example1.png)
- [images/Sigma_rule_example2.png](images/Sigma_rule_example2.png)
- [images/Sigma_rule_example3.png](images/Sigma_rule_example3.png)
- [images/Sigma_rule_example4.png](images/Sigma_rule_example4.png)
- [images/Sigma_rule_example5.png](images/Sigma_rule_example5.png)
- [tests/logsource.json](tests/logsource.json)
- [tests/test_logsource.py](tests/test_logsource.py)

</details>



This page explains the core concepts and terminology used throughout the Sigma project. It provides a foundation for understanding how Sigma rules are structured, how they work, and how they are converted to different SIEM query languages. For detailed information about rule structure and format specifications, see [Rule Structure and Format](#1.2).

## What is Sigma?

Sigma is a generic and open signature format that allows security practitioners to describe relevant log events in a straightforward manner. It's designed to be flexible, easy to write, and applicable to any type of log file.

As stated in the project's README:
> Sigma is for log files what Snort is to network traffic and YARA is to files.

The main purpose of Sigma is to provide a structured form in which researchers or analysts can describe their detection methods and make them shareable with others, regardless of the target SIEM system.

```mermaid
flowchart TD
    A["Sigma Rules (YAML Files)"] --> B["Sigma Converter"]
    B --> C["SIEM Queries"]
    C --> D1["Splunk"]
    C --> D2["Elasticsearch"]
    C --> D3["QRadar"]
    C --> D4["Other SIEMs"]
```

**Diagram: High-level overview of Sigma conversion process**

Sources: [README.md:34-46]()

## Rule Types

The Sigma repository offers three main types of rules:

1. **Generic Detection Rules**: Threat-agnostic rules that detect behaviors or techniques that could be used by potential threat actors, regardless of the specific threat.

2. **Threat Hunting Rules**: Broader rules that provide starting points to hunt for potential suspicious or malicious activity, often requiring further analysis.

3. **Emerging Threat Rules**: Rules covering specific current threats such as APT campaigns, exploitation of zero-day vulnerabilities, or specific malware used during attacks.

Sources: [README.md:23-29]()

## Rule Format Overview

Sigma rules are written in YAML format and follow a standardized structure that defines both metadata about the rule and the detection logic itself.

```mermaid
classDiagram
    class SigmaRule {
        title: string
        id: string
        status: string
        description: string
        references: list
        author: string
        date: date
        tags: list
        logsource: LogSource
        detection: Detection
        falsepositives: list
        level: string
    }
    
    class LogSource {
        product: string
        category: string
        service: string
    }
    
    class Detection {
        selection: dict
        condition: string
    }
    
    SigmaRule --> LogSource: defines
    SigmaRule --> Detection: contains
```

**Diagram: Sigma Rule Structure**

A typical Sigma rule contains:

- **Metadata**: Information about the rule itself (title, ID, author, status, etc.)
- **Logsource**: Defines what types of logs this rule applies to
- **Detection**: Contains the actual detection logic
- **Condition**: Specifies how the detection parts should be combined
- **Falsepositives**: Lists known legitimate activities that might trigger the rule
- **Level**: Indicates the severity or confidence of the detection (informational, low, medium, high, critical)

Sources: [images/Sigma_rule_example1.png](), [images/Sigma_rule_example2.png]()

## Logsource Specification

The logsource section of a Sigma rule defines the scope of log sources the rule applies to. It has a hierarchical structure that can specify various levels of detail:

```yaml
logsource:
  product: windows
  category: process_creation
  service: sysmon
```

The key components are:

- **Product**: The major system type (e.g., windows, linux, macos, aws, azure)
- **Category**: The type of event within that product (e.g., process_creation, network_connection)
- **Service**: The specific service generating the logs (e.g., sysmon, security, powershell)

The valid field names for different logsources are defined in the Sigma testing framework, ensuring consistency across rules.

```mermaid
flowchart TD
    A["Logsource"] --> B["Product"]
    A --> C["Category"]
    A --> D["Service"]
    
    B --> B1["windows"]
    B --> B2["linux"]
    B --> B3["macos"]
    B --> B4["aws"]
    B --> B5["azure"]
    B --> B6["other platforms"]
    
    C --> C1["process_creation"]
    C --> C2["file_event"]
    C --> C3["network_connection"]
    C --> C4["registry_event"]
    C --> C5["other categories"]
    
    D --> D1["sysmon"]
    D --> D2["security"]
    D --> D3["powershell"]
    D --> D4["other services"]
```

**Diagram: Logsource Hierarchy**

Sources: [tests/logsource.json:1-102](), [tests/test_logsource.py:84-94]()

## Detection Logic

The detection section is the heart of a Sigma rule. It defines the patterns or conditions to look for in the logs:

```yaml
detection:
  selection:
    EventID: 4688
    NewProcessName|endswith: '\cmd.exe'
    ParentProcessName|endswith: '\winword.exe'
  condition: selection
```

Key components of the detection logic:

- **Selection**: A named group of conditions to match (can have multiple named selections)
- **Field names**: Specify which log fields to examine
- **Values**: What to look for in those fields (can be single values or lists)
- **Modifiers**: Special operations like `endswith`, `contains`, `startswith`, applied using the pipe symbol `|`
- **Condition**: How to combine different selections (using AND, OR, NOT, etc.)

### Value Modifiers

Sigma supports various modifiers to create flexible detection criteria:

| Modifier | Description |
|----------|-------------|
| contains | Value is a substring of the field |
| endswith | Field ends with the value |
| startswith | Field starts with the value |
| re | Value is a regular expression |
| cidr | Value is a CIDR range for IP matching |
| all | All values in a list must match |

### Condition Operators

Conditions can combine multiple selections using operators:

| Operator | Description |
|----------|-------------|
| and | Logical AND |
| or | Logical OR |
| not | Logical NOT |
| 1/all of | At least one/all of the specified selections match |

Sources: [images/Sigma_rule_example4.png](), [images/Sigma_rule_example5.png]()

## Rule Conversion Process

One of the key strengths of Sigma is its ability to be converted to different SIEM query languages. The conversion process is handled by specialized tools in the Sigma ecosystem.

```mermaid
flowchart LR
    A["SigmaRule"] --> B["Parser"]
    B --> C["FieldMapper"]
    C --> D["Backend"]
    D --> E["Query"]
    
    F["FieldMappings"] --> C
    G["BackendConfig"] --> D
```

**Diagram: Sigma Rule Conversion Pipeline**

The conversion process involves:

1. **Parsing**: The YAML rule is parsed into a structured object representation
2. **Field Mapping**: Sigma field names are mapped to the target SIEM's field names
3. **Backend Processing**: The detection logic is translated to the target query language
4. **Query Generation**: The final query is produced for the specific SIEM

This conversion can be done using:
- [Sigma CLI](https://github.com/SigmaHQ/sigma-cli) for command-line conversion
- [pySigma](https://github.com/SigmaHQ/pySigma) for programmatic integration
- [sigconverter.io](https://sigconverter.io) for GUI-based conversion

Sources: [README.md:75-79]()

## Rule Testing Framework

The Sigma project includes a comprehensive testing framework to ensure rule quality and consistency:

```mermaid
classDiagram
    class TestRules {
        path_to_rules: list
        yield_next_rule_file_path()
        get_rule_yaml()
        get_rule_part()
        get_detection_field()
        full_logsource()
        exist_logsource()
        get_logsource()
        test_invalid_logsource_attributes()
        test_logsource_value()
        test_fieldname_case()
    }
    
    class SigmaRule {
        title
        id
        status
        description
        references
        author
        date
        tags
        logsource
        detection
        falsepositives
        level
    }
    
    TestRules --> SigmaRule: validates
```

**Diagram: Rule Testing Framework Classes**

The test framework validates that:
- Logsource attributes are valid (product, category, service)
- Logsource values exist in the defined schema
- Field names used in detection are valid for the specified logsource
- Rule syntax follows the correct YAML format

```mermaid
flowchart TD
    A["Sigma Rule"] --> B["Testing Framework"]
    
    B --> C["Syntax Validation"]
    C --> C1["YAML Lint"]
    C --> C2["Structure Check"]
    
    B --> D["Logsource Validation"]
    D --> D1["Field Name Check"]
    D --> D2["Product/Category Check"]
    
    B --> E["Reference Management"]
    E --> E1["URL Check"]
    
    B --> F["False Positive Check"]
    
    G["GitHub Actions"] --> B
```

**Diagram: Rule Validation Process**

Sources: [tests/test_logsource.py:17-202](), [tests/logsource.json:1-50]()

## Example Rule

Here's an example of a complete Sigma rule showing the key components in action:

```yaml
title: Command Line Execution with PowerShell Encoded Command
id: 73bba97f-a82d-42ce-b315-9183ecb78559
status: test
description: Detects suspicious powershell command line parameters
author: Florian Roth
date: 2017/03/12
modified: 2021/06/27
logsource:
  category: process_creation
  product: windows
detection:
  selection:
    CommandLine|contains: 
      - 'powershell'
      - 'pwsh'
    CommandLine|contains|all:
      - 'encodedcommand'
      - 'FromBase64String'
  condition: selection
falsepositives:
  - Legitimate PowerShell scripts
level: medium
tags:
  - attack.execution
  - attack.t1059.001
```

This rule detects PowerShell command lines that use encoded commands, which is a common technique used by attackers to obfuscate malicious code. The rule:

1. Targets Windows process creation events
2. Looks for command lines containing 'powershell' or 'pwsh'
3. Also checks if those command lines have both 'encodedcommand' and 'FromBase64String'
4. Notes legitimate PowerShell scripts as potential false positives
5. Assigns a medium severity level
6. Tags the rule with relevant MITRE ATT&CK techniques

Sources: [images/Sigma_rule_example2.png]()

## Sigma Ecosystem

The Sigma ecosystem consists of several key components that work together:

```mermaid
flowchart TD
    A["Sigma Rules Repository"] --> B["Rules"]
    A --> C["Tools"]
    A --> D["Documentation"]
    
    B --> B1["Generic Detection Rules"]
    B --> B2["Threat Hunting Rules"]
    B --> B3["Emerging Threat Rules"]
    
    C --> C1["Sigma CLI"]
    C --> C2["pySigma"]
    C --> C3["sigconverter.io"]
    
    D --> D1["Rule Creation Guide"]
    D --> D2["Contribution Guidelines"]
    D --> D3["Wiki"]
```

**Diagram: Sigma Ecosystem Components**

The Sigma ecosystem is designed to support the complete lifecycle of security detection rules, from creation to testing to implementation in various SIEM systems.

Sources: [README.md:23-79]()

## Field Validation

Field names used in Sigma rules must be valid for the specified logsource. The Sigma testing framework validates field names against a comprehensive schema defined in `logsource.json`:

```mermaid
flowchart TD
    A["Rule Detection Field"] --> B{"Is field valid for logsource?"}
    B -->|Yes| C["Valid Sigma Rule"]
    B -->|No| D["Validation Error"]
    
    E["logsource.json Schema"] --> B
```

**Diagram: Field Validation Process**

For example, Windows process creation events have specific valid fields such as:
- CommandLine
- Image
- ParentImage
- ProcessId
- ProcessGuid
- ParentProcessId
- ParentCommandLine

Using invalid fields for a logsource would fail validation.

Sources: [tests/logsource.json:8-17](), [tests/test_logsource.py:228-258]()

---

# Page: Rule Structure and Format

# Rule Structure and Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/Problem_OSI_v01.png](images/Problem_OSI_v01.png)
- [images/Sigma_description_dark.png](images/Sigma_description_dark.png)
- [images/Sigma_description_light.png](images/Sigma_description_light.png)
- [images/Sigma_rule_example1.png](images/Sigma_rule_example1.png)
- [images/Sigma_rule_example2.png](images/Sigma_rule_example2.png)
- [images/Sigma_rule_example3.png](images/Sigma_rule_example3.png)
- [images/Sigma_rule_example4.png](images/Sigma_rule_example4.png)
- [images/Sigma_rule_example5.png](images/Sigma_rule_example5.png)
- [tests/logsource.json](tests/logsource.json)
- [tests/test_logsource.py](tests/test_logsource.py)

</details>



## Purpose and Scope

This document provides a detailed explanation of Sigma rule syntax, fields, and formatting requirements. It serves as a reference for creating, understanding, and validating Sigma rules. For information about contributing new rules to the repository, see [Contributing to Sigma](#5) and [Rule Creation Guidelines](#5.2).

Sigma rules are YAML-formatted files that describe detections for potentially malicious behavior in log data. The rules are designed to be vendor-agnostic, allowing them to be converted to various SIEM query languages.

## Basic Rule Structure

Sigma rules are written in YAML format and consist of several mandatory and optional sections. Below is a diagram showing the high-level structure of a Sigma rule:

```mermaid
graph TD
    subgraph "Sigma Rule Components"
        A["Metadata"] --> B["Logsource"]
        A --> C["Detection"]
        A --> D["Optional Sections"]
        C --> E["Selections"]
        C --> F["Condition"]
        D --> G["Fields"]
        D --> H["FalsePositives"]
        D --> I["Level"]
        D --> J["Tags"]
        D --> K["References"]
    end
```

Sources: README.md, tests/logsource.json, tests/test_logsource.py

A Sigma rule must contain at minimum:
- Metadata information (title, id, etc.)
- Logsource specification
- Detection logic

Each of these sections serves a specific purpose in defining what the rule is looking for and where it should be applied.

## Metadata Section

The metadata section contains information about the rule itself.

| Field | Required | Description |
|-------|----------|-------------|
| title | Yes | A short, descriptive name for the rule |
| id | Yes | Unique identifier, typically a UUID |
| status | No | Status of the rule (e.g., stable, experimental, test) |
| description | No | Detailed description of what the rule detects |
| author | No | Who created the rule |
| date | No | Creation date (format: YYYY/MM/DD) |
| modified | No | Last modification date |
| tags | No | Array of tags for categorization (e.g., attack techniques) |
| references | No | Array of URLs or other references |

Example metadata section:

```yaml
title: Suspicious Process Creation
id: 61ab5c6d-7b73-42b7-8bb3-2e3e0ea6ccd2
status: stable
description: Detects suspicious process creation that could indicate command execution
author: Security Analyst
date: 2023/01/15
modified: 2023/02/20
```

Sources: README.md

## Logsource Section

The logsource section defines where the rule should be applied. This is crucial for rule conversion as it determines which log sources are relevant for the detection.

```mermaid
graph TD
    subgraph "Logsource Definition"
        A["logsource"] --> B["product"]
        A --> C["category"]
        A --> D["service"]
        B --> B1["windows, linux, macos, etc."]
        C --> C1["process_creation, network_connection, etc."]
        D --> D1["sysmon, auditd, etc."]
    end
```

Sources: tests/logsource.json, tests/test_logsource.py

Valid logsource attributes:
- product: Operating system or platform generating the logs (e.g., windows, linux, aws)
- category: Type of activity (e.g., process_creation, network_connection)
- service: Specific service generating logs (e.g., sysmon, auditd)
- definition: Custom definition (rarely used)

Example logsource sections:

```yaml
# For Windows process creation events
logsource:
  product: windows
  category: process_creation

# For Linux auditd events
logsource:
  product: linux
  service: auditd
```

The product and category/service fields determine which field names are valid in the detection section. The logsource validation ensures that only appropriate fields are used for the specified log source.

Sources: tests/test_logsource.py:160-201, tests/logsource.json

## Detection Section

The detection section is the heart of a Sigma rule. It defines what to look for in the logs.

```mermaid
graph TD
    subgraph "Detection Section Structure"
        A["detection"] --> B["Selection Definitions"]
        A --> C["Condition"]
        B --> D["selection1"]
        B --> E["selection2"]
        B --> F["filter1"]
        C --> G["Logical Expression"]
        G --> H["selection1 and selection2 and not filter1"]
    end
```

Sources: tests/test_logsource.py, README.md

### Selections

Selections define criteria to match in log data. Each selection is a named group of field-value pairs.

Example selection:

```yaml
detection:
  selection1:
    CommandLine|contains: 
      - 'powershell.exe -enc'
      - 'cmd.exe /c'
    
  selection2:
    ParentImage|endswith: 'svchost.exe'
    
  filter1:
    User: 'NT AUTHORITY\SYSTEM'
    
  condition: (selection1 or selection2) and not filter1
```

### Field Modifiers

Field names can include modifiers using the pipe character `|`:

| Modifier | Description |
|----------|-------------|
| contains | Value is contained in field (substring) |
| startswith | Field starts with value |
| endswith | Field ends with value |
| all | All values must match (for lists) |
| base64 | Value is base64-encoded |
| re | Regular expression match |
| cidr | Value is an IP address in CIDR notation |

Example with modifiers:

```yaml
CommandLine|contains|all:
  - 'powershell'
  - '-enc'
```

### Condition

The condition field is a logical expression that defines how selections are combined:

- Logical operators: `and`, `or`, `not`
- Grouping with parentheses: `(selection1 or selection2) and not filter1`
- Special conditions:
  - `1 of them`: At least one selection matches
  - `all of them`: All selections match
  - `all of selection*`: All selections starting with "selection" match

Sources: README.md

## Additional Sections

Sigma rules can include several optional sections to provide more context and help with rule management.

### Fields Section

The `fields` section lists the fields that are particularly relevant for this detection and should be included in the resulting query:

```yaml
fields:
  - CommandLine
  - ParentImage
  - User
```

### FalsePositives Section

Lists scenarios that might trigger this rule but are not actual security issues:

```yaml
falsepositives:
  - Administrative tools that use encoded commands
  - Legitimate system operations
```

### Level Section

Indicates the severity level of detected activity:

```yaml
level: high  # Other values: medium, low, critical, informational
```

### Tags Section

Tags help categorize rules and typically follow frameworks like MITRE ATT&CK:

```yaml
tags:
  - attack.execution
  - attack.t1059.001
  - attack.defense_evasion
  - attack.t1027
```

Sources: README.md

## Field Name Validation

Sigma enforces that field names used in the detection section are valid for the specified logsource. This ensures rules are well-formed and can be properly converted to target SIEM queries.

```mermaid
graph TD
    subgraph "Field Validation Process"
        A["Logsource Definition"] --> B["Determine Valid Fields"]
        B --> C["Check Detection Fields"]
        C --> D{"Fields Valid?"}
        D -->|"Yes"| E["Valid Rule"]
        D -->|"No"| F["Validation Error"]
    end
```

Sources: tests/test_logsource.py:228-258, tests/logsource.json

Different log sources have different valid field names:

- Windows process_creation: CommandLine, Image, ParentImage, ProcessId, etc.
- Windows registry_event: TargetObject, EventType, Details, etc.
- Linux auditd: a0, a1, a2, exe, uid, gid, etc.
- Network events: src_ip, dst_ip, dst_port, protocol, etc.

The valid field names for each logsource combination are defined in the logsource.json file used by rule validation tools.

Sources: tests/logsource.json:8-200

## Complete Rule Example

Here's a complete example of a Sigma rule:

```yaml
title: Suspicious PowerShell Execution
id: 5620829f-c14d-4c5b-8b77-29456be0a8f6
status: stable
description: Detects suspicious PowerShell execution with encoded commands
author: John Doe
date: 2023/05/15
references:
  - https://attack.mitre.org/techniques/T1059/001/
tags:
  - attack.execution
  - attack.t1059.001
logsource:
  product: windows
  category: process_creation
detection:
  selection:
    Image|endswith: '\powershell.exe'
    CommandLine|contains: '-enc'
  filter:
    CommandLine|contains: 'NonSuspiciousScript.ps1'
  condition: selection and not filter
fields:
  - CommandLine
  - ParentImage
  - User
falsepositives:
  - Legitimate administrative scripts using encoding
level: medium
```

Sources: README.md

## Validation Rules and Best Practices

When creating Sigma rules, follow these best practices:

1. Use descriptive titles that clearly indicate what's being detected
2. Include a detailed description of the behavior detected
3. Specify the correct logsource for your detection
4. Use field modifiers appropriately to match the intended pattern
5. Include references to support your detection methodology
6. List potential false positives to help analysts
7. Set an appropriate severity level
8. Use proper tags to categorize your rule (especially MITRE ATT&CK references)
9. Only use field names valid for your specified logsource
10. Document your rule adequately with comments if needed for complex logic

Rule validation tools check for:
- Valid YAML syntax
- Required fields presence
- Valid logsource attributes
- Valid field names for the specified logsource
- Proper condition syntax

Sources: tests/test_logsource.py, README.md

## Rule Testing

Testing your Sigma rules is an important step before submission. You can:

1. Validate the rule syntax using Sigma tools
2. Test the rule against sample log data
3. Verify that the rule generates the expected SIEM queries

For more information on testing Sigma rules, refer to the [Rule Testing Framework](#2) section.

Sources: README.md

## Summary

Sigma rules follow a structured YAML format with specific sections:
- Metadata provides information about the rule itself
- Logsource defines where the rule applies
- Detection specifies what to look for in logs
- Additional sections provide context and management information

The structure ensures rules are standardized, shareable, and convertible to various SIEM platforms while remaining vendor-agnostic.

---

# Page: Rule Testing Framework

# Rule Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matchgrep.sh](.github/workflows/matchgrep.sh)
- [.github/workflows/sigma-test.yml](.github/workflows/sigma-test.yml)
- [deprecated/windows/proc_creation_win_lolbin_office.yml](deprecated/windows/proc_creation_win_lolbin_office.yml)
- [deprecated/windows/registry_set_disable_microsoft_office_security_features.yml](deprecated/windows/registry_set_disable_microsoft_office_security_features.yml)
- [deprecated/windows/registry_set_office_security.yml](deprecated/windows/registry_set_office_security.yml)
- [rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml](rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml)
- [rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml](rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing.yml](rules/windows/builtin/security/win_security_disable_event_auditing.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml](rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml)
- [rules/windows/file/file_event/file_event_win_office_startup_persistence.yml](rules/windows/file/file_event/file_event_win_office_startup_persistence.yml)
- [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml](rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml](rules/windows/registry/registry_set/registry_set_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml](rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml)
- [tests/check-baseline-local.sh](tests/check-baseline-local.sh)
- [tests/logsource.json](tests/logsource.json)
- [tests/sigma_cli_conf.yml](tests/sigma_cli_conf.yml)
- [tests/test_logsource.py](tests/test_logsource.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



The Sigma Rule Testing Framework provides a comprehensive system for validating, testing, and ensuring quality assurance of Sigma detection rules. This framework helps contributors and maintainers identify issues with rule syntax, logical errors, false positives, and other potential problems before they're integrated into the main repository.

For information about rule structure and format, see [Rule Structure and Format](#1.2). For details on specific test procedures, see [Test Rules and Validation](#2.1).

## Overview of the Testing Framework

The Sigma Rule Testing Framework consists of multiple components working together to validate rules through various checks. Tests are run automatically via GitHub Actions when rules are submitted through pull requests and can also be executed locally for rule development.

```mermaid
flowchart TD
    A["Rule Testing Framework"] --> B["Syntax Testing"]
    A --> C["LogSource Validation"]
    A --> D["Reference Management"]
    A --> E["False Positive Management"]
    A --> F["Duplicate Detection"]
    A --> G["Field Name Validation"]
    
    B --> B1["YAML Validation"]
    B --> B2["Rule Structure Checks"]
    B --> B3["File Name Conventions"]
    
    C --> C1["Product/Category Validation"]
    C --> C2["Service Validation"]
    
    D --> D1["Reference Format Checks"]
    
    E --> E1["False Positive Format"]
    E --> E2["Common FP Detection"]
    
    F --> F1["Duplicate Rule Detection"]
    
    G --> G1["Field Name Case Checks"]
    G --> G2["Valid Field Names"]
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/test_rules.py:25-33](), [tests/test_logsource.py:156-205]()

## Key Components

The testing framework consists of several key files and systems that work together to provide comprehensive rule validation.

### Core Testing Files

```mermaid
flowchart LR
    A["GitHub Actions<br>Workflow"] --> B["test_rules.py"]
    A --> C["test_logsource.py"]
    A --> D["sigma CLI checks"]
    
    B --> B1["Rule Syntax Checks"]
    B --> B2["Duplicate Detection"]
    B --> B3["File Name Validation"]
    
    C --> C1["Log Source Validation"]
    C --> C2["Field Name Validation"]
    
    D --> D1["Sigma Rule Validation"]
    
    E["logsource.json"] --> C
    F["sigma_cli_conf.yml"] --> D
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/sigma-test.yml:42-87](), [tests/test_rules.py](), [tests/test_logsource.py]()

### Testing System Architecture

The testing system uses a combination of Python unit tests, shell scripts, and external tools to validate rules against a defined schema and expected behavior.

```mermaid
flowchart TD
    A["Rule Submission<br>(PR or local test)"] --> B["Sigma Test Workflow"]
    
    B --> C["YAML Linting"]
    C --> D["LogSource Testing"]
    D --> E["Rule Testing"]
    
    E --> F["Pass/Fail Result"]
    
    G["sigma_cli_conf.yml"] --> E
    H["logsource.json"] --> D
    
    E --> I["Baseline Testing<br>(Optional)"]
    I --> J["False Positive Detection"]
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/sigma-test.yml:42-87](), [tests/check-baseline-local.sh]()

## Testing Process

### Rule Validation Tests

The testing framework runs a series of validation tests on every rule submitted to the repository:

1. **YAML Linting**: Ensures the rule follows proper YAML syntax
2. **LogSource Validation**: Validates that log sources and field names match expected schemas
3. **Rule Structure Testing**: Checks the structure of the rule against the Sigma specification
4. **False Positive Detection**: Identifies common patterns that may cause false positives
5. **Duplicate Detection**: Finds duplicated rule content to avoid overlapping coverage

#### Syntax Testing

Rules are validated for correct YAML syntax and adherence to the Sigma rule format requirements.

| Test Type | Description | Implemented By |
|-----------|-------------|----------------|
| YAML Validation | Ensures valid YAML structure | yamllint in GitHub Actions |
| File Name Conventions | Checks rule file names follow standardized naming conventions | test_file_names() |
| Rule Structure | Validates all required fields are present and correctly formatted | Various test functions |
| Trademark Violations | Checks for potential trademark issues | test_legal_trademark_violations() |

Sources: [tests/test_rules.py:91-108](), [tests/test_rules.py:546-737](), [.github/workflows/sigma-test.yml:43-47]()

#### LogSource and Field Validation

Rules are checked to ensure they reference valid log sources and field names according to the defined schema.

```mermaid
flowchart TD
    A["Rule"] --> B["test_logsource.py"]
    B --> C{"Valid LogSource?"}
    C -->|Yes| D{"Valid Field Names?"}
    C -->|No| E["Validation Error"]
    D -->|Yes| F["Pass Validation"]
    D -->|No| G["Field Name Error"]
    
    H["logsource.json"] --> B
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/test_logsource.py:160-258](), [tests/logsource.json]()

### Duplicate Detection

One important feature of the testing framework is its ability to detect rules with duplicated detection logic:

```python
# Example of duplicate detection logic
def compare_detections(detection1: dict, detection2: dict) -> bool:
    # Check if logsources are different
    if detection1["logsource"] != detection2["logsource"]:
        return False
    
    # Check condition clause
    if detection1["condition"] != detection2["condition"]:
        return False
    
    # Check named conditions and their values
    # ...
```

Sources: [tests/test_rules.py:218-273]()

### Field Name Validation

The framework validates that field names used in rules match the expected schema for the specified log source:

```mermaid
flowchart LR
    A["Rule Detection"] --> B["Extract Field Names"]
    B --> C["Lookup Valid Fields"]
    C --> D{"Field Valid?"}
    D -->|Yes| E["Pass Validation"]
    D -->|No| F["Field Error"]
    
    G["logsource.json"] --> C
    
    style C fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/test_logsource.py:228-258](), [tests/logsource.json]()

## CI/CD Integration

The Rule Testing Framework is integrated with GitHub Actions to automatically test rules when they are submitted in pull requests.

### GitHub Actions Workflow

```mermaid
flowchart TD
    A["Pull Request"] --> B["GitHub Actions Workflow"]
    
    B --> C["yamllint"]
    C --> D["test-sigma-logsource"]
    D --> E["test-sigma"]
    
    C -->|Fail| F["Build Failure"]
    D -->|Fail| F
    E -->|Fail| F
    
    E -->|Pass| G["Pull Request Ready for Review"]
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [.github/workflows/sigma-test.yml:42-87]()

The workflow follows these steps:

1. **yamllint**: Validates YAML syntax
2. **test-sigma-logsource**: Checks log source definitions
3. **test-sigma**: Runs the full suite of rule tests

### Execution Sequence

```mermaid
sequenceDiagram
    participant PR as "Pull Request"
    participant GH as "GitHub Actions"
    participant YL as "YAML Lint"
    participant LS as "LogSource Test"
    participant RT as "Rule Tests"
    
    PR->>GH: Submit PR
    GH->>YL: Run YAML validation
    YL-->>GH: Report results
    GH->>LS: Test log sources
    LS-->>GH: Report results
    GH->>RT: Run rule tests
    RT-->>GH: Report results
    GH-->>PR: Update PR status
```

Sources: [.github/workflows/sigma-test.yml:42-87]()

## Baseline Testing

The framework includes capabilities for testing rules against baseline data to identify false positives and ensure rules don't trigger on normal system activity.

### Baseline Testing Process

```mermaid
flowchart TD
    A["Rule Set"] --> B["check-baseline-local.sh"]
    B --> C["Download Baseline EVTXs"]
    C --> D["Run evtx-sigma-checker"]
    D --> E["Process Results"]
    E --> F["Report False Positives"]
    
    G["matchgrep.sh"] --> E
    H["known-FPs.csv"] --> E
    
    style B fill:#f5f5f5,stroke:#333,stroke-width:2px
```

Sources: [tests/check-baseline-local.sh:59-163](), [.github/workflows/matchgrep.sh]()

Baseline testing uses event log data from clean systems to verify that rules don't trigger false positives on normal activity. The script downloads baseline EVTX files for various Windows versions and runs the rules against them.

## Running Tests Locally

To run the tests locally during rule development:

1. **YAML Linting**:
   - Use a YAML linter to validate syntax

2. **Sigma CLI Validation**:
   - Run `sigma check --fail-on-error --fail-on-issues --validation-config tests/sigma_cli_conf.yml rules*`

3. **Rule Tests**:
   - Run `python tests/test_rules.py`

4. **LogSource Tests**:
   - Run `python tests/test_logsource.py`

5. **Baseline Testing**:
   - Run `./tests/check-baseline-local.sh [rules_directory]`

Sources: [.github/workflows/sigma-test.yml:76-87](), [tests/check-baseline-local.sh]()

## False Positive Management

The framework includes mechanisms to manage and track known false positives:

1. **Filtering Known False Positives**:
   - Known false positives can be documented in a CSV file
   - The `.github/workflows/matchgrep.sh` script filters these known issues

2. **Rule Level Assignment**:
   - Rules with potential false positives can be assigned a lower level (e.g., "low" or "medium")
   - Critical rules with no known false positives can be assigned "high" level

Sources: [.github/workflows/matchgrep.sh:20-28]()

## Rule Validation Requirements

To pass the testing framework, rules must meet the following requirements:

| Requirement | Description |
|-------------|-------------|
| Valid YAML | Rule must be valid YAML format |
| Correct Structure | Must contain required fields (title, id, status, etc.) |
| Valid LogSource | Must specify a valid log source |
| Valid Field Names | Must use correct field names for the specified log source |
| Unique Content | Must not duplicate detection logic of another rule |
| Proper File Name | Must follow naming convention for file names |
| Reference Format | References must be properly formatted |

Sources: [tests/test_rules.py](), [tests/test_logsource.py]()

## Conclusion

The Sigma Rule Testing Framework provides a comprehensive system for validating and testing detection rules. By automating these checks through GitHub Actions and providing tools for local testing, the framework ensures high-quality rules that minimize false positives while maintaining effective detection capabilities.

For details on specific test procedures and rule validation methods, see [Test Rules and Validation](#2.1).

---

# Page: Test Rules and Validation

# Test Rules and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/matchgrep.sh](.github/workflows/matchgrep.sh)
- [.github/workflows/sigma-test.yml](.github/workflows/sigma-test.yml)
- [.yamllint](.yamllint)
- [deprecated/windows/proc_creation_win_lolbin_office.yml](deprecated/windows/proc_creation_win_lolbin_office.yml)
- [deprecated/windows/registry_set_disable_microsoft_office_security_features.yml](deprecated/windows/registry_set_disable_microsoft_office_security_features.yml)
- [deprecated/windows/registry_set_office_security.yml](deprecated/windows/registry_set_office_security.yml)
- [rules-emerging-threats/2023/TA/Lazarus/README.md](rules-emerging-threats/2023/TA/Lazarus/README.md)
- [rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml](rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml)
- [rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml](rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing.yml](rules/windows/builtin/security/win_security_disable_event_auditing.yml)
- [rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml](rules/windows/builtin/security/win_security_disable_event_auditing_critical.yml)
- [rules/windows/file/file_event/file_event_win_adsi_cache_creation_by_uncommon_tool.yml](rules/windows/file/file_event/file_event_win_adsi_cache_creation_by_uncommon_tool.yml)
- [rules/windows/file/file_event/file_event_win_office_startup_persistence.yml](rules/windows/file/file_event/file_event_win_office_startup_persistence.yml)
- [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml](rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml](rules/windows/registry/registry_set/registry_set_desktop_background_change.yml)
- [rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml](rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml)
- [tests/check-baseline-local.sh](tests/check-baseline-local.sh)
- [tests/sigma_cli_conf.yml](tests/sigma_cli_conf.yml)
- [tests/test_rules.py](tests/test_rules.py)

</details>



This document describes the comprehensive testing and validation framework for Sigma rules. It explains how rules are tested, validated, and verified to ensure quality and reliability before being accepted into the repository.

## Purpose and Overview

The Sigma rule testing framework ensures that detection rules follow project standards, have correct syntax, avoid common pitfalls, and minimize false positives. This validation process is critical to maintaining a high-quality collection of detection rules that security teams can rely on.

For information about rule creation guidelines and best practices, see [Rule Creation Guidelines](#5.2).

## Rule Testing Architecture

The testing infrastructure in Sigma consists of multiple validation layers that work together to ensure rule quality.

```mermaid
flowchart TD
    A["Sigma Rules Repository"] --> B["Rule Testing Framework"]
    
    B --> C["Syntax Testing"]
    B --> D["Structure Testing"]
    B --> E["Content Validation"]
    B --> F["False Positive Testing"]
    
    C --> C1["YAML Validation"]
    C --> C2["Rule Format Checks"]
    
    D --> D1["Required Fields Check"]
    D --> D2["Field Value Validation"]
    D --> D3["LogSource Validation"]
    
    E --> E1["Duplicate Detection Logic"]
    E --> E2["Trademark Compliance"]
    E --> E3["File Naming Conventions"]
    E --> E4["Title Format Validation"]
    
    F --> F1["Baseline Event Testing"]
    F --> F2["Known FP Filtering"]
    
    G["CI/CD Pipeline"] --> |"Automates"| B
    H["Manual Testing"] --> |"Supplements"| B
```

Sources: [tests/test_rules.py](), [.github/workflows/sigma-test.yml]()

## Testing Components and Implementation

The Sigma testing framework performs various checks on rules to validate different aspects:

### 1. Syntax and Structure Validation

These tests verify that rules adhere to proper YAML format and follow the Sigma specification:

| Test Type | Description | Implementation |
|-----------|-------------|----------------|
| YAML Linting | Validates proper YAML syntax | `yamllint` via GitHub Action |
| Sigma CLI Validation | Checks rule structure against Sigma spec | `sigma check` command with validation config |
| TestRules Class | Custom Python tests for rule validation | `tests/test_rules.py` |

Sources: [.github/workflows/sigma-test.yml:42-48](), [.github/workflows/sigma-test.yml:76-83]()

### 2. Rule Content Tests

These tests examine the actual content of rules for quality and consistency issues:

```mermaid
flowchart LR
    A["test_rules.py"] --> B["TestRules Class"]
    
    B --> C["test_legal_trademark_violations()"]
    B --> D["test_duplicate_detections()"]
    B --> E["test_source_eventlog()"]
    B --> F["test_file_names()"]
    B --> G["test_title_in_first_line()"]
    B --> H["test_event_id_instead_of_process_creation()"]
    B --> I["test_sysmon_rule_without_eventid()"]
    B --> J["test_optional_license()"]
    
    C --> |"Checks"| K["Trademark Compliance"]
    D --> |"Checks"| L["Duplicate Detection Logic"]
    E --> |"Checks"| M["Eventlog Source Usage"]
    F --> |"Checks"| N["File Naming Standards"]
    G --> |"Checks"| O["Title Placement"]
    H --> |"Checks"| P["Process Creation Category Usage"]
    I --> |"Checks"| Q["Sysmon EventID Presence"]
    J --> |"Checks"| R["License Field Format"]
```

Sources: [tests/test_rules.py:26-485]()

### 3. False Positive Testing

A crucial aspect of rule validation involves testing against baseline data to identify potential false positives:

| Component | Description |
|-----------|-------------|
| Baseline Event Logs | Clean system logs from various Windows versions for testing |
| evtx-sigma-checker | Tool that evaluates rules against baseline logs |
| Known FP Filter | CSV-based filtering system for documented false positives |
| matchgrep.sh | Script that processes and reports rule matches |

Sources: [tests/check-baseline-local.sh](), [.github/workflows/matchgrep.sh]()

## CI/CD Integration

Sigma uses GitHub Actions to automatically test rules when changes are submitted:

| Job | Purpose | Implementation |
|-----|---------|----------------|
| yamllint | YAML syntax validation | GitHub Action step |
| test-sigma-logsource | Validates logsource configurations | Python test script |
| test-sigma | Complete rule syntax and structure testing | Sigma CLI + custom tests |

Sources: [.github/workflows/sigma-test.yml:42-87]()

## Local Rule Testing

Developers can run tests locally before submitting changes:

```bash
# Validate YAML syntax
yamllint rules/your_rule.yml

# Check rule structure and format
sigma check --fail-on-error --fail-on-issues --validation-config tests/sigma_cli_conf.yml rules/your_rule.yml

# Run complete test suite
python tests/test_rules.py
```

## False Positive Management

The testing framework includes mechanisms to identify and manage false positives:

1. Rules are tested against clean baseline logs from various Windows versions
2. Known false positives are documented in a CSV file
3. The `matchgrep.sh` script filters known false positives from results
4. Only unexpected matches are reported as potential issues

Sources: [tests/check-baseline-local.sh:90-178](), [.github/workflows/matchgrep.sh:20-41]()

## Rule Validation Workflow

The typical workflow for rule validation involves multiple testing stages:

```mermaid
sequenceDiagram
    participant Developer
    participant LocalTests
    participant GitHub
    participant CI

    Developer->>LocalTests: Run local rule tests
    LocalTests-->>Developer: Fix issues found locally
    Developer->>GitHub: Submit pull request
    GitHub->>CI: Trigger automated tests
    
    CI->>CI: Run YAML linting
    CI->>CI: Validate logsource
    CI->>CI: Perform rule tests
    CI->>CI: Check against baseline logs
    
    CI-->>GitHub: Report test results
    GitHub-->>Developer: Request fixes if needed
    Developer->>GitHub: Make corrections
    GitHub->>CI: Re-run tests
    CI-->>GitHub: Confirm all tests pass
    GitHub->>Developer: Rule accepted
```

Sources: [.github/workflows/sigma-test.yml]()

## Key Test Validations

The rule testing framework performs several critical validations:

1. **Trademark Compliance**: Ensures rules don't contain trademarked terms that could cause legal issues
2. **Duplicate Detection**: Identifies rules with identical detection logic to prevent redundancy
3. **File Naming**: Validates that rule filenames follow repository conventions
4. **Event Source**: Ensures proper categorization of Windows event sources
5. **Process Creation**: Verifies correct usage of process creation detection patterns

Sources: [tests/test_rules.py:92-398]()

## Example Failure Cases

Here are common rule validation failures and how to address them:

| Issue | Description | Resolution |
|-------|-------------|------------|
| Trademark Violation | Rule contains trademarked term | Remove trademark references |
| Duplicate Detection | Logic matches existing rule | Differentiate or combine with existing rule |
| File Naming Error | Filename doesn't follow pattern | Use `[a-z0-9_]{10,90}.yml` format with proper prefix |
| Missing EventID | Sysmon rule without EventID | Add appropriate EventID field |
| Process Creation | Using EventID instead of category | Use process_creation category instead |

Sources: [tests/test_rules.py:92-399]()

## Conclusion

The Sigma rule testing and validation framework ensures that all detection rules maintain high quality and reliability. By implementing automatic testing via CI/CD and providing tools for local validation, the framework helps contributors create effective rules while minimizing false positives and other common issues.

---

# Page: Reference Management

# Reference Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/latest_archiver_output.md](.github/latest_archiver_output.md)
- [deprecated/windows/sysmon_mimikatz_detection_lsass.yml](deprecated/windows/sysmon_mimikatz_detection_lsass.yml)
- [rules/cloud/azure/audit_logs/azure_app_role_added.yml](rules/cloud/azure/audit_logs/azure_app_role_added.yml)
- [rules/cloud/azure/signin_logs/azure_legacy_authentication_protocols.yml](rules/cloud/azure/signin_logs/azure_legacy_authentication_protocols.yml)
- [rules/linux/process_creation/proc_creation_lnx_susp_container_residence_discovery.yml](rules/linux/process_creation/proc_creation_lnx_susp_container_residence_discovery.yml)
- [rules/linux/process_creation/proc_creation_lnx_susp_dockerenv_recon.yml](rules/linux/process_creation/proc_creation_lnx_susp_dockerenv_recon.yml)
- [rules/linux/process_creation/proc_creation_lnx_susp_inod_listing.yml](rules/linux/process_creation/proc_creation_lnx_susp_inod_listing.yml)
- [rules/windows/builtin/security/account_management/win_security_overpass_the_hash.yml](rules/windows/builtin/security/account_management/win_security_overpass_the_hash.yml)
- [rules/windows/builtin/security/win_security_alert_active_directory_user_control.yml](rules/windows/builtin/security/win_security_alert_active_directory_user_control.yml)
- [rules/windows/builtin/security/win_security_alert_enable_weak_encryption.yml](rules/windows/builtin/security/win_security_alert_enable_weak_encryption.yml)
- [rules/windows/builtin/security/win_security_smb_file_creation_admin_shares.yml](rules/windows/builtin/security/win_security_smb_file_creation_admin_shares.yml)
- [rules/windows/file/file_change/file_change_win_2022_timestomping.yml](rules/windows/file/file_change/file_change_win_2022_timestomping.yml)
- [rules/windows/file/file_change/file_change_win_unusual_modification_by_dns_exe.yml](rules/windows/file/file_change/file_change_win_unusual_modification_by_dns_exe.yml)
- [rules/windows/file/file_delete/file_delete_win_delete_backup_file.yml](rules/windows/file/file_delete/file_delete_win_delete_backup_file.yml)
- [rules/windows/file/file_delete/file_delete_win_delete_event_log_files.yml](rules/windows/file/file_delete/file_delete_win_delete_event_log_files.yml)
- [rules/windows/file/file_delete/file_delete_win_sysinternals_sdelete_file_deletion.yml](rules/windows/file/file_delete/file_delete_win_sysinternals_sdelete_file_deletion.yml)
- [rules/windows/file/file_delete/file_delete_win_unusual_deletion_by_dns_exe.yml](rules/windows/file/file_delete/file_delete_win_unusual_deletion_by_dns_exe.yml)
- [rules/windows/process_creation/proc_creation_win_dns_susp_child_process.yml](rules/windows/process_creation/proc_creation_win_dns_susp_child_process.yml)
- [tests/rule-references.txt](tests/rule-references.txt)

</details>



## Purpose and Scope

This document describes the reference management system in the Sigma project. References in Sigma rules provide context, attribution, and evidence for detection logic. The reference management system ensures these links remain accessible over time through archiving and validation mechanisms.

For information about false positive management in rules, see [False Positive Management](#2.3).

## Understanding References in Sigma Rules

References in Sigma rules provide crucial context and attribution by linking to external resources that:

1. Document the techniques being detected
2. Provide evidence of real-world exploitation
3. Describe the malware or threat actor behavior being targeted
4. Credit original research or inspiration for the rule

References are specified in the YAML rule format under the `references` field as a list of URLs.

```yaml
references:
  - https://github.com/OTRF/detection-hackathon-apt29/issues/9
  - https://github.com/OTRF/ThreatHunter-Playbook/blob/2d4257f630f4c9770f78d0c1df059f891ffc3fec/docs/evals/apt29/detections/4.B.4_83D62033-105A-4A02-8B75-DAB52D8D51EC.md
```

Sources: [rules/windows/file/file_delete/file_delete_win_sysinternals_sdelete_file_deletion.yml:5-7]()

## Reference Structure and Management

### Diagram: Reference Flow in Sigma Ecosystem

```mermaid
flowchart TD
    A["Rule Author"] -->|"Adds references to"| B["Sigma Rule YAML"]
    B -->|"References stored in"| C["references field"]
    C -->|"Validated by"| D["Reference Testing Framework"]
    D -->|"Archives valid references"| E["Web Archive"]
    D -->|"Reports issues"| F["Reference Test Results"]
    G["CI/CD Pipeline"] -->|"Triggers"| D
    F -->|"Reviewed by"| A
    E -->|"Available for"| H["Rule Users"]
    B -->|"Published to"| I["Sigma Repository"]
    I -->|"Used by"| H
```

Sources: [tests/rule-references.txt](), [.github/latest_archiver_output.md]()

## Reference Archiving Process

To mitigate link rot and ensure references remain accessible even if the original sources become unavailable, Sigma implements an automated reference archiving process. This process captures snapshots of referenced URLs and stores them in web archives.

### Archiving Workflow

1. References are extracted from Sigma rule files
2. Each reference is checked against existing archives
3. New references are submitted for archiving
4. The archiving results are recorded and reported

The archiving process produces reports categorizing references as:
- Newly archived references
- Already archived references
- Failed archiving attempts

### Diagram: Reference Archiving System

```mermaid
sequenceDiagram
    participant RuleRepo as "Sigma Rules Repository"
    participant Archiver as "Reference Archiver"
    participant WebArchive as "Web Archive Service"
    participant Report as "Archiver Report"
    
    RuleRepo->>Archiver: Extract references from rules
    Archiver->>Archiver: Filter unarchived references
    Archiver->>WebArchive: Submit URLs for archiving
    WebArchive-->>Archiver: Return archive URLs
    Archiver->>Report: Log newly archived references
    Archiver->>Report: Log already archived references
    Archiver->>Report: Log failed archiving attempts
    Report->>RuleRepo: Update reference status
```

Sources: [.github/latest_archiver_output.md:3-10]()

## Archive Output Example

The reference archiver generates reports showing the outcome of archiving operations. Here's an example of what these reports look like:

```
# Reference Archiver Results

Last Execution: 2025-04-15 02:12:00

### Archiver Script Results

#### Newly Archived References
- https://web.archive.org/web/20220519091349/https://fatrodzianko.com/2020/02/15/dll-side-loading-appverif-exe/

#### Already Archived References
- https://twitter.com/DTCERT/status/1712785421845790799
- https://objective-see.org/blog/blog_0x1E.html
- https://learn.microsoft.com/en-us/virtualization/hyper-v-on-windows/quick-start/enable-hyper-v
[...]

#### Error While Archiving References
- https://www.hexacorn.com/blog/2020/02/02/settingsynchost-exe-as-a-lolbin
- https://www.loobins.io/binaries/pbpaste/
[...]
```

Sources: [.github/latest_archiver_output.md:1-42]()

## Reference Validation

The Sigma testing framework validates references to ensure they are properly formatted and accessible. References validation is important because:

1. It helps identify and correct broken links
2. It ensures detection rules have proper attribution
3. It maintains the quality and usability of the Sigma rule repository

### Validation Checks

References undergo the following validation checks:

| Check | Description | Error |
|-------|-------------|-------|
| Format | Verifies URL format is valid | Invalid URL format |
| Accessibility | Checks if URL is reachable | URL not accessible |
| Duplication | Identifies duplicate references | Duplicate reference |
| Archive Status | Confirms URL has been archived | URL not archived |

## Reference Types and Examples

Sigma rules contain references to various types of resources:

### Types of Common References

| Reference Type | Purpose | Example |
|----------------|---------|---------|
| Threat Research | Links to reports describing threats | `https://www.elastic.co/guide/en/security/current/unusual-file-modification-by-dns-exe.html` |
| GitHub Repositories | References to tools or implementations | `https://github.com/OTRF/ThreatHunter-Playbook/blob/...` |
| Microsoft Documentation | Official documentation for Windows components | `https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624` |
| Blog Posts | Detailed analysis by security researchers | `https://thedfirreport.com/2022/08/08/bumblebee-roasts-its-way-to-domain-admin/` |
| Social Media | Observations shared by security professionals | `https://twitter.com/Cyb3rWard0g/status/1381642789369286662` |

Sources: [tests/rule-references.txt:1-10](), [rules/windows/file/file_delete/file_delete_win_unusual_deletion_by_dns_exe.yml:8-9]()

## Best Practices for Reference Management

When adding references to Sigma rules, follow these guidelines to ensure they remain valuable and maintainable:

### 1. Reference Quality

- Prefer primary sources over secondary ones
- Include references that directly support the detection logic
- Use stable and authoritative sources when available

### 2. Reference Format

- Use the full URL including the protocol (https://)
- Avoid URL shorteners that may expire
- Specify exact URLs to relevant sections rather than general pages

### 3. Reference Diversity

- Include a mix of reference types when possible (e.g., technical documentation, threat research, implementation examples)
- Provide context that covers both the threat and the detection approach

### 4. Reference Maintenance

- Periodically check if references are still valid
- Update references when better information becomes available
- Replace broken links with archived versions when necessary

Sources: [tests/rule-references.txt]()

## Implementation in Sigma Rules

References are implemented in Sigma rule YAML files under the `references` field. Here's a structure showing where references fit in a typical Sigma rule:

```yaml
title: Detection Rule Name
id: unique-uuid-for-the-rule
status: test
description: Describes what the rule detects and why it's significant
references:
  - https://url-to-supporting-evidence-1
  - https://url-to-supporting-evidence-2
author: Author Name
date: YYYY-MM-DD
tags:
  - attack.tactic
  - attack.technique
logsource:
  # logsource configuration
detection:
  # detection logic
falsepositives:
  - List of known false positives
level: medium
```

Sources: [rules/windows/file/file_delete/file_delete_win_sysinternals_sdelete_file_deletion.yml](), [rules/cloud/azure/audit_logs/azure_app_role_added.yml]()

## Rule Reference Examples

Different types of Sigma rules use references appropriate to their detection logic. Here are some examples:

### Windows Event Log Rules

```yaml
references:
  - https://blog.harmj0y.net/activedirectory/the-most-dangerous-user-right-you-probably-have-never-heard-of/
```

Sources: [rules/windows/builtin/security/win_security_alert_active_directory_user_control.yml:5-6]()

### Network Detection Rules

```yaml
references:
  - https://www.elastic.co/guide/en/security/current/unusual-file-modification-by-dns-exe.html
```

Sources: [rules/windows/file/file_change/file_change_win_unusual_modification_by_dns_exe.yml:8-9]()

### Cloud Platform Rules

```yaml
references:
  - https://learn.microsoft.com/en-us/entra/architecture/security-operations-applications#service-principal-assigned-to-a-role
```

Sources: [rules/cloud/azure/audit_logs/azure_app_role_added.yml:5-6]()

## Technical Implementation

The reference management system consists of:

1. A central repository of references extracted from rules
2. An archiving mechanism that periodically captures snapshots
3. Testing components that validate references during CI/CD
4. Reporting tools that track archiving status

The central list of references is maintained at `tests/rule-references.txt`, which serves as the source of truth for all references used in Sigma rules.

Sources: [tests/rule-references.txt](), [.github/latest_archiver_output.md]()

## Integration with CI/CD Pipeline

Reference validation is integrated into the Sigma project's CI/CD pipeline to ensure new rules or modifications to existing rules maintain reference quality standards.

### Reference Testing Workflow

```mermaid
flowchart LR
    A["Pull Request"] -->|"Submits new/modified rule"| B["CI/CD Pipeline"]
    B -->|"Extracts references"| C["Reference Validator"]
    C -->|"Checks format"| D["Format Validation"]
    C -->|"Checks accessibility"| E["Accessibility Check"]
    C -->|"Checks archive status"| F["Archive Status Check"]
    D -->|"Results"| G["Validation Report"]
    E -->|"Results"| G
    F -->|"Results"| G
    G -->|"Pass/Fail"| H["PR Tests"]
    H -->|"If pass"| I["Manual Review"]
    H -->|"If fail"| J["Request Changes"]
```

Sources: [.github/latest_archiver_output.md]()

## Conclusion

Proper reference management is a critical aspect of maintaining high-quality detection rules in the Sigma project. References provide valuable context and attribution for detection logic, while the archiving process ensures these resources remain accessible over time. By following the guidelines outlined in this document, rule contributors can help maintain the integrity and usefulness of the Sigma rule repository.

---

# Page: False Positive Management

# False Positive Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/known-FPs.csv](.github/workflows/known-FPs.csv)
- [rules-emerging-threats/2017/Malware/CosmicDuke/win_security_mal_cosmik_duke_persistence.yml](rules-emerging-threats/2017/Malware/CosmicDuke/win_security_mal_cosmik_duke_persistence.yml)
- [rules-threat-hunting/windows/process_creation/proc_creation_win_schtasks_creation_from_susp_parent.yml](rules-threat-hunting/windows/process_creation/proc_creation_win_schtasks_creation_from_susp_parent.yml)
- [rules/windows/file/file_event/file_event_win_susp_executable_creation.yml](rules/windows/file/file_event/file_event_win_susp_executable_creation.yml)
- [rules/windows/process_creation/proc_creation_win_format_uncommon_filesystem_load.yml](rules/windows/process_creation/proc_creation_win_format_uncommon_filesystem_load.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_evil_winrm.yml](rules/windows/process_creation/proc_creation_win_hktl_evil_winrm.yml)
- [rules/windows/process_creation/proc_creation_win_reg_disable_sec_services.yml](rules/windows/process_creation/proc_creation_win_reg_disable_sec_services.yml)
- [rules/windows/process_creation/proc_creation_win_schtasks_creation_temp_folder.yml](rules/windows/process_creation/proc_creation_win_schtasks_creation_temp_folder.yml)
- [rules/windows/process_creation/proc_creation_win_schtasks_delete.yml](rules/windows/process_creation/proc_creation_win_schtasks_delete.yml)
- [rules/windows/process_creation/proc_creation_win_schtasks_disable.yml](rules/windows/process_creation/proc_creation_win_schtasks_disable.yml)
- [rules/windows/process_creation/proc_creation_win_susp_service_tamper.yml](rules/windows/process_creation/proc_creation_win_susp_service_tamper.yml)
- [rules/windows/process_creation/proc_creation_win_vscode_tunnel_renamed_execution.yml](rules/windows/process_creation/proc_creation_win_vscode_tunnel_renamed_execution.yml)
- [rules/windows/registry/registry_set/registry_set_lsass_usermode_dumping.yml](rules/windows/registry/registry_set/registry_set_lsass_usermode_dumping.yml)

</details>



This document provides a comprehensive guide to managing false positives in Sigma detection rules. False positive management is a critical component of the Sigma rule testing framework that helps ensure high-quality detection rules with minimal noise. For information about general rule testing and validation, see [Test Rules and Validation](#2.1).

## Introduction to False Positive Management

False positives (FPs) are alerts generated by security detection rules that flag legitimate activity as malicious. In production environments, excessive false positives can lead to alert fatigue, wasted analyst time, and potentially missed genuine threats.

Sigma provides several mechanisms to handle false positives:

1. Rule-specific false positive filters within YAML rule definitions
2. Global known false positive database
3. Documentation of common false positive scenarios

```mermaid
flowchart TD
    A["Sigma Rule"] --> B["Detection Logic"]
    B --> C{"Match Found?"}
    C -->|"Yes"| D{"Check FP Filters"}
    C -->|"No"| E["No Alert"]
    D -->|"Is FP"| E
    D -->|"Not FP"| F["Generate Alert"]
    
    G["Known-FPs Database"] --> D
    H["Rule-specific FP Filters"] --> D
```

Sources: [.github/workflows/known-FPs.csv:1-62]()

## Known False Positives Database

The Sigma project maintains a centralized database of known false positives in `.github/workflows/known-FPs.csv`. This file associates rule IDs with specific match patterns that should be excluded from alerting.

### Database Structure

The known false positives database follows a simple CSV structure with three columns:

| Column | Description |
|--------|-------------|
| RuleId | The UUID of the Sigma rule |
| RuleName | The title of the Sigma rule |
| MatchString | Regular expression pattern that identifies a false positive match |

### Example Entries

```
RuleId;RuleName;MatchString
8e5e38e4-5350-4c0b-895a-e872ce0dd54f;Msiexec Initiated Connection;.*
db809f10-56ce-4420-8c86-d6a7d793c79c;Raw Disk Access Using Illegitimate Tools;python-3
96f697b0-b499-4e5d-9908-a67bec11cdb6;Removal of Potential COM Hijacking Registry Keys;sharepointclient
```

The MatchString column uses regular expressions to define patterns that should be excluded. For example:
- `.*` will match everything (effectively disabling the rule)
- `python-3` will only exclude matches containing this specific string
- More complex patterns can target specific legitimate tools or environments

Sources: [.github/workflows/known-FPs.csv:1-5]()

## Rule-Specific False Positive Handling

Within each Sigma rule YAML file, authors can implement false positive handling mechanisms at the rule level.

### Filter Conditions

The most common approach is to use filtering conditions in the detection section:

```mermaid
flowchart TD
    A["Detection Logic"] --> B["selection: Suspicious behavior pattern"]
    A --> C["filter_main: Known legitimate patterns"]
    B --> D{"Condition: selection AND NOT filter_main"}
    D -->|"True"| E["Alert generated"]
    D -->|"False"| F["No alert (FP filtered)"]
```

Sources: [rules/windows/process_creation/proc_creation_win_format_uncommon_filesystem_load.yml:18-28]()

### Filter Structure Examples

Rule authors typically structure their filters in one of these patterns:

1. **Main filter approach**:
   ```yaml
   detection:
     selection: [suspicious patterns]
     filter_main: [known legitimate patterns]
     condition: selection and not filter_main
   ```

2. **Multiple categorized filters**:
   ```yaml
   detection:
     selection: [suspicious patterns]
     filter_legitimate_software: [known software patterns]
     filter_admin_activities: [known admin activities]
     condition: selection and not 1 of filter_*
   ```

In example from a real rule, we can see filtering of known filesystem types:

```yaml
detection:
    selection:
        Image|endswith: '\format.com'
        CommandLine|contains: '/fs:'
    filter_main_known_fs:
        CommandLine|contains:
            - '/fs:exFAT'
            - '/fs:FAT'
            - '/fs:NTFS'
            - '/fs:ReFS'
            - '/fs:UDF'
    condition: selection and not 1 of filter_main_*
```

Sources: [rules/windows/process_creation/proc_creation_win_format_uncommon_filesystem_load.yml:18-28]()

### Documenting False Positives

Each rule should include a `falsepositives` section that documents known legitimate scenarios that might trigger the rule. This helps analysts understand potential FP sources and can guide future filter development.

Example documentation from a rule:
```yaml
falsepositives:
    - Administrators or tools shutting down the services due to upgrade or removal purposes. If you experience some false positive, please consider adding filters to the parent process launching this command and not removing the entry
```

Sources: [rules/windows/process_creation/proc_creation_win_susp_service_tamper.yml:286-287]()

## FP Management Workflow

The following diagram illustrates the workflow for identifying, documenting, and managing false positives in Sigma rules:

```mermaid
flowchart TD
    A["Rule Generates Alert"] --> B{"Is it a True Positive?"}
    B -->|"Yes"| C["Investigate Threat"]
    B -->|"No"| D["Document False Positive"]
    D --> E{"Is it a common pattern?"}
    E -->|"Yes"| F["Add to Known-FPs Database"]
    E -->|"No"| G["Add Rule-Specific Filter"]
    F --> H["Update .github/workflows/known-FPs.csv"]
    G --> I["Modify Rule YAML File"]
    I --> J["Test Updated Rule"]
    H --> J
    J --> K["Submit PR with Changes"]
```

Sources: [.github/workflows/known-FPs.csv:1-62](), [rules/windows/process_creation/proc_creation_win_susp_service_tamper.yml:286-287]()

## Common False Positive Scenarios

Based on the Sigma repository, several common scenarios frequently generate false positives:

### 1. Legitimate Administrative Tools

Many security tools and administrative utilities can trigger alerts designed to detect malicious activity. Examples include:
- TeamViewer and other remote access tools
- Backup software accessing disk sectors directly
- Windows management utilities like `schtasks.exe` and `sc.exe`

Sources: [.github/workflows/known-FPs.csv:16-19](), [.github/workflows/known-FPs.csv:45-46]()

### 2. Software Installation and Updates

Software installation processes often perform actions that resemble malicious behavior:
- Creating scheduled tasks in temporary locations
- Modifying system services
- Writing to sensitive registry locations

Sources: [rules-threat-hunting/windows/process_creation/proc_creation_win_schtasks_creation_from_susp_parent.yml:30-33]()

### 3. Development Environments

Development tools and environments can trigger alerts due to their need to access system resources:
- Python and other interpreters making network connections
- Visual Studio Code tunnels for remote development
- Compiler and build processes accessing system files

Sources: [.github/workflows/known-FPs.csv:19](), [rules/windows/process_creation/proc_creation_win_vscode_tunnel_renamed_execution.yml:39-46]()

## Best Practices for Managing False Positives

### When Creating Rules

1. **Document known false positives**
   - Always fill in the `falsepositives` section with possible legitimate scenarios
   - Be specific about expected FP sources

2. **Use precise detection logic**
   - Target specific malicious behaviors rather than broad patterns
   - Combine multiple indicators to reduce FP rates

3. **Implement effective filters**
   - Filter out known legitimate tools and scenarios
   - Use the most specific filtering possible to avoid missing true positives

### When Encountering False Positives

1. **Determine if it's a common pattern**
   - If many environments would trigger the same FP, add it to the Known-FPs database
   - If it's environment-specific, consider a rule modification instead

2. **Balance detection and noise**
   - Consider the impact of filtering on true positive detection
   - For high-severity detections, it may be better to accept some FPs rather than risk missing attacks

3. **Test thoroughly**
   - Ensure that FP filters don't inadvertently exclude true positive scenarios
   - Validate against known-good and known-bad samples

Sources: [rules/windows/process_creation/proc_creation_win_susp_service_tamper.yml:286-287]()

## Technical Implementation

### Adding Entries to Known-FPs Database

To add a new entry to the centralized false positive database:

1. Identify the rule ID and name from the YAML file
2. Determine the specific match pattern that causes the false positive
3. Add a new line to `.github/workflows/known-FPs.csv` with the format: `RuleId;RuleName;MatchString`
4. Ensure the MatchString is a valid regular expression that precisely targets only legitimate matches

### Implementing Rule-Specific Filters

To add filters to an existing rule:

1. Identify the specific legitimate pattern that causes false positives
2. Add a filter section to the detection block with a descriptive name (e.g., `filter_legitimate_software`)
3. Define the filter criteria that precisely identifies legitimate activity
4. Update the condition to exclude the filter: `selection and not filter_legitimate_software`
5. If adding multiple filters, consider using the pattern: `selection and not 1 of filter_*`

Sources: [rules/windows/process_creation/proc_creation_win_format_uncommon_filesystem_load.yml:18-28]()

## Conclusion

Effective false positive management is critical to maintaining high-quality Sigma detection rules. By leveraging both rule-specific filters and the centralized known false positives database, Sigma provides a flexible framework to balance detection efficacy with operational practicality.

When developing or modifying rules, always consider potential false positive scenarios and implement appropriate filtering mechanisms. When encountering false positives in production, contribute back to the Sigma project by documenting these cases and providing appropriate filters to benefit the entire community.

---

# Page: Windows Detection Rules

# Windows Detection Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deprecated/windows/image_load_side_load_svchost_dlls.yml](deprecated/windows/image_load_side_load_svchost_dlls.yml)
- [rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml](rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml)
- [rules/windows/image_load/image_load_side_load_from_non_system_location.yml](rules/windows/image_load/image_load_side_load_from_non_system_location.yml)
- [rules/windows/image_load/image_load_side_load_non_existent_dlls.yml](rules/windows/image_load/image_load_side_load_non_existent_dlls.yml)
- [rules/windows/image_load/image_load_susp_dll_load_system_process.yml](rules/windows/image_load/image_load_susp_dll_load_system_process.yml)
- [rules/windows/image_load/image_load_uac_bypass_iscsicpl.yml](rules/windows/image_load/image_load_uac_bypass_iscsicpl.yml)
- [rules/windows/image_load/image_load_wsman_provider_image_load.yml](rules/windows/image_load/image_load_wsman_provider_image_load.yml)
- [rules/windows/process_creation/proc_creation_win_psr_capture_screenshots.yml](rules/windows/process_creation/proc_creation_win_psr_capture_screenshots.yml)
- [rules/windows/process_creation/proc_creation_win_sdbinst_susp_extension.yml](rules/windows/process_creation/proc_creation_win_sdbinst_susp_extension.yml)
- [rules/windows/registry/registry_set/registry_set_deviceguard_hypervisorenforcedcodeintegrity_disabled.yml](rules/windows/registry/registry_set/registry_set_deviceguard_hypervisorenforcedcodeintegrity_disabled.yml)
- [rules/windows/registry/registry_set/registry_set_persistence_app_cpmpat_layer_registerapprestart.yml](rules/windows/registry/registry_set/registry_set_persistence_app_cpmpat_layer_registerapprestart.yml)
- [rules/windows/registry/registry_set/registry_set_treatas_persistence.yml](rules/windows/registry/registry_set/registry_set_treatas_persistence.yml)

</details>



## Purpose and Scope

This page documents the Windows Detection Rules within the Sigma project, explaining their structure, detection techniques, and implementation patterns. These rules are designed to detect suspicious or malicious activities on Windows systems by analyzing various Windows event logs and telemetry. For general information about Sigma rule syntax and formatting, see [Key Concepts and Terminology](#1.1) and [Rule Structure and Format](#1.2).

## Windows Detection Overview

Windows Detection Rules represent one of the largest collections within the Sigma project, covering a wide range of monitoring capabilities across Windows operating systems. These rules target various data sources within Windows to identify potentially malicious activities.

```mermaid
flowchart TD
    A["Windows Detection Rules"] --> B["Event Sources"]
    A --> C["Detection Techniques"]
    A --> D["MITRE ATT&CK Coverage"]

    B --> B1["Process Creation"]
    B --> B2["Image Loading"]
    B --> B3["File Events"]
    B --> B4["Registry Events"]
    B --> B5["Network Connections"]
    B --> B6["Windows Security Logs"]
    B --> B7["Sysmon Events"]
    B --> B8["PowerShell Logs"]

    C --> C1["DLL Sideloading Detection"]
    C --> C2["UAC Bypass Detection"]
    C --> C3["Persistence Detection"]
    C --> C4["Defense Evasion Detection"]
    C --> C5["Credential Access Detection"]
    C --> C6["Privilege Escalation Detection"]
    C --> C7["Lateral Movement Detection"]

    D --> D1["Initial Access"]
    D --> D2["Execution"]
    D --> D3["Persistence"]
    D --> D4["Privilege Escalation"]
    D --> D5["Defense Evasion"]
    D --> D6["Credential Access"]
    D --> D7["Lateral Movement"]
```

Sources: rules/windows/image_load/image_load_side_load_from_non_system_location.yml, rules/windows/image_load/image_load_wsman_provider_image_load.yml, rules/windows/registry/registry_set/registry_set_treatas_persistence.yml

## Log Sources and Event Categories

Windows Detection Rules leverage various log sources and event categories to detect suspicious activities. The primary log sources include:

| Log Source Category | Description | Common Use Cases |
|--------------------|-------------|------------------|
| process_creation | Events generated when a process is created | Detecting suspicious process execution, command line parameters |
| image_load | Events generated when a module/DLL is loaded by a process | Detecting DLL sideloading, suspicious module loading |
| file_event | Events generated by file system operations | Detecting file creation/modification in sensitive locations |
| registry_set | Events generated when registry values are set/modified | Detecting persistence via registry modifications |
| registry_add | Events generated when registry keys are added | Detecting new autorun entries, COM hijacking |
| network_connection | Events related to network connection attempts | Detecting suspicious outbound connections |
| pipe_created | Events related to named pipe creation | Detecting common C2 channels and lateral movement |
| wmi_event | Events related to WMI operations | Detecting WMI persistence and lateral movement |

Sources: rules/windows/image_load/image_load_side_load_from_non_system_location.yml, rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml, rules/windows/registry/registry_set/registry_set_treatas_persistence.yml

## Detection Techniques

### Process Monitoring

Process monitoring rules focus on identifying suspicious process creation events. These rules analyze process names, command-line arguments, parent-child relationships, and process paths to identify potentially malicious activity.

```mermaid
flowchart TD
    A["Process Monitoring"] --> B["Command Line Analysis"]
    A --> C["Process Hierarchy"]
    A --> D["Process Path Analysis"]
    A --> E["Process Metadata"]

    B --> B1["Suspicious Parameters"]
    B --> B2["Encoded Commands"]
    B --> B3["Obfuscation Patterns"]

    C --> C1["Parent-Child Relationships"]
    C --> C2["Process Ancestry"]

    D --> D1["Non-Standard Paths"]
    D --> D2["Temp Directories"]
    D --> D3["User Directory Execution"]

    E --> E1["Digital Signatures"]
    E --> E2["File Metadata"]
```

Sources: rules/windows/process_creation/proc_creation_win_psr_capture_screenshots.yml, rules/windows/process_creation/proc_creation_win_sdbinst_susp_extension.yml

### DLL Sideloading Detection

DLL sideloading is a common technique used by attackers to execute malicious code by exploiting the DLL search order in Windows. Sigma rules detect this technique by monitoring image load events and identifying suspicious DLL loading patterns.

```mermaid
flowchart TD
    A["DLL Sideloading Detection"] --> B["System DLLs from Non-System Locations"]
    A --> C["Non-Existent System DLLs"]
    A --> D["DLL Search Order Hijacking"]
    A --> E["UAC Bypass via DLL Sideloading"]

    B --> B1["ImageLoaded Path Analysis"]
    B --> B2["System DLL Names"]

    C --> C1["TSMSISrv.dll"]
    C --> C2["TSVIPSrv.dll"]
    C --> C3["wbemcomn.dll"]
    C --> C4["WLBSCTRL.dll"]
    C --> C5["wow64log.dll"]
    C --> C6["WptsExtensions.dll"]

    D --> D1["Service DLLs"]
    D --> D2["Application DLLs"]

    E --> E1["iscsicpl UAC Bypass"]
    E --> E2["Other UAC Bypass Techniques"]
```

Sources: rules/windows/image_load/image_load_side_load_from_non_system_location.yml, rules/windows/image_load/image_load_side_load_non_existent_dlls.yml, rules/windows/image_load/image_load_uac_bypass_iscsicpl.yml, rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml

### Registry Monitoring

Registry monitoring detects changes to the Windows registry that may indicate persistence, privilege escalation, or defense evasion attempts. These rules focus on common registry locations used by attackers.

```mermaid
flowchart TD
    A["Registry Monitoring"] --> B["Autorun Keys"]
    A --> C["COM Hijacking"]
    A --> D["Security Feature Modifications"]
    A --> E["Credential Storage"]

    B --> B1["Run Keys"]
    B --> B2["Startup Folder"]
    B --> B3["Service Modifications"]

    C --> C1["TreatAs COM Hijacking"]
    C --> C2["CLSID Hijacking"]
    C --> C3["InprocServer32 Modifications"]

    D --> D1["Hypervisor Enforced Code Integrity"]
    D --> D2["AppCompat Compatibility Layers"]
    D --> D3["UAC Settings"]

    E --> E1["Credential Storage Locations"]
    E --> E2["Authentication Packages"]
```

Sources: rules/windows/registry/registry_set/registry_set_treatas_persistence.yml, rules/windows/registry/registry_set/registry_set_deviceguard_hypervisorenforcedcodeintegrity_disabled.yml, rules/windows/registry/registry_set/registry_set_persistence_app_cpmpat_layer_registerapprestart.yml

### File Event Monitoring

File event monitoring detects the creation, modification, or deletion of files that may indicate malicious activity. This includes the creation of files in sensitive locations or with suspicious names/extensions.

```mermaid
flowchart TD
    A["File Event Monitoring"] --> B["Creation of Non-Existent DLLs"]
    A --> C["Suspicious File Locations"]
    A --> D["File Type Analysis"]
    A --> E["Sensitive File Access"]

    B --> B1["System32 Directory"]
    B --> B2["SysWOW64 Directory"]

    C --> C1["Temp Directories"]
    C --> C2["User Directories"]
    C --> C3["Public Directories"]

    D --> D1["Executable Files"]
    D --> D2["Script Files"]
    D --> D3["Configuration Files"]

    E --> E1["System Files"]
    E --> E2["Security Database Files"]
```

Sources: rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml, rules/windows/image_load/image_load_susp_dll_load_system_process.yml

## Rule Implementation Examples

### DLL Sideloading Detection Rule

This example shows how Sigma detects DLL sideloading attempts, where system DLLs are loaded from non-system locations:

```yaml
# Detection of DLL sideloading from non-system locations
detection:
    selection:
        ImageLoaded|endswith: # List of system DLLs that could be sideloaded
            - '\aclui.dll'
            - '\activeds.dll'
            # ... many more DLLs ...
    filter_main_generic:
        ImageLoaded|contains: # Legitimate system locations
            - 'C:\Windows\System32\'
            - 'C:\Windows\SysWOW64\'
            # ... other system locations ...
    condition: selection and not 1 of filter_main_*
```

This rule checks for system DLLs being loaded from locations other than the standard system directories, which could indicate a DLL sideloading attack.

Sources: rules/windows/image_load/image_load_side_load_from_non_system_location.yml

### Non-Existent System DLLs Detection

The following example detects the creation or loading of system DLLs that are not normally present in system directories:

```yaml
# Detection of non-existent system DLLs
selection:
    ImageLoaded|endswith:
        - ':\Windows\System32\TSMSISrv.dll'
        - ':\Windows\System32\TSVIPSrv.dll'
        - ':\Windows\System32\wbem\wbemcomn.dll'
        - ':\Windows\System32\WLBSCTRL.dll'
        - ':\Windows\System32\wow64log.dll'
        - ':\Windows\System32\WptsExtensions.dll'
```

These DLLs are not normally present in system directories but are searched for by legitimate processes, making them prime targets for DLL sideloading attacks.

Sources: rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml, rules/windows/image_load/image_load_side_load_non_existent_dlls.yml

### Registry Persistence Detection

This example shows how Sigma detects registry modifications used for persistence:

```yaml
# Detection of COM hijacking via TreatAs
detection:
    selection:
        TargetObject|endswith: 'TreatAs\(Default)'
    filter_office:
        Image|startswith: 'C:\Program Files\Common Files\Microsoft Shared\ClickToRun\'
        Image|endswith: '\OfficeClickToRun.exe'
    # ... additional filters ...
    condition: selection and not 1 of filter_*
```

This rule detects COM hijacking via the TreatAs registry key, which can be used to establish persistence.

Sources: rules/windows/registry/registry_set/registry_set_treatas_persistence.yml

## MITRE ATT&CK Coverage

Windows Detection Rules provide comprehensive coverage across the MITRE ATT&CK framework, focusing on techniques commonly used in Windows environments:

| Tactic | Techniques Covered | Example Rules |
|--------|-------------------|---------------|
| Initial Access | Web Shell Detection, Suspicious Office Documents | Multiple rules |
| Execution | PowerShell Execution, Command Line Execution, Process Creation | Process creation rules |
| Persistence | Registry ASEP Modification, COM Hijacking, Scheduled Tasks | Registry_set rules |
| Privilege Escalation | UAC Bypass, DLL Sideloading, Service Installation | Image_load UAC bypass rules |
| Defense Evasion | AMSI Bypass, Defender Exclusion, DLL Side-loading | DLL sideloading rules |
| Credential Access | LSASS Access, Credential Dumping | Memory access rules |
| Lateral Movement | WMI Usage, Remote PowerShell, PsExec | WSMAN provider rules |
| Collection | Screen Capture, Clipboard Capture | PSR capture rules |

Sources: rules/windows/image_load/image_load_wsman_provider_image_load.yml, rules/windows/process_creation/proc_creation_win_psr_capture_screenshots.yml

## Rule Management and False Positives

Managing false positives is a critical aspect of Windows Detection Rules. Most rules include filters to exclude known legitimate behaviors:

```yaml
# Example of false positive filters
filter_main_generic:
    ImageLoaded|contains:
        - 'C:\Windows\System32\'
        - 'C:\Windows\SysWOW64\'
        # ... other legitimate locations ...

filter_main_dot_net:
    ImageLoaded|startswith: 'C:\Windows\Microsoft.NET\'
    
filter_optional_office_appvpolicy:
    Image: 'C:\Program Files\Common Files\microsoft shared\ClickToRun\OfficeClickToRun.exe'
    ImageLoaded: 'C:\Program Files\Common Files\microsoft shared\ClickToRun\AppVPolicy.dll'
```

These filters help reduce noise from legitimate activities while maintaining detection efficacy for real threats.

Sources: rules/windows/image_load/image_load_side_load_from_non_system_location.yml, rules/windows/registry/registry_set/registry_set_treatas_persistence.yml

## Conclusion

Windows Detection Rules form a critical component of the Sigma project, providing comprehensive detection capabilities for Windows-based threats. By leveraging various Windows event sources and focusing on commonly abused techniques, these rules help security teams identify potential threats in their Windows environments.

For more specific Windows detection techniques, see the related pages:
- [Process Monitoring](#3.1)
- [Registry Monitoring](#3.2)
- [DLL and Driver Monitoring](#3.3)
- [PowerShell Threat Detection](#3.4)

---

# Page: Process Monitoring

# Process Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/windows/builtin/security/win_security_service_installation_by_unusal_client.yml](rules/windows/builtin/security/win_security_service_installation_by_unusal_client.yml)
- [rules/windows/builtin/security/win_security_susp_computer_name.yml](rules/windows/builtin/security/win_security_susp_computer_name.yml)
- [rules/windows/image_load/image_load_wsman_provider_image_load.yml](rules/windows/image_load/image_load_wsman_provider_image_load.yml)
- [rules/windows/powershell/powershell_script/posh_ps_ntfs_ads_access.yml](rules/windows/powershell/powershell_script/posh_ps_ntfs_ads_access.yml)
- [rules/windows/powershell/powershell_script/posh_ps_potential_invoke_mimikatz.yml](rules/windows/powershell/powershell_script/posh_ps_potential_invoke_mimikatz.yml)
- [rules/windows/powershell/powershell_script/posh_ps_win_defender_exclusions_added.yml](rules/windows/powershell/powershell_script/posh_ps_win_defender_exclusions_added.yml)
- [rules/windows/powershell/powershell_script/posh_ps_windows_firewall_profile_disabled.yml](rules/windows/powershell/powershell_script/posh_ps_windows_firewall_profile_disabled.yml)
- [rules/windows/process_creation/proc_creation_win_iis_connection_strings_decryption.yml](rules/windows/process_creation/proc_creation_win_iis_connection_strings_decryption.yml)
- [rules/windows/process_creation/proc_creation_win_msiexec_embedding.yml](rules/windows/process_creation/proc_creation_win_msiexec_embedding.yml)
- [rules/windows/process_creation/proc_creation_win_uac_bypass_hijacking_firwall_snap_in.yml](rules/windows/process_creation/proc_creation_win_uac_bypass_hijacking_firwall_snap_in.yml)
- [rules/windows/registry/registry_set/registry_set_renamed_sysinternals_eula_accepted.yml](rules/windows/registry/registry_set/registry_set_renamed_sysinternals_eula_accepted.yml)

</details>



## Purpose and Scope

Process monitoring is a critical Windows detection technique used in Sigma rules to identify suspicious or malicious activity based on process creation, process access, and parent-child relationships. This page describes the core concepts of process monitoring in Sigma, common detection patterns, and how to effectively implement process monitoring rules for threat detection.

For information about registry-based detection techniques, see [Registry Monitoring](#3.2). For information about DLL/driver related detections, see [DLL and Driver Monitoring](#3.3).

## Core Concepts of Process Monitoring

Process monitoring in Sigma rules focuses on three primary detection areas:

1. **Process Creation** - Detects suspicious processes that are spawned
2. **Process Access** - Monitors when one process accesses memory or handles of another process
3. **Parent-Child Relationships** - Identifies unusual process parentage that may indicate malicious activity

The following diagram illustrates the core process monitoring components:

```mermaid
flowchart TD
    PM["Process Monitoring"] --> PC["Process Creation"]
    PM --> PA["Process Access"]
    PM --> PCR["Parent-Child Relationships"]
    
    PC --> PCE["Event ID 4688 (Security)\nSysmon Event ID 1"]
    PA --> PAE["Sysmon Event ID 10"]
    PCR --> PCRE["Parent Process ID\nCommandLine"]
    
    PC --> PCF["Key Fields:\n- Image\n- CommandLine\n- User\n- IntegrityLevel"]
    PCR --> PCRF["Key Fields:\n- ParentImage\n- ParentCommandLine\n- ParentProcessId"]
    PA --> PAF["Key Fields:\n- SourceImage\n- TargetImage\n- GrantedAccess"]
```

Sources: [rules/windows/image_load/image_load_wsman_provider_image_load.yml:18-64](), [rules/windows/process_creation/proc_creation_win_msiexec_embedding.yml:12-33]()

## Process Creation Monitoring

Process creation monitoring is the most common form of process-based detection in Sigma. It focuses on identifying suspicious processes that are launched on a system, including command line parameters, process paths, and user context.

### Log Sources

Process creation events are primarily captured via:

| Log Source | Event ID | Description |
|------------|----------|-------------|
| Windows Security Log | 4688 | Process creation audit events |
| Sysmon | 1 | Detailed process creation with command lines |
| PowerShell Script Block | Various | PowerShell script execution |

### Common Detection Patterns

```mermaid
flowchart TD
    PCD["Process Creation Detection\nPatterns"]
    
    PCD --> LOL["LOLBin Execution\n(Living Off the Land)"]
    PCD --> USP["Unusual Parent-Child\nRelationships"]
    PCD --> SSA["Suspicious Script\nArguments"]
    PCD --> SAV["Security Tool\nAvoidance"]
    
    LOL --> LOLE["msiexec.exe, powershell.exe\ncmd.exe with unusual args"]
    USP --> USPE["Services spawning\npowershell.exe"]
    SSA --> SSAE["Encoded PowerShell\ncommands"]
    SAV --> SAVE["Disabling Windows\nDefender, Firewall"]
```

Sources: [rules/windows/process_creation/proc_creation_win_msiexec_embedding.yml:1-36](), [rules/windows/powershell/powershell_script/posh_ps_win_defender_exclusions_added.yml:1-36](), [rules/windows/powershell/powershell_script/posh_ps_windows_firewall_profile_disabled.yml:1-39]()

### Example Detection: Suspicious MSIExec Embedding

One common process monitoring technique watches for suspicious parent-child relationships. For example, the rule [proc_creation_win_msiexec_embedding.yml]() detects when PowerShell, cmd.exe, or pwsh.exe are spawned by MsiExec.exe with the "-Embedding" parameter, which may indicate malicious payload execution through MSI packages:

```
Image|endswith:
    - '\powershell.exe'
    - '\pwsh.exe' 
    - '\cmd.exe'
ParentCommandLine|contains|all:
    - 'MsiExec.exe'
    - '-Embedding '
```

Sources: [rules/windows/process_creation/proc_creation_win_msiexec_embedding.yml:16-24]()

## Parent-Child Relationship Monitoring

Parent-child relationship monitoring focuses on identifying processes that have been launched by unexpected parent processes. Attackers often use legitimate processes to spawn malicious child processes to evade detection.

### Key Detection Patterns

```mermaid
flowchart TD
    PCR["Parent-Child Relationships"] --> ASP["Anomalous Service\nParent"]
    PCR --> UPP["Unusual Process\nParentage"]
    PCR --> NPP["Null Process\nParent"]
    
    ASP --> ASPE["Service installation\nby unusual client"]
    UPP --> UPPE["mmc.exe spawning\nunusual child processes"]
    NPP --> NPPE["PID 0 or\nParentPID 0"]
```

Sources: [rules/windows/builtin/security/win_security_service_installation_by_unusal_client.yml:1-31](), [rules/windows/process_creation/proc_creation_win_uac_bypass_hijacking_firwall_snap_in.yml:1-24]()

### Example: Detecting Unusual Service Installation

Sigma can detect services installed by unusual clients by monitoring events where the client or parent process has unusual characteristics, such as PID 0:

```
selection_pid:
    - ClientProcessId: 0
    - ParentProcessId: 0
```

Source: [rules/windows/builtin/security/win_security_service_installation_by_unusal_client.yml:22-27]()

## Process Commandline Monitoring

Commandline monitoring is a powerful technique to detect malicious activities based on the parameters passed to processes. This includes encoded commands, suspicious flags, or attempts to disable security features.

### Common Commandline Detection Patterns

```mermaid
flowchart LR
    CM["Commandline\nMonitoring"]
    
    CM --> DSF["Disabling Security\nFeatures"]
    CM --> EXC["Execution\nTechniques"]
    CM --> DEC["Decryption\nTools"]
    
    DSF --> DSFE["Disabling Windows Defender\nFirewall Exclusions"]
    EXC --> EXCE["PowerShell Encoded Commands\nData Stream Redirection"]
    DEC --> DECE["Credential Dumping\nString Decryption"]
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_windows_firewall_profile_disabled.yml:1-39](), [rules/windows/powershell/powershell_script/posh_ps_win_defender_exclusions_added.yml:1-36](), [rules/windows/powershell/powershell_script/posh_ps_ntfs_ads_access.yml:1-30](), [rules/windows/process_creation/proc_creation_win_iis_connection_strings_decryption.yml:1-27]()

### Example: Detecting Defender Exclusion Addition

Attackers often try to disable security controls. Sigma can detect attempts to add exclusions to Windows Defender using PowerShell:

```
selection_args_exc:
    ScriptBlockText|contains:
        - ' -ExclusionPath '
        - ' -ExclusionExtension '
        - ' -ExclusionProcess '
        - ' -ExclusionIpAddress '
selection_args_pref:
    ScriptBlockText|contains:
        - 'Add-MpPreference '
        - 'Set-MpPreference '
```

Source: [rules/windows/powershell/powershell_script/posh_ps_win_defender_exclusions_added.yml:22-32]()

## Advanced Process Monitoring Techniques

### Image Load Monitoring

Image load monitoring detects when specific DLLs or executable modules are loaded into a process, which can indicate malicious activity.

```mermaid
flowchart TD
    IL["Image Load\nMonitoring"]
    
    IL --> SIL["Suspicious Image\nLoads"]
    IL --> RIL["Renamed Tool\nImage Loads"]
    
    SIL --> SILE["WSMAN Provider\nLoads in unusual processes"]
    RIL --> RILE["Renamed SysInternals\nTool Detection"]
```

Sources: [rules/windows/image_load/image_load_wsman_provider_image_load.yml:1-69](), [rules/windows/registry/registry_set/registry_set_renamed_sysinternals_eula_accepted.yml:1-56]()

### Example: WSMAN Provider Image Loads

Lateral movement techniques often use Windows Remote Management (WinRM). Sigma can detect suspicious WSMAN provider DLL loads:

```
request_client:
    - ImageLoaded|endswith:
          - '\WsmSvc.dll'
          - '\WsmAuto.dll'
          - '\Microsoft.WSMan.Management.ni.dll'
    - OriginalFileName:
          - 'WsmSvc.dll'
          - 'WSMANAUTOMATION.DLL'
          - 'Microsoft.WSMan.Management.dll'
```

Source: [rules/windows/image_load/image_load_wsman_provider_image_load.yml:22-30]()

## Detection of Credential Access through Process Monitoring

Process monitoring is often used to detect credential theft attempts, including the execution of tools like Mimikatz or dumping techniques.

```mermaid
flowchart TD
    CA["Credential Access\nDetection"]
    
    CA --> MI["Mimikatz\nDetection"]
    CA --> CS["Connection String\nDecryption"]
    
    MI --> MIE["PowerShell scripts with\nmimikatz indicators"]
    CS --> CSE["aspnet_regiis.exe for\nconnection string decryption"]
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_potential_invoke_mimikatz.yml:1-29](), [rules/windows/process_creation/proc_creation_win_iis_connection_strings_decryption.yml:1-27]()

### Example: Mimikatz Detection

Detecting Mimikatz execution through PowerShell script blocks:

```
selection_1:
    ScriptBlockText|contains|all:
        - 'DumpCreds'
        - 'DumpCerts'
selection_2:
    ScriptBlockText|contains: 'sekurlsa::logonpasswords'
selection_3:
    ScriptBlockText|contains|all:
        - 'crypto::certificates'
        - 'CERT_SYSTEM_STORE_LOCAL_MACHINE'
```

Source: [rules/windows/powershell/powershell_script/posh_ps_potential_invoke_mimikatz.yml:16-26]()

## Best Practices for Process Monitoring Rules

When creating process monitoring rules:

1. **Filter known false positives** - Exclude legitimate process patterns that match detection criteria
2. **Consider parent-child relationships** - Often more effective than looking at single processes
3. **Watch command line arguments** - Malicious activity often reveals itself in command line parameters
4. **Use multiple detection conditions** - Combine image name, command line, and parent process criteria
5. **Consider process privileges and user context** - Many attacks require or generate specific privileges

Sources: [rules/windows/process_creation/proc_creation_win_msiexec_embedding.yml:25-33](), [rules/windows/image_load/image_load_wsman_provider_image_load.yml:34-65]()

## Common False Positives and Filtering

Effective process monitoring requires filtering out known false positives to maintain detection fidelity. Common filtering patterns include:

```
filter_general:
    Image|endswith:
        - '\powershell.exe'
        - 'C:\Windows\System32\sdiagnhost.exe'
        - 'C:\Windows\System32\services.exe'
```

Source: [rules/windows/image_load/image_load_wsman_provider_image_load.yml:34-38]()

---

# Page: Registry Monitoring

# Registry Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml](rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml)
- [rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml](rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml)
- [rules/windows/process_creation/proc_creation_win_registry_logon_script.yml](rules/windows/process_creation/proc_creation_win_registry_logon_script.yml)
- [rules/windows/registry/registry_add/registry_add_malware_netwire.yml](rules/windows/registry/registry_add/registry_add_malware_netwire.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_amsi_providers.yml](rules/windows/registry/registry_add/registry_add_persistence_amsi_providers.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml](rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_disk_cleanup_handler_entry.yml](rules/windows/registry/registry_add/registry_add_persistence_disk_cleanup_handler_entry.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml](rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_execution_via_eula.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_renamed_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_renamed_execution_via_eula.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml)
- [rules/windows/registry/registry_delete/registry_delete_exploit_guard_protected_folders.yml](rules/windows/registry/registry_delete/registry_delete_exploit_guard_protected_folders.yml)
- [rules/windows/registry/registry_delete/registry_delete_mstsc_history_cleared.yml](rules/windows/registry/registry_delete/registry_delete_mstsc_history_cleared.yml)
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml](rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml)
- [rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml](rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml)
- [rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_index_value_removal.yml](rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_index_value_removal.yml)
- [rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_sd_value_removal.yml](rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_sd_value_removal.yml)
- [rules/windows/registry/registry_event/registry_event_susp_atbroker_change.yml](rules/windows/registry/registry_event/registry_event_susp_atbroker_change.yml)
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml](rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml)
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml](rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml)
- [rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml](rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml)

</details>



## Purpose and Scope

This document details the Registry Monitoring detection techniques used in Sigma rules to identify suspicious registry activities on Windows systems. The Registry is a common target for threat actors seeking to establish persistence, evade defenses, or maintain access to compromised systems. This page covers the types of registry events monitored, common attack patterns detected, and the structure of registry-focused Sigma rules.

For information about Process Monitoring techniques, see [Process Monitoring](#3.1). For information about PowerShell threat detection, see [PowerShell Threat Detection](#3.4).

## Registry Event Categories

Sigma rules for registry monitoring are categorized based on the type of registry operation being observed:

| Event Category | Description | Common Use Cases |
|----------------|-------------|------------------|
| registry_set | Detects value modifications in registry | ASEP modifications, security feature tampering |
| registry_add | Detects creation of new registry keys | Persistence mechanisms, malicious configurations |
| registry_delete | Detects deletion of registry keys/values | Defense evasion, covering tracks |
| registry_event | Captures all registry operations | General registry activity monitoring |

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:19-21](), [registry_add_persistence_com_key_linking.yml:13-15](), [registry_delete_removal_com_hijacking_registry_key.yml:19-20]()

## Registry Monitoring Architecture

```mermaid
flowchart TD
    A["Windows Registry Events"] --> B["Sigma Registry Rules"]
    
    B --> C["Registry Operations"]
    C --> C1["registry_set"]
    C --> C2["registry_add"]
    C --> C3["registry_delete"]
    C --> C4["registry_event"]
    
    B --> D["Detection Categories"]
    D --> D1["Persistence\nDetection"]
    D --> D2["Defense Evasion\nDetection"]
    D --> D3["Suspicious Tool\nDetection"]
    D --> D4["Credential Access\nDetection"]
    
    D1 --> E1["ASEP Modifications"]
    D1 --> E2["Logon Scripts"]
    D1 --> E3["COM Hijacking"]
    D1 --> E4["Startup Items"]
    
    D2 --> F1["Security Feature\nDisabling"]
    D2 --> F2["AMSI Bypass"]
    D2 --> F3["Task Hiding"]
    D2 --> F4["Log Clearing"]
```

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml](), [registry_add_persistence_logon_scripts_userinitmprlogonscript.yml](), [registry_delete_removal_amsi_registry_key.yml](), [registry_delete_schtasks_hide_task_via_sd_value_removal.yml]()

## Key Detection Patterns

### Persistence Techniques

Registry monitoring effectively identifies various persistence mechanisms attackers use to maintain access to compromised systems:

1. **ASEP (AutoStart Extensibility Point) Modifications**: Detecting changes to registry keys that control automatic program execution on startup.

```mermaid
flowchart LR
    A["ASEP Registry Detection"] --> B{"Registry Locations"}
    
    B --> C1["CurrentVersion\Run"]
    B --> C2["CurrentVersion\RunOnce"]
    B --> C3["CurrentVersion\RunOnceEx"]
    B --> C4["ShellServiceObjectDelayLoad"]
    B --> C5["Explorer\Browser Helper Objects"]
    
    A --> D["Detection Logic"]
    D --> D1["Target Object Monitoring"]
    D --> D2["Whitelisting Filters"]
    D --> D3["Known Legitimate\nSoftware Exclusions"]
```

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:23-46](), [registry_set_asep_reg_keys_modification_wow6432node.yml:22-37]()

2. **Logon Scripts**: Detection of registry modifications that set up scripts to execute when users log in.

3. **COM Object Hijacking**: Identifying suspicious COM key linking or modifications that can be used for persistence.

4. **Disk Cleanup Handler Abuse**: Detecting non-standard additions to disk cleanup handlers, which can be abused for persistence.

Sources: [registry_add_persistence_logon_scripts_userinitmprlogonscript.yml](), [registry_add_persistence_com_key_linking.yml](), [registry_add_persistence_disk_cleanup_handler_entry.yml]()

### Defense Evasion Techniques

Registry monitoring detects attempts to disable or bypass security controls:

1. **AMSI Provider Removal**: Detecting deletion of Anti-Malware Scan Interface providers to bypass security scanning.

2. **Exploit Guard Manipulation**: Identifying suspicious changes to Windows Defender Exploit Guard configurations.

3. **Scheduled Task Hiding**: Detecting removal of task-related registry values to hide malicious scheduled tasks.

Sources: [registry_delete_removal_amsi_registry_key.yml](), [registry_delete_exploit_guard_protected_folders.yml](), [registry_set_exploit_guard_susp_allowed_apps.yml](), [registry_delete_schtasks_hide_task_via_sd_value_removal.yml](), [registry_delete_schtasks_hide_task_via_index_value_removal.yml]()

### Malicious Tool Usage

Registry monitoring can detect evidence of particular security tools or malware:

1. **SysInternals Tools Detection**: Identifying execution of SysInternals tools (potentially renamed) through EULA registry key creation.

2. **NetWire RAT Detection**: Spotting registry keys associated with specific malware families.

Sources: [registry_add_pua_sysinternals_execution_via_eula.yml](), [registry_add_pua_sysinternals_renamed_execution_via_eula.yml](), [registry_add_malware_netwire.yml]()

## Registry Rule Structure

Registry monitoring rules in Sigma typically follow this structure:

```mermaid
flowchart TD
    A["Registry Monitoring Rule"] --> B["Logsource Definition"]
    A --> C["Detection Conditions"]
    
    B --> B1["Product: Windows"]
    B --> B2["Category: registry_*"]
    
    C --> C1["Selection Criteria"]
    C --> C2["Filter Conditions"]
    C --> C3["Final Condition Logic"]
    
    C1 --> D1["TargetObject Patterns"]
    C1 --> D2["EventType Values"]
    
    C2 --> E1["Legitimate Software\nExclusions"]
    C2 --> E2["Expected System\nBehavior Exclusions"]
    
    C3 --> F1["Logic: selection AND NOT filter"]
```

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:19-141](), [registry_delete_removal_com_hijacking_registry_key.yml:19-63]()

### Common Rule Components

1. **Selection Criteria**:
   - `TargetObject` patterns to match specific registry paths
   - `EventType` to specify the registry operation type (CreateKey, DeleteKey, etc.)
   - `Details` to examine value content when applicable

2. **Filter Conditions**:
   - Exclusions for legitimate software making similar registry changes
   - System processes that normally interact with targeted registry areas
   - Known false positive patterns

3. **Condition Logic**:
   - Typically combines selection criteria with filter exclusions

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:23-141](), [registry_set_asep_reg_keys_modification_wow6432node.yml:23-94]()

## Common Registry Attack Targets

The registry locations most commonly targeted by attackers include:

| Registry Area | Attack Purpose | MITRE ATT&CK Tactics |
|---------------|----------------|----------------------|
| Run/RunOnce Keys | Persistence | Persistence (T1547.001) |
| COM Objects & CLSID | Persistence, Privilege Escalation | Persistence (T1546.015) |
| Shell Open Command | Hijacking & Execution | Defense Evasion (T1112) |
| UserInitMprLogonScript | Persistence via Logon Scripts | Persistence (T1037.001) |
| Security Feature Settings | Defense Evasion | Defense Evasion (T1562.001) |
| Scheduled Tasks Registry | Hiding Malicious Tasks | Defense Evasion (T1112) |

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:16-18](), [registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:10-12](), [registry_delete_removal_amsi_registry_key.yml:11-13]()

## False Positive Management

Registry monitoring rules often generate false positives due to legitimate software making similar registry changes. Sigma rules typically implement:

1. **Software-specific filters**: Exclusions for known legitimate software that make similar registry changes

2. **System process exclusions**: Filtering out standard Windows processes (e.g., svchost.exe) that regularly interact with registry

3. **Installation pattern exceptions**: Excluding patterns associated with software installation

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:47-126](), [registry_set_asep_reg_keys_modification_wow6432node.yml:38-93]()

## Relation to MITRE ATT&CK Framework

Registry monitoring detection rules are primarily associated with these MITRE ATT&CK techniques:

1. **T1547.001 - Boot or Logon Autostart Execution: Registry Run Keys / Startup Folder**
2. **T1112 - Modify Registry**
3. **T1037.001 - Boot or Logon Initialization Scripts: Logon Script (Windows)**
4. **T1562.001 - Impair Defenses: Disable or Modify Tools**
5. **T1546.015 - Event Triggered Execution: Component Object Model Hijacking**

Sources: [registry_set_asep_reg_keys_modification_currentversion.yml:16-18](), [registry_delete_removal_com_hijacking_registry_key.yml:16-18](), [registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:10-12]()

## Integration with Other Detection Systems

Registry monitoring complements other detection mechanisms in the Sigma project:

```mermaid
flowchart TD
    A["Windows Detection Systems"] --> B["Registry Monitoring"]
    A --> C["Process Monitoring"]
    A --> D["File Monitoring"]
    A --> E["Network Monitoring"]
    
    B <--> C
    B <--> D
    
    B --> F["Combined Detection Scenarios"]
    C --> F
    D --> F
    E --> F
    
    F --> G1["Malware Installation"]
    F --> G2["Lateral Movement"]
    F --> G3["Data Exfiltration"]
    F --> G4["Command & Control"]
```

In many detection scenarios, registry monitoring rules work alongside process creation rules to provide a more complete picture of attacker activity:

- Registry persistence + suspicious process execution
- Registry modifications + unexpected network connections
- Registry defense evasion + suspicious file creation

Sources: [proc_creation_win_registry_logon_script.yml](), [proc_creation_win_mshta_susp_pattern.yml](), [proc_creation_win_hktl_mimikatz_command_line.yml]()

## Conclusion

Registry monitoring forms a crucial component of Windows detection capabilities in the Sigma project. By monitoring registry operations, security teams can detect a wide range of malicious activities, from persistence establishment to defense evasion techniques. The rules are designed to balance detection capability with false positive reduction through carefully crafted selection criteria and filtering conditions.

---

# Page: DLL and Driver Monitoring

# DLL and Driver Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deprecated/windows/image_load_side_load_svchost_dlls.yml](deprecated/windows/image_load_side_load_svchost_dlls.yml)
- [rules/category/antivirus/av_exploiting.yml](rules/category/antivirus/av_exploiting.yml)
- [rules/category/antivirus/av_hacktool.yml](rules/category/antivirus/av_hacktool.yml)
- [rules/category/antivirus/av_password_dumper.yml](rules/category/antivirus/av_password_dumper.yml)
- [rules/category/antivirus/av_ransomware.yml](rules/category/antivirus/av_ransomware.yml)
- [rules/category/antivirus/av_relevant_files.yml](rules/category/antivirus/av_relevant_files.yml)
- [rules/category/antivirus/av_webshell.yml](rules/category/antivirus/av_webshell.yml)
- [rules/category/database/db_anomalous_query.yml](rules/category/database/db_anomalous_query.yml)
- [rules/windows/builtin/application/Other/win_av_relevant_match.yml](rules/windows/builtin/application/Other/win_av_relevant_match.yml)
- [rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_applocker_block.yml](rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_applocker_block.yml)
- [rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_mal_appx_names.yml](rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_mal_appx_names.yml)
- [rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_policy_block.yml](rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_policy_block.yml)
- [rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_susp_appx_package_installation.yml](rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_susp_appx_package_installation.yml)
- [rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_susp_package_locations.yml](rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_susp_package_locations.yml)
- [rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_uncommon_package_locations.yml](rules/windows/builtin/appxdeployment_server/win_appxdeployment_server_uncommon_package_locations.yml)
- [rules/windows/builtin/bits_client/win_bits_client_new_job_via_powershell.yml](rules/windows/builtin/bits_client/win_bits_client_new_job_via_powershell.yml)
- [rules/windows/builtin/bits_client/win_bits_client_new_transfer_saving_susp_extensions.yml](rules/windows/builtin/bits_client/win_bits_client_new_transfer_saving_susp_extensions.yml)
- [rules/windows/builtin/bits_client/win_bits_client_new_transfer_via_ip_address.yml](rules/windows/builtin/bits_client/win_bits_client_new_transfer_via_ip_address.yml)
- [rules/windows/builtin/bits_client/win_bits_client_new_transfer_via_uncommon_tld.yml](rules/windows/builtin/bits_client/win_bits_client_new_transfer_via_uncommon_tld.yml)
- [rules/windows/builtin/bits_client/win_bits_client_new_trasnfer_susp_local_folder.yml](rules/windows/builtin/bits_client/win_bits_client_new_trasnfer_susp_local_folder.yml)
- [rules/windows/builtin/code_integrity/win_codeintegrity_attempted_dll_load.yml](rules/windows/builtin/code_integrity/win_codeintegrity_attempted_dll_load.yml)
- [rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml](rules/windows/file/file_event/file_event_win_create_non_existent_dlls.yml)
- [rules/windows/file/file_event/file_event_win_lsass_shtinkering.yml](rules/windows/file/file_event/file_event_win_lsass_shtinkering.yml)
- [rules/windows/image_load/image_load_side_load_from_non_system_location.yml](rules/windows/image_load/image_load_side_load_from_non_system_location.yml)
- [rules/windows/image_load/image_load_side_load_non_existent_dlls.yml](rules/windows/image_load/image_load_side_load_non_existent_dlls.yml)
- [rules/windows/image_load/image_load_susp_dll_load_system_process.yml](rules/windows/image_load/image_load_susp_dll_load_system_process.yml)
- [rules/windows/image_load/image_load_uac_bypass_iscsicpl.yml](rules/windows/image_load/image_load_uac_bypass_iscsicpl.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_cobaltstrike_process_patterns.yml](rules/windows/process_creation/proc_creation_win_hktl_cobaltstrike_process_patterns.yml)
- [rules/windows/process_creation/proc_creation_win_psr_capture_screenshots.yml](rules/windows/process_creation/proc_creation_win_psr_capture_screenshots.yml)
- [rules/windows/process_creation/proc_creation_win_sdbinst_susp_extension.yml](rules/windows/process_creation/proc_creation_win_sdbinst_susp_extension.yml)
- [rules/windows/process_creation/proc_creation_win_susp_child_process_as_system_.yml](rules/windows/process_creation/proc_creation_win_susp_child_process_as_system_.yml)
- [rules/windows/process_creation/proc_creation_win_susp_commandline_path_traversal_evasion.yml](rules/windows/process_creation/proc_creation_win_susp_commandline_path_traversal_evasion.yml)
- [rules/windows/process_creation/proc_creation_win_sysinternals_pssuspend_execution.yml](rules/windows/process_creation/proc_creation_win_sysinternals_pssuspend_execution.yml)
- [rules/windows/registry/registry_set/registry_set_deviceguard_hypervisorenforcedcodeintegrity_disabled.yml](rules/windows/registry/registry_set/registry_set_deviceguard_hypervisorenforcedcodeintegrity_disabled.yml)
- [rules/windows/registry/registry_set/registry_set_persistence_app_cpmpat_layer_registerapprestart.yml](rules/windows/registry/registry_set/registry_set_persistence_app_cpmpat_layer_registerapprestart.yml)
- [rules/windows/registry/registry_set/registry_set_treatas_persistence.yml](rules/windows/registry/registry_set/registry_set_treatas_persistence.yml)

</details>



This document provides an overview of DLL and driver monitoring techniques implemented in Sigma rules to detect various attack vectors related to Dynamic Link Libraries (DLLs) and device drivers in Windows environments. These detections focus on identifying common attack techniques such as DLL sideloading, hijacking, driver tampering, and code integrity violations that adversaries use for persistence, privilege escalation, and defense evasion.

## Table of Contents
- [Introduction to DLL and Driver Monitoring](#introduction-to-dll-and-driver-monitoring)
- [Common Attack Techniques](#common-attack-techniques)
- [DLL Sideloading Detection](#dll-sideloading-detection)
- [Non-Existent DLL Hijacking](#non-existent-dll-hijacking)
- [Code Integrity Violations](#code-integrity-violations)
- [System Process DLL Tampering](#system-process-dll-tampering)
- [False Positive Management](#false-positive-management)

## Introduction to DLL and Driver Monitoring

DLL and driver monitoring involves tracking the loading, creation, and execution of dynamic link libraries and device drivers within Windows systems. These components are critical to system operation but also present significant attack surfaces that adversaries frequently target.

### Key Monitoring Objectives

1. Detect unauthorized DLL loading from non-standard locations
2. Identify attempts to load malicious or tampered drivers
3. Monitor system processes for suspicious DLL behavior
4. Track code integrity violations related to unsigned or improperly signed components

```mermaid
flowchart TD
    A["DLL/Driver Monitoring"]
    A --> B["Event Sources"]
    A --> C["Attack Techniques"]
    A --> D["Security Controls"]
    
    B --> B1["Sysmon ImageLoad Events"]
    B --> B2["Windows Event Logs"]
    B --> B3["File Creation Events"]
    B --> B4["CodeIntegrity Logs"]
    
    C --> C1["DLL Sideloading"]
    C --> C2["DLL Hijacking"]
    C --> C3["Driver Tampering"]
    C --> C4["UAC Bypass via DLLs"]
    
    D --> D1["Application Allowlisting"]
    D --> D2["Driver Signing Enforcement"]
    D --> D3["Hypervisor-Enforced Code Integrity"]
```

Sources: [rules/windows/image_load/image_load_side_load_from_non_system_location.yml](), [rules/windows/builtin/code_integrity/win_codeintegrity_attempted_dll_load.yml](), [rules/windows/image_load/image_load_susp_dll_load_system_process.yml]()

## Common Attack Techniques

### DLL Sideloading

DLL sideloading occurs when an attacker places a malicious DLL in a location where a legitimate application will load it instead of the legitimate DLL. This is possible due to the Windows DLL search order, which may prioritize local directories over system directories.

### DLL Hijacking

DLL hijacking involves exploiting applications that attempt to load non-existent DLLs. Attackers place malicious DLLs with the expected names in locations where the vulnerable application will find and load them.

### Driver Tampering

This technique involves loading unsigned or maliciously signed drivers to gain kernel-level access to the system, often for the purpose of disabling security controls or hiding malicious activity.

```mermaid
flowchart TD
    A["Windows Application"]
    B["DLL Search Order"]
    C["Security Implications"]
    
    A --> B
    B --> C
    
    B --> B1["1. Application Directory"]
    B --> B2["2. System Directory"]
    B --> B3["3. Windows Directory"]
    B --> B4["4. Current Directory"]
    B --> B5["5. PATH Directories"]
    
    C --> C1["DLL Sideloading Attack"]
    C --> C2["DLL Hijacking Attack"]
    
    C1 --> D1["Place malicious DLL in\napplication directory"]
    C2 --> D2["Target applications looking\nfor non-existent DLLs"]
    
    style A stroke-width:2px
    style B stroke-width:2px
    style C stroke-width:2px
```

Sources: [rules/windows/image_load/image_load_side_load_from_non_system_location.yml](), [rules/windows/file_event/file_event_win_create_non_existent_dlls.yml]()

## DLL Sideloading Detection

DLL sideloading detection focuses on identifying instances where system DLLs are loaded from non-standard locations. The primary Sigma rule for this is `image_load_side_load_from_non_system_location.yml`, which monitors for system DLLs loaded from directories other than their legitimate locations.

The rule contains an extensive list of system DLLs that are commonly targeted for sideloading, including critical components like:
- `iphlpapi.dll`
- `windowscodecs.dll`
- `cryptsp.dll`
- `version.dll`
- And hundreds of other system DLLs

```mermaid
graph TD
    A["DLL Sideloading Detection"]
    B["Legitimate DLL Load Path"]
    C["Suspicious DLL Load Path"]
    
    A --> B
    A --> C
    
    B --> B1["C:\Windows\System32\xyz.dll"]
    B --> B2["C:\Windows\SysWOW64\xyz.dll"]
    
    C --> C1["C:\Users\Public\xyz.dll"]
    C --> C2["C:\Temp\xyz.dll"]
    C --> C3["C:\ProgramData\xyz.dll"]
    
    C1 --> D["Potential\nSideloading Attack"]
    C2 --> D
    C3 --> D
    
    D --> E["Sigma Rule Detection"]
    E --> F["image_load_side_load_from_non_system_location.yml"]
```

This detection strategy is implemented by monitoring the `ImageLoaded` field in Sysmon events and looking for system DLLs loaded from non-standard paths.

### Filtering Approach

To reduce false positives, the rule includes multiple filter conditions:
- Legitimate system locations (`C:\Windows\System32\`, `C:\Windows\SysWOW64\`, etc.)
- Microsoft .NET Framework directories
- Windows Defender platform directories
- DirectX runtime locations

Sources: [rules/windows/image_load/image_load_side_load_from_non_system_location.yml:1-503]()

## Non-Existent DLL Hijacking

Some applications attempt to load DLLs that don't exist on a standard Windows installation. Attackers can exploit this behavior by placing malicious versions of these non-existent DLLs in appropriate locations.

The Sigma rules `file_event_win_create_non_existent_dlls.yml` and `image_load_side_load_non_existent_dlls.yml` specifically target this technique by monitoring for the creation or loading of known non-existent DLLs, such as:

- `TSMSISrv.dll`
- `TSVIPSrv.dll`
- `wbem\wbemcomn.dll`
- `WLBSCTRL.dll`
- `wow64log.dll`
- `WptsExtensions.dll`

```mermaid
sequenceDiagram
    participant App as "Windows Application"
    participant OS as "Windows OS"
    participant Attacker as "Attacker"
    participant Defense as "Security Monitoring"
    
    Note over App,OS: Normal Operation (No DLL Found)
    App->>OS: Load DLL "TSMSISrv.dll"
    OS-->>App: DLL not found, continue
    
    Note over App,Attacker: Attack Scenario
    Attacker->>OS: Create malicious "TSMSISrv.dll"
    Defense->>Defense: Detect file creation (file_event rule)
    
    App->>OS: Load DLL "TSMSISrv.dll"
    OS->>Attacker: Load malicious DLL
    Defense->>Defense: Detect image load (image_load rule)
```

Sources: [rules/windows/file_event/file_event_win_create_non_existent_dlls.yml](), [rules/windows/image_load/image_load_side_load_non_existent_dlls.yml]()

## Code Integrity Violations

Windows Code Integrity enforces signing requirements for drivers and DLLs. Violations of these requirements can indicate attempts to load malicious code.

The rule `win_codeintegrity_attempted_dll_load.yml` identifies instances where the Windows Code Integrity subsystem blocks the loading of a file that does not meet the required signing level. This can be particularly effective at detecting:

- Revoked driver signatures
- Expired signatures
- Maliciously signed drivers and DLLs

The rule monitors for EventIDs 3033 and 3034 in the CodeIntegrity-Operational log, which indicate that a process attempted to load a file that did not meet signing requirements.

```mermaid
flowchart TD
    A["Windows Code Integrity"]
    A --> B["Signature Validation"]
    A --> C["Policy Enforcement"]
    
    B --> B1["Valid Signature"]
    B --> B2["Invalid Signature\n(EventID 3033/3034)"]
    B --> B3["Revoked Signature"]
    
    C --> C1["Blocked Load"]
    C --> C2["Audit Mode"]
    
    B2 --> D["Sigma Detection"]
    B3 --> D
    
    D --> E["win_codeintegrity_attempted_dll_load.yml"]
    
    style A stroke-width:2px
    style D stroke-width:2px
```

Sources: [rules/windows/builtin/code_integrity/win_codeintegrity_attempted_dll_load.yml]()

## System Process DLL Tampering

System processes loading DLLs from suspicious locations can indicate advanced attacks such as process injection or defense evasion techniques.

The rule `image_load_susp_dll_load_system_process.yml` detects when a Windows system process (located in `C:\Windows\`) loads a DLL from a suspicious location with permissive permissions, such as:

- `C:\Users\Public\`
- `C:\PerfLogs\`

This technique is often used in UAC bypass methods, as exemplified in the rule `image_load_uac_bypass_iscsicpl.yml`, which detects the "iscsicpl.exe" UAC bypass technique through DLL search order hijacking.

```mermaid
graph TD
    A["System Process DLL Loading"]
    B["Legitimate System Process"]
    C["Suspicious DLL Source"]
    
    A --> B
    A --> C
    
    B --> B1["svchost.exe"]
    B --> B2["dllhost.exe"]
    B --> B3["iscsicpl.exe\n(UAC Bypass Target)"]
    
    C --> C1["C:\Users\Public\"]
    C --> C2["C:\PerfLogs\"]
    C --> C3["Custom Location\nin User PATH"]
    
    B1 --> D["Load DLL"]
    B2 --> D
    B3 --> D
    
    C1 --> D
    C2 --> D
    C3 --> D
    
    D --> E["Detection"]
    E --> E1["image_load_susp_dll_load_system_process.yml"]
    E --> E2["image_load_uac_bypass_iscsicpl.yml"]
```

Sources: [rules/windows/image_load/image_load_susp_dll_load_system_process.yml](), [rules/windows/image_load/image_load_uac_bypass_iscsicpl.yml]()

## False Positive Management

DLL and driver monitoring can generate a significant number of false positives due to legitimate software behaviors. The Sigma rules include extensive filtering to reduce these false positives.

### Common False Positive Sources

| Software/Component | False Positive Scenario | Filter Strategy |
|--------------------|--------------------------|--------------------|
| Microsoft Defender | Loads DLLs from platform-specific directories | Filter paths starting with `C:\ProgramData\Microsoft\Windows Defender\Platform\` |
| DirectX Runtime | Loads specific DLLs from Windows Apps | Filter specific combinations of paths and DLLs |
| Exchange Server | Loads system DLLs from Exchange directories | Filter paths starting with `C:\Program Files\Microsoft\Exchange Server\` |
| Third-party AVs | Generate code integrity alerts | Filter specific error codes and file paths |
| Driver installations | Trigger code integrity checks | Filter based on process context and signing information |

### Filter Implementation Example

The rule `image_load_side_load_from_non_system_location.yml` implements several filter categories:

```yaml
# Main filters to exclude legitimate locations
filter_main_generic:
    ImageLoaded|contains:
        - 'C:\$WINDOWS.~BT\'
        - 'C:\$WinREAgent\'
        - 'C:\Windows\SoftwareDistribution\'
        - 'C:\Windows\System32\'
        - 'C:\Windows\SystemTemp\'
        - 'C:\Windows\SysWOW64\'
        - 'C:\Windows\WinSxS\'

# Optional filters for specific applications
filter_optional_exchange:
    ImageLoaded|startswith: 'C:\Program Files\Microsoft\Exchange Server\'
    ImageLoaded|endswith: '\mswb7.dll'
```

### Tuning Recommendations

1. Baseline your environment to understand normal DLL loading patterns
2. Add filters for legitimate applications in your environment
3. Focus initial monitoring on high-value targets and critical system processes
4. Consider implementing whitelisting for known-good driver signatures

Sources: [rules/windows/image_load/image_load_side_load_from_non_system_location.yml:451-500](), [rules/windows/builtin/code_integrity/win_codeintegrity_attempted_dll_load.yml:25-118]()

## Relationship to Other Detection Types

DLL and driver monitoring complements other detection categories in the Sigma repository:

```mermaid
graph TD
    A["DLL/Driver Monitoring"] --> B["Process Creation\nMonitoring"]
    A --> C["File Event\nMonitoring"]
    A --> D["Registry\nMonitoring"]
    A --> E["Code Integrity\nMonitoring"]
    
    B --> B1["Detect suspicious\nprocess execution"]
    C --> C1["Detect suspicious\nfile creation"]
    D --> D1["Detect registry\nmanipulation"]
    E --> E1["Detect signature\nviolations"]
    
    A --> F["Related Attack Techniques"]
    F --> F1["Defense Evasion\n(T1574.001/002)"]
    F --> F2["Persistence\n(T1546.015)"]
    F --> F3["Privilege Escalation\n(T1548.002)"]
    
    style A stroke-width:2px
```

Sources: [rules/windows/registry/registry_set/registry_set_treatas_persistence.yml](), [rules/windows/process_creation/proc_creation_win_sdbinst_susp_extension.yml]()

## Conclusion

DLL and driver monitoring are critical components of a comprehensive security monitoring strategy. The Sigma rules in this category enable detection of common attack techniques targeting Windows DLLs and drivers, including sideloading, hijacking, and code integrity violations.

By implementing these detection rules and properly tuning them for your environment, you can effectively identify malicious activity involving DLLs and drivers, which are common vectors for persistence, privilege escalation, and defense evasion techniques.

---

# Page: PowerShell Threat Detection

# PowerShell Threat Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/windows/builtin/win_alert_mimikatz_keywords.yml](rules/windows/builtin/win_alert_mimikatz_keywords.yml)
- [rules/windows/file/file_event/file_event_win_powershell_exploit_scripts.yml](rules/windows/file/file_event/file_event_win_powershell_exploit_scripts.yml)
- [rules/windows/powershell/powershell_module/posh_pm_exploit_scripts.yml](rules/windows/powershell/powershell_module/posh_pm_exploit_scripts.yml)
- [rules/windows/powershell/powershell_module/posh_pm_malicious_commandlets.yml](rules/windows/powershell/powershell_module/posh_pm_malicious_commandlets.yml)
- [rules/windows/powershell/powershell_module/posh_pm_remote_powershell_session.yml](rules/windows/powershell/powershell_module/posh_pm_remote_powershell_session.yml)
- [rules/windows/powershell/powershell_module/posh_pm_susp_ad_group_reco.yml](rules/windows/powershell/powershell_module/posh_pm_susp_ad_group_reco.yml)
- [rules/windows/powershell/powershell_module/posh_pm_susp_download.yml](rules/windows/powershell/powershell_module/posh_pm_susp_download.yml)
- [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml](rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml)
- [rules/windows/powershell/powershell_script/posh_ps_nishang_malicious_commandlets.yml](rules/windows/powershell/powershell_script/posh_ps_nishang_malicious_commandlets.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_certify.yml](rules/windows/process_creation/proc_creation_win_hktl_certify.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_certipy.yml](rules/windows/process_creation/proc_creation_win_hktl_certipy.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_stracciatella_execution.yml](rules/windows/process_creation/proc_creation_win_hktl_stracciatella_execution.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_malicious_cmdlets.yml](rules/windows/process_creation/proc_creation_win_powershell_malicious_cmdlets.yml)
- [rules/windows/process_creation/proc_creation_win_pua_crassus.yml](rules/windows/process_creation/proc_creation_win_pua_crassus.yml)

</details>



This document outlines the techniques, rules, and methods used for detecting malicious PowerShell activities within the Sigma project. PowerShell has become a preferred tool for attackers due to its powerful scripting capabilities, system access, and ability to operate in-memory with minimal footprint. This page focuses specifically on detection strategies for PowerShell-based threats through Sigma rules.

## Overview of PowerShell as an Attack Vector

PowerShell presents a significant attack surface in Windows environments due to its:

- Native integration with Windows operating systems
- Access to .NET Framework, COM objects, and WMI
- Ability to execute code directly in memory ("fileless malware")
- PowerShell remoting capabilities
- Ability to bypass application whitelisting and execution policies
- Support for obfuscation techniques

```mermaid
flowchart TD
    A["PowerShell Attack Surface"] --> B["Script Execution"]
    A --> C["Commandlet Usage"]
    A --> D["Remote Sessions"]
    A --> E["Module Loading"]
    
    B --> B1["Obfuscated Scripts"]
    B --> B2["Encoded Commands"]
    B --> B3["Fileless Execution"]
    
    C --> C1["Offensive Security Tools"]
    C --> C2["Custom Attack Modules"]
    
    D --> D1["PSRemoting"]
    D --> D2["WSMan/WinRM"]
    D --> D3["Invoke-Command"]
    
    E --> E1["Malicious Modules"]
    E --> E2["DLL Loading"]
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml:12-50](), [rules/windows/process_creation/proc_creation_win_powershell_malicious_cmdlets.yml:44-46]()

## PowerShell Logging Requirements

Effective PowerShell threat detection requires proper logging configuration. Sigma rules leverage different PowerShell logging mechanisms:

| Logging Type | Windows Event ID | Description | Used in Rule Type |
|--------------|------------------|-------------|-------------------|
| Script Block Logging | 4104 | Records script content being executed | ps_script |
| Module Logging | 4103 | Records pipeline execution details | ps_module |
| Transcription | N/A (file-based) | Records entire PowerShell sessions | N/A |
| Process Creation | 4688/1 | Creation of PowerShell processes | process_creation |

Most detection rules in Sigma require Script Block Logging to be enabled. This is the most comprehensive method for capturing potentially malicious script content.

```mermaid
flowchart TD
    A["PowerShell Activity"] --> B["Windows Event Logs"]
    B --> C["Script Block Logging (4104)"]
    B --> D["Module Logging (4103)"]
    B --> E["Process Creation (4688/1)"]
    
    A --> F["File System"]
    F --> G["Transcription Logs"]
    F --> H["Script Files (.ps1)"]
    
    C --> I["Sigma PS_Script Rules"]
    D --> J["Sigma PS_Module Rules"]
    E --> K["Sigma Process_Creation Rules"]
    H --> L["Sigma File_Event Rules"]
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml:47-50](), [rules/windows/powershell/powershell_module/posh_pm_malicious_commandlets.yml:44-47]()

## Detection Techniques

### Malicious Commandlet Detection

One of the primary detection methods is identifying known malicious PowerShell commandlets from offensive security frameworks. These are typically functions and commands from frameworks like:

- PowerSploit/PowerShell Empire
- Nishang
- PowerSharpPack
- BloodHound/SharpHound
- Mimikatz PowerShell wrappers

```mermaid
graph LR
    A["PowerShell Execution"] --> B["Commandlet Execution"]
    B --> C["Match Against Known Malicious Commandlets"]
    C --> D["Trigger Alert"]
    
    E["Offensive Frameworks"] --> F["PowerSploit"]
    E --> G["Nishang"]
    E --> H["PowerSharpPack"]
    E --> I["ADRecon"]
    
    F --> J["Invoke-Mimikatz"]
    F --> K["PowerView"]
    F --> L["Get-GPPPassword"]
    
    G --> M["Invoke-PowerShellTcpOneLine"]
    G --> N["Out-CHM"]
    G --> O["Invoke-Interceptor"]
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml:52-247](), [rules/windows/powershell/powershell_module/posh_pm_malicious_commandlets.yml:49-243]()

### Common Malicious PowerShell Commandlets

Sigma rules contain an extensive list of malicious commandlets that are monitored. The most common include:

| Category | Example Commandlets |
|----------|---------------------|
| Credential Access | `Invoke-Mimikatz`, `Get-PassHashes`, `Invoke-Kerberoast`, `Get-VaultCredential` |
| Discovery | `Invoke-ShareFinder`, `Get-NetComputer`, `PowerView`, `Invoke-UserHunter` |
| Lateral Movement | `Invoke-PsExec`, `Invoke-WmiCommand`, `Invoke-SCShell` |
| Persistence | `Add-Persistence`, `Add-RegBackdoor`, `Install-SSP` |
| Exfiltration | `Invoke-DropboxUpload`, `Add-Exfiltration`, `Do-Exfiltration` |
| Evasion | `Invoke-Obfuscation`, `Out-EncodedCommand` |

Sources: [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml:52-247](), [rules/windows/powershell/powershell_module/posh_pm_malicious_commandlets.yml:49-243]()

### Script-Based Detection

Another detection method focuses on identifying known malicious PowerShell script filenames being created or loaded on a system:

```mermaid
flowchart TD
    A["File Creation Event"] --> B["Match File Name"]
    B --> C["Known Malicious Scripts"]
    C --> D["Trigger Alert"]
    
    E["PowerShell Script Loading"] --> F["Extract Script Path"]
    F --> C
    
    C --> G["Exploitation Scripts"]
    C --> H["Recon Scripts"]
    C --> I["Post-Exploitation Scripts"]
    
    G --> G1["Invoke-Mimikatz.ps1"]
    G --> G2["Invoke-PsExec.ps1"]
    
    H --> H1["PowerView.ps1"]
    H --> H2["Get-GPPPassword.ps1"]
    
    I --> I1["Invoke-Nightmare.ps1"]
    I --> I2["Invoke-Zerologon.ps1"]
```

Sources: [rules/windows/file/file_event/file_event_win_powershell_exploit_scripts.yml:40-270](), [rules/windows/powershell/powershell_module/posh_pm_exploit_scripts.yml:40-270]()

### Command Line Argument Detection

This technique looks for suspicious command line arguments and patterns commonly used in PowerShell-based attacks:

- Base64 encoded commands (often used to obfuscate malicious code)
- Direct download and execution patterns
- Execution of common attack tools
- Evasion techniques (such as AMSI bypass)

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Pattern Analysis"]
    
    B --> C["Encoding Detection"]
    C --> C1["Base64 Encoded Commands"]
    C --> C2["Compressed Scripts"]
    
    B --> D["Download Patterns"]
    D --> D1["WebClient.DownloadString"]
    D --> D2["Invoke-WebRequest"]
    
    B --> E["Evasion Techniques"]
    E --> E1["AMSI Bypass"]
    E --> E2["Execution Policy Bypass"]
    
    B --> F["Tool Execution"]
    F --> F1["Specific Tool Arguments"]
    F --> F2["Tool-Specific Syntax"]
```

Sources: [rules/windows/process_creation/proc_creation_win_powershell_malicious_cmdlets.yml:48-242](), [rules/windows/powershell/powershell_module/posh_pm_susp_download.yml:22-28]()

### Remote PowerShell Session Detection

Detecting PowerShell remoting sessions that may indicate lateral movement:

```mermaid
flowchart LR
    A["Remote PowerShell Session"] --> B["WinRM/WSMan Protocol"]
    B --> C["wsmprovhost.exe Process"]
    C --> D["ServerRemoteHost Context"]
    D --> E["Alert on Remote Session"]
    
    F["Legitimate Admin Activity"] --> G["False Positive Filtering"]
    G --> E
```

Sources: [rules/windows/powershell/powershell_module/posh_pm_remote_powershell_session.yml:20-26]()

## Specific Tool Detection

Sigma includes detections for specific PowerShell-based attack tools:

### Mimikatz Detection

```mermaid
flowchart TD
    A["Mimikatz Detection"] --> B["Command Line Parameters"]
    A --> C["Script Content"]
    A --> D["Keywords in Logs"]
    
    B --> B1["privilege::debug"]
    B --> B2["sekurlsa::"]
    B --> B3["lsadump::"]
    
    C --> C1["Invoke-Mimikatz"]
    C --> C2["Invoke-SafetyKatz"]
    
    D --> D1["gentilkiwi.com"]
    D --> D2["mimikatz"]
    D --> D3["mimilib.dll"]
```

Sources: [rules/windows/builtin/win_alert_mimikatz_keywords.yml:23-45]()

### Certificate Abuse Tools

```mermaid
flowchart TD
    A["Certificate Abuse Tools"] --> B["Certify"]
    A --> C["Certipy"]
    
    B --> B1["Command Line Arguments"]
    B1 --> B1a["certify.exe find"]
    B1 --> B1b["certify.exe request"]
    
    C --> C1["Command Line Arguments"]
    C1 --> C1a["certipy.exe find"]
    C1 --> C1b["certipy.exe req"]
```

Sources: [rules/windows/process_creation/proc_creation_win_hktl_certify.yml:22-36](), [rules/windows/process_creation/proc_creation_win_hktl_certipy.yml:24-52]()

## Rule Implementation Strategy

Sigma implements PowerShell threat detection through multiple rule types covering different logging sources:

```mermaid
flowchart TD
    A["PowerShell Threat Detection"] --> B["Multiple Rule Types"]
    
    B --> C["ps_script Rules"]
    C --> C1["Script Block Content"]
    C --> C2["Maximum Script Visibility"]
    
    B --> D["ps_module Rules"]
    D --> D1["Module Execution Tracking"]
    D --> D2["Context Information"]
    
    B --> E["process_creation Rules"]
    E --> E1["Command Line Arguments"]
    E --> E2["Process Metadata"]
    
    B --> F["file_event Rules"]
    F --> F1["Script Creation"]
    F --> F2["Script Modification"]
```

### Detection Coverage Matrix

Sigma implements a comprehensive approach to PowerShell threat detection by creating overlapping detection rules that cover multiple logging sources. This ensures detection even if certain logging types are not enabled.

| Threat Type | ps_script | ps_module | process_creation | file_event |
|-------------|-----------|-----------|------------------|------------|
| Malicious Commandlets | ✓ | ✓ | ✓ | - |
| Exploitation Tools | ✓ | ✓ | ✓ | ✓ |
| Remote Sessions | - | ✓ | ✓ | - |
| Suspicious Downloads | ✓ | ✓ | ✓ | - |
| Certificate Abuse | - | - | ✓ | - |
| Credential Access | ✓ | ✓ | ✓ | ✓ |

Sources: [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml](), [rules/windows/powershell/powershell_module/posh_pm_malicious_commandlets.yml](), [rules/windows/process_creation/proc_creation_win_powershell_malicious_cmdlets.yml](), [rules/windows/file/file_event/file_event_win_powershell_exploit_scripts.yml]()

## False Positive Management

PowerShell threat detection can generate false positives in environments with legitimate administrative PowerShell usage. Sigma rules implement several strategies to reduce false positives:

1. **Specific Command String Matching**: Targeting exact malicious commandlet names rather than generic patterns
2. **Context-Based Filtering**: Excluding known legitimate contexts
3. **Multiple Condition Matching**: Requiring multiple suspicious indicators before alerting

Example filters in the rules include:

- Excluding PowerShell activities related to Amazon EC2 instances
- Filtering out legitimate Windows system operations
- Excluding specific file paths related to legitimate software

Sources: [rules/windows/powershell/powershell_script/posh_ps_malicious_commandlets.yml:249-252](), [rules/windows/powershell/powershell_module/posh_pm_remote_powershell_session.yml:24-26]()

## Recommended Logging Configuration

To maximize the effectiveness of Sigma's PowerShell threat detection rules, the following logging configuration is recommended:

1. **Enable PowerShell Script Block Logging**:
   - Group Policy: `Computer Configuration > Administrative Templates > Windows Components > Windows PowerShell > Turn on PowerShell Script Block Logging`

2. **Enable PowerShell Module Logging**:
   - Group Policy: `Computer Configuration > Administrative Templates > Windows Components > Windows PowerShell > Turn on Module Logging`

3. **Enable PowerShell Transcription**:
   - Group Policy: `Computer Configuration > Administrative Templates > Windows Components > Windows PowerShell > Turn on PowerShell Transcription`

4. **Configure Enhanced Process Creation Logging**:
   - Enable command line auditing for process creation events

5. **Deploy Sysmon** for additional visibility:
   - Configure file creation monitoring (Event ID 11) to detect malicious script creation

These logging settings provide the data sources required for Sigma's comprehensive PowerShell threat detection.

## Summary

PowerShell threat detection in Sigma combines multiple detection techniques across different log sources to identify malicious PowerShell usage. By implementing rules that detect known malicious commandlets, scripts, tools, and suspicious patterns, Sigma provides comprehensive coverage for PowerShell-based attacks while minimizing false positives through careful rule design.

---

# Page: Linux Detection Rules

# Linux Detection Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml](rules/linux/auditd/lnx_auditd_system_info_discovery2.yml)

</details>



## Purpose and Scope

This document provides an overview of Linux-specific detection rules within the Sigma project. These rules are designed to identify potentially malicious or suspicious activities on Linux systems by analyzing various log sources. For information about Windows-specific detection techniques, see [Windows Detection Rules](#3).

## Linux Rule Structure and Format

Linux detection rules follow the standard Sigma rule format but are specifically tailored for Linux environments and log sources. Each rule consists of metadata, detection logic, and additional contextual information.

```mermaid
graph TD
    A["Linux Detection Rule"] --> B["rule_metadata"]
    A --> C["logsource_definition"]
    A --> D["detection_logic"]
    A --> E["falsepositives_and_level"]
    
    B --> B1["title: System Information Discovery"]
    B --> B2["id: 1f358e2e-cb63-43c3-b575-dfb072a6814f"]
    B --> B3["tags: attack.discovery, attack.t1082"]
    
    C --> C1["product: linux"]
    C --> C2["service: auditd/syslog/auth"]
    
    D --> D1["selection: type, name, etc."]
    D --> D2["condition: selection logic"]
    
    E --> E1["falsepositives: known legitimate cases"]
    E --> E2["level: informational/low/medium/high/critical"]
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:1-35]()

Example of a typical Linux detection rule structure:

```yaml
title: System and Hardware Information Discovery
id: 1f358e2e-cb63-43c3-b575-dfb072a6814f
status: stable
description: Detects system information discovery commands
logsource:
    product: linux
    service: auditd
detection:
    selection:
        type: 'PATH'
        name:
            - '/proc/version'
            - '/etc/*version'
            - '/etc/*release'
    condition: selection
falsepositives:
    - Legitimate administration activities
level: informational
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:1-35]()

## Linux Log Sources

Linux detection rules in Sigma leverage various log sources to detect suspicious activities. The primary log sources include:

| Log Source | Description | Common Use Cases |
|------------|-------------|------------------|
| auditd | Linux Audit daemon logs | File access, system calls, command execution |
| syslog | System logging facility | Service activities, system messages |
| auth.log/secure | Authentication logs | Login attempts, privilege escalation |
| journald | Systemd journal | System and service logs on systemd-based distributions |
| bash_history | Command history | Historical command execution |

```mermaid
graph TD
    A["Linux Log Sources"] --> B["auditd"]
    A --> C["syslog"]
    A --> D["auth_log"]
    
    B --> B1["file_access_monitoring"]
    B --> B2["command_execution"]
    B --> B3["system_call_monitoring"]
    
    C --> C1["service_activities"]
    C --> C2["system_messages"]
    
    D --> D1["authentication_events"]
    D --> D2["sudo_usage"]
    D --> D3["account_modifications"]
    
    B1 --> E1["PATH type records"]
    B2 --> E2["EXECVE type records"]
    B3 --> E3["SYSCALL type records"]
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:16-18]()

## Linux Detection Techniques

### File and Directory Access Monitoring

A common technique in Linux detection rules is monitoring access to sensitive files and directories. This allows for detection of activities like system information discovery, credential access, and configuration tampering.

Example from the repository:

```yaml
detection:
    selection:
        type: 'PATH'
        name:
            - '/sys/class/dmi/id/bios_version'
            - '/sys/class/dmi/id/product_name'
            - '/proc/scsi/scsi'
            - '/proc/version'
            - '/etc/*version'
            - '/etc/*release'
    condition: selection
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:19-32]()

This rule detects attempts to access files commonly used for system information discovery, which may indicate reconnaissance activities.

### Command Execution Monitoring

Linux rules can detect suspicious command execution patterns by monitoring:
- Command line arguments
- Executed binaries
- Process creation chains
- Shell usage patterns

Example structure:
```yaml
detection:
    selection:
        type: 'EXECVE'
        a0: 'cat'  # command name
        a1|contains:  # first argument
            - '/etc/passwd'
            - '/etc/shadow'
    condition: selection
```

### User and Authentication Monitoring

These rules focus on authentication events, account modifications, and privilege usage:
- Unusual login patterns
- Account creation or modification
- Privilege escalation attempts
- Sudo usage

### Network Activity Monitoring

Linux rules can detect suspicious network activities:
- Unusual outbound connections
- Listening ports and services
- Networking tool usage
- Data exfiltration attempts

## Linux Detection Techniques by ATT&CK Tactic

```mermaid
graph TD
    A["Linux Detection Rules by ATT&CK Tactics"] --> B["Reconnaissance"]
    A --> C["Initial Access"]
    A --> D["Execution"]
    A --> E["Persistence"]
    A --> F["Privilege Escalation"]
    A --> G["Defense Evasion"]
    A --> H["Credential Access"]
    A --> I["Lateral Movement"]
    
    B --> B1["System Information Discovery"]
    B1 --> B1a["file_path_monitoring: /proc, /etc/*version"]
    
    D --> D1["Command and Script Execution"]
    D1 --> D1a["shell_command_monitoring: bash, sh, python"]
    
    E --> E1["Startup Scripts"]
    E1 --> E1a["file_monitoring: rc.local, init.d, systemd"]
    
    F --> F1["Sudo Misuse"]
    F1 --> F1a["auth_log_monitoring: sudo commands"]
    
    G --> G1["Log Tampering"]
    G1 --> G1a["file_access: log files, deletion patterns"]
    
    H --> H1["Credential File Access"]
    H1 --> H1a["file_access: /etc/passwd, /etc/shadow"]
```

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:13-15]()

## Implementation Considerations

When implementing Linux detection rules, consider the following:

1. **Log Collection Configuration**:
   - Ensure auditd rules are properly configured to collect relevant events
   - Configure appropriate syslog collection and forwarding

2. **Performance Impact**:
   - Balance detection coverage with system performance
   - Consider the volume of logs generated by comprehensive auditing

3. **False Positive Handling**:
   - Account for legitimate administrative activities
   - Use context-specific filtering for high-noise environments
   - Implement tuning based on your environment

4. **Distribution Differences**:
   - Be aware of differences between Linux distributions
   - Path locations and system configurations may vary

## Integration with Sigma Framework

Linux detection rules are fully integrated with the Sigma ecosystem:

1. **Conversion**: Rules can be converted to various SIEM and EDR query formats
2. **Testing**: Rules can be validated using the Sigma testing framework
3. **Management**: Rules are managed through the standard Sigma contribution process

For information on contributing Linux detection rules, see [Contributing to Sigma](#5).

## Common Linux Rule Categories

| Category | Description | Example Detection |
|----------|-------------|-------------------|
| System Information Discovery | Detecting reconnaissance of system configuration | File access to `/etc/*release`, `/proc/version` |
| Credential Access | Attempts to access or steal credentials | Access to `/etc/passwd`, `/etc/shadow` |
| Privilege Escalation | Attempts to gain higher privileges | Monitoring sudo usage, SUID binary execution |
| Persistence | Installation of persistent access | Monitoring startup scripts, cron modifications |
| Defense Evasion | Attempts to avoid detection | Log deletion, history clearing |
| Execution | Running malicious commands | Monitoring shell commands, script execution |

Sources: [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:13-15](), [rules/linux/auditd/lnx_auditd_system_info_discovery2.yml:19-32]()

---

# Page: Contributing to Sigma

# Contributing to Sigma

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/false_positive_report.yml](.github/ISSUE_TEMPLATE/false_positive_report.yml)
- [.github/ISSUE_TEMPLATE/rule_proposal.md](.github/ISSUE_TEMPLATE/rule_proposal.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.yamllint](.yamllint)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Releases.md](Releases.md)
- [images/sigma_logo_dark.png](images/sigma_logo_dark.png)
- [images/sigma_logo_light.png](images/sigma_logo_light.png)
- [rules-emerging-threats/2023/TA/Lazarus/README.md](rules-emerging-threats/2023/TA/Lazarus/README.md)
- [rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml](rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml)
- [rules/windows/file/file_event/file_event_win_adsi_cache_creation_by_uncommon_tool.yml](rules/windows/file/file_event/file_event_win_adsi_cache_creation_by_uncommon_tool.yml)
- [rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml](rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml](rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml](rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml)
- [rules/windows/process_creation/proc_creation_win_susp_execution_path.yml](rules/windows/process_creation/proc_creation_win_susp_execution_path.yml)
- [rules/windows/process_creation/proc_creation_win_susp_ntfs_short_name_path_use_image.yml](rules/windows/process_creation/proc_creation_win_susp_ntfs_short_name_path_use_image.yml)
- [tests/reference-archiver.py](tests/reference-archiver.py)
- [tests/sigma-package-release.py](tests/sigma-package-release.py)

</details>



This page provides a comprehensive guide on how to contribute to the Sigma project, including the process for submitting pull requests, creating rules, and reporting issues. This document is focused on the contribution workflow and best practices; for information about rule structure and format, see [Rule Structure and Format](#1.2).

## Overview of the Contribution Process

Contributing to Sigma involves multiple steps, from identifying an issue or enhancement to having your changes merged into the main repository. The project accepts various types of contributions, including new detection rules, fixes for existing rules, and improvements to the codebase.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Test Changes"]
    E --> F["Push to Fork"]
    F --> G["Create Pull Request"]
    G --> H["Automated Tests Run"]
    H --> I["Review Process"]
    I --> J["Address Feedback"]
    J --> K["Merge into Main"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md](), [CONTRIBUTING.md]()

## Reporting Issues

### False Positive Reports

If you identify a false positive in an existing rule but don't have time to fix it yourself, you can report it using the False Positive Report template.

Key information to include:
- Rule UUID
- Example event log showing the false positive
- Additional context explaining why this is a false positive

```mermaid
flowchart LR
    A["Identify False Positive"] --> B["Create Issue with Template"]
    B --> C["Provide Rule UUID"]
    C --> D["Include Example Event Log"]
    D --> E["Add Description"]
    E --> F["Issue Triaged by Maintainers"]
```

Sources: [.github/ISSUE_TEMPLATE/false_positive_report.yml]()

### Rule Proposals

If you have an idea for a new detection rule, you can propose it using the Rule Proposal template.

Key information to include:
- Description of the detection idea
- Public references or example event logs if available
- Any additional context that might help in rule development

Sources: [.github/ISSUE_TEMPLATE/rule_proposal.md]()

## Contributing Rules and Code

### Setting Up Your Environment

1. Fork the [SigmaHQ/sigma](https://github.com/SigmaHQ/sigma) repository to your GitHub account
2. Clone your fork to your local machine:
   ```bash
   git clone https://github.com/YOUR-USERNAME/sigma.git
   ```
3. Create a new branch for your changes:
   ```bash
   git checkout -b your-feature-branch
   ```

### Rule Creation Guidelines

When creating or modifying Sigma rules, follow these best practices:

1. **Follow the SigmaHQ Conventions**: Adhere to the [SigmaHQ conventions](https://github.com/SigmaHQ/sigma-specification/blob/main/sigmahq/) for rule structure and content.

2. **Include Proper Metadata**:
   - Unique ID (UUID)
   - Descriptive title
   - Status (experimental, test, stable)
   - Clear description
   - Author information
   - Creation date and modification dates
   - Appropriate tags (MITRE ATT&CK techniques)

3. **Detection Logic**:
   - Make rules as precise as possible
   - Document any potential false positives
   - Set appropriate rule level (informational, low, medium, high, critical)

4. **References**:
   - Include links to related information, documentation, or threat reports
   - Ensure references are valid and preferably archived

5. **Tags**:
   - Use MITRE ATT&CK tactics and techniques where applicable
   - Include other relevant categorization tags

Example rule structure:

```yaml
title: Detection Rule Title
id: uuid-goes-here
status: experimental
description: Clear description of what the rule detects
references:
    - https://example.com/reference
author: Your Name
date: YYYY/MM/DD
modified: YYYY/MM/DD
tags:
    - attack.tactic
    - attack.technique
logsource:
    product: windows
    service: security
detection:
    selection:
        EventID: 4688
        CommandLine|contains: 'suspicious-command'
    condition: selection
falsepositives:
    - Known false positives
level: medium
```

Sources: [rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml](), [rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml](), [rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml]()

### Testing Your Contributions

Before submitting a pull request, test your changes:

1. Run rule validation tests:
   ```bash
   python tests/test_rules.py
   python tests/test_logsource.py
   ```

2. Check for common issues:
   - YAML syntax errors
   - Duplicate rule IDs
   - Missing required fields
   - Inconsistent formatting

3. Verify that references are valid and consider archiving them using the reference archiver tool:
   ```bash
   python tests/reference-archiver.py
   ```

Sources: [tests/reference-archiver.py](), [CONTRIBUTING.md]()

## Pull Request Process

### Creating a Pull Request

1. Commit your changes to your feature branch:
   ```bash
   git add .
   git commit -m "Your commit message"
   ```

2. Push your changes to your fork:
   ```bash
   git push origin your-feature-branch
   ```

3. Create a new pull request against the upstream repository:
   - Go to your fork on GitHub
   - Click "New Pull Request"
   - Select your feature branch
   - Fill out the PR template

### PR Template Requirements

The pull request template requires specific information:

1. **Summary of the Pull Request**: A clear description of the changes made

2. **Changelog**: Entries for each modified file with appropriate prefixes:
   - `new:` for new rules
   - `update:` for updated rules
   - `fix:` for rule fixes
   - `remove:` for removed rules
   - `chore:` for non-detection related changes

3. **Example Log Event**: For false positive fixes

4. **Fixed Issues**: Links to related issues

```mermaid
flowchart TD
    A["Create Pull Request"] --> B["Fill PR Template"]
    B --> C["Add Summary"]
    B --> D["Add Changelog Entries"]
    B --> E["Add Examples (if applicable)"]
    B --> F["Link Fixed Issues (if applicable)"]
    G["Automated Tests Run"] --> H["GitHub Actions Validate PR"]
    H --> I["Maintainer Review"]
    I -- "Changes Requested" --> J["Address Feedback"]
    J --> I
    I -- "Approved" --> K["PR Merged"]
    K --> L["Included in Next Release"]
```

Sources: [.github/PULL_REQUEST_TEMPLATE.md](), [.github/workflows/greetings.yml]()

## Review Process

After submitting a PR:

1. **Automated Tests**: GitHub Actions will run tests to validate your changes.

2. **Maintainer Review**: Maintainers will review your contribution and may suggest changes.

3. **Addressing Feedback**: Make any requested changes to address the feedback.

4. **Merge**: Once approved, your contribution will be merged into the main branch.

5. **Release**: Your changes will be included in the next Sigma release.

```mermaid
flowchart LR
    A["PR Submitted"] --> B["Automated Tests"]
    B -- "Pass" --> C["Manual Review"]
    B -- "Fail" --> D["Fix Issues"]
    D --> B
    C -- "Approved" --> E["Merged"]
    C -- "Changes Requested" --> F["Address Feedback"]
    F --> C
    E --> G["Included in Next Release"]
```

## Release Process

Sigma releases are created when maintainers tag the repository with a release tag (format: `r<ISO date>`). The release process:

1. Generates a changelog from commit messages
2. Creates different rule packages based on status, level, and type
3. Publishes the release with assets

The release packages include:
- Core rules (tested, high-level rules)
- Core+ (including medium-level rules)
- Core++ (including experimental rules)
- Emerging threats addon
- All rules package

Sources: [.github/workflows/release.yml](), [tests/sigma-package-release.py](), [Releases.md]()

## Best Practices

1. **Rule Quality**: Focus on creating high-quality, precise detection rules with minimal false positives.

2. **Documentation**: Thoroughly document your rules, including clear descriptions and references.

3. **Testing**: Test rules thoroughly before submission.

4. **Communication**: Respond to feedback on your PR in a timely manner.

5. **Changelog**: Ensure your changelog entries are clear and follow the required format.

Sources: [CONTRIBUTING.md](), [.github/PULL_REQUEST_TEMPLATE.md]()

## Additional Resources

- [Sigma Specification](https://github.com/SigmaHQ/sigma-specification)
- [SigmaHQ Conventions](https://github.com/SigmaHQ/sigma-specification/blob/main/sigmahq/)
- [VsCode Sigma Extension](https://marketplace.visualstudio.com/items?itemName=humpalum.sigma) (recommended for rule development)

By following these guidelines, you'll help maintain the quality and effectiveness of the Sigma project while making valuable contributions to the security community.

Sources: [CONTRIBUTING.md]()

---

# Page: Pull Request Process

# Pull Request Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/false_positive_report.yml](.github/ISSUE_TEMPLATE/false_positive_report.yml)
- [.github/ISSUE_TEMPLATE/rule_proposal.md](.github/ISSUE_TEMPLATE/rule_proposal.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/greetings.yml](.github/workflows/greetings.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Releases.md](Releases.md)
- [images/sigma_logo_dark.png](images/sigma_logo_dark.png)
- [images/sigma_logo_light.png](images/sigma_logo_light.png)
- [rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml](rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml)
- [rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml](rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml](rules/windows/process_creation/proc_creation_win_powershell_snapins_hafnium.yml)
- [rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml](rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml)
- [rules/windows/process_creation/proc_creation_win_susp_execution_path.yml](rules/windows/process_creation/proc_creation_win_susp_execution_path.yml)
- [rules/windows/process_creation/proc_creation_win_susp_ntfs_short_name_path_use_image.yml](rules/windows/process_creation/proc_creation_win_susp_ntfs_short_name_path_use_image.yml)
- [tests/reference-archiver.py](tests/reference-archiver.py)
- [tests/sigma-package-release.py](tests/sigma-package-release.py)

</details>



This document describes the process for submitting pull requests (PRs) to the Sigma repository. It covers the entire workflow from preparing your changes to getting them merged, including required PR template fields, automated validation checks, and the review process.

For information about creating effective Sigma detection rules, see [Rule Creation Guidelines](#5.2).

## Table of Contents

1. [Overview](#overview)
2. [PR Preparation](#pr-preparation)
3. [Creating a Pull Request](#creating-a-pull-request)
4. [PR Template Requirements](#pr-template-requirements)
5. [PR Validation and Review](#pr-validation-and-review)
6. [PR Merge and Release Process](#pr-merge-and-release-process)

## Overview

Pull requests are the primary mechanism for contributing to the Sigma project. Whether you're submitting new detection rules, fixing existing ones, or updating documentation, the PR process ensures that all contributions are properly reviewed and validated before being merged into the main repository.

The Sigma project's contribution workflow is designed to maintain high-quality detection rules while making the process as straightforward as possible for contributors.

### PR Workflow Diagram

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Fork Locally"]
    B --> C["Create Feature Branch"]
    C --> D["Make Changes"]
    D --> E["Run Local Tests"]
    E --> F["Push Changes to Fork"]
    F --> G["Create Pull Request"]
    G --> H["PR Template Check"]
    H --> I["Automated Validation"]
    I --> J["Manual Review"]
    J --> |"Changes Needed"| D
    J --> |"Approved"| K["PR Merged"]
    K --> L["Included in Release"]
```

Sources: `.github/PULL_REQUEST_TEMPLATE.md`, `CONTRIBUTING.md`, `.github/workflows/greetings.yml`

## PR Preparation

Before submitting a pull request, ensure you've properly prepared your changes:

1. **Understand the conventions**: Read the [SigmaHQ conventions document](https://github.com/SigmaHQ/sigma-specification/blob/main/sigmahq/) to ensure your contributions adhere to best practices.

2. **Test your changes**: Run the appropriate tests locally to ensure your changes meet the requirements:

   ```bash
   python tests/test_logsource.py
   python tests/test_rules.py
   ```

3. **Create quality detection rules**: If submitting new rules, ensure they follow best practices for effectiveness and minimal false positives.

Sources: `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`

## Creating a Pull Request

Follow these steps to create a pull request:

1. **Fork the repository**: Create your own fork of the [SigmaHQ repository](https://github.com/SigmaHQ/sigma).

2. **Clone your fork**: Download your fork to your local machine.

3. **Create a feature branch**:
   ```bash
   git checkout -b your-feature-branch
   ```

4. **Make your changes**: Add or modify files according to your contribution goal.

5. **Commit changes**: Use descriptive commit messages.
   ```bash
   git add .
   git commit -m "Your commit message"
   ```

6. **Push to your fork**:
   ```bash
   git push origin your-feature-branch
   ```

7. **Create the PR**: Go to the SigmaHQ repository, click "New Pull Request", and choose your fork and branch.

Sources: `CONTRIBUTING.md`

## PR Template Requirements

When you create a pull request, you'll need to fill out the PR template with specific information. Do not delete any sections of the template.

### Required PR Template Fields

| Section | Description | Requirement |
|---------|-------------|-------------|
| Summary | Brief description of your changes | Required |
| Changelog | List of changes with prefixes (new/update/fix/remove/chore) | Required |
| Example Log Event | Sample log for false positive fixes | Required for FP fixes |
| Fixed Issues | Links to issues fixed by the PR | Optional |
| SigmaHQ Rule Creation Conventions | Reference to follow conventions | Informational |

### Changelog Entry Format

Your changelog entries must use specific prefixes:

- `new:` - For new detection rules
- `update:` - For updates to existing rules
- `fix:` - For false positive fixes
- `remove:` - For deprecated/removed rules
- `chore:` - For non-detection related changes (e.g., dates/titles) and workflow changes

Example:
```
new: Brute-Force Attacks on Azure Admin Account
update: Suspicious Microsoft Office Child Process - add MSPUB.EXE
fix: Malware User Agent - remove legitimate Firefox UA
chore: workflow - update checkout version
```

Sources: `.github/PULL_REQUEST_TEMPLATE.md`

## PR Validation and Review

After submitting your PR, it goes through several validation and review steps:

### PR Review Process

```mermaid
flowchart TD
    A["PR Submitted"] --> B["Automated Welcome for First-time Contributors"]
    A --> C["Automated Tests"]
    C --> |"Tests Pass"| D["Manual Review"]
    C --> |"Tests Fail"| E["Fix Issues"]
    E --> C
    D --> |"Changes Requested"| F["Address Feedback"]
    F --> D
    D --> |"Approved"| G["PR Merged"]

    subgraph "Automated Tests"
    H["Rule Syntax Validation"]
    I["LogSource Validation"]
    J["Reference Management"]
    end

    C --- H
    C --- I
    C --- J
```

Sources: `.github/workflows/greetings.yml`, `tests/test_rules.py`, `tests/test_logsource.py`, `tests/reference-archiver.py`

### Automated Checks

When you submit a PR, several automated checks run:

1. **First-time contributor greeting**: If this is your first PR, an automated welcome message will point you to the conventions document.

2. **Rule validation**: Automated tests check:
   - Rule syntax and structure
   - LogSource validation (field names, product/category)
   - Reference management (URL validation and archiving)

3. **Reference archiving**: References in your rules are automatically archived to ensure they remain accessible in the future.

### Manual Review

After automated checks pass, maintainers will review your PR, checking for:

1. **Adherence to conventions**
2. **Rule quality and effectiveness**
3. **Potential false positives**
4. **Proper formatting and documentation**

You may be asked to make changes before your PR is approved.

Sources: `.github/workflows/greetings.yml`, `tests/reference-archiver.py`

## PR Merge and Release Process

Once your PR is approved, it will be merged into the main repository. Here's what happens next:

1. **Changes become part of the codebase**: Your contributions are now in the main branch.

2. **Release tagging**: Periodically, releases are tagged using the format `r<ISO 8601 date>` (e.g., `r2023-12-24`).

3. **Release packages**: During release, different rule packages are created based on rule status, level, and type:
   - Core (Default): testing/stable rules of high/critical level
   - Core+: adds medium level rules
   - Core++: adds experimental status rules
   - Emerging Threats AddOn
   - All Rules

### Release Package Creation

```mermaid
flowchart TD
    A["Release Trigger"] --> B["Generate Changelog"]
    B --> C["Extract Changes by Type"]
    C --> D["Build Release Packages"]
    D --> E["Core Package"]
    D --> F["Core+ Package"]
    D --> G["Core++ Package"]
    D --> H["ET AddOn Package"]
    D --> I["All Rules Package"]
    E --> J["Create GitHub Release"]
    F --> J
    G --> J
    H --> J
    I --> J
```

Sources: `.github/workflows/release.yml`, `tests/sigma-package-release.py`, `Releases.md`

### Release Package Types

| Package Name | Status | Level | Rule Types |
|--------------|--------|-------|------------|
| Core (Default) | testing, stable | high, critical | core |
| Core+ | testing, stable | medium, high, critical | core |
| Core++ | experimental, testing, stable | medium, high, critical | core |
| Emerging Threats AddOn | experimental, testing, stable | medium, high, critical | emerging threats |
| All Rules | experimental, testing, stable | medium, high, critical | core, emerging threats |

Your merged changes will be included in the appropriate packages based on the status, level, and type of the rules you modified or added.

Sources: `.github/workflows/release.yml`, `tests/sigma-package-release.py`, `Releases.md`

## Common PR Issues and Solutions

| Issue | Solution |
|-------|----------|
| Missing PR template fields | Fill out all required sections of the PR template |
| Failed validation tests | Run tests locally before submitting PR |
| Improper changelog format | Use the correct prefixes (new/update/fix/remove/chore) |
| False positives in rules | Include example log events and consider rule tuning |
| Missing references or poor references | Ensure rules have quality references for context |
| Rule missing proper status/level | Set appropriate status and level based on confidence |

Sources: `.github/PULL_REQUEST_TEMPLATE.md`, `rules/windows/process_creation/proc_creation_win_powershell_token_obfuscation.yml`, `rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml`

## Example Rules and PR Contributions

For examples of well-structured rules that were contributed through PRs, see:

- Detection of PowerShell token obfuscation ([rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml]())
- Suspicious LSASS access detection ([rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml]())
- Process execution from suspicious paths ([rules/windows/process_creation/proc_creation_win_susp_execution_path.yml]())

These examples demonstrate proper rule structure, false positive handling, reference management, and effective detection techniques.

Sources: `rules/windows/powershell/powershell_script/posh_ps_token_obfuscation.yml`, `rules/windows/builtin/security/win_security_susp_lsass_dump_generic.yml`, `rules/windows/process_creation/proc_creation_win_susp_execution_path.yml`

---

# Page: Rule Creation Guidelines

# Rule Creation Guidelines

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
- [tests/logsource.json](tests/logsource.json)
- [tests/sigma_cli_conf.yml](tests/sigma_cli_conf.yml)
- [tests/test_logsource.py](tests/test_logsource.py)
- [tests/test_rules.py](tests/test_rules.py)

</details>



This document provides comprehensive guidelines for creating effective Sigma detection rules. Following these standards ensures that your rules are compatible with the Sigma project, maintain consistency, and can be easily converted to various SIEM query languages. These guidelines apply to all detection rules within the Sigma ecosystem.

For information about the Sigma rule format specification, see [Key Concepts and Terminology](#1.1). For details on testing and validating rules, see [Rule Testing Framework](#2).

## Rule Structure and Components

Sigma rules are written in YAML format and contain several key components that define what the rule detects and how it should be interpreted.

### Required Fields

| Field       | Description                                                 |
|-------------|-------------------------------------------------------------|
| title       | Brief, descriptive title of what the rule detects           |
| id          | Unique identifier (UUID)                                    |
| status      | Current status (experimental, test, stable)                 |
| description | Detailed explanation of what the rule detects               |
| logsource   | Log source the rule applies to                              |
| detection   | Detection logic                                             |
| level       | Severity level (low, medium, high, critical)                |

### Optional Fields

| Field          | Description                                             |
|----------------|---------------------------------------------------------|
| references     | URLs or references related to the rule                  |
| author         | Author of the rule                                      |
| date           | Creation date (YYYY-MM-DD format)                       |
| modified       | Last modification date                                  |
| tags           | Tags categorizing the rule (often MITRE ATT&CK techniques) |
| falsepositives | Known false positive scenarios                          |
| related        | Related rules by ID and relationship type               |

Sources: [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml](), [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml](), [README.md]()

### Rule Structure Diagram

```mermaid
graph TD
    A["Sigma Rule"] --> B["Required Fields"]
    A --> C["Optional Fields"]
    
    B --> B1["title"]
    B --> B2["id"]
    B --> B3["status"]
    B --> B4["description"]
    B --> B5["logsource"]
    B --> B6["detection"]
    B --> B7["level"]
    
    C --> C1["references"]
    C --> C2["author"]
    C --> C3["date"]
    C --> C4["modified"]
    C --> C5["tags"]
    C --> C6["falsepositives"]
    C --> C7["related"]
    
    B5 --> B5A["product"]
    B5 --> B5B["category"]
    B5 --> B5C["service"]
    
    B6 --> B6A["selection blocks"]
    B6 --> B6B["condition"]
```

Sources: [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml](), [rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml]()

## File Naming and Organization

### File Naming Conventions

File names must follow these requirements:
- Must match pattern `[a-z0-9_]{10,90}\.yml`
- Must be lowercase letters, numbers, and underscores
- Must be between 10 and 90 characters long
- Must contain at least one underscore character
- Must start with a prefix indicating the rule type

The naming prefix depends on the rule's log source as shown in the table below:

| Log Source Type | Prefix |
|-----------------|--------|
| Windows process creation | `proc_creation_win_` |
| Windows registry set | `registry_set_win_` |
| Windows network connection | `net_connection_win_` |
| Windows file event | `file_event_win_` |
| Linux auditd | `lnx_auditd_` |
| Azure activity logs | `azure_` |
| AWS CloudTrail | `aws_` |

Sources: [tests/test_rules.py:547-730]()

### Directory Organization

Rules are organized in directories based on their platform and category:

```mermaid
flowchart TD
    A["Sigma Repository Root"] --> B["rules/"]
    A --> C["rules-threat-hunting/"]
    A --> D["rules-emerging-threats/"]
    
    B --> B1["windows/"]
    B --> B2["linux/"]
    B --> B3["macos/"]
    B --> B4["cloud/"]
    
    B1 --> B1A["process_creation/"]
    B1 --> B1B["registry/"]
    B1B --> B1B1["registry_set/"]
    B1B --> B1B2["registry_event/"]
    B1 --> B1C["file_event/"]
    B1 --> B1D["network_connection/"]
```

Sources: [tests/test_rules.py:582-729](), [README.md:26-29]()

## Writing Detection Logic

The detection section is the core of a Sigma rule, containing the actual detection logic.

### Detection Section Structure

Detection logic consists of:
1. Selection blocks defining conditions
2. A condition expression combining the selections

```mermaid
flowchart TD
    A["detection:"] --> B["selection blocks"]
    A --> C["condition expression"]
    
    B --> B1["selection:
    field1: value1
    field2: value2"]
    
    B --> B2["selection_cli:
    field3|modifier: value3"]
    
    B --> B3["filter_main:
    field4: value4"]
    
    C --> C1["selection and selection_cli and not filter_main"]
    
    D["Common Modifiers"] --> D1["|contains: partial match"]
    D --> D2["|endswith: suffix match"]
    D --> D3["|startswith: prefix match"]
    D --> D4["|re: regular expression"]
    D --> D5["|all: all values must match"]
```

Sources: [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml:27-51](), [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml:24-44]()

### Field Names and Log Sources

Field names must match those defined for the specific log source. The `tests/logsource.json` file contains valid field names for each log source.

The logsource section specifies which logs the rule applies to:

```yaml
logsource:
    product: windows
    category: process_creation
```

Valid products include:
- windows
- linux
- macos
- aws
- azure
- gcp

Categories depend on the product, for example:
- Windows: process_creation, registry_set, network_connection, etc.
- Linux: process_creation, file_event, etc.

Sources: [tests/logsource.json:1-429](), [tests/test_logsource.py:1-258]()

## Quality Guidelines

### Title Formatting

Titles should:
- Not start with "Detects"
- Not end with a period
- Use title case capitalization (except for common words like "the", "for", "in")
- Be concise but descriptive (max 110 characters)

Good: "PowerShell Encoded Command Execution"  
Bad: "Detects PowerShell encoded command execution."

Sources: [tests/test_rules.py:740-812]()

### False Positives Documentation

Document known false positives to help users of your rule:
- Each false positive should start with a capital letter
- Avoid phrases like "none", "pentest", "penetration test"
- Avoid common typos like "unkown", "ligitimate"
- Provide meaningful scenarios that could trigger the rule

Good: "Legitimate administrative scripts using encoded commands"  
Bad: "None" or "Pentest"

Sources: [tests/test_rules.py:402-463]()

### References

References should be provided as a list of URLs or citations:
- Don't embed links in the description
- Include relevant blog posts, research papers, or documentation
- Include links to related attacks or techniques

Example:
```yaml
references:
    - https://attack.mitre.org/techniques/T1059/001/
    - https://github.com/PowerShellMafia/PowerSploit
```

Sources: [tests/test_rules.py:487-544](), [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml:10-16]()

## Testing and Validation

Before submitting a rule, test it to ensure it works as expected and doesn't produce excessive false positives.

### Local Testing Process

```mermaid
flowchart LR
    A["Create Rule"] --> B["Validate YAML"]
    B --> C["Check Sigma Syntax"]
    C --> D["Test Against Logs"]
    D --> E["Refine Rule"]
    E --> D
    D -->|"Rule Works Well"| F["Submit PR"]
    
    B1["yamllint rule.yml"] --> B
    C1["sigma check --validation-config tests/sigma_cli_conf.yml rule.yml"] --> C
    D1["evtx-sigma-checker or other testing tools"] --> D
```

Sources: [.github/workflows/sigma-test.yml:65-87](), [tests/check-baseline-local.sh:1-218]()

### CI/CD Testing

When submitted via pull request, rules go through automated tests checking:
- YAML syntax (yamllint)
- Log source validation
- Sigma rule syntax and format
- Field names and duplicates
- False positive definitions
- Title formatting

Sources: [.github/workflows/sigma-test.yml:42-87](), [.github/workflows/matchgrep.sh:1-41]()

## Best Practices

### Focusing on Effective Detection

1. **Balance Specificity and Coverage**
   - Too specific: May miss variations of the attack
   - Too broad: May generate too many false positives
   - Aim for techniques rather than specific tools or commands

2. **Use Appropriate Rule Level**
   - **critical**: Imminent danger, high-confidence IoCs
   - **high**: Strong indicators of malicious activity
   - **medium**: Suspicious activity requiring investigation
   - **low**: Very noisy rules, primarily for hunting

3. **Document Well**
   - Provide clear descriptions of what the rule detects
   - List known false positives to aid in triage
   - Include references to related research or techniques

Sources: [rules-threat-hunting/windows/image_load/image_load_office_word_wll_load.yml:1-26](), [rules-threat-hunting/windows/registry/registry_set/registry_set_office_trusted_location.yml:1-44]()

### Rule Creation Workflow

```mermaid
flowchart TD
    A["Identify Threat or Technique"] --> B["Research Detection Opportunities"]
    B --> C["Define Log Sources and Fields"]
    C --> D["Create Detection Logic"]
    D --> E["Test Rule"]
    E --> F{"Effective?"}
    F -->|"No"| G["Refine Detection Logic"]
    G --> E
    F -->|"Yes"| H["Document False Positives"]
    H --> I["Submit Rule PR"]
    I --> J["Address Review Comments"]
    J --> K["Rule Merged"]
```

Sources: [README.md:60-69](), [tests/test_rules.py:1-817]()

## Common Rule Patterns

### Process Creation Detection

Process creation rules typically look for suspicious command lines, process names, or parent-child process relationships.

Example pattern:
```yaml
detection:
    selection_img:
        - Image|endswith: '\suspicious.exe'
        - OriginalFileName: 'suspicious.exe'
    selection_cli:
        CommandLine|contains: '--suspicious-flag'
    condition: all of selection_*
```

Sources: [rules/windows/process_creation/proc_creation_win_reg_desktop_background_change.yml:27-51]()

### Registry Modification Detection

Registry rules detect modifications to registry keys that might indicate persistence, defense evasion, or other malicious activity.

Example pattern:
```yaml
detection:
    selection:
        TargetObject|contains: '\Software\Microsoft\Windows\CurrentVersion\Run'
    filter_legitimate:
        Image|contains: '\Program Files\'
    condition: selection and not filter_legitimate
```

Sources: [rules/windows/registry/registry_set/registry_set_desktop_background_change.yml:24-44](), [rules/windows/registry/registry_set/registry_set_office_trusted_location_uncommon.yml:20-41]()

### File Event Detection

File event rules detect suspicious file creations, modifications, or deletions.

Example pattern:
```yaml
detection:
    selection:
        TargetFilename|contains: 
            - '\AppData\Local\Temp\'
            - '\Windows\Temp\'
        TargetFilename|endswith: '.exe'
    condition: selection
```

## Conclusion

Creating effective Sigma rules requires a good understanding of the attack techniques you're targeting, the log sources available, and the best practices for crafting detection logic. By following these guidelines, you can create high-quality detection rules that help identify malicious activity while minimizing false positives.

Remember:
- Focus on techniques rather than specific tools
- Create well-structured detection logic with appropriate modifiers
- Document false positives and provide useful references
- Test your rules thoroughly before submission
- Follow naming and formatting conventions

Sources: [README.md:1-131](), [tests/test_rules.py:1-817](), [tests/test_logsource.py:1-316]()

---

# Page: Attack Detection Techniques

# Attack Detection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rules/windows/builtin/win_alert_mimikatz_keywords.yml](rules/windows/builtin/win_alert_mimikatz_keywords.yml)
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml](rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml)
- [rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml](rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml)
- [rules/windows/process_creation/proc_creation_win_registry_logon_script.yml](rules/windows/process_creation/proc_creation_win_registry_logon_script.yml)
- [rules/windows/registry/registry_add/registry_add_malware_netwire.yml](rules/windows/registry/registry_add/registry_add_malware_netwire.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_amsi_providers.yml](rules/windows/registry/registry_add/registry_add_persistence_amsi_providers.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml](rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_disk_cleanup_handler_entry.yml](rules/windows/registry/registry_add/registry_add_persistence_disk_cleanup_handler_entry.yml)
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml](rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_execution_via_eula.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_renamed_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_renamed_execution_via_eula.yml)
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml](rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml)
- [rules/windows/registry/registry_delete/registry_delete_exploit_guard_protected_folders.yml](rules/windows/registry/registry_delete/registry_delete_exploit_guard_protected_folders.yml)
- [rules/windows/registry/registry_delete/registry_delete_mstsc_history_cleared.yml](rules/windows/registry/registry_delete/registry_delete_mstsc_history_cleared.yml)
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml](rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml)
- [rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml](rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml)
- [rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_index_value_removal.yml](rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_index_value_removal.yml)
- [rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_sd_value_removal.yml](rules/windows/registry/registry_delete/registry_delete_schtasks_hide_task_via_sd_value_removal.yml)
- [rules/windows/registry/registry_event/registry_event_susp_atbroker_change.yml](rules/windows/registry/registry_event/registry_event_susp_atbroker_change.yml)
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml](rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml)
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml](rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml)
- [rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml](rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml)

</details>



This page documents cross-platform techniques used in Sigma rules to detect various attack patterns, tools, and tactics across different systems. It outlines the methodologies used to create effective detection rules and how they align with attacker techniques. For information about specific Windows detection rules, see [Windows Detection Rules](#3).

## Overview of Attack Detection in Sigma

Sigma provides a framework for writing detection rules that identify malicious or suspicious behavior across various systems. These detection techniques are aligned with the MITRE ATT&CK framework and focus on detecting activities at different stages of the attack lifecycle.

```mermaid
flowchart TD
    A["Attack Detection Techniques"] --> B["Indicator-Based Detection"]
    A --> C["Behavioral Detection"]
    A --> D["Contextual Detection"]
    
    B --> B1["Binary/Tool Detection"]
    B --> B2["Command Line Patterns"]
    B --> B3["Registry Modifications"]
    
    C --> C1["Process Chain Analysis"]
    C --> C2["Parent-Child Relationships"]
    C --> C3["Execution Flow Analysis"]
    
    D --> D1["Environmental Context"]
    D --> D2["User Activity Context"]
    D --> D3["System State Analysis"]
    
    B1 --> B1a["Known Malware Signatures"]
    B1 --> B1b["PUA/Tool Detection"]
    
    B2 --> B2a["Suspicious Parameter Usage"]
    B2 --> B2b["Obfuscation Techniques"]
    
    B3 --> B3a["Persistence Mechanisms"]
    B3 --> B3b["Defense Evasion Techniques"]
```

Sources:
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:1-52]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:1-55]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:1-146]()

## Detection by Attack Phase

Sigma rules are often organized according to the MITRE ATT&CK framework, which maps adversary tactics and techniques. The detection techniques target specific phases of an attack:

```mermaid
graph LR
    A["Attack Phases"] --> B["Initial Access"]
    A --> C["Execution"]
    A --> D["Persistence"]
    A --> E["Privilege Escalation"]
    A --> F["Defense Evasion"]
    A --> G["Credential Access"]
    A --> H["Lateral Movement"]
    
    subgraph "Detection Methods"
        B --> B1["Web Shell Detection<br>Phishing Document Detection"]
        
        C --> C1["Command Line Pattern Analysis<br>Script Execution Detection"]
        
        D --> D2["Registry Autorun Keys Monitoring<br>Scheduled Task Creation<br>Logon Script Detection"]
        
        E --> E1["UAC Bypass Detection<br>Service Installation Monitoring"]
        
        F --> F1["AMSI Bypass Detection<br>Event Log Clearing<br>Security Tool Disabling"]
        
        G --> G1["Mimikatz Detection<br>LSASS Access Monitoring<br>Credential Dumping"]
        
        H --> H1["PsExec Usage<br>Remote PowerShell<br>RDP Connection Analysis"]
    end
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:16-18]()
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:10-18]()
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:10-13]()
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml:12-13]()

## Common Detection Techniques

### Tool-Based Detection

Sigma rules frequently target specific tools used by attackers. For example, Mimikatz is a widely-used credential dumping tool that leaves specific artifacts:

```
# Example from Mimikatz detection rule
detection:
    keywords:
        - 'dpapi::masterkey'
        - 'kerberos::golden'
        - 'lsadump::'
        - 'sekurlsa::'
        - 'privilege::debug'
```

Similarly, detection rules for SysInternals tools abuse focus on registry artifacts created upon execution:

```
# Detection for SysInternals tools execution
detection:
    selection:
        EventType: CreateKey
        TargetObject|contains:
            - '\Active Directory Explorer'
            - '\Handle'
            - '\ProcDump'
            - '\PsExec'
        TargetObject|endswith: '\EulaAccepted'
```

Sources:
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:22-46]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:22-51]()
- [rules/windows/registry/registry_add/registry_add_pua_sysinternals_susp_execution_via_eula.yml:22-36]()

### Registry Modification Detection

Registry modifications are a common technique used for persistence, defense evasion, and other malicious activities:

#### Persistence via Registry Autorun Keys

```
# Detection for autorun keys modification
detection:
    current_version_keys:
        TargetObject|contains:
            - '\Run\'
            - '\RunOnce\'
            - '\RunOnceEx\'
            - '\RunServices\'
```

#### Defense Evasion via AMSI Disabling

```
# Detection for AMSI provider removal
detection:
    selection:
        EventType: DeleteKey
        TargetObject|endswith:
            - '{2781761E-28E0-4109-99FE-B9D127C57AFE}' # IOfficeAntiVirus
            - '{A7C452EF-8E9F-42EB-9F2B-245613CA0DC9}' # ProtectionManagement.dll
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:25-47]()
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml:17-23]()
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:17-20]()
- [rules/windows/registry/registry_set/registry_set_exploit_guard_susp_allowed_apps.yml:17-27]()

### Suspicious Process Creation Patterns

Process creation monitoring detects the execution of suspicious commands, tools, or patterns:

```
# Detection for suspicious MSHTA execution
detection:
    selection_img:
        - Image|endswith: '\mshta.exe'
        - OriginalFileName: 'MSHTA.EXE'
    selection_susp:
        ParentImage|endswith:
            - '\cmd.exe'
            - '\powershell.exe'
            - '\wscript.exe'
        CommandLine|contains:
            - '\AppData\Local\'
            - 'C:\ProgramData\'
            - 'C:\Users\Public\'
```

Sources:
- [rules/windows/process_creation/proc_creation_win_mshta_susp_pattern.yml:19-50]()
- [rules/windows/process_creation/proc_creation_win_registry_logon_script.yml:16-21]()

## Platform-Specific Detection Approaches

### Windows Detection Techniques

Windows detection techniques leverage various data sources:

| Data Source | Detection Focus | Example Technique |
|-------------|-----------------|-------------------|
| Registry Events | Persistence, Defense Evasion | Monitoring registry modifications in autorun locations |
| Process Creation | Execution, Defense Evasion | Analysis of command line arguments and parent-child process relationships |
| File System Events | Persistence, Defense Evasion | Monitoring critical system directories for unexpected file creation |
| Windows Logs | Authentication, Lateral Movement | Analysis of authentication events and remote access patterns |

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:19-21]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml:19-21]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:18-20]()

### COM Object Hijacking Detection

COM object hijacking is a persistence technique detected through registry monitoring:

```
# Detection for COM object hijacking
detection:
    selection:
        EventType: 'CreateKey'
        TargetObject|contains|all:
            - 'HKU\'
            - 'Classes\CLSID\'
            - '\TreatAs'
```

Sources:
- [rules/windows/registry/registry_add/registry_add_persistence_com_key_linking.yml:16-22]()
- [rules/windows/registry/registry_delete/registry_delete_removal_com_hijacking_registry_key.yml:22-25]()

## Advanced Detection Implementation Patterns

The implementation of detection logic in Sigma rules follows several patterns that balance detection effectiveness with false positive reduction:

```mermaid
graph TD
    A["Detection Logic Patterns"] --> B["Selection-Based Detection"]
    A --> C["Selection-Filter Pattern"]
    A --> D["Multi-Condition Detection"]
    
    B --> B1["Selection Only<br>- Simple indicators<br>- Very specific patterns"]
    
    C --> C1["Selection With Filters<br>- Common technique with specific exclusions<br>- Reduces false positives"]
    
    D --> D1["Multiple Selection Conditions<br>- Complex detection scenarios<br>- Behavioral patterns"]
    
    subgraph "Example: Registry Modification Detection"
        E["registry_set rule"] --> F["Selection: Registry Path"]
        E --> G["Selection: Registry Keys"]
        E --> H["Filters: Legitimate Software"]
        
        F --> I["registry_set_asep_reg_keys_modification_currentversion.yml"]
        
        G --> I
        
        H --> I
    end
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:23-141]()
- [rules/windows/registry/registry_delete/registry_delete_removal_amsi_registry_key.yml:17-23]()
- [rules/windows/registry/registry_add/registry_add_persistence_logon_scripts_userinitmprlogonscript.yml:17-21]()

### Selection-Filter Pattern

The most common pattern in Sigma rules is the selection-filter pattern, which defines:

1. **Selection criteria** - The suspicious activity to detect
2. **Filter criteria** - Known legitimate activities that match the selection but are benign
3. **Condition** - Logical expression (typically `selection and not filter`)

Example from ASEP registry keys modification:

```yaml
detection:
    current_version_base:
        TargetObject|contains: '\SOFTWARE\Microsoft\Windows\CurrentVersion'
    current_version_keys:
        TargetObject|contains:
            - '\Run\'
            - '\RunOnce\'
            # ...more keys...
    filter_all:
        - Details: '(Empty)'
        - Image|endswith:
            - '\OneDriveSetup.exe'
            # ...more legitimate programs...
    condition: all of current_version_* and not 1 of filter_*
```

Sources:
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:23-141]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_wow6432node.yml:22-94]()

### False Positive Management

False positive management is critical for effective detection. Common techniques include:

1. **Specific exclusions** - Excluding known legitimate tools and behaviors
2. **Multi-condition matching** - Requiring multiple suspicious indicators
3. **Environmental context** - Adapting detection to specific environments

Example from Mimikatz detection:

```yaml
falsepositives:
    - Naughty administrators
    - AV Signature updates
    - Files with Mimikatz in their filename
level: high
```

Sources:
- [rules/windows/builtin/win_alert_mimikatz_keywords.yml:47-50]()
- [rules/windows/registry/registry_set/registry_set_asep_reg_keys_modification_currentversion.yml:142-144]()
- [rules/windows/process_creation/proc_creation_win_hktl_mimikatz_command_line.yml:52-53]()

## Targeted Malware Families

Some detection rules target specific malware families based on their known behaviors:

```yaml
# NetWire RAT detection
detection:
    selection:
        EventType: CreateKey
        TargetObject|contains: '\software\NetWire'
```

Sources:
- [rules/windows/registry/registry_add/registry_add_malware_netwire.yml:17-24]()

## Conclusion

Attack detection techniques in Sigma rules leverage a combination of indicator-based, behavioral, and contextual detection approaches. By focusing on common attack patterns and techniques across different phases of the attack lifecycle, Sigma provides comprehensive coverage for detecting malicious activities.

The use of a structured detection logic pattern (selection-filter) with careful false positive management enables effective detection while minimizing alert fatigue.