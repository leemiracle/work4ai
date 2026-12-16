<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/MobileLLM · page 6 Licensing and Community Guidelines · fetched 2026-11-26 -->

# Licensing and Community Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides comprehensive information about the licensing terms, acceptable use policies, code of conduct, and contribution guidelines for the MobileLLM project. These legal and community frameworks govern how the MobileLLM codebase can be used, modified, distributed, and contributed to.

## License Overview

MobileLLM is released under the FAIR Noncommercial Research License, a specific license developed by Meta for research materials. This license allows noncommercial research use while restricting commercial applications.

```mermaid
graph TD
    A["MobileLLM Repository"]
    B["FAIR Noncommercial Research License"]
    C["FAIR Acceptable Use Policy"]
    D["Code of Conduct"]
    E["Contribution Guidelines"]
    
    A -->|"governed by"| B
    B -->|"incorporates"| C
    A -->|"enforces"| D
    A -->|"defines"| E
```

Sources: [LICENSE:1-119](), [CODE_OF_CONDUCT.md:1-80](), [CONTRIBUTING.md:1-31]()

## FAIR Noncommercial Research License

The FAIR Noncommercial Research License is a specific license designed for Meta's research materials that permits noncommercial research use while prohibiting commercial applications.

### License Terms

| Term | Description |
|------|-------------|
| Research Materials | Documentation, models, software, algorithms, model code, weights, inference code, training code, fine-tuning code, and demonstration materials |
| Noncommercial Research Uses | Research, development, education, processing, or analysis that is not primarily intended for commercial advantage or monetary compensation |
| Grant of Rights | Non-exclusive, worldwide, non-transferable and royalty-free limited license to use, reproduce, distribute, copy, create derivative works, and make modifications |
| License Duration | From acceptance until termination (which can occur if license terms are breached) |

### Key License Restrictions

```mermaid
flowchart TD
    A["Using MobileLLM"]
    B{"Is it for\nNoncommercial\nResearch?"}
    C["Permitted Use"]
    D["Prohibited Use"]
    E{"Complies with\nAcceptable\nUse Policy?"}
    F{"Redistributes\nunder same\nlicense?"}
    
    A --> B
    B -->|"Yes"| E
    B -->|"No"| D
    E -->|"Yes"| F
    E -->|"No"| D
    F -->|"Yes"| C
    F -->|"No"| D
```

Sources: [LICENSE:1-54]()

The license specifically:

1. **Prohibits commercial use**: You may not use MobileLLM in connection with any commercial use or for any use other than Noncommercial Research Uses.

2. **Requires attribution**: When publishing research results, you must acknowledge the use of MobileLLM.

3. **Requires compliance with laws**: Usage must comply with applicable laws and regulations including Trade Control Laws.

4. **Mandates same-terms redistribution**: Any redistribution must be under the same license terms.

5. **Disclaims warranties**: The materials are provided "as is" without warranties of any kind.

6. **Limits liability**: Meta is not liable for any direct or indirect damages arising from use of the materials.

Sources: [LICENSE:24-44]()

## FAIR Acceptable Use Policy

The Acceptable Use Policy is incorporated into the license agreement and prohibits using the Research Materials for harmful purposes.

### Prohibited Uses

The policy explicitly prohibits using MobileLLM to:

1. **Violate laws or others' rights**, including:
   - Promoting illegal activities (violence, terrorism, exploitation)
   - Harassing or abusing individuals
   - Discriminating against individuals
   - Unauthorized practice of professional services
   - Infringing on third-party rights

2. **Create risks of harm to individuals**, including:
   - Military or warfare applications
   - Weapons development
   - Critical infrastructure operation
   - Self-harm or harm to others

3. **Deceive or mislead others**, including:
   - Generating fraud or disinformation
   - Creating defamatory content
   - Impersonating individuals
   - Misrepresenting AI outputs as human-generated

Sources: [LICENSE:55-115]()

### Reporting Violations

Violations of the Acceptable Use Policy can be reported through the form provided in the license.

Sources: [LICENSE:116-119]()

## Code of Conduct

The Code of Conduct establishes standards for participation in the MobileLLM community to create a harassment-free experience for everyone.

```mermaid
graph LR
    A["Project Participation"]
    B["Positive Behaviors"]
    C["Unacceptable Behaviors"]
    D["Enforcement Process"]
    
    A -->|"guided by"| B
    A -->|"prohibits"| C
    C -->|"triggers"| D
    
    subgraph "Code of Conduct"
        B
        C
        D
    end
```

Sources: [CODE_OF_CONDUCT.md:1-80]()

### Standards of Behavior

**Positive behaviors** that contribute to a welcoming environment include:
- Using inclusive language
- Respecting different viewpoints
- Accepting constructive criticism
- Showing empathy toward community members

**Unacceptable behaviors** include:
- Using sexualized language or imagery
- Trolling or derogatory comments
- Harassment (public or private)
- Publishing others' private information
- Inappropriate conduct in professional settings

Sources: [CODE_OF_CONDUCT.md:12-32]()

### Scope and Enforcement

- The Code of Conduct applies to all project spaces and when representing the project
- Violations can be reported to opensource-conduct@meta.com
- All complaints will be reviewed and investigated confidentially
- Project maintainers who don't follow or enforce the Code of Conduct may face repercussions

Sources: [CODE_OF_CONDUCT.md:46-70]()

## Contributing to MobileLLM

The contribution guidelines outline how to contribute to the MobileLLM project effectively.

```mermaid
flowchart TD
    A["Decide to Contribute"]
    B["Fork Repository"]
    C["Create Branch"]
    D["Make Changes"]
    E["Add Tests"]
    F["Update Documentation"]
    G["Run Tests"]
    H["Submit Pull Request"]
    I["Complete CLA"]
    J["Review Process"]
    K["Changes Accepted"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J -->|"Approved"| K
    J -->|"Needs work"| D
```

Sources: [CONTRIBUTING.md:1-31]()

### Pull Request Process

1. Fork the repository and create a branch from `main`
2. Add tests for new code
3. Update documentation for API changes
4. Ensure tests pass
5. Make sure code lints properly
6. Complete the Contributor License Agreement (CLA)

Sources: [CONTRIBUTING.md:5-13]()

### Contributor License Agreement

- Contributors must complete the CLA at https://code.facebook.com/cla
- This only needs to be done once to work on any of Meta's open source projects
- By contributing, you agree that your contributions will be licensed under the same license as the project

Sources: [CONTRIBUTING.md:15-19](), [CONTRIBUTING.md:29-31]()

### Issue Reporting

- GitHub issues are used to track public bugs
- Issue descriptions should be clear with sufficient instructions to reproduce
- Security bugs should be reported through Meta's bug bounty program rather than public issues

Sources: [CONTRIBUTING.md:21-27]()

## License Implications for Development

When developing with or contributing to MobileLLM, it's important to understand the licensing implications:

1. **Derivative Works**: While you own derivative works you create, they must be distributed under the same license terms.

2. **License Termination**: The license terminates if you initiate litigation against Meta alleging that the Research Materials constitute infringement.

3. **Indemnification**: You must indemnify Meta against third-party claims arising from your use or distribution of the Research Materials.

Sources: [LICENSE:44-48]()

## Relationship Between Guidelines

```mermaid
graph TB
    subgraph "Legal Framework"
        A["FAIR Noncommercial Research License"]
        B["FAIR Acceptable Use Policy"]
        D["Contributor License Agreement"]
    end
    
    subgraph "Community Framework"
        C["Code of Conduct"]
        E["Contribution Guidelines"]
    end
    
    F["MobileLLM Repository"]
    
    F -->|"governed by"| A
    A -->|"incorporates"| B
    F -->|"enforces"| C
    E -->|"requires"| D
    F -->|"follows"| E
```

Sources: [LICENSE:1-119](), [CODE_OF_CONDUCT.md:1-80](), [CONTRIBUTING.md:1-31]()

The license, acceptable use policy, code of conduct, and contribution guidelines work together to create a framework that enables research use while protecting against misuse and ensuring a positive community environment for contributors.