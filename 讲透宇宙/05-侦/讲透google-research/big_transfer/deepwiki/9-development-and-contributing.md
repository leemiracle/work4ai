<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_transfer · page 9 Development and Contributing · fetched 2026-11-24 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This document provides guidelines for contributing to the Big Transfer (BiT) repository, including development workflows, project structure orientation, and legal requirements. It covers the contribution process across the multi-framework codebase and community standards.

For installation and dependency setup instructions, see [Installation and Dependencies](#8). For specific framework implementation details, see [Framework Implementations](#3).

## Legal Requirements

### Contributor License Agreement

All contributions to this project must be accompanied by a Contributor License Agreement (CLA). The CLA retains copyright with the contributor while granting Google permission to use and redistribute contributions as part of the project.

Contributors need to submit a CLA at https://cla.developers.google.com/. Generally, you only need to submit a CLA once across Google open source projects - if you've previously submitted one for another Google project, you likely don't need to submit another.

**Sources: [CONTRIBUTING.md:6-17]()**

### License

The project is licensed under Apache License 2.0, which governs the terms for use, reproduction, and distribution of the work and any derivative contributions.

**Sources: [LICENSE:1-203]()**

## Development Workflow

### Code Review Process

All submissions, including those by project members, require code review through GitHub pull requests. No direct commits to the main branch are permitted.

The standard workflow follows these steps:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Fork as Forked Repository  
    participant PR as Pull Request
    participant Review as Code Review
    participant Main as Main Repository

    Dev->>Fork: "Clone and create feature branch"
    Dev->>Fork: "Implement changes"
    Dev->>Fork: "Commit and push changes"
    Dev->>PR: "Create pull request"
    PR->>Review: "Trigger review process"
    Review->>Dev: "Request changes (if needed)"
    Dev->>Fork: "Address review feedback"
    Review->>Main: "Approve and merge"
```

**Sources: [CONTRIBUTING.md:19-24]()**

### Git Configuration

The repository uses specific Git attributes for file handling:

| File Type | Configuration | Purpose |
|-----------|---------------|---------|
| `*.ipynb` | `linguist-documentation` | Jupyter notebooks treated as documentation |

**Sources: [.gitattributes:1-2]()**

### Ignored Files

The following files and directories are excluded from version control:

| Pattern | Description |
|---------|-------------|
| `*.npz` | NumPy archive files (model weights) |
| `__pycache__/` | Python bytecode cache directories |

**Sources: [.gitignore:1-3]()**

## Project Structure for Contributors

### Multi-Framework Architecture

The BiT repository implements three parallel framework implementations with shared infrastructure:

```mermaid
graph TD
    subgraph "Shared Infrastructure"
        BitCommon["bit_common.py<br/>Argument parsing & logging"]
        BitHyperRule["bit_hyperrule.py<br/>Hyperparameter rules"]
        InputPipeline["input_pipeline_tf2_or_jax.py<br/>Data preprocessing"]
    end
    
    subgraph "Framework Implementations"
        TF2Dir["bit_tf2/<br/>TensorFlow 2 implementation"]
        PyTorchDir["bit_pytorch/<br/>PyTorch implementation"] 
        JAXDir["bit_jax/<br/>JAX/Flax implementation"]
    end
    
    subgraph "Interactive Examples"
        ColabDir["colabs/<br/>Jupyter notebooks"]
    end
    
    subgraph "Core Components Per Framework"
        TrainPy["train.py<br/>Training orchestration"]
        ModelsPy["models.py<br/>Architecture definitions"]
        UtilsPy["Framework-specific utilities"]
    end
    
    BitCommon --> TF2Dir
    BitCommon --> PyTorchDir
    BitCommon --> JAXDir
    
    BitHyperRule --> TF2Dir
    BitHyperRule --> PyTorchDir
    BitHyperRule --> JAXDir
    
    InputPipeline --> TF2Dir
    InputPipeline --> JAXDir
    
    TrainPy --> TF2Dir
    TrainPy --> PyTorchDir
    TrainPy --> JAXDir
    
    ModelsPy --> TF2Dir
    ModelsPy --> PyTorchDir
    ModelsPy --> JAXDir
    
    UtilsPy --> TF2Dir
    UtilsPy --> PyTorchDir
    UtilsPy --> JAXDir
```

**Sources: [CONTRIBUTING.md:1-30](), [.gitattributes:1-2](), [.gitignore:1-3]()**

### Contribution Areas

Contributors can focus on different areas of the codebase:

| Component | Location | Description |
|-----------|----------|-------------|
| **Shared Infrastructure** | `bit_common.py`, `bit_hyperrule.py` | Cross-framework utilities and hyperparameter rules |
| **TensorFlow 2** | `bit_tf2/` | TF2-specific model implementations and training |
| **PyTorch** | `bit_pytorch/` | PyTorch-specific model implementations and utilities |
| **JAX/Flax** | `bit_jax/` | JAX/Flax-specific implementations with functional programming |
| **Data Pipeline** | `input_pipeline_tf2_or_jax.py` | Data loading and preprocessing (TF2/JAX) |
| **Interactive Examples** | `colabs/` | Jupyter notebooks for demonstration and tutorials |

### Framework-Specific Considerations

When contributing to framework-specific implementations:

```mermaid
graph LR
    subgraph "TensorFlow 2 Stack"
        TF2Train["bit_tf2/train.py"]
        TF2Models["bit_tf2/models.py<br/>ResNetV2 implementation"]
        TF2Norm["bit_tf2/normalization.py<br/>GroupNormalization layer"]
    end
    
    subgraph "PyTorch Stack"
        PyTorchTrain["bit_pytorch/train.py"]
        PyTorchModels["bit_pytorch/models.py<br/>ResNetV2 implementation"]
        PyTorchLB["bit_pytorch/lbtoolbox.py<br/>Utilities & profiling"]
        PyTorchFew["bit_pytorch/fewshot.py<br/>Few-shot sampling"]
    end
    
    subgraph "JAX/Flax Stack"
        JAXTrain["bit_jax/train.py"]
        JAXModels["bit_jax/models.py<br/>Functional ResNet"]
        JAXTF2JAX["bit_jax/tf2jax.py<br/>Weight conversion utilities"]
    end
    
    TF2Train --> TF2Models
    TF2Models --> TF2Norm
    
    PyTorchTrain --> PyTorchModels
    PyTorchTrain --> PyTorchLB
    PyTorchTrain --> PyTorchFew
    
    JAXTrain --> JAXModels
    JAXTrain --> JAXTF2JAX
```

**Sources: [CONTRIBUTING.md:1-30](), [.gitignore:1-3]()**

## Community Guidelines

### Code of Conduct

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for:

- **Respectful Communication**: Professional and constructive interactions
- **Inclusive Environment**: Welcoming to contributors from diverse backgrounds  
- **Collaborative Development**: Focus on technical merit and project improvement
- **Constructive Feedback**: Helpful and actionable code review comments

### Best Practices

When contributing to the multi-framework codebase:

1. **Consistency Across Frameworks**: Maintain similar APIs and behavior patterns across `bit_tf2/`, `bit_pytorch/`, and `bit_jax/` implementations
2. **Shared Infrastructure**: Leverage common utilities in `bit_common.py` and `bit_hyperrule.py` rather than duplicating logic
3. **Documentation**: Update relevant Jupyter notebooks in `colabs/` when adding new features
4. **Testing**: Ensure changes work across all supported frameworks where applicable

**Sources: [CONTRIBUTING.md:26-30]()**

## Development Environment Setup

### Repository Structure Understanding

Before contributing, familiarize yourself with the key directories and their purposes:

```mermaid
graph TD
    Root["big_transfer repository"]
    
    subgraph "Implementation Directories"
        BitTF2["bit_tf2/<br/>TensorFlow 2 implementation"]
        BitPyTorch["bit_pytorch/<br/>PyTorch implementation"]
        BitJAX["bit_jax/<br/>JAX/Flax implementation"]
    end
    
    subgraph "Shared Modules"
        SharedUtils["bit_common.py<br/>bit_hyperrule.py<br/>input_pipeline_tf2_or_jax.py"]
    end
    
    subgraph "Documentation & Examples"  
        Colabs["colabs/<br/>Interactive notebooks"]
        Contributing["CONTRIBUTING.md<br/>LICENSE"]
    end
    
    subgraph "Configuration"
        GitFiles[".gitignore<br/>.gitattributes"]
    end
    
    Root --> BitTF2
    Root --> BitPyTorch  
    Root --> BitJAX
    Root --> SharedUtils
    Root --> Colabs
    Root --> Contributing
    Root --> GitFiles
```

### File Exclusions

Be aware that model weight files (`*.npz`) and Python cache directories (`__pycache__/`) are excluded from version control. Contributors should not attempt to commit these files.

**Sources: [.gitignore:1-3](), [.gitattributes:1-2](), [CONTRIBUTING.md:1-30]()**