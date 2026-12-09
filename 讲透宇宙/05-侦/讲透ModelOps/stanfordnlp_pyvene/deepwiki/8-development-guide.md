<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/pyvene · page 8 Development Guide · fetched 2026-11-28 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/guides/causal_abstraction.rst](docs/source/guides/causal_abstraction.rst)
- [docs/source/index.rst](docs/source/index.rst)

</details>



This guide provides comprehensive instructions for developers who want to contribute to PyVene, a Python library for neural network interventions. The document covers development environment setup, code structure, contribution workflows, testing, documentation, and release procedures.

For information about NDIF integration specifically, see [NDIF Integration](#7.1). For more detailed testing guidance, see [Testing](#7.2).

## Development Environment Setup

Setting up your environment correctly is crucial for effective development with PyVene.

### Prerequisites

- Python 3.9 or higher
- Git

### Installation Steps

1. **Fork and clone the repository**:
   ```bash
   git clone https://github.com/yourusername/pyvene.git
   cd pyvene
   ```

2. **Uninstall existing PyVene (if installed)** to avoid import conflicts:
   ```bash
   pip uninstall pyvene
   ```

3. **Install in development mode**:
   ```bash
   pip install -e ".[dev]"
   ```

The development dependencies are specified in `pyproject.toml` and include:
- flake8 for linting
- pytest for testing
- ipykernel for notebook support

Sources: [pyproject.toml:35-40](), [CONTRIBUTING.md:16-20]()

## Code Structure

PyVene is organized into a modular architecture as illustrated in the diagram below:

```mermaid
graph TD
    A["PyVene Core System"] --> B["IntervenableModel"]
    A --> C["Configuration"]
    A --> D["Interventions"]
    A --> E["Model Support"]
    
    C --> C1["IntervenableConfig"]
    C --> C2["RepresentationConfig"]
    
    D --> D1["Basic Interventions"]
    D --> D2["Advanced Interventions"]
    D --> D3["Trainable Interventions"]
    
    D1 --> D1a["VanillaIntervention"]
    D1 --> D1b["AdditionIntervention"]
    D1 --> D1c["SubtractionIntervention"]
    D1 --> D1d["ZeroIntervention"]
    D1 --> D1e["CollectIntervention"]
    
    D2 --> D2a["RotatedSpaceIntervention"]
    D2 --> D2b["LowRankRotatedSpaceIntervention"]
    D2 --> D2c["BoundlessRotatedSpaceIntervention"]
    D2 --> D2d["SigmoidMaskIntervention"]
    
    E --> E1["GPT-2 Support"]
    E --> E2["LLaMA Support"]
    E --> E3["OLMo Support"]
    E --> E4["Other Models"]
```

### Code Organization

This diagram shows the main classes and their relationships within PyVene:

```mermaid
graph TD
    subgraph "Core Framework Components"
        A1["IntervenableModel"] --- A2["RepresentationConfig"]
        A1 --- A3["IntervenableConfig"]
        A1 --- A4["Intervention"]
    end
    
    subgraph "Model Support"
        B1["create_gpt2"]
        B2["create_llama"]
        B3["create_gpt_neo"]
        B4["create_gpt_neox"]
        B5["Other Model Creators"]
    end
    
    subgraph "Intervention Types"
        C1["Intervention (Base Class)"]
        C1 --- C2["VanillaIntervention"]
        C1 --- C3["AdditionIntervention"]
        C1 --- C4["RotatedSpaceIntervention"]
        C1 --- C5["Other Interventions"]
    end
    
    A1 -- "uses" --> B1
    A1 -- "uses" --> B2
    A1 -- "uses" --> B3
    A1 -- "applies" --> C1
```

Sources: [tests/utils.py:17-27]()

## Contribution Workflow

The recommended contribution process for PyVene is illustrated below:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Locally"]
    B --> C["Create Branch"]
    C --> D["Make Changes"]
    D --> E["Run Tests"]
    E --> F["Submit PR"]
    F --> G["CI/CD Checks"]
    G --> H["Code Review"]
    H --> I["Merge"]
    
    E -.->|"Tests Fail"| D
    G -.->|"Checks Fail"| D
    H -.->|"Review Feedback"| D
```

### PR Format Requirements

1. **Title Format**: `[Priority Tag] Short Title`
   - Priority tags: `[P0]` (highest) to `[P2]`, `[Bug Fix]`, `[Minor]`, or `[External]` for external contributors

2. **Description Template**:
   ```
   **Descriptions**:
   
   [Describe your PR Here]
   
   
   **Testing Done**:
   
   [Provide logs, screen-shots, and files that contain tests you have done]
   ```

Sources: [CONTRIBUTING.md:6-46]()

## Testing

Testing is a critical part of the PyVene development process. All new methods and APIs require unit tests.

### Running Tests Locally

To run all tests:
```bash
python -m unittest discover -p '*TestCase.py'
```

To run a specific test case:
```bash
python -m unittest tests.integration_tests.ComplexInterventionWithGPT2TestCase
```

Sources: [CONTRIBUTING.md:23-33](), [.github/workflows/python-app.yml:37-39]()

### Testing Workflow

The automated testing workflow in PyVene is illustrated below:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Tests as "Tests (tests/*.py)"
    participant CI as "GitHub Actions"
    participant Repo as "GitHub Repository"
    
    Dev->>Tests: Run unittest
    Tests-->>Dev: Test results
    Dev->>Repo: Push changes
    Repo->>CI: Trigger workflow
    CI->>CI: Run flake8
    CI->>CI: Run unittest
    CI->>CI: Build documentation
    CI-->>Repo: Update status
    Repo-->>Dev: PR status
```

### Testing Utilities

PyVene provides several testing utilities in `tests/utils.py`, including:

| Utility Function | Purpose |
|------------------|---------|
| `DO_INTERVENTION` | Apply interventions to hidden states during testing |
| `GPT2_RUN` | Run GPT-2 forward pass with interventions |
| `Llama_RUN` | Run LLaMA forward pass with interventions |
| `split_heads` | Helper for attention mechanism testing |
| `merge_heads` | Helper for attention mechanism testing |

Sources: [tests/utils.py:80-83](), [tests/utils.py:210-241](), [tests/utils.py:438-472]()

## Documentation

### Building Documentation Locally

1. **Install documentation dependencies**:
   ```bash
   pip install -r requirements.txt
   pip install -r docs/requirements.txt
   ```

2. **Build and serve documentation**:
   ```bash
   cd docs
   make html
   python -m http.server
   ```

3. **View the documentation** at [localhost:8000/build/html](http://localhost:8000/build/html)

Sources: [CONTRIBUTING.md:58-71](), [.github/workflows/documentation.yml:14-20]()

### Documentation Workflow

```mermaid
flowchart TD
    A["Edit Documentation Files"] --> B["Build Locally"]
    B --> C["Check in Browser"]
    C --> D["Push to GitHub"]
    D --> E["GitHub Actions"]
    E --> F["Published to GitHub Pages"]
    
    C -.->|"Needs Changes"| A
```

The documentation is built using Sphinx and deployed to GitHub Pages. The main configuration file is `docs/source/conf.py`, which specifies the extensions, templates, and build options.

Sources: [.github/workflows/documentation.yml:1-28](), [docs/source/conf.py:1-87]()

## Release Process

PyVene follows semantic versioning (MAJOR.MINOR.PATCH). Releases are published to PyPI using the `hatchling` build system.

### Package Structure

The package structure is controlled by `pyproject.toml`, which specifies:

```mermaid
graph TD
    A["pyproject.toml"] --> B["Package Metadata"]
    A --> C["Dependencies"]
    A --> D["Build Configuration"]
    
    B --> B1["name = 'pyvene'"]
    B --> B2["version = '0.1.8'"]
    B --> B3["authors"]
    
    C --> C1["Core Dependencies"]
    C --> C2["Dev Dependencies"]
    
    C1 --> C1a["torch>=2.0.0"]
    C1 --> C1b["transformers>=4.45.1"]
    C1 --> C1c["datasets>=3.0.1"]
    
    C2 --> C2a["flake8>=7.1.1"]
    C2 --> C2b["pytest>=8.3.4"]
    C2 --> C2c["ipykernel>=6.29.5"]
    
    D --> D1["hatchling build system"]
    D --> D2["package inclusion rules"]
    D --> D3["test configuration"]
```

The included files are specified in the `tool.hatch.build.include` section of `pyproject.toml`.

Sources: [pyproject.toml:1-76]()

## Continuous Integration

PyVene uses GitHub Actions for continuous integration, configured in the workflow files in the `.github/workflows/` directory:

| Workflow File | Purpose |
|---------------|---------|
| `python-app.yml` | Runs linting and tests on push and pull requests |
| `documentation.yml` | Builds and deploys documentation |

These workflows ensure code quality and help maintain a high standard of documentation.

Sources: [.github/workflows/python-app.yml:1-40](), [.github/workflows/documentation.yml:1-28]()

## Conclusion

This development guide should provide all the information needed to start contributing to PyVene. If you have questions or need clarification, please open an issue on the GitHub repository.

Remember that the key to successful contributions is following the testing requirements and documentation standards outlined in this guide.

---

