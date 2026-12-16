<!-- source: DeepWiki mcp.deepwiki.com · repo OpenBMB/MiniCPM-V · page 6 Community and Support · fetched 2026-11-26 -->

# Community and Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yaml](.github/ISSUE_TEMPLATE/bug_report.yaml)
- [.github/ISSUE_TEMPLATE/config.yaml](.github/ISSUE_TEMPLATE/config.yaml)
- [.github/ISSUE_TEMPLATE/feature_request.yaml](.github/ISSUE_TEMPLATE/feature_request.yaml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [assets/wechat-QR.jpeg](assets/wechat-QR.jpeg)
- [docs/wechat.md](docs/wechat.md)

</details>



This document outlines the community resources, project licensing, and support channels for the MiniCPM-V ecosystem. It serves as a high-level guide for users to engage with developers, report issues, and understand the terms of use for the MiniCPM model family.

For detailed information, see [Community Channels](#6.1) and [License and Usage Terms](#6.2).

## Community Channels

The MiniCPM-V project maintains a multi-layered support system ranging from real-time chat groups to formal issue tracking.

### Interactive Support
Users can engage with the core development team and other community members through the following channels:
*   **WeChat Discussion Group**: A primary hub for real-time discussion on MiniCPM-o and MiniCPM-V. Access is provided via a QR code in the repository.
*   **GitHub Issues**: The formal channel for reporting bugs and requesting features using standardized templates.
*   **HuggingFace Spaces**: Community-hosted demos and model repositories for direct testing.

For details, see [Community Channels](#6.1).

### Issue Reporting Workflow
The project uses structured GitHub Issue templates to streamline support for technical problems.

```mermaid
graph TD
    subgraph "Issue Submission Process"
        START["User Encounters Issue"] --> SEARCH{"Search Existing Issues/FAQ?"}
        SEARCH -- "Yes" --> SOLVED["Follow Existing Solution"]
        SEARCH -- "No" --> SELECT["Select Template"]
        
        SELECT --> BUG["Bug Report Template"]
        SELECT --> FEAT["Feature Request Template"]
        
        BUG --> INFO["Provide Environment, Steps, Behavior"]
        FEAT --> SUMM["Provide Summary, Examples, Drawbacks"]
        
        INFO --> SUBMIT["Submit to OpenBMB/MiniCPM-V"]
        SUMM --> SUBMIT
    end

    subgraph "Code Entities"
        TEMPLATE_BUG[".github/ISSUE_TEMPLATE/bug_report.yaml"]
        TEMPLATE_FEAT[".github/ISSUE_TEMPLATE/feature_request.yaml"]
        FAQ_DOC["FAQ.md"]
    end

    BUG -.-> TEMPLATE_BUG
    FEAT -.-> TEMPLATE_FEAT
    SEARCH -.-> FAQ_DOC
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:1-90](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-78](), [docs/wechat.md:1-7]()

## License and Usage Terms

The MiniCPM-V codebase and model weights are governed by specific licensing terms that balance open access with commercial considerations.

### Software Licensing
The source code in the repository is generally licensed under the **Apache License 2.0**. This allows for:
*   **Commercial Use**: You can use the code for commercial purposes.
*   **Modification**: You can modify the source code.
*   **Distribution**: You can distribute the code under the terms of the license.

### Model Weights and Commercial Usage
While the code is Apache 2.0, the model weights (e.g., MiniCPM-V 2.6, MiniCPM-o 2.6) may have additional usage terms. Users intending to use the models for commercial purposes should verify the specific requirements for the MiniCPM model family.

For details, see [License and Usage Terms](#6.2).

### Legal Entity Definitions
The project follows standard definitions for contributors and users to ensure legal clarity.

| Term | Definition in License | Code Reference |
| :--- | :--- | :--- |
| **Licensor** | The copyright owner or entity authorized by the owner. | [LICENSE:12-14]() |
| **Legal Entity** | The union of the acting entity and all controlling entities. | [LICENSE:15-21]() |
| **Contribution** | Any work of authorship intentionally submitted for inclusion. | [LICENSE:48-60]() |

```mermaid
graph LR
    subgraph "License Permissions"
        A["Apache 2.0"] --> B["Copyright Grant"]
        A --> C["Patent Grant"]
        A --> D["Redistribution Rights"]
    end

    subgraph "Requirements"
        D --> E["Include LICENSE file"]
        D --> F["Notice of Changes"]
        D --> G["Retain Attributions"]
    end
    
    subgraph "Code Entity Space"
        LICENSE_FILE["LICENSE"]
    end

    A --- LICENSE_FILE
```

Sources: [LICENSE:1-131]()

## Community Contributions

The MiniCPM-V project encourages community contributions to improve model performance and ecosystem compatibility.

### Contribution Channels
*   **Bug Reports**: Using `bug_report.yaml` to provide environment details (OS, Python, Transformers, PyTorch, CUDA).
*   **Feature Requests**: Using `feature_request.yaml` to propose new capabilities or integrations (e.g., vLLM, Ollama, llama.cpp).
*   **Pull Requests**: Direct code contributions to model architecture or training scripts.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yaml:60-75](), [.github/ISSUE_TEMPLATE/feature_request.yaml:1-7]()

---

