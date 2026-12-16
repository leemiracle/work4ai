<!-- source: DeepWiki mcp.deepwiki.com · repo shap/shap · page 9 Development and Benchmarking · fetched 2026-11-19 -->

# Development and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug-report.yml](.github/ISSUE_TEMPLATE/bug-report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/feature-request.yml](.github/ISSUE_TEMPLATE/feature-request.yml)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/build_wheels.yml](.github/workflows/build_wheels.yml)
- [.github/workflows/run_tests.yml](.github/workflows/run_tests.yml)
- [.github/workflows/stale_issues.yml](.github/workflows/stale_issues.yml)
- [.readthedocs.yml](.readthedocs.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/genomic_examples.rst](docs/genomic_examples.rst)
- [docs/release_notes.rst](docs/release_notes.rst)
- [docs/requirements-docs.txt](docs/requirements-docs.txt)
- [pyproject.toml](pyproject.toml)
- [requirements.ci.txt](requirements.ci.txt)
- [shap/benchmark/__init__.py](shap/benchmark/__init__.py)
- [shap/benchmark/experiments.py](shap/benchmark/experiments.py)
- [shap/benchmark/measures.py](shap/benchmark/measures.py)
- [shap/benchmark/methods.py](shap/benchmark/methods.py)
- [shap/benchmark/metrics.py](shap/benchmark/metrics.py)
- [shap/benchmark/models.py](shap/benchmark/models.py)
- [shap/benchmark/plots.py](shap/benchmark/plots.py)
- [shap/utils/_show_progress.py](shap/utils/_show_progress.py)
- [tests/plots/__init__.py](tests/plots/__init__.py)

</details>



This page provides a high-level guide for developers contributing to the SHAP library and using its benchmarking system. It covers the infrastructure for building, testing, and evaluating explanation methods.

## Development Environment Setup

### Prerequisites and Dependencies

SHAP requires Python 3.12 or later [pyproject.toml:21](). The build system is powered by `scikit-build-core` and `nanobind` to manage C++ and CUDA extensions [pyproject.toml:1-11]().

```mermaid
flowchart LR
    shap["SHAP Library"]
    
    subgraph "Core Dependencies"
        numpy["numpy >= 2.0"]
        scipy["scipy"]
        sklearn["scikit-learn"]
        pandas["pandas"]
        numba["numba"]
        slicer["slicer == 0.0.8"]
    end
    
    subgraph "Development Extras"
        test["test-core: pytest, mypy, pytest-mpl"]
        docs["docs: sphinx, nbsphinx, myst-parser"]
        viz["plots: matplotlib, ipython"]
    end
    
    shap --> "Core Dependencies"
    shap -.-> "Development Extras"
```

Sources: [pyproject.toml:1-35](), [pyproject.toml:54-104]()

### Setting Up for Development

To set up a local environment, it is recommended to use a compiler (GCC on Linux, mingw64 on Windows) and install the package in editable mode [CONTRIBUTING.MD:103-122]().

```bash
# Install with testing and plotting dependencies
pip install --editable '.[test,plots,docs]'

# Set up pre-commit hooks
pip install pre-commit
pre-commit install
```

Sources: [CONTRIBUTING.MD:103-149](), [pyproject.toml:122-123]()

## Building and Testing

### Build System
SHAP uses `scikit-build-core` as the build backend [pyproject.toml:11](). The project includes C++ and CUDA extensions for performance, particularly for tree-based models. Versioning is handled dynamically via `setuptools-scm` [pyproject.toml:6]().

For details, see [Building and Testing](#9.1).

Sources: [pyproject.toml:1-11](), [pyproject.toml:156-164]()

### CI/CD and Testing Infrastructure
SHAP employs a robust CI/CD pipeline using GitHub Actions to ensure cross-platform compatibility and code quality.

```mermaid
flowchart TD
    subgraph "Quality Assurance (GitHub Actions)"
        lint["ruff check"]
        types["mypy"]
        unit["pytest"]
        visual["pytest-mpl (Image Comparison)"]
    end
    
    subgraph "Build & Distribution"
        cibuild["cibuildwheel"]
        pypi["PyPI / TestPyPI"]
    end
    
    lint --> unit
    types --> unit
    unit --> visual
    visual --> cibuild
    cibuild --> pypi
```

The testing suite uses `pytest` and includes a specialized data caching strategy to avoid redundant downloads during CI runs [run_tests.yml:27-55](). Visualizations are verified using `pytest-mpl` [run_tests.yml:156-160]().

Sources: [.github/workflows/run_tests.yml:1-172](), [.github/workflows/build_wheels.yml:1-102](), [pyproject.toml:166-208]()

## Benchmarking System

The SHAP benchmarking system provides a standardized framework for comparing different explanation methods across various models and datasets.

### Benchmarking Architecture

The system is organized into experiments that combine models, methods, and metrics.

```mermaid
graph TD
    subgraph "shap.benchmark"
        models["models.py<br>(KerasWrap, corrgroups60__*)"]
        methods["methods.py<br>(linear_shap_corr, tree_shap_*)"]
        metrics["metrics.py<br>(runtime, local_accuracy)"]
        experiments["experiments.py<br>(run_experiment)"]
        plots["plots.py<br>(plot_grids)"]
    end

    experiments --> models
    experiments --> methods
    experiments --> metrics
    experiments --> plots
```

For details, see [Benchmarking](#9.2).

Sources: [shap/benchmark/experiments.py:11-12](), [shap/benchmark/methods.py:1-15]()

### Key Components

*   **Models**: Standardized model generators for datasets like `corrgroups60`, `cric`, and `independentlinear60` [shap/benchmark/models.py:33-183]().
*   **Methods**: Wrappers for SHAP explainers (e.g., `TreeExplainer`, `DeepExplainer`) and baselines like `LIME` or `Saabas` [shap/benchmark/methods.py:17-165]().
*   **Metrics**: Quantitative measures including `runtime`, `local_accuracy`, and feature perturbation tests like `keep_positive_mask` or `remove_negative_resample` [shap/benchmark/metrics.py:22-217]().
*   **Experiments**: A registry of pre-defined experiment configurations [shap/benchmark/experiments.py:168-201]().

Sources: [shap/benchmark/experiments.py:1-223](), [shap/benchmark/methods.py:1-166](), [shap/benchmark/metrics.py:1-219](), [shap/benchmark/models.py:1-220]()

### Execution and Visualization
Benchmarks can be run sequentially or in parallel [shap/benchmark/experiments.py:9](). Results are typically cached to disk as pickle files [shap/benchmark/experiments.py:220-223](). Visualization is handled via `plot_grids` and `plot_curve` to produce comparative reports [shap/benchmark/plots.py:249-612]().

Sources: [shap/benchmark/experiments.py:216-240](), [shap/benchmark/plots.py:11-13]()

---

