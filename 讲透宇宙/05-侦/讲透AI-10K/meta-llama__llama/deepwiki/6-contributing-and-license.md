<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama · page 6 Contributing and License · fetched 2026-11-19 -->

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides essential information for contributors to the Llama 2 repository and explains the licensing terms that govern its use. It covers the contribution process, code of conduct guidelines, and the Llama 2 Community License Agreement terms.

## 1. Contributing to Llama 2

Meta welcomes contributions to the Llama 2 project and aims to make the process as transparent and straightforward as possible. This section outlines how you can contribute to the project.

### 1.1 Pull Request Process

For bug-fixes or improvements to the core model, follow these steps:

1. Fork the repository and create your branch from `main`
2. Add tests for any new code
3. Update documentation for API changes
4. Ensure all tests pass
5. Ensure your code passes any linting requirements
6. Submit your pull request

For adding new features, additional platform support, or model use cases, consider contributing to the [llama-recipes repository](https://github.com/facebookresearch/llama-recipes) instead of the core Llama repository.

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Branch from main"]
    B --> C["Make Changes"]
    C --> D["Add Tests"]
    D --> E["Update Documentation"]
    E --> F["Run Tests"]
    F --> G["Submit Pull Request"]
    G --> H["CLA Check"]
    H --> I["Code Review"]
    I --> J["Merge to main"]
    
    C -.-> K["For new features/platform support"]
    K -.-> L["Contribute to llama-recipes repo instead"]
```

Sources: [CONTRIBUTING.md:5-17]()

### 1.2 Issues and Bug Reports

GitHub issues are used to track public bugs. When filing an issue:

1. Ensure your description is clear
2. Include sufficient instructions to reproduce the issue
3. For security bugs, use Meta's [bounty program](https://www.facebook.com/whitehat/) instead of filing a public issue

Sources: [CONTRIBUTING.md:27-33]()

## 2. Contributor License Agreement

Before your contributions can be accepted, you must sign Meta's Contributor License Agreement (CLA).

- The CLA needs to be completed only once for any of Meta's open source projects
- Complete your CLA at: https://code.facebook.com/cla
- By contributing to Llama, you agree that your contributions will be licensed under the LICENSE file in the root directory

```mermaid
flowchart LR
    A["Contributor"] --> B["Submit Contribution"]
    B --> C{"CLA Signed?"}
    C -->|"No"| D["Sign CLA at code.facebook.com/cla"]
    D --> E["CLA Check Passes"]
    C -->|"Yes"| E
    E --> F["Contribution Reviewed"]
    F --> G["Contribution Merged"]
```

Sources: [CONTRIBUTING.md:21-25](), [CONTRIBUTING.md:35-37]()

## 3. Code of Conduct

The Llama 2 project has adopted a Code of Conduct that all contributors are expected to adhere to. This ensures a positive and inclusive environment for everyone involved.

### 3.1 Core Principles

The Code of Conduct pledges to make participation a harassment-free experience for everyone, regardless of age, body size, disability, ethnicity, sex characteristics, gender identity, experience level, education, socio-economic status, nationality, appearance, race, religion, or sexual orientation.

Positive behaviors that are encouraged include:
- Using welcoming and inclusive language
- Respecting differing viewpoints
- Accepting constructive criticism
- Focusing on community benefit
- Showing empathy

Unacceptable behaviors include harassment, trolling, derogatory comments, unwelcome sexual attention, publishing others' private information, and other unprofessional conduct.

### 3.2 Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported by contacting the project team at opensource-conduct@meta.com. All complaints will be reviewed and investigated.

Project maintainers have the responsibility to clarify standards of acceptable behavior and take appropriate corrective action in response to unacceptable behavior.

Sources: [CODE_OF_CONDUCT.md:1-80]()

## 4. Llama 2 Community License Agreement

The Llama 2 models are released under the Llama 2 Community License Agreement, which governs the use, reproduction, distribution, and modification of the Llama Materials.

### 4.1 License Rights

The license grants users a non-exclusive, worldwide, non-transferable, and royalty-free limited license to:
- Use
- Reproduce
- Distribute
- Copy
- Create derivative works
- Make modifications to the Llama Materials

```mermaid
graph TD
    subgraph "License_Rights"
        A["Non-exclusive"] 
        B["Worldwide"]
        C["Non-transferable"]
        D["Royalty-free"]
    end
    
    subgraph "Permitted_Actions"
        E["Use"]
        F["Reproduce"]
        G["Distribute"]
        H["Copy"]
        I["Create derivative works"]
        J["Make modifications"]
    end
    
    K["Llama 2 Community License"] --> License_Rights
    K --> Permitted_Actions
```

Sources: [LICENSE:33-39]()

### 4.2 Redistribution Requirements

When redistributing Llama Materials:

1. You must provide a copy of the License Agreement to third parties
2. You must retain the attribution notice: "Llama 2 is licensed under the LLAMA 2 Community License, Copyright (c) Meta Platforms, Inc. All Rights Reserved."
3. Your use must comply with applicable laws and the Acceptable Use Policy
4. You cannot use Llama Materials or their outputs to improve other large language models (excluding Llama 2 or its derivatives)

Sources: [LICENSE:41-63]()

### 4.3 Commercial Use Considerations

Special requirements apply to organizations with large user bases:

- If your organization (or its affiliates) has more than 700 million monthly active users as of the Llama 2 release date, you must request a separate license from Meta
- Meta may grant this license at its sole discretion
- Without such license, organizations meeting this criterion are not authorized to use Llama Materials

This section aims to regulate usage by very large technology companies while allowing most commercial users to freely use the model.

```mermaid
flowchart TD
    A["Organization wants to use Llama 2"] --> B{"Monthly active users > 700M?"}
    B -->|"Yes"| C["Request special license from Meta"]
    C --> D{"License granted?"}
    D -->|"Yes"| E["Authorized to use under special terms"]
    D -->|"No"| F["Not authorized to use"]
    B -->|"No"| G["Authorized to use under Community License"]
```

Sources: [LICENSE:65-71]()

### 4.4 Intellectual Property

The license specifies important intellectual property considerations:

1. No trademark licenses are granted under this Agreement
2. For derivative works and modifications created by you, you own those derivatives (subject to Meta's ownership of the original Llama Materials)
3. If you institute litigation against Meta alleging that Llama Materials or outputs infringe on your intellectual property, your license terminates
4. You must indemnify Meta against third-party claims arising from your use or distribution of the Llama Materials

Sources: [LICENSE:91-111]()

### 4.5 Disclaimers and Limitations

The license includes standard disclaimers and limitations:

- The materials are provided "AS IS" without warranties
- Meta disclaims liability for lost profits or indirect, special, consequential, incidental, exemplary or punitive damages
- The license can be terminated if you breach its terms

Sources: [LICENSE:73-89](), [LICENSE:113-119]()

## 5. License and Contribution Relationships

The following diagram illustrates how the contribution process relates to the license terms and the overall Llama 2 ecosystem:

```mermaid
graph TD
    subgraph "Meta_Ownership"
        A["Llama 2 Core Model"] 
        B["Documentation"]
        C["Original Code"]
    end
    
    subgraph "Contributor_Ownership"
        D["Contributor Derivatives"]
        E["Modifications"]
        F["Extensions"]
    end
    
    subgraph "License_Terms"
        G["Use Restrictions"]
        H["Attribution Requirements"]
        I["Commercial Limitations"]
        J["IP Provisions"]
    end
    
    subgraph "Contribution_Process"
        K["Fork Repo"]
        L["Make Changes"]
        M["Sign CLA"]
        N["Submit PR"]
    end
    
    A --> D
    C --> E
    Contribution_Process --> Contributor_Ownership
    Contributor_Ownership -.-> Meta_Ownership
    Meta_Ownership --> License_Terms
    License_Terms --> Contributor_Ownership
```

Sources: [CONTRIBUTING.md:1-37](), [LICENSE:1-127]()

## 6. Summary

Contributing to Llama 2 requires following the established contribution guidelines and signing the Contributor License Agreement. The Llama 2 Community License Agreement provides fairly permissive terms for most users while restricting usage by very large organizations and prohibiting the use of Llama 2 to improve competing large language models.

Both contributions and usage must adhere to the Code of Conduct and Acceptable Use Policy to ensure a positive and safe environment for all community members.

Sources: [CONTRIBUTING.md:1-37](), [LICENSE:1-127](), [CODE_OF_CONDUCT.md:1-80]()