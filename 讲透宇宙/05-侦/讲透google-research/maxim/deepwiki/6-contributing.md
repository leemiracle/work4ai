<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/maxim · page 6 Contributing · fetched 2026-11-24 -->

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides guidelines and information for contributing to the MAXIM project, a multi-axis MLP framework for image processing tasks. For information about using MAXIM models for specific image processing tasks, see [Using MAXIM](#4).

## Overview

MAXIM is an open-source project released under the Apache License 2.0. The project welcomes contributions from the community, including bug fixes, feature enhancements, documentation improvements, and more.

```mermaid
flowchart TD
    subgraph "Contribution Process"
        A["Fork Repository"] --> B["Set Up Environment"]
        B --> C["Make Changes"]
        C --> D["Test Changes"]
        D --> E["Submit Pull Request"]
        E --> F["Code Review"]
        F --> G["Merge"]
    end
```

Sources: [CONTRIBUTING.md:1-30]()

## Licensing and Legal Requirements

### Apache License 2.0

The MAXIM project is licensed under the Apache License 2.0, which allows for free use, modification, and distribution of the code, subject to certain conditions.

### Contributor License Agreement

All contributions to MAXIM must be accompanied by a Contributor License Agreement (CLA):

- You (or your employer) retain the copyright to your contribution
- The CLA gives Google permission to use and redistribute your contributions as part of the project
- If you've already submitted a CLA for another Google project, you generally don't need to submit a new one
- Visit https://cla.developers.google.com/ to see your current agreements or sign a new one

Sources: [CONTRIBUTING.md:6-17](), [LICENSE:1-202]()

## Development Setup

Before contributing to MAXIM, you need to set up your development environment:

```mermaid
flowchart LR
    subgraph "Development Environment Setup"
        A["Clone Repository"] --> B["Install Dependencies"]
        B --> C["Set Up Project"]
    end
    
    B --> |"pip install -r requirements.txt"| B1["Install Required Packages"]
    C --> |"pip install ."| C1["Install Project in Development Mode"]
```

### Required Steps

1. Fork and clone the repository
2. Install dependencies: `pip install -r requirements.txt`
3. Set up the project: `pip install .`

Sources: [README.md:67-78]()

## Repository Structure

Understanding the repository structure is essential for effective contributions:

```mermaid
flowchart TD
    subgraph "MAXIM Repository Structure"
        Root["github.com/google-research/maxim"] --> Docs["Documentation Files"]
        Root --> Setup["Setup Files"]
        Root --> MaximDir["maxim/"]
        
        Docs --> README["README.md"]
        Docs --> CONTRIBUTING["CONTRIBUTING.md"]
        Docs --> LICENSE["LICENSE"]
        
        Setup --> Requirements["requirements.txt"]
        Setup --> SetupPy["setup.py"]
        Setup --> Cog["cog.yaml"]
        
        MaximDir --> RunEval["run_eval.py"]
        MaximDir --> Predict["predict.py"]
        MaximDir --> ModelsDir["models/"]
        MaximDir --> ImagesDir["images/"]
        
        ModelsDir --> MaximModel["maxim.py"]
        ModelsDir --> ModelInit["__init__.py"]
        
        ImagesDir --> TaskDirs["Task-specific directories"]
    end
```

Sources: [README.md:61-101]()

## Contribution Workflow

### Creating Issues

Before submitting a contribution, consider opening an issue to discuss proposed changes, especially for larger modifications. This helps ensure your contribution aligns with the project's goals.

### Pull Request Process

The MAXIM project follows a standard GitHub pull request workflow:

1. **Fork the repository**: Create your own fork of the project
2. **Create a branch**: Make your changes in a new branch
3. **Make your changes**: Implement your feature or fix
4. **Test your changes**: Ensure your changes work as expected
5. **Submit a pull request**: Open a PR against the main repository
6. **Code review**: Address feedback from project maintainers
7. **Merge**: Once approved, your changes will be merged

All submissions, including those from project members, require review through GitHub pull requests.

```mermaid
flowchart LR
    subgraph "GitHub Pull Request Workflow"
        A["Fork Repository"] --> B["Create Branch"]
        B --> C["Make Changes"]
        C --> D["Test Changes"]
        D --> E["Submit PR"]
        E --> F["Code Review"]
        F --> G["Address Feedback"]
        G --> |"Changes Approved"| H["Merge PR"]
        G --> |"More Changes Needed"| F
    end
```

Sources: [CONTRIBUTING.md:19-24]()

## Code Standards and Guidelines

When contributing to MAXIM, please follow these guidelines:

### Documentation

- Document new features, APIs, or significant changes
- Use clear, concise language in comments and documentation
- Include examples where appropriate

### Code Style

While the repository doesn't explicitly define a code style guide, follow the conventions used in the existing codebase:
- Consistent indentation
- Meaningful variable and function names
- Clear comments for complex sections

### Testing

- Test your changes to ensure they work as expected
- For model modifications, verify performance on relevant datasets
- Include test cases for new features when possible

## Community Guidelines

The MAXIM project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize:

- Using welcoming and inclusive language
- Being respectful of differing viewpoints and experiences
- Gracefully accepting constructive criticism
- Focusing on what is best for the community

Sources: [CONTRIBUTING.md:26-30]()

## Acknowledgements

When contributing, consider that your work may be building upon or extending the work of others. The MAXIM repository acknowledges that it is built on other repositories including:
- vision_transformer
- musiq
- HiT
- MPRNet
- HINet

Your contributions should similarly respect and acknowledge prior work where applicable.

Sources: [README.md:234-236]()

## Alternative Implementations

If you're interested in contributing alternative implementations, note that there are already some community implementations available:

- PyTorch implementation: maxim-pytorch
- TensorFlow port: maxim-tf

These can serve as reference points for other implementation approaches.

```mermaid
flowchart LR
    subgraph "MAXIM Implementations"
        Original["MAXIM (Official)"] --- PyTorch["maxim-pytorch"]
        Original --- TensorFlow["maxim-tf"]
        Original --- NewImpl["Your Implementation"]
    end
```

Sources: [README.md:36-45]()