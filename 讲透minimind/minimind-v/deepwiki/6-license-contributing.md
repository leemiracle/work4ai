<!-- source: DeepWiki mcp.deepwiki.com · repo jingyaogong/minimind-v · page 6 License & Contributing · fetched 2026-11-26 -->

# License & Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LICENSE](LICENSE)

</details>



This page provides comprehensive information about the licensing terms of the MiniMind-V project and guidelines for contributing to its development. It covers the legal framework governing the use of the codebase, as well as the procedures and expectations for community contributions.

## License

MiniMind-V is licensed under the Apache License 2.0, an open-source license that balances freedom of use with appropriate protections and requirements.

### License Terms Overview

The following diagram illustrates the key aspects of the Apache License 2.0 as applied to MiniMind-V:

**Apache License 2.0 Structure**

```mermaid
graph TD
    subgraph "Apache_License_2.0"
        License["LICENSE File"] --> Permissions["Permissions"]
        License --> Conditions["Conditions"]
        License --> Limitations["Limitations"]
    end
    
    Permissions --> P1["Use for any purpose"]
    Permissions --> P2["Modify source code"]
    Permissions --> P3["Distribute original/modified versions"]
    Permissions --> P4["Use for commercial purposes"]
    
    Conditions --> C1["Include license copy"]
    Conditions --> C2["Document changes made to code"]
    Conditions --> C3["Preserve all notices"]
    
    Limitations --> L1["No trademark rights granted"]
    Limitations --> L2["No warranty provided"]
    Limitations --> L3["No liability accepted"]
```

Sources: [LICENSE:1-176]()

### What This Means for Users

- You are free to use, modify, and distribute MiniMind-V for both personal and commercial purposes [LICENSE:66-88]().
- You must include a copy of the license with any distribution [LICENSE:94-95]().
- You must cause any modified files to carry prominent notices stating that you changed the files [LICENSE:97-98]().
- You must retain all copyright, patent, and trademark notices [LICENSE:100-102]().
- The code is provided "as is" without warranties or guarantees [LICENSE:156-161]().

## Contributing to MiniMind-V

The MiniMind-V project welcomes contributions from the community. All contributors are expected to adhere to the project's technical standards and social guidelines.

### Development Workflow

```mermaid
flowchart LR
    subgraph "Contribution_Process"
        A["Fork Repository"] --> B["Clone Locally"]
        B --> C["Create Branch"]
        C --> D["Make Changes"]
        D --> E["Test Changes"]
        E --> F["Submit PR"]
        F --> G["Code Review"]
        G --> H["Merge to Main"]
    end

    subgraph "Development_Environment"
        Dev["System Setup"]
        Dev --> Python["Python 3.10.16"]
        Dev --> CUDA["CUDA 12.2"]
        Dev --> OS["Ubuntu 20.04"]
    end
```

Sources: [CODE_OF_CONDUCT.md:46-49]()

### Codebase Entry Points for Contributors

When contributing new features or fixes, it is important to target the correct functional modules:

| Component | Target File(s) | Role |
| :--- | :--- | :--- |
| **Model Definition** | `model/model_vlm.py` | Defines the `MiniMindVLM` class and integration of vision/language components. |
| **Language Backbone** | `model/model.py` | Contains the underlying `Transformer` and `Block` implementations. |
| **Training Logic** | `train_pretrain_vlm.py`, `train_sft_vlm.py` | Handles the training loops, loss calculation, and optimization. |
| **Data Loading** | `model/dataset_vlm.py` | Defines `VLMDataset` for processing image-text pairs. |
| **Inference** | `eval_vlm.py`, `web_demo_vlm.py` | Implementation of generation and interactive interfaces. |

Sources: [model/model_vlm.py:10-15](), [model/dataset_vlm.py:12-20](), [train_sft_vlm.py:1-50]()

## Code of Conduct

The MiniMind-V project follows the Contributor Covenant Code of Conduct (version 2.0), which establishes standards for participation in the community.

### Standards of Behavior

| Encouraged Behaviors | Prohibited Behaviors |
| :--- | :--- |
| Demonstrating empathy and kindness [CODE_OF_CONDUCT.md:20]() | Sexualized language or imagery [CODE_OF_CONDUCT.md:30]() |
| Respecting differing viewpoints [CODE_OF_CONDUCT.md:21]() | Trolling or insulting/derogatory comments [CODE_OF_CONDUCT.md:32]() |
| Giving/accepting constructive feedback [CODE_OF_CONDUCT.md:22]() | Public or private harassment [CODE_OF_CONDUCT.md:33]() |
| Focusing on community best interests [CODE_OF_CONDUCT.md:25-27]() | Publishing others' private information [CODE_OF_CONDUCT.md:34-35]() |

### Enforcement and Responsibilities

Community leaders (maintainers) are responsible for clarifying and enforcing standards of acceptable behavior [CODE_OF_CONDUCT.md:41-43](). They have the right to remove or reject comments, commits, code, and wiki edits that are not aligned with the Code of Conduct [CODE_OF_CONDUCT.md:46-49]().

**Enforcement Escalation**

```mermaid
stateDiagram-v2
    [*] --> Correction
    Correction --> Warning: Repeated behavior
    Warning --> TemporaryBan: Serious violation
    TemporaryBan --> PermanentBan: Pattern of violation
    
    Correction: Private written warning and clarity
    Warning: Warning with interaction restrictions
    TemporaryBan: Temporary exclusion from community
    PermanentBan: Permanent expulsion
```

Sources: [CODE_OF_CONDUCT.md:71-113]()

## Submission Guidelines

1. **Bug Reports**: Use the GitHub Issue tracker. Provide environment details (Python/CUDA versions) and a minimal reproducible example.
2. **Feature Requests**: Open an issue to discuss the proposal before implementation.
3. **Pull Requests**:
    - Ensure code follows existing style (e.g., use of `torch.nn` modules).
    - Update documentation/wiki if the change affects public APIs or configuration parameters.
    - Ensure all tests pass in the specified development environment.

Sources: [CODE_OF_CONDUCT.md:46-49](), [LICENSE:48-60]()

---

