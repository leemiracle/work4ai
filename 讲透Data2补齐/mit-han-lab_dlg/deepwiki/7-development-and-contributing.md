<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/dlg · page 7 Development and Contributing · fetched 2026-11-22 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



This document provides information for developers who wish to work with, modify, or contribute to the Deep Leakage from Gradients (DLG) codebase. It covers development environment setup, dependency management, tooling infrastructure, and licensing terms.

For detailed information on specific aspects of development, see:
- [Development Environment Setup](#7.1) for tooling and environment configuration
- [License and Usage Terms](#7.2) for MIT License details

**Sources:** [README.md:1-102]()

---

## Development Prerequisites

The DLG project has minimal dependencies, making it accessible for researchers and developers. The following table summarizes the core requirements:

| Dependency | Minimum Version | Purpose |
|------------|----------------|---------|
| Python | 3.6 | Core language runtime |
| PyTorch | 1.0 | Deep learning framework for gradient computation |
| torchvision | 0.4 | Dataset loading (CIFAR-100) and image transforms |

Additional implicit dependencies include:
- `matplotlib` - for visualization output [main.py:6]()
- `numpy` - for numerical operations [main.py:7]()
- `PIL` (Pillow) - for custom image loading [main.py:8]()

**Sources:** [README.md:60-66](), [main.py:1-15]()

---

## Project Structure for Development

The following diagram maps the repository structure to development workflows:

### Development Repository Structure

```mermaid
graph TB
    subgraph "Source Code"
        MAIN["main.py<br/>Entry point & orchestration"]
        MODELS["models/vision.py<br/>Neural network architectures"]
        UTILS["utils.py<br/>Utility functions"]
    end
    
    subgraph "Version Control"
        GIT[".gitignore<br/>Excludes build artifacts,<br/>caches, environments"]
        LICENSE["LICENSE<br/>MIT License terms"]
    end
    
    subgraph "Documentation & Assets"
        README["README.md<br/>Project overview & usage"]
        ASSETS["assets/<br/>Visualization outputs<br/>demo GIFs, method diagrams"]
    end
    
    subgraph "Generated Artifacts (Ignored)"
        PYCACHE["__pycache__/<br/>Compiled Python bytecode"]
        VENV["venv/, env/<br/>Virtual environments"]
        PYTEST[".pytest_cache/<br/>Test framework cache"]
        COVERAGE[".coverage<br/>Code coverage reports"]
        SPHINX["docs/_build/<br/>Sphinx documentation"]
        JUPYTER[".ipynb_checkpoints/<br/>Jupyter notebook state"]
    end
    
    MAIN -.->|imports| MODELS
    MAIN -.->|imports| UTILS
    
    GIT -.->|excludes| PYCACHE
    GIT -.->|excludes| VENV
    GIT -.->|excludes| PYTEST
    GIT -.->|excludes| COVERAGE
    GIT -.->|excludes| SPHINX
    GIT -.->|excludes| JUPYTER
```

**Sources:** [.gitignore:1-105](), [README.md:1-102]()

---

## Development Environment Setup

### Virtual Environment Configuration

The `.gitignore` file indicates support for multiple Python environment management systems:

```
.env
.venv
env/
venv/
ENV/
env.bak/
venv.bak/
```

**Recommended setup workflow:**

1. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. Install core dependencies:
   ```bash
   pip install torch>=1.0 torchvision>=0.4 matplotlib numpy pillow
   ```

3. Verify installation:
   ```bash
   python main.py --index 25
   ```

**Sources:** [.gitignore:84-91](), [README.md:60-66]()

---

### Inferred Development Tooling

The `.gitignore` file reveals the development infrastructure used or anticipated by the project maintainers:

### Testing and Quality Assurance Infrastructure

```mermaid
graph LR
    subgraph "Testing Framework"
        PYTEST[".pytest_cache/<br/>pytest test runner"]
        COV[".coverage<br/>coverage.py reports"]
        HTMLCOV["htmlcov/<br/>HTML coverage reports"]
        HYPOTHESIS[".hypothesis/<br/>property-based testing"]
    end
    
    subgraph "Code Quality"
        MYPY[".mypy_cache/<br/>Static type checking"]
        TOX[".tox/<br/>Multi-environment testing"]
    end
    
    subgraph "Documentation"
        SPHINX["docs/_build/<br/>Sphinx documentation builder"]
        MKDOCS["/site<br/>MkDocs static site"]
    end
    
    subgraph "Interactive Development"
        JUPYTER[".ipynb_checkpoints/<br/>Jupyter Notebook state"]
        IPYNB["*.ipynb files<br/>Interactive notebooks"]
    end
```

| Tool Category | Files/Directories | Purpose |
|---------------|------------------|---------|
| **Unit Testing** | `.pytest_cache/`, `.tox/`, `.coverage` | Test execution and coverage measurement |
| **Type Checking** | `.mypy_cache/` | Static type analysis |
| **Documentation** | `docs/_build/`, `/site` | Sphinx and MkDocs documentation generation |
| **Notebooks** | `.ipynb_checkpoints/` | Jupyter interactive development |
| **Property Testing** | `.hypothesis/` | Hypothesis-based testing cache |

**Sources:** [.gitignore:39-48](), [.gitignore:66-67](), [.gitignore:72-73](), [.gitignore:100-104]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
flowchart TD
    START["Developer Clone Repository"]
    SETUP["Setup Virtual Environment<br/>venv/"]
    INSTALL["Install Dependencies<br/>torch, torchvision, matplotlib"]
    
    subgraph "Development Loop"
        MODIFY["Modify Source Code<br/>main.py, models/vision.py, utils.py"]
        TEST["Run Attack<br/>python main.py --index N"]
        DEBUG["Debug Output<br/>Visual inspection of reconstructions"]
    end
    
    subgraph "Optional Quality Checks"
        UNITTEST["Run Unit Tests<br/>pytest (if tests exist)"]
        TYPCHECK["Type Check<br/>mypy (if types defined)"]
        DOCGEN["Generate Documentation<br/>sphinx-build docs/"]
    end
    
    COMMIT["Commit Changes<br/>.gitignore excludes artifacts"]
    
    START --> SETUP
    SETUP --> INSTALL
    INSTALL --> MODIFY
    MODIFY --> TEST
    TEST --> DEBUG
    DEBUG --> MODIFY
    
    DEBUG -.->|optional| UNITTEST
    DEBUG -.->|optional| TYPCHECK
    DEBUG -.->|optional| DOCGEN
    
    UNITTEST --> COMMIT
    TYPCHECK --> COMMIT
    DOCGEN --> COMMIT
    DEBUG --> COMMIT
```

**Sources:** [README.md:78-84](), [.gitignore:1-105]()

---

## Build and Distribution Artifacts

The `.gitignore` configuration excludes standard Python packaging artifacts:

```
build/
dist/
*.egg-info/
*.egg
wheels/
```

This indicates the project can be packaged for distribution, though no `setup.py` or `pyproject.toml` is currently present in the repository. The exclusions follow Python packaging best practices.

**Sources:** [.gitignore:9-26]()

---

## IDE and Editor Support

The `.gitignore` includes configurations for multiple development environments:

| IDE/Editor | Excluded Files | Notes |
|------------|----------------|-------|
| **Spyder** | `.spyderproject/`, `.spyproject/` | Python scientific IDE |
| **Rope** | `.ropeproject/` | Python refactoring library |
| **PyCharm** | (implicit via standard Python patterns) | JetBrains Python IDE |

The project supports development in any Python-compatible IDE or editor. No project-specific IDE configuration files are tracked in version control.

**Sources:** [.gitignore:93-98]()

---

## Contributing Code

### Modifying the Attack Algorithm

The core attack implementation resides in [main.py:56-96](). To experiment with the algorithm:

1. **Modify optimization parameters:**
   - Change iteration count (default: 300) in the loop at [main.py:76]()
   - Adjust LBFGS optimizer parameters in initialization at [main.py:72]()

2. **Experiment with different models:**
   - Swap `LeNet()` at [main.py:47]() with ResNet architectures from [models/vision.py:100-143]()
   - Ensure model output dimensions match dataset classes

3. **Customize loss functions:**
   - Modify `cross_entropy_for_onehot` at [utils.py:7-13]() for different loss formulations

### Adding New Models

To add a new neural network architecture:

1. Define the model class in [models/vision.py]()
2. Follow the pattern of `LeNet` at [models/vision.py:10-28]() or `ResNet` at [models/vision.py:100-106]()
3. Implement `forward()` method returning class logits
4. Optionally apply `weights_init` at [models/vision.py:5-8]() for consistent initialization

### Testing Changes

While no formal test suite is currently included, verify changes by:

1. Running the attack on a known CIFAR-100 index:
   ```bash
   python main.py --index 25
   ```

2. Checking reconstruction quality visually in the generated plots

3. Ensuring dummy data converges to match original data over iterations

**Sources:** [main.py:1-112](), [models/vision.py:1-143](), [utils.py:1-13]()

---

## License Information

### MIT License Summary

The project is released under the MIT License, one of the most permissive open-source licenses.

**Copyright Holder:** MIT HAN Lab (2019)

**Key Permissions:**
- ✓ Commercial use
- ✓ Modification
- ✓ Distribution
- ✓ Private use

**Conditions:**
- License and copyright notice must be included in all copies or substantial portions

**Limitations:**
- No warranty provided
- No liability accepted

### License Text Reference

The complete license text is available at [LICENSE:1-22](). The key disclaimer states:

> THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT.

This disclaimer is particularly important for security research tools like DLG, as the attack demonstrates a vulnerability but carries no warranty regarding effectiveness or appropriateness for any particular use case.

For detailed legal interpretation, see [License and Usage Terms](#7.2).

**Sources:** [LICENSE:1-22](), [README.md:99-102]()

---

## Academic Use and Citation

This codebase accompanies a research publication. If you use this code in academic work, include the following citation:

```bibtex
@inproceedings{zhu19deep,
  title={Deep Leakage from Gradients},
  author={Zhu, Ligeng and Liu, Zhijian and Han, Song},
  booktitle={Advances in Neural Information Processing Systems},
  year={2019}
}
```

The arXiv preprint and project website provide additional context:
- arXiv: https://arxiv.org/abs/1906.08935
- Website: https://dlg.mit.edu

**Sources:** [README.md:5-11]()

---

## Repository Maintenance

### Version Control Practices

The `.gitignore` configuration ensures clean version control by excluding:

1. **Compiled bytecode:** `__pycache__/`, `*.pyc`, `*.pyo`
2. **Environment artifacts:** `venv/`, `.env`, `ENV/`
3. **Build outputs:** `build/`, `dist/`, `*.egg-info/`
4. **Testing artifacts:** `.pytest_cache/`, `.coverage`, `.tox/`
5. **Documentation builds:** `docs/_build/`, `/site`
6. **IDE configurations:** `.spyderproject/`, `.ropeproject/`

This configuration follows Python community best practices and keeps the repository focused on source code and documentation.

**Sources:** [.gitignore:1-105]()

---

## External Resources

For researchers and developers seeking additional context:

| Resource | Purpose |
|----------|---------|
| [Quick Start Guide](#2) | Running the attack for the first time |
| [Understanding the Attack](#3) | Theoretical foundation |
| [Implementation Architecture](#4) | Codebase structure and components |
| [API Reference](#5) | Detailed function and class documentation |

**Sources:** [README.md:1-102]()

---

