<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/flood-forecasting · page 9 Developer Tools and Infrastructure · fetched 2026-11-24 -->

# Developer Tools and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-ci.yml](.github/workflows/docs-ci.yml)
- [.github/workflows/package-install.yml](.github/workflows/package-install.yml)
- [.github/workflows/publish-pypi.yml](.github/workflows/publish-pypi.yml)
- [.github/workflows/pytest-ci.yml](.github/workflows/pytest-ci.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [environments/conda.yml](environments/conda.yml)
- [environments/rtd_requirements.txt](environments/rtd_requirements.txt)
- [setup.py](setup.py)

</details>



This section provides an overview of the tooling, automation, and infrastructure supporting the development of the `googlehydrology` library. It covers the continuous integration pipelines, performance profiling utilities, and systematic experimentation tools used to maintain code quality and facilitate large-scale hydrological modeling.

## CI/CD and Package Publishing

The project utilizes GitHub Actions to automate testing, documentation builds, and package distribution. These workflows ensure that changes across different operating systems do not introduce regressions and that the library remains easily installable via standard Python package managers.

*   **Continuous Integration**: The `pytest-ci.yml` workflow executes the test suite across Ubuntu, macOS, and Windows environments [ .github/workflows/pytest-ci.yml:29-33]().
*   **Documentation Automation**: Documentation is built using Sphinx and hosted on ReadTheDocs [ .readthedocs.yaml:17-25](). A dedicated `docs-ci.yml` workflow treats Sphinx warnings as errors to maintain documentation quality [ .github/workflows/docs-ci.yml:37-42]().
*   **Distribution**: Packaging is configured in `setup.py`, defining entry points for the `run` and `schedule-runs` CLIs [ setup.py:51-56](). Releases to PyPI are automated via the `publish-pypi.yml` workflow upon tag creation [ .github/workflows/publish-pypi.yml:16-21]().

For details, see [CI/CD and Package Publishing](#9.1).

### Infrastructure to Code Mapping

The following diagram maps the high-level infrastructure components to the specific configuration files and entry points in the codebase.

"Infrastructure to Code Entity Mapping"
```mermaid
graph TD
    subgraph "CI/CD Infrastructure"
        A["GitHub Actions"]
        B["ReadTheDocs"]
        C["PyPI"]
    end

    subgraph "Code Entities"
        A1[".github/workflows/pytest-ci.yml"]
        A2[".github/workflows/docs-ci.yml"]
        A3[".github/workflows/publish-pypi.yml"]
        
        B1["docs/source/conf.py"]
        B2[".readthedocs.yaml"]
        
        C1["setup.py"]
        C2["googlehydrology/__about__.py"]
    end

    A --> A1
    A --> A2
    A --> A3
    B --> B1
    B --> B2
    C --> C1
    C1 --> C2
```
Sources: [ .github/workflows/pytest-ci.yml:1-46](), [ .github/workflows/docs-ci.yml:1-43](), [ .github/workflows/publish-pypi.yml:1-49](), [ .readthedocs.yaml:1-25](), [ setup.py:1-67]()

## Profiling and Performance Tools

To handle the high-memory demands of global hydrological datasets like Caravan, the repository includes specialized profiling scripts and memory management utilities.

*   **Profiling Scripts**: Located in `tools/profilers/`, these scripts provide wrappers for `memray` (memory flamegraphs), `cProfile` (CPU execution time), and `scalene` (combined resource analysis).
*   **Memory Management**: The library includes a `memory.release()` utility in `googlehydrology/utils/memory.py` to trigger garbage collection and clear internal caches during long-running training or evaluation loops.
*   **Progress Tracking**: For complex multi-basin runs, `AutoRefreshTqdm` is used to manage multiple progress bars without cluttering the terminal output.

For details, see [Profiling and Performance Tools](#9.2).

## Cross-Validation Tooling

Systematic evaluation of hydrological models often requires k-fold cross-validation or basin-splitting strategies. The `tools/cross_validation/` directory contains utilities to automate the generation of these experiment configurations.

*   **Config Generation**: Jupyter notebooks are provided to programmatically create batches of YAML configuration files for k-fold runs.
*   **Basin Management**: Utilities for splitting basin lists into folds ensure that there is no spatial leakage between training and validation sets.
*   **Orchestration**: These generated configs are typically fed into the `schedule-runs` CLI [ setup.py:53]() to parallelize the cross-validation process across multiple GPUs.

For details, see [Cross-Validation Tooling](#9.3).

### Systematic Experimentation Workflow

This diagram illustrates how developer tools bridge the gap between raw data and systematic model evaluation.

"Cross-Validation Workflow"
```mermaid
graph LR
    subgraph "Natural Language Space"
        "Data Splitting"
        "Hyperparameter Sweep"
        "Model Evaluation"
    end

    subgraph "Code Entity Space"
        CV1["create_basin_lists.ipynb"]
        CV2["create_cross_validation_configs.ipynb"]
        SR["run_scheduler.py"]
        CLI["schedule-runs CLI"]
    end

    "Data Splitting" --> CV1
    "Hyperparameter Sweep" --> CV2
    CV1 --> CV2
    CV2 --> CLI
    CLI --> SR
```
Sources: [ setup.py:51-56](), [ .github/workflows/pytest-ci.yml:15-17]()

## Dependency Management

The project maintains a strict environment definition to ensure reproducibility across different developer machines and CI runners.

| Environment File | Purpose | Key Dependencies |
| :--- | :--- | :--- |
| `environments/conda.yml` | Full development environment [ environments/conda.yml:18]() | `pytorch`, `xarray`, `dask`, `zarr`, `cuda-toolkit` |
| `environments/rtd_requirements.txt` | Documentation build environment [ environments/rtd_requirements.txt:1-11]() | `sphinx`, `nbsphinx`, `ipython`, `torch` (CPU) |
| `pyproject.toml` / `setup.py` | Package distribution metadata [ setup.py:28-67]() | `setuptools` |

Sources: [ environments/conda.yml:18-63](), [ environments/rtd_requirements.txt:1-11](), [ setup.py:28-67]()

---

