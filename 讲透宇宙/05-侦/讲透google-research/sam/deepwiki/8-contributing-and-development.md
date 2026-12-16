<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/sam · page 8 Contributing and Development · fetched 2026-11-24 -->

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING](CONTRIBUTING)
- [LICENSE](LICENSE)
- [OWNERS](OWNERS)

</details>



This page provides essential information for developers who want to contribute to the SAM (Sharpness-Aware Minimization) research framework. It covers licensing requirements, contribution processes, development workflows, and project governance. For information about setting up the development environment and dependencies, see [Setup and Dependencies](#7). For an overview of the codebase structure, see [Package Structure and Organization](#6).

## License and Legal Requirements

The SAM project is licensed under the Apache License 2.0, which provides broad permissions for use, modification, and distribution while requiring proper attribution and license preservation.

### Apache License 2.0 Terms

The project uses the Apache License 2.0 as specified in [LICENSE:1-202](). Key provisions include:

| Permission | Requirement | Limitation |
|------------|-------------|------------|
| Commercial use | Include license and copyright notice | No warranty provided |
| Modification | State changes made to files | No liability for damages |
| Distribution | Include license with distributions | No trademark use |
| Patent use | Grant patent license for contributions | Patent litigation terminates license |

### Copyright and Attribution

When contributing code, you retain copyright to your contributions while granting the project permission to use and redistribute them under the Apache License terms [LICENSE:67-72]().

**Sources:** [LICENSE:1-202]()

## Contributing Process

All contributions to the SAM project must follow Google's standard contribution process, which includes legal agreements and code review requirements.

### Contributor License Agreement (CLA)

Before any code contributions can be accepted, contributors must sign a Contributor License Agreement (CLA) as specified in [CONTRIBUTING:6-17]():

```mermaid
graph TD
    A["Developer"] --> B{"CLA Signed?"}
    B -->|No| C["Sign CLA at cla.developers.google.com"]
    B -->|Yes| D["Submit Pull Request"]
    C --> D
    D --> E["Code Review Process"]
    E --> F{"Review Approved?"}
    F -->|No| G["Address Review Comments"]
    F -->|Yes| H["Merge to Main Branch"]
    G --> E
```

The CLA process ensures legal clarity for contributions:
- You retain copyright to your contributions
- Grants permission for the project to use and redistribute your code
- Generally only needs to be signed once across Google projects
- Applies to both individual and corporate contributors

### Code Review Requirements

All code submissions, including those from project members, require review through GitHub pull requests as outlined in [CONTRIBUTING:19-24]():

```mermaid
graph LR
    subgraph "Review Process"
        A["Pull Request"] --> B["Automated Checks"]
        B --> C["Peer Review"]
        C --> D["Owner Approval"]
        D --> E["Merge"]
    end
    
    subgraph "Project Owners"
        F["pierreforet"]
        G["akleiner"]
    end
    
    C --> F
    C --> G
    D --> F
    D --> G
```

**Sources:** [CONTRIBUTING:1-29](), [OWNERS:1-3]()

## Project Ownership and Governance

The SAM project follows a structured ownership model that determines review and approval authority for contributions.

### Project Owners

The project is maintained by two primary owners as defined in [OWNERS:1-2]():

| Owner | GitHub Username | Role |
|-------|----------------|------|
| Pierre Foret | `pierreforet` | Primary maintainer |
| Andreas Kleiner | `akleiner` | Co-maintainer |

### Review Authority

Project owners have the following responsibilities:
- Final approval authority for all pull requests
- Setting project direction and technical standards
- Ensuring compliance with contribution guidelines
- Maintaining code quality and research integrity

**Sources:** [OWNERS:1-3]()

## Development Workflow

Contributing to the SAM framework involves working with the core training pipeline, model implementations, and experimental configurations.

### Key Development Areas

```mermaid
graph TB
    subgraph "Core SAM Implementation"
        A["sam_jax/training_utils/flax_training.py"]
        B["SAM optimizer logic"]
    end
    
    subgraph "Model Architectures"
        C["sam_jax/imagenet_models/"]
        D["Model loading and fine-tuning"]
    end
    
    subgraph "Dataset Processing"
        E["sam_jax/datasets/dataset_source.py"]
        F["Augmentation policies"]
    end
    
    subgraph "Training Pipeline"
        G["sam_jax/train.py"]
        H["Experiment configuration"]
    end
    
    I["Contributor"] --> A
    I --> C
    I --> E
    I --> G
    
    A --> J["Performance Impact"]
    C --> K["Model Support"]
    E --> L["Data Quality"]
    G --> M["Usability"]
```

### Common Contribution Types

| Contribution Type | Primary Files | Review Focus |
|------------------|---------------|--------------|
| SAM Algorithm Improvements | `sam_jax/training_utils/flax_training.py` | Mathematical correctness, performance |
| New Model Architecture | `sam_jax/imagenet_models/` | Architecture validity, integration |
| Dataset Support | `sam_jax/datasets/` | Data pipeline correctness |
| Training Features | `sam_jax/train.py` | Configuration handling, usability |
| Augmentation Policies | `autoaugment/` | Experimental validation |

**Sources:** Inferred from codebase structure and diagrams

## Community Guidelines and Standards

The project follows Google's Open Source Community Guidelines to ensure a welcoming and productive development environment.

### Community Standards

All participants in the SAM project community must adhere to [Google's Open Source Community Guidelines](https://opensource.google/conduct/) as referenced in [CONTRIBUTING:26-29]():

- **Respectful Communication:** Maintain professional and constructive dialogue
- **Inclusive Environment:** Welcome contributors from diverse backgrounds
- **Collaborative Spirit:** Focus on shared goals of advancing SAM research
- **Technical Excellence:** Prioritize code quality and scientific rigor

### Quality Expectations

Given the research nature of the SAM framework, contributions should meet high standards for:
- **Experimental Validation:** New features should include appropriate benchmarks
- **Documentation:** Code changes should include clear documentation
- **Reproducibility:** Ensure experimental results can be replicated
- **Performance:** Maintain or improve training efficiency

**Sources:** [CONTRIBUTING:26-29]()

## Getting Help and Support

For developers needing assistance with contributions:

1. **Technical Questions:** Review existing documentation in pages [1](#1) through [7](#7)
2. **Setup Issues:** Consult [Setup and Dependencies](#7)
3. **Code Structure:** Reference [Package Structure and Organization](#6)
4. **GitHub Issues:** Use the project's GitHub issue tracker for bug reports and feature requests
5. **Pull Request Guidance:** Follow the process outlined in [CONTRIBUTING:19-24]()

The project maintainers are committed to supporting contributors while maintaining the high quality standards necessary for reproducible research.

**Sources:** [CONTRIBUTING:1-29]()