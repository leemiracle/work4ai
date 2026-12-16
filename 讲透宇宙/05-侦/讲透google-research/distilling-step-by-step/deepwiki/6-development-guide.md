<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/distilling-step-by-step · page 6 Development Guide · fetched 2026-11-24 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides essential information for contributors to the Distilling Step-by-Step project, including contribution workflows, licensing requirements, and development best practices. 

For technical system architecture details, see [System Architecture](#4). For usage instructions and running experiments, see [Usage Guide](#5).

## Project Licensing

The Distilling Step-by-Step project is released under the Apache License 2.0, which allows for both commercial and non-commercial use with attribution requirements.

### License Terms

The project uses the Apache License 2.0, which provides:

- **Freedom to use**: The software can be used for any purpose, including commercial applications
- **Freedom to modify**: You can modify the source code to suit your needs
- **Freedom to distribute**: You can distribute original or modified versions
- **Patent protection**: Contributors grant patent licenses for their contributions
- **Attribution requirement**: You must include the license and attribution notices

Key obligations include:
- Retain copyright, patent, trademark, and attribution notices
- Include a copy of the license with distributions
- Indicate if you modified the files
- Include the NOTICE file if one exists

**Sources:** [LICENSE:1-202]()

## Contribution Process

Contributing to the project requires following Google's standard open source contribution workflow with specific requirements for this research project.

### Contributor License Agreement

All contributions must be accompanied by a signed Contributor License Agreement (CLA):

1. **Individual contributors**: Sign the CLA if you haven't previously signed one for Google projects
2. **Corporate contributors**: Ensure your employer has signed the appropriate corporate CLA
3. **Existing Google CLA holders**: No additional action needed if you've previously signed for other Google projects

Visit the [Google CLA portal](https://cla.developers.google.com/) to check your status or sign a new agreement.

### Code Review Workflow

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Implement Changes"]
    C --> D["Write/Update Tests"]
    D --> E["Run Local Validation"]
    E --> F["Commit Changes"]
    F --> G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["CLA Verification"]
    I --> J["Code Review"]
    J --> K{"Review Approved?"}
    K -->|No| L["Address Feedback"]
    L --> C
    K -->|Yes| M["Merge to Main"]
    
    subgraph "Review Requirements"
        N["Community Guidelines Check"]
        O["Technical Review"]
        P["Documentation Review"]
    end
    
    J --> N
    J --> O
    J --> P
```

The contribution workflow follows GitHub's standard pull request model:

1. **Fork and branch**: Create a fork and feature branch for your changes
2. **Implementation**: Make your changes following the project's coding standards
3. **Testing**: Ensure all tests pass and add new tests for new functionality
4. **Pull request**: Submit a pull request with clear description of changes
5. **Review**: All submissions require review, including those from project members
6. **Iteration**: Address reviewer feedback until approval is granted

**Sources:** [CONTRIBUTING.md:26-34]()

### Community Guidelines

All interactions must follow [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which emphasize:

- **Respectful communication**: Be considerate and respectful in all interactions
- **Constructive feedback**: Provide helpful, actionable feedback during reviews
- **Inclusive environment**: Welcome contributors from all backgrounds and experience levels
- **Professional conduct**: Maintain professional standards in all project communications

**Sources:** [CONTRIBUTING.md:21-24]()

## Development Environment Setup

Setting up a development environment involves configuring the Python environment, installing dependencies, and understanding the codebase structure.

### Development Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        A["Python 3.8+"]
        B["PyTorch"]
        C["HuggingFace Transformers"]
        D["HuggingFace Datasets"]
    end
    
    subgraph "Development Tools"
        E["Git"]
        F["GitHub CLI (optional)"]
        G["Testing Framework"]
        H["Code Formatting"]
    end
    
    subgraph "Project Structure"
        I["run.py - Main Entry Point"]
        J["data_utils.py - Dataset Processing"]
        K["train_utils.py - Training Infrastructure"]
        L["model_utils.py - Multi-task Components"]
        M["metrics.py - Evaluation"]
    end
    
    A --> B
    A --> C
    A --> D
    E --> F
    
    I --> J
    I --> K
    I --> L
    I --> M
```

For detailed installation instructions, see [Installation and Setup](#2).

**Sources:** Based on system architecture analysis from diagrams

## Codebase Organization for Contributors

Understanding the codebase structure is essential for effective contributions. The system follows a modular architecture with clear separation of concerns.

### Core Module Structure

| Module | Primary Classes/Functions | Responsibility |
|--------|---------------------------|----------------|
| `run.py` | `main()`, argument parsing | Main execution pipeline and configuration |
| `data_utils.py` | `CQADatasetLoader`, `SVAMPDatasetLoader`, `ESNLIDatasetLoader` | Dataset loading and preprocessing |
| `train_utils.py` | `TaskPrefixTrainer`, `train_and_evaluate()` | Training orchestration and model management |
| `model_utils.py` | `TaskPrefixDataCollator`, multi-task loss functions | Multi-task learning components |
| `metrics.py` | accuracy computation functions | Evaluation metrics and validation |

### Development Workflow Integration

```mermaid
flowchart LR
    subgraph "Local Development"
        A["Clone Fork"]
        B["Install Dependencies"]
        C["Run Tests"]
        D["Make Changes"]
    end
    
    subgraph "Testing Pipeline"
        E["Unit Tests"]
        F["Integration Tests"]
        G["Example Runs"]
    end
    
    subgraph "Validation Commands"
        H["python run.py --help"]
        I["python run.py --dataset cqa --mode finetuning"]
        J["python run.py --dataset svamp --mode distillation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

### Key Development Areas

**Data Processing Contributions:**
- Extend dataset loaders in `data_utils.py` for new datasets
- Modify tokenization strategies for different model architectures
- Enhance LLM prediction integration workflows

**Model Architecture Contributions:**
- Extend `TaskPrefixTrainer` in `train_utils.py` for new training modes
- Modify loss computation in `model_utils.py` for different multi-task objectives
- Add new evaluation metrics in `metrics.py`

**Infrastructure Contributions:**
- Enhance configuration management in `run.py`
- Improve training orchestration in `train_utils.py`
- Add support for new model architectures

**Sources:** Based on architectural analysis and file structure examination

## Best Practices for Contributors

### Code Quality Standards

1. **Documentation**: All public functions and classes must include docstrings
2. **Type hints**: Use Python type annotations for function signatures
3. **Error handling**: Implement appropriate error handling and validation
4. **Testing**: Include unit tests for new functionality
5. **Configuration**: Make new features configurable through command-line arguments

### Research Code Considerations

This is a research codebase with specific considerations:

- **Reproducibility**: Ensure changes maintain experimental reproducibility
- **Baseline compatibility**: New features should not break existing baselines
- **Dataset handling**: Be careful with dataset modifications that could affect comparisons
- **Model checkpoints**: Consider backward compatibility with existing trained models

### Submission Guidelines

When submitting contributions:

1. **Clear descriptions**: Provide detailed pull request descriptions explaining the purpose and impact of changes
2. **Test coverage**: Include tests that validate the new functionality
3. **Documentation updates**: Update relevant documentation for new features
4. **Example usage**: Provide examples of how to use new features
5. **Performance considerations**: Document any performance implications

**Sources:** [CONTRIBUTING.md:1-34](), development best practices analysis

## Getting Help

For development questions and support:

1. **Documentation**: Review existing documentation in this wiki
2. **Issues**: Check existing GitHub issues for similar problems
3. **Community**: Follow community guidelines when asking questions
4. **Code review**: Use the pull request process for technical discussions

Remember that this is a research project, so contributions should align with the research goals of advancing step-by-step distillation methodologies.

**Sources:** [CONTRIBUTING.md:21-34]()