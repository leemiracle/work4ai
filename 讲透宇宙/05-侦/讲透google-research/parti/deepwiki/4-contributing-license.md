<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/parti · page 4 Contributing & License · fetched 2026-11-24 -->

# Contributing & License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/contributing.md](docs/contributing.md)

</details>



This document outlines the contribution guidelines and licensing information for the Parti (Pathways Autoregressive Text-to-Image) repository. For information about the model architecture and technical details, see [Overview](#1) and [Model Architecture](#1.1).

## Contribution Status

The Parti repository currently has specific limitations regarding external contributions.

```mermaid
flowchart TD
    A["Contribution Status"] --> B["Not Accepting Pull Requests"]
    A --> C["Contributor License Agreement Required"]
    A --> D["Google's Open Source Community Guidelines"]
    
    B --> B1["No external code contributions"]
    C --> C1["CLA must be signed via developers.google.com"]
    D --> D1["Code of conduct for participation"]
```

Sources: [docs/contributing.md:1-24]()

### Current Contribution Policy

As stated explicitly in the contribution guidelines, the Parti project is **not accepting pull requests** at this time. This means that while the code is open source and available for use according to the license terms, the maintainers are not currently incorporating community code contributions into the main repository.

```
We are not accepting pull requests at this time.
```

This limitation applies to code submissions but does not prevent users from:
- Forking the repository
- Using the code according to the license terms
- Creating derivative works (subject to license conditions)
- Reporting issues (though code fixes may not be merged)

Sources: [docs/contributing.md:3](), [docs/contributing.md:19]()

### Contributor License Agreement

Although pull requests are not being accepted currently, any future contributions to the project would require signing a Contributor License Agreement (CLA).

```mermaid
sequenceDiagram
    participant Contributor
    participant CLA as "CLA System"
    participant Google as "Google Repository"
    
    Contributor->>CLA: Visit CLA portal
    Note over Contributor,CLA: https://cla.developers.google.com/
    CLA->>Contributor: Present CLA terms
    Contributor->>CLA: Sign agreement
    CLA->>Google: Record CLA acceptance
    
    Note over Contributor,Google: CLA generally only needs to be submitted once
```

Key points about the CLA:
- Contributors retain copyright to their contributions
- The CLA gives Google permission to use and redistribute contributions
- A CLA only needs to be submitted once (even for different Google projects)
- Both individual and corporate CLAs are available

Sources: [docs/contributing.md:5-15]()

### Community Guidelines

All interactions related to this project must follow [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for respectful and constructive community participation.

Sources: [docs/contributing.md:21-24]()

## License Information

The Parti repository is licensed under the Apache License, Version 2.0, which is a permissive open source license.

```mermaid
flowchart TD
    License["Apache License 2.0"] --> Permissions["Permissions"]
    License --> Conditions["Conditions"]
    License --> Limitations["Limitations"]
    
    Permissions --> P1["Commercial use"]
    Permissions --> P2["Modification"]
    Permissions --> P3["Distribution"]
    Permissions --> P4["Patent use"]
    Permissions --> P5["Private use"]
    
    Conditions --> C1["License and copyright notice"]
    Conditions --> C2["State changes"]
    
    Limitations --> L1["Trademark use"]
    Limitations --> L2["Liability"]
    Limitations --> L3["Warranty"]
```

Sources: [LICENSE:1-202]()

### Key License Terms

The Apache License 2.0 grants users significant freedom to use and modify the code with some important conditions:

| Permission | Description |
|------------|-------------|
| Use and Modification | You can use, modify, and distribute the code |
| Commercial Use | You can use the code for commercial purposes |
| Patent Rights | The license provides an express grant of patent rights from contributors |
| Redistribution | You can redistribute the code in source or binary form |

| Requirement | Description |
|-------------|-------------|
| License Copy | Include a copy of the license with any distribution |
| Copyright Notice | Retain all copyright, patent, and attribution notices |
| Modification Notice | Clearly mark any modifications you make |
| NOTICE File | If present, include the NOTICE file with distributions |

| Limitation | Description |
|------------|-------------|
| Trademark Use | Does not grant permission to use trademarks of contributors |
| Warranty | No warranty or liability is provided |

Sources: [LICENSE:67-176]()

### License Application to Repository Components

The Apache License 2.0 applies to all components of the Parti repository, including:

```mermaid
flowchart LR
    License["Apache License 2.0"] --> Components["Repository Components"]
    
    Components --> ModelCode["Model Code"]
    Components --> Evaluation["Evaluation Framework"]
    Components --> Documentation["Documentation"]
    Components --> Benchmarks["PartiPrompts Benchmark"]
    
    ModelCode --> MC1["Text Encoder"]
    ModelCode --> MC2["Autoregressive Decoder"] 
    ModelCode --> MC3["ViT-VQGAN Tokenizer"]
    
    Evaluation --> E1["FID Score Implementation"]
    Evaluation --> E2["Benchmark Scripts"]
```

When using any component of the Parti repository, users must adhere to the terms of the Apache License 2.0, including maintaining copyright notices and documenting any changes made to the original code.

Sources: [LICENSE:1-202]()

## Relationship Between License and Contributions

The relationship between the Apache License 2.0 and the contribution process establishes the legal framework for the Parti project.

```mermaid
flowchart TD
    subgraph "License Framework"
        AL["Apache License 2.0"]
        CLA["Contributor License Agreement"]
        COND["License Conditions"]
    end
    
    subgraph "User Rights"
        USE["Use Rights"]
        MOD["Modification Rights"]
        DIST["Distribution Rights"] 
    end
    
    AL --> USE
    AL --> MOD
    AL --> DIST
    
    CLA --> CONTRIB["Contribution Process"]
    CONTRIB --> CURRENT["Currently Closed"]
    
    COND --> REQ["License Requirements"]
    REQ --> REQ1["Include License"]
    REQ --> REQ2["State Changes"]
    REQ --> REQ3["Retain Notices"]
```

Key points about this relationship:
- The Apache License 2.0 governs how the code can be used, regardless of contribution status
- The CLA would govern contributions if they were being accepted
- Users can create derivative works even without the ability to contribute back
- All derivative works must comply with the Apache License 2.0 terms

Sources: [LICENSE:131-137](), [docs/contributing.md:1-24]()

## Practical Implications for Users

Understanding how the license and contribution guidelines affect your use of the Parti repository:

| Use Case | Permitted | Requirements |
|----------|-----------|--------------|
| Using the code for research | Yes | Include license and attribution |
| Modifying the code | Yes | Document changes, include license |
| Distributing modified code | Yes | Include license, document changes |
| Contributing changes back | Not currently | N/A (not accepting PRs) |
| Commercial use | Yes | Include license and attribution |
| Patent implementation | Yes | Subject to license terms |

These practical implications help users understand what they can and cannot do with the Parti codebase while remaining compliant with the license terms.

Sources: [LICENSE:67-129](), [docs/contributing.md:3]()

## Contact Information

While the repository is not accepting direct code contributions, users with questions about the license or usage of the code should refer to:

1. The original repository: https://github.com/google-research/parti
2. Google's Open Source documentation: https://opensource.google/

For specific CLA information, visit: https://cla.developers.google.com/

Sources: [docs/contributing.md:10]()