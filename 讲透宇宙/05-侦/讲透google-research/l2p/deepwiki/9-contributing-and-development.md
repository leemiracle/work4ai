<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/l2p · page 9 Contributing and Development · fetched 2026-11-24 -->

# Contributing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



This page provides an overview of how to contribute to the L2P/DualPrompt repository and guidelines for development work. This repository is a research codebase designed to reproduce published results for Learning-to-Prompt (L2P) and DualPrompt methods. Due to the need to maintain permanent compatibility with pre-trained model files and published results, the scope of contributions is intentionally limited.

For detailed contribution requirements and procedures, see [Contribution Guidelines](#9.1). For licensing terms, see [License](#9.2).

## Repository Nature and Contribution Scope

The L2P/DualPrompt repository is a **research artifact** rather than a general-purpose library. This fundamentally shapes what contributions can be accepted.

### Compatibility Constraints

The repository must maintain permanent compatibility with:
- Pre-trained ViT model checkpoint format ([ViT-B_16.npz]())
- Published experimental configurations in [configs/]()
- Model parameter structures in [models/vit.py](), [models/prompt.py](), and [models/prefix_attention.py]()
- Checkpoint loading logic in [libml/utils_vit.py]()

```mermaid
graph TB
    subgraph "Stable Components (High Compatibility Requirements)"
        PRETRAINED["Pre-trained ViT Checkpoint<br/>ViT-B_16.npz"]
        VIT["models/vit.py<br/>VisionTransformer class"]
        PROMPT["models/prompt.py<br/>Prompt class"]
        PREFIX["models/prefix_attention.py<br/>MultiHeadDotProductAttention"]
        UTILS["libml/utils_vit.py<br/>load_pretrained function"]
        CONFIGS["configs/*.py<br/>Published configurations"]
    end
    
    subgraph "Flexible Components (Can Accept Changes)"
        DOCS["Documentation<br/>README, comments"]
        INPUT["libml/input_pipeline.py<br/>Dataset loading"]
        AUG["libml/augment_ops.py<br/>Data augmentation"]
        HELPERS["Helper utilities<br/>Non-critical functions"]
    end
    
    PRETRAINED -->|"Must load correctly"| UTILS
    UTILS -->|"Must initialize"| VIT
    VIT -->|"Must maintain structure"| PROMPT
    VIT -->|"Must maintain structure"| PREFIX
    CONFIGS -->|"Must reproduce results"| VIT
    
    style PRETRAINED fill:#ffcccc
    style VIT fill:#ffcccc
    style PROMPT fill:#ffcccc
    style PREFIX fill:#ffcccc
    style UTILS fill:#ffcccc
    style CONFIGS fill:#ffcccc
```

**Sources:** [CONTRIBUTING.md:1-2]()

### Acceptable Contribution Types

| Contribution Type | Scope | Example |
|------------------|-------|---------|
| **Documentation** | High | Clarifying code comments, README improvements, wiki pages |
| **Refactoring** | Limited | Code reorganization that maintains API compatibility |
| **Bug Fixes** | Moderate | Fixes that don't alter model behavior or outputs |
| **Configuration Examples** | Moderate | New config files for experiments (non-breaking) |
| **Dataset Support** | Limited | Adding new datasets via [libml/input_pipeline.py]() |
| **Major Features** | Not Accepted | Changes to core model architecture or training algorithms |

**Sources:** [CONTRIBUTING.md:1-2]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant Contributor
    participant Fork as "Forked Repository"
    participant CLA as "Google CLA System<br/>cla.developers.google.com"
    participant PR as "GitHub Pull Request"
    participant Maintainer as "Repository Maintainer"
    participant Main as "Main Repository"
    
    Contributor->>CLA: 1. Sign Contributor License Agreement
    CLA-->>Contributor: CLA recorded
    
    Contributor->>Fork: 2. Fork repository
    Contributor->>Fork: 3. Create feature branch
    Contributor->>Fork: 4. Make changes<br/>(documentation, refactoring, etc.)
    
    Contributor->>Fork: 5. Test changes locally<br/>Run experiments to verify
    
    Contributor->>PR: 6. Submit Pull Request
    PR->>Maintainer: 7. Notify maintainer
    
    Maintainer->>PR: 8. Review code<br/>Check compatibility
    
    alt Changes requested
        Maintainer->>Contributor: Request modifications
        Contributor->>Fork: Make requested changes
        Contributor->>PR: Update PR
        Maintainer->>PR: Re-review
    end
    
    Maintainer->>Main: 9. Merge approved PR
    Main-->>Contributor: Contribution accepted
```

**Sources:** [CONTRIBUTING.md:4-10]()

### Step-by-Step Process

#### 1. Sign the Contributor License Agreement (CLA)

All contributions require a signed CLA. This legal agreement allows Google to use and redistribute your contributions while you retain copyright.

- Visit https://cla.developers.google.com/
- Sign the CLA (individual or corporate)
- CLA is typically needed only once across all Google projects

**Sources:** [CONTRIBUTING.md:4-7]()

#### 2. Fork and Clone

```bash
# Fork the repository on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/l2p.git
cd l2p

# Add upstream remote
git remote add upstream https://github.com/google-research/l2p.git
```

#### 3. Create a Feature Branch

```bash
git checkout -b feature/improve-documentation
# or
git checkout -b fix/input-pipeline-bug
```

#### 4. Make Changes

Focus on areas that don't affect core compatibility:

**Documentation Changes:**
- Update [README.md]() with clearer examples
- Add comments to complex functions in [train_continual.py]()
- Improve docstrings in [models/vit.py]()

**Refactoring (Carefully):**
- Extract duplicate code into helper functions
- Improve variable naming for clarity
- Maintain exact function signatures for exported APIs

**Bug Fixes:**
- Fix issues in [libml/input_pipeline.py]() that don't alter data distribution
- Correct errors in [libml/augment_ops.py]() that don't change augmentation behavior
- Address edge cases in [libml/utils_vit.py]() checkpoint loading

#### 5. Test Locally

Validate that your changes don't break compatibility:

```bash
# Run a simple CIFAR-100 experiment to verify
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir /tmp/test_contribution

# Verify checkpoint loading still works
python main.py \
  --my_config configs/cifar100_l2p.py \
  --workdir /tmp/test_checkpoint_compat \
  --my_config.init_checkpoint pretrained/ViT-B_16.npz
```

For changes to [libml/input_pipeline.py](), verify all datasets load correctly:

```bash
# Test CIFAR-100 loading
python -c "from libml import input_pipeline; input_pipeline.create_continual_datasets({'dataset': 'cifar100', 'class_order': 'icarl'})"

# Test ImageNet-R loading
python -c "from libml import input_pipeline; input_pipeline.create_split_imagenet_r({'dataset': 'imagenet_r'})"
```

#### 6. Submit Pull Request

```bash
# Push to your fork
git push origin feature/improve-documentation

# Create pull request on GitHub
# Title: "[Docs] Improve README examples"
# Description: Explain what changed and why
```

**Pull Request Checklist:**
- [ ] CLA signed
- [ ] Changes are small and focused
- [ ] No modifications to core model architecture
- [ ] Tested locally with at least one experiment
- [ ] Documentation updated if needed
- [ ] Commit messages are clear

#### 7. Code Review

Maintainers will review based on:
- **Compatibility:** Does it maintain checkpoint compatibility?
- **Scope:** Is it within acceptable contribution types?
- **Quality:** Is the code clear and well-documented?
- **Testing:** Have you verified it doesn't break existing functionality?

**Sources:** [CONTRIBUTING.md:9-10]()

## Development Environment Setup

```mermaid
graph LR
    subgraph "Initial Setup"
        CLONE["git clone repository"]
        DEPS["Install dependencies<br/>pip install -r requirements.txt"]
    end
    
    subgraph "Data Preparation"
        TFDS["Download TFDS datasets<br/>CIFAR-100, ImageNet-R"]
        CUSTOM["Prepare custom datasets<br/>CORe50, notMNIST"]
        CONVERT["Convert to TFDS format<br/>tfds build"]
    end
    
    subgraph "Model Preparation"
        DOWNLOAD["Download pre-trained ViT<br/>ViT-B_16.npz"]
        VERIFY["Verify checkpoint loads<br/>libml/utils_vit.py"]
    end
    
    subgraph "Development Workflow"
        EDIT["Edit code"]
        TEST["Run experiments"]
        DEBUG["Check logs in workdir/"]
    end
    
    CLONE --> DEPS
    DEPS --> TFDS
    DEPS --> CUSTOM
    CUSTOM --> CONVERT
    DEPS --> DOWNLOAD
    DOWNLOAD --> VERIFY
    
    VERIFY --> EDIT
    CONVERT --> EDIT
    TFDS --> EDIT
    
    EDIT --> TEST
    TEST --> DEBUG
    DEBUG -.->|"Fix issues"| EDIT
```

For detailed setup instructions, see [Installation](#2.1) and [Dataset Preparation](#2.3).

**Sources:** Multiple repository files

## Areas Open for Contribution

### Documentation Improvements

Documentation is always welcome and has the lowest barrier to entry.

**Examples:**
- Clarifying comments in [train_continual.py:1-500]()
- Improving docstrings in [models/prompt.py]()
- Adding usage examples to [README.md]()
- Creating configuration guides for [configs/]()

### Input Pipeline Enhancements

Contributions to [libml/input_pipeline.py]() are acceptable if they:
- Add new dataset support without breaking existing datasets
- Improve data loading efficiency
- Add new augmentation strategies in [libml/augment_ops.py]()
- Fix bugs in dataset splits (e.g., [create_split_imagenet_r]())

**Key Functions to Understand:**
- `create_continual_datasets()` at [libml/input_pipeline.py:100-200]()
- `create_split_imagenet_r()` at [libml/input_pipeline.py:300-400]()
- `create_5datasets()` at [libml/input_pipeline.py:500-600]()

### Configuration Examples

New configuration files are welcome for:
- Different hyperparameter settings
- Novel dataset combinations
- Ablation studies

**Template Structure:**
```python
# configs/my_experiment.py
import ml_collections

def get_config():
    """Configuration for my experiment."""
    config = ml_collections.ConfigDict()
    
    # Base settings (don't change core parameters)
    config.model_type = 'vit'
    config.model_name = 'ViT-B_16'
    
    # Your custom settings
    config.learning_rate = 0.001  # Your modification
    config.batch_size = 64        # Your modification
    
    return config
```

### Bug Fixes and Edge Cases

Small bug fixes are welcome, especially for:
- Edge cases in [libml/utils_vit.py]() checkpoint loading
- Boundary conditions in [train_continual.py]() evaluation
- Dataset loading issues in [libml/input_pipeline.py]()

**Critical:** Ensure fixes don't alter model behavior on existing benchmarks.

## Areas NOT Open for Contribution

The following changes will **not** be accepted:

### Core Model Architecture

- Changes to [models/vit.py]() `VisionTransformer` class structure
- Modifications to [models/prompt.py]() `Prompt` class prompt selection logic
- Alterations to [models/prefix_attention.py]() attention mechanism
- Changes to layer structure or embedding dimensions

### Training Algorithm

- Modifications to [train_continual.py]() `train_step()` function
- Changes to loss computation or gradient flow
- Alterations to optimizer initialization
- Changes to parameter freezing logic

### Checkpoint Format

- Changes to [libml/utils_vit.py]() `load_pretrained()` that alter parameter naming
- Modifications to checkpoint saving format
- Changes to position embedding rescaling logic

## Testing and Validation

Since this is a research repository without extensive unit tests, validation relies on **experiment reproducibility**.

### Validation Checklist

Before submitting a PR:

| Test | Command | Expected Outcome |
|------|---------|------------------|
| **CIFAR-100 L2P** | `python main.py --my_config configs/cifar100_l2p.py --workdir /tmp/test` | Runs without errors, creates checkpoints |
| **ImageNet-R DualPrompt** | `python main.py --my_config configs/imr_dualprompt.py --workdir /tmp/test` | Runs without errors, loads checkpoint |
| **Checkpoint Loading** | Verify [utils_vit.py:load_pretrained()]() still works | No parameter shape mismatches |
| **Dataset Loading** | Import and call dataset functions | No TFDS errors |

### Manual Testing Example

```python
# Test that your changes don't break model creation
from models import vit
import ml_collections

config = ml_collections.ConfigDict()
config.model_name = 'ViT-B_16'
config.prompt_pool = True
config.prompt_length = 5

# Should succeed without errors
model = vit.create_model(config)
```

**Sources:** Repository structure and common development practices

## Community Guidelines

This project follows [Google's Open Source Community Guidelines](https://opensource.google/conduct/).

**Key Principles:**
- Be respectful and constructive in discussions
- Focus on the technical merits of contributions
- Assume good faith in all interactions
- Help maintain a welcoming environment

**Sources:** [CONTRIBUTING.md:12-13]()

## Additional Resources

- **Contribution Guidelines:** See [Contribution Guidelines](#9.1) for detailed requirements
- **License Information:** See [License](#9.2) for Apache License 2.0 terms
- **Getting Started:** See [Quick Start](#2.2) for running initial experiments
- **Configuration:** See [Configuration Guide](#7) for creating custom configs

## Summary

The L2P/DualPrompt repository accepts **limited contributions** focused on:
1. Documentation improvements
2. Small refactoring that maintains compatibility
3. Bug fixes that don't alter behavior
4. New configuration examples

All contributions require:
1. Signed CLA via https://cla.developers.google.com/
2. GitHub pull request
3. Code review approval
4. Local testing to verify compatibility

The repository prioritizes **reproducibility** over new features, ensuring published results remain verifiable.

**Sources:** [CONTRIBUTING.md:1-13](), [LICENSE:1-171]()

---

