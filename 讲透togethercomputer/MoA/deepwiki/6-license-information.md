<!-- source: DeepWiki mcp.deepwiki.com · repo togethercomputer/MoA · page 6 License Information · fetched 2026-12-02 -->

# License Information

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides detailed information about the licensing terms and conditions that govern the MoA (Mixture-of-Agents) repository. Understanding these licenses is essential for users who intend to use, modify, distribute, or contribute to the MoA codebase.

## License Overview

The MoA repository uses a dual-licensing approach:

1. The main codebase is licensed under the **Apache License 2.0**
2. Training code components are licensed under the **MIT License**

```mermaid
graph TD
    subgraph "MoA Repository"
        subgraph "Main Codebase"
            direction LR
            core["Core Components"] 
            utils["Utility Functions"]
            demo["Interactive Demo"]
            eval["Evaluation Framework"]
        end
        
        subgraph "Training Code"
            direction LR
            train["Training Components"]
        end
    end
    
    apache["Apache License 2.0"] --> core
    apache --> utils
    apache --> demo
    apache --> eval
    
    mit["MIT License"] --> train
```

Sources: [LICENSE:1-203](), [LICENSE:204-224]()

## Apache License 2.0 (Main Codebase)

The primary components of the MoA repository, including the core implementation files, utilities, interactive demo, and evaluation framework, are licensed under the Apache License 2.0.

### Key Permissions

The Apache License 2.0 grants users the following rights:

| Permission | Description |
|------------|-------------|
| Use | Right to use the software for any purpose |
| Modification | Right to modify the software |
| Distribution | Right to distribute original or modified versions |
| Sublicensing | Right to apply different license terms to your modifications |
| Patent Use | Express grant of patent rights from contributors |

### Key Conditions

Using the Apache-licensed portions of MoA requires compliance with these conditions:

| Condition | Requirement |
|-----------|-------------|
| License Notice | Include a copy of the license with any distribution |
| State Changes | Include notices of any changes you made to files |
| Retain Attributions | Retain all copyright, patent, and attribution notices |
| Include NOTICE | If a NOTICE file exists, include its contents with distributions |

### Components Covered by Apache License 2.0

```mermaid
graph LR
    subgraph "Apache License 2.0 Coverage"
        direction TB
        moa["moa.py: Basic 2-layer MoA"]
        advanced["advanced-moa.py: Multi-layer MoA"]
        utilities["utils.py: Generation Utilities"]
        interactive["bot.py: Interactive CLI Demo"]
        eval["Evaluation Scripts"]
    end
```

Sources: [LICENSE:1-203]()

## MIT License (Training Code)

Training code components within the MoA repository are licensed under the MIT License, which is more permissive than the Apache License 2.0.

### Key Permissions and Conditions

| Permission | Description |
|------------|-------------|
| Commercial Use | May use the software for commercial purposes |
| Modification | May modify the software |
| Distribution | May distribute original or modified versions |
| Private Use | May use and modify the software privately |

| Condition | Requirement |
|-----------|-------------|
| License Notice | Include the original license and copyright notice with any distribution |

### Liability and Warranty

The MIT License explicitly states that the software is provided "AS IS", without warranty of any kind, and the authors or copyright holders cannot be held liable for any claims or damages.

Sources: [LICENSE:204-224]()

## License Compliance Guidelines

### Using MoA in Your Projects

When incorporating MoA into your own projects:

1. **For Apache-licensed components:**
   - Include a copy of the Apache License 2.0
   - State any modifications you've made to the files
   - Retain all copyright, patent, and attribution notices

2. **For MIT-licensed training code:**
   - Include the MIT license text and copyright notice

### Contributing to MoA

When contributing to the MoA repository:

1. Ensure your contributions comply with the appropriate license based on which part of the codebase you're modifying
2. By submitting contributions, you agree that your work will be licensed under the same terms as the files you're modifying

```mermaid
flowchart TD
    start["Want to use MoA?"]
    purpose{"What for?"}
    mainCode["Use Main Codebase"]
    trainCode["Use Training Code"]
    apacheLicense["Follow Apache License 2.0 Requirements"]
    mitLicense["Follow MIT License Requirements"]
    
    start --> purpose
    purpose -->|"Core Components, Utils, Demo, or Evaluation"| mainCode
    purpose -->|"Training Components"| trainCode
    mainCode --> apacheLicense
    trainCode --> mitLicense
    
    apacheLicense --> compliance["License Compliance"]
    mitLicense --> compliance
```

Sources: [LICENSE:1-224]()

## License Text References

The full text of both licenses can be found in the [LICENSE]() file at the root of the repository:

- Apache License 2.0: [LICENSE:1-203]()
- MIT License for training code: [LICENSE:204-224]()

It's recommended to review these licenses in full before using or contributing to the MoA repository.