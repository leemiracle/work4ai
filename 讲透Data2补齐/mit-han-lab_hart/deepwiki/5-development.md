<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/hart · page 5 Development · fetched 2026-11-22 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [LICENSE](LICENSE)

</details>



This page provides essential information for developers who want to contribute to or extend the HART (Hybrid Autoregressive Transformer) project. It covers the repository structure, development setup, coding standards, and contribution guidelines. For information about using HART as an end-user, see [Getting Started](#2) and [Usage Guide](#2.2).

## Repository Structure

The HART repository is organized to separate core model components, CUDA optimizations, interfaces, and utility code. Understanding this structure is essential for effective development.

```mermaid
graph TD
    subgraph "hart_repository" ["HART Repository Structure"]
        direction TB
        
        root["Root Directory"]
        csrc["csrc/ - C++ & CUDA Code"]
        hart["hart/ - Python Core Models"]
        apps["app.py - Gradio Interface"]
        sample["sample.py - CLI Interface"]
        latency["latency_profile.py - Benchmarking"]
        setup["setup.py - Installation"]
        config["Configuration Files"]
        
        root --> csrc
        root --> hart
        root --> apps
        root --> sample
        root --> latency
        root --> setup
        root --> config

        subgraph "CUDA Components"
            kernels["kernels/ - CUDA Kernels"]
            layernorm["layernorm/ - LayerNorm Implementation"]
            rope["fused_rope/ - Rotary Position Embeddings"]
            pybind["pybind.cpp - Python Bindings"]
            
            csrc --> kernels
            csrc --> layernorm
            csrc --> rope
            csrc --> pybind
        end
        
        subgraph "Python Model Components"
            modeling["modeling/ - Core Model Definitions"]
            utils["utils/ - Helper Functions"]
            generation["generation/ - Sampling Logic"]
            
            hart --> modeling
            hart --> utils
            hart --> generation
        end
    end
```

Sources: [.gitignore](), [.pre-commit-config.yaml]()

## Development Environment Setup

To set up a development environment for HART, follow these steps to install dependencies, prepare pre-commit hooks, and build the CUDA extensions.

### Prerequisites

- Python 3.8+
- CUDA toolkit 11.8+ (for CUDA kernel development)
- C++ compiler compatible with your CUDA version
- Git

### Initial Setup

```mermaid
flowchart LR
    A["Clone Repository"] --> B["Install Dependencies"]
    B --> C["Setup Pre-commit Hooks"]
    C --> D["Build CUDA Extensions"]
    D --> E["Install in Development Mode"]
    
    classDef step stroke:#333,stroke-width:1px;
    class A,B,C,D,E step;
```

Sources: [.pre-commit-config.yaml]()

### Pre-commit Configuration

HART uses pre-commit hooks to enforce code style and quality standards. The configured hooks include:

| Category | Tools | Purpose |
|----------|-------|---------|
| Common | pre-commit-hooks | Remove trailing whitespace, fix line endings, etc. |
| Python | pyupgrade, isort, black | Modernize syntax, sort imports, format code |
| C++/CUDA | clang-format | Format code with Google style |
| Documentation | mdformat | Format Markdown files |
| Configuration | yamlfmt | Format YAML files |

Sources: [.pre-commit-config.yaml]()

## Coding Standards

When contributing to HART, follow these coding standards to ensure consistency across the codebase.

### Python Style Guide

- Code formatting follows Black with a line length of 88 characters
- Import sorting follows isort conventions
- Type hints are encouraged for all public functions
- Documentation uses Google-style docstrings

### C++/CUDA Style Guide

- Code follows Google C++ Style Guide
- CUDA kernel functions should be documented with clear input/output specifications
- Template code should have explicit instantiations for commonly used types

Sources: [.pre-commit-config.yaml]()

## Contribution Workflow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Repo as HART Repository
    participant CI as Continuous Integration
    
    Dev->>Repo: Fork repository
    Dev->>Dev: Create feature branch
    Dev->>Dev: Make changes
    Dev->>Dev: Run pre-commit hooks
    Dev->>Dev: Test changes locally
    Dev->>Repo: Submit pull request
    Repo->>CI: Trigger CI checks
    
    alt CI Passes
        CI->>Repo: Approve checks
        Repo->>Dev: Request review
    else CI Fails
        CI->>Dev: Return feedback
        Dev->>Dev: Fix issues
        Dev->>Repo: Update PR
    end
    
    Repo->>Repo: Review process
    Repo->>Dev: Provide feedback
    Dev->>Repo: Address feedback
    Repo->>Repo: Merge changes
```

Sources: [.pre-commit-config.yaml]()

## Core Development Areas

The following diagram shows the key components that developers might want to extend or modify, mapped to their corresponding code entities.

```mermaid
graph TD
    subgraph "Development_Focus_Areas"
        direction TB
        
        A["HART Core Components"]
        B["CUDA Optimization"]
        C["Interface Development"]
        D["Testing & Benchmarking"]
        
        A --> A1["Hybrid Tokenizer\nhart/modeling/tokenizer.py"]
        A --> A2["Autoregressive Model\nhart/modeling/ar_model.py"]
        A --> A3["Diffusion Module\nhart/modeling/diffusion.py"]
        
        B --> B1["Layer Normalization\ncsrc/layernorm/"]
        B --> B2["Rotary Position Embedding\ncsrc/fused_rope/"]
        B --> B3["Custom CUDA Kernels\ncsrc/kernels/"]
        
        C --> C1["Gradio Demo\napp.py"]
        C --> C2["CLI Interface\nsample.py"]
        
        D --> D1["Latency Profiling\nlatency_profile.py"]
        D --> D2["Quality Assessment\nhart/utils/metrics.py"]
    end
```

Sources: [.gitignore]()

## License and Legal Considerations

HART is released under the MIT License, which allows for broad usage and modification with minimal restrictions.

### License Details

The MIT License permits:
- Commercial use
- Modification
- Distribution
- Private use

Requirements:
- License and copyright notice must be included in all copies

Limitations:
- No liability
- No warranty

When contributing to HART, you agree that your contributions will be licensed under the same MIT License.

Sources: [LICENSE]()

## Extension Points

The following diagram identifies common extension points in HART where developers might want to contribute new functionality.

```mermaid
graph TD
    subgraph "Extension_Points_In_Codebase"
        direction TB
        
        Model["Model Extensions"]
        Optimization["Performance Optimizations"]
        Interfaces["User Interfaces"]
        Deployment["Deployment Options"]
        
        Model --> TokenizerExt["Tokenizer Extensions\nhart/modeling/tokenizer.py"]
        Model --> ARModelExt["AR Model Architectures\nhart/modeling/ar_model.py"]
        Model --> DiffusionExt["Diffusion Module Variants\nhart/modeling/diffusion.py"]
        
        Optimization --> KernelOpt["CUDA Kernel Optimization\ncsrc/kernels/"]
        Optimization --> MemoryOpt["Memory Optimization\nhart/utils/memory.py"]
        Optimization --> SamplingOpt["Sampling Optimization\nhart/generation/"]
        
        Interfaces --> WebAPI["Web API Development"]
        Interfaces --> CustomUI["Custom UI Components\napp.py"]
        
        Deployment --> Quantization["Model Quantization"]
        Deployment --> Serving["Model Serving"]
    end
```

Sources: [.gitignore]()

## Development Best Practices

When developing for HART, consider these best practices:

1. **Test Locally**: Ensure all changes work on your local environment before submitting
2. **Document Changes**: Update or add documentation for any new features or changes
3. **Performance Impact**: Consider the performance implications of changes, especially for CUDA code
4. **Memory Usage**: Be mindful of memory usage, as HART handles large models and images
5. **Backward Compatibility**: Maintain backward compatibility or document breaking changes

For any questions about development or contributions, open an issue on the GitHub repository to get guidance from the maintainers.

---

