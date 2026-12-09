<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 8 Development Guide · fetched 2026-12-09 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docs/Makefile](docs/Makefile)
- [docs/conf.py](docs/conf.py)
- [docs/devdocs.rst](docs/devdocs.rst)
- [docs/installation.rst](docs/installation.rst)
- [docs/papers.rst](docs/papers.rst)
- [docs/refs.bib](docs/refs.bib)
- [setup.py](setup.py)
- [tests/test_recipes.sh](tests/test_recipes.sh)

</details>



This page provides comprehensive guidance for developers who want to contribute to the NNSVS codebase itself. It covers repository structure, development environment setup, testing procedures, continuous integration, and code quality standards.

**Scope**: This guide is for **NNSVS library contributors**. For training your own SVS models using NNSVS, see the [Recipe System](#6). For general installation, see [Installation and Setup](#1.2).

---

## Repository Organization

The NNSVS repository follows a clear separation between the core library, reproducible recipes, documentation, and testing infrastructure.

### Repository Structure

```mermaid
graph TB
    subgraph "Repository Root"
        nnsvs["nnsvs/<br/>Core Python Library"]
        recipes["recipes/<br/>Training Recipes"]
        docs["docs/<br/>Sphinx Documentation"]
        tests["tests/<br/>Test Suite"]
        utils["utils/<br/>Recipe Utilities"]
        notebooks["notebooks/<br/>Jupyter Notebooks"]
        setup["setup.py<br/>Package Definition"]
        ci[".github/workflows/ci.yml<br/>CI/CD Pipeline"]
        pysen[".pysen.yaml<br/>Linting Config"]
    end
    
    subgraph "nnsvs/ Components"
        bin["nnsvs/bin/<br/>CLI Entry Points"]
        acoustic["nnsvs/acoustic_models.py"]
        base["nnsvs/base.py<br/>BaseModel"]
        train_util["nnsvs/train_util.py"]
        data_source["nnsvs/data_source.py"]
        gen["nnsvs/gen.py"]
        mdn["nnsvs/mdn.py"]
        dsp["nnsvs/dsp.py"]
        spsvs["nnsvs/svs.py<br/>SPSVS class"]
        neutrino["nnsvs/neutrino.py"]
    end
    
    subgraph "recipes/ Structure"
        recipe_run["run.sh<br/>Main workflow"]
        recipe_conf["conf/<br/>Hydra configs"]
        recipe_scripts["00-svs-*.sh<br/>Stage scripts"]
    end
    
    subgraph "tests/ Components"
        pytest_tests["test_*.py<br/>Unit tests"]
        recipe_tests["test_recipes.sh<br/>Integration tests"]
    end
    
    nnsvs --> bin
    nnsvs --> acoustic
    nnsvs --> base
    nnsvs --> train_util
    nnsvs --> data_source
    nnsvs --> gen
    nnsvs --> mdn
    nnsvs --> dsp
    nnsvs --> spsvs
    nnsvs --> neutrino
    
    recipes --> recipe_run
    recipes --> recipe_conf
    recipes --> recipe_scripts
    
    tests --> pytest_tests
    tests --> recipe_tests
    
    setup -.-> nnsvs
    ci -.-> tests
```

**Sources**: [docs/devdocs.rst:18-28](), [setup.py:1-93]()

### Key Directory Responsibilities

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `nnsvs/` | Core library implementation | `base.py`, `acoustic_models.py`, `train_util.py`, `gen.py`, `svs.py` |
| `nnsvs/bin/` | CLI entry points | `train.py`, `train_acoustic.py`, `generate.py`, `synthesis.py` |
| `recipes/` | Reproducible training workflows | `run.sh`, `conf/`, stage scripts |
| `tests/` | Test suite | `test_*.py`, `test_recipes.sh` |
| `utils/` | Recipe utilities | `merge_postfilters.py`, conversion scripts |
| `docs/` | Sphinx documentation | `*.rst`, `conf.py`, `refs.bib` |
| `notebooks/` | Interactive development | Jupyter notebooks for debugging |

**Sources**: [docs/devdocs.rst:18-28]()

---

## Development Environment Setup

### Installation for Development

Install NNSVS in **editable mode** with all development dependencies:

```bash
git clone https://github.com/nnsvs/nnsvs.git && cd nnsvs
pip install -e ".[dev,lint,test,docs]"
```

The `-e` flag enables editable mode, making local code changes immediately available without reinstalling.

**Sources**: [docs/devdocs.rst:6-15](), [docs/installation.rst:43-51]()

### Dependency Groups

The [setup.py:40-76]() file defines multiple dependency groups:

| Group | Purpose | Key Packages |
|-------|---------|--------------|
| Core (required) | Basic NNSVS functionality | `torch`, `hydra-core`, `librosa`, `pyworld`, `nnmnkwii`, `pysinsy` |
| `dev` | Training features | `matplotlib`, `seaborn`, `mlflow`, `optuna`, `hydra-optuna-sweeper` |
| `lint` | Code quality tools | `pysen`, `mypy`, `black`, `flake8`, `isort` |
| `test` | Testing | `pytest` |
| `docs` | Documentation building | `sphinx`, `nbsphinx`, `sphinxcontrib-bibtex` |

**Sources**: [setup.py:24-76]()

### External Vocoder Dependencies

For complete development capabilities, install neural vocoder implementations:

```bash
# NSF implementations for ParallelWaveGAN
pip install git+https://github.com/nnsvs/ParallelWaveGAN@nnsvs --no-build-isolation

# hn-uSFGAN
pip install git+https://github.com/nnsvs/HN-UnifiedSourceFilterGAN@nnsvs --no-build-isolation

# SiFi-GAN
pip install git+https://github.com/nnsvs/SiFiGAN@nnsvs --no-build-isolation
```

**Sources**: [.github/workflows/ci.yml:58-63]()

### CLI Entry Points

The package provides multiple CLI commands defined in [setup.py:77-91]():

| Command | Module | Purpose |
|---------|--------|---------|
| `nnsvs-prepare-features` | `nnsvs.bin.prepare_features` | Extract acoustic/linguistic features |
| `nnsvs-fit-scaler` | `nnsvs.bin.fit_scaler` | Fit normalization scalers |
| `nnsvs-train` | `nnsvs.bin.train` | Train timelag/duration models |
| `nnsvs-train-acoustic` | `nnsvs.bin.train_acoustic` | Train acoustic models |
| `nnsvs-train-postfilter` | `nnsvs.bin.train_postfilter` | Train GAN-based post-filters |
| `nnsvs-generate` | `nnsvs.bin.generate` | Generate features from labels |
| `nnsvs-synthesis` | `nnsvs.bin.synthesis` | Synthesize waveforms |

**Sources**: [setup.py:77-91]()

---

## Testing Infrastructure

NNSVS employs a two-tier testing strategy: **unit tests** with pytest and **integration tests** via recipe execution.

### Testing Workflow

```mermaid
graph LR
    subgraph "Developer Actions"
        code["Code Changes"]
        run_format["pysen run format"]
        run_lint["pysen run lint"]
        run_pytest["pytest --cov"]
        run_recipes["./tests/test_recipes.sh"]
    end
    
    subgraph "Test Execution"
        unit_tests["Unit Tests<br/>test_*.py"]
        recipe_test_48k["Recipe: test-48k-melf0"]
        recipe_test_world["Recipe: test-48k-world"]
    end
    
    subgraph "Validation"
        coverage["Coverage Report<br/>codecov"]
        pass_fail["All Tests Pass?"]
    end
    
    code --> run_format
    run_format --> run_lint
    run_lint --> run_pytest
    run_pytest --> unit_tests
    unit_tests --> run_recipes
    run_recipes --> recipe_test_48k
    run_recipes --> recipe_test_world
    recipe_test_48k --> coverage
    recipe_test_world --> coverage
    coverage --> pass_fail
```

**Sources**: [tests/test_recipes.sh:1-205](), [.github/workflows/ci.yml:69-85]()

### Running Unit Tests

Execute pytest with coverage reporting:

```bash
pip install pytest pytest-cov
pytest --cov=./ --cov-report=xml -v -s
```

The `-v` flag enables verbose output, `-s` shows print statements, and `--cov` generates coverage metrics.

**Sources**: [.github/workflows/ci.yml:70-72](), [docs/devdocs.rst:56-65]()

### Recipe Integration Tests

The [tests/test_recipes.sh:1-205]() script validates the complete training pipeline:

```bash
./tests/test_recipes.sh
```

This script:
1. Sets `RUNNING_TEST_RECIPES=1` environment variable
2. Tests `nit-song070/test-48k-melf0` recipe with mel-spectrogram features
3. Tests `nit-song070/test-48k-world` recipe with WORLD parametric features
4. Validates each stage: data prep, timelag, duration, acoustic, post-filter, vocoder
5. Tests model packaging (stage 99)

**Sources**: [tests/test_recipes.sh:1-205]()

### Recipe Test Coverage

The integration tests cover multiple model configurations:

**Mel-spectrogram Recipe** ([tests/test_recipes.sh:16-93]()):
- Normal setup (stages -1 to 4)
- Multi-stream acoustic model
- Mel-based post-filter training (stages 7-8)
- Neural vocoder training with hn-sinc-nsf (stages 9-10)
- hn-uSFGAN training (stage 11)
- SiFi-GAN training (stage 13)
- Model packaging with different vocoders (stage 99)

**WORLD Recipe** ([tests/test_recipes.sh:99-205]()):
- Normal setup (stages -1 to 6)
- Sinsy baseline model
- Multi-stream acoustic model
- Separate post-filters for MGC and BAP streams
- Post-filter merging with `merge_postfilters.py`
- Neural vocoder variants
- Analysis-by-synthesis (stage 12)

**Sources**: [tests/test_recipes.sh:16-205]()

---

## Continuous Integration Pipeline

NNSVS uses GitHub Actions for automated testing across multiple platforms and Python versions.

### CI/CD Workflow Architecture

```mermaid
graph TB
    subgraph "Trigger Events"
        push["Push to master"]
        pr["Pull Request"]
    end
    
    subgraph "Matrix Strategy"
        ubuntu37["Ubuntu 20.04<br/>Python 3.7"]
        ubuntu38["Ubuntu 20.04<br/>Python 3.8"]
        ubuntu39["Ubuntu 20.04<br/>Python 3.9"]
        ubuntu310["Ubuntu 20.04<br/>Python 3.10"]
        ubuntu311["Ubuntu 20.04<br/>Python 3.11"]
        macos39["macOS latest<br/>Python 3.9"]
        windows39["Windows latest<br/>Python 3.9"]
    end
    
    subgraph "Build Steps"
        checkout["actions/checkout@v3"]
        setup_python["actions/setup-python@v4"]
        install_os["Install OS Dependencies<br/>libsamplerate, libsndfile"]
        install_deps["pip install -r requirements.txt<br/>pip install -e .[dev,lint,test]"]
        install_vocoders["Install PWG, uSFGAN, SiFiGAN"]
    end
    
    subgraph "Validation Steps"
        lint["pysen run lint"]
        pytest["pytest --cov"]
        upload_cov["Upload to Codecov"]
        test_recipes["./tests/test_recipes.sh<br/>(Linux only)"]
    end
    
    push --> ubuntu37
    push --> ubuntu38
    push --> ubuntu39
    push --> ubuntu310
    push --> ubuntu311
    push --> macos39
    push --> windows39
    
    pr --> ubuntu37
    pr --> ubuntu38
    
    ubuntu37 --> checkout
    checkout --> setup_python
    setup_python --> install_os
    install_os --> install_deps
    install_deps --> install_vocoders
    install_vocoders --> lint
    lint --> pytest
    pytest --> upload_cov
    upload_cov --> test_recipes
```

**Sources**: [.github/workflows/ci.yml:1-86]()

### Platform-Specific Dependencies

The CI pipeline installs platform-specific dependencies ([.github/workflows/ci.yml:40-50]()):

| Platform | Dependencies | Installation |
|----------|--------------|--------------|
| Linux (Ubuntu 20.04) | `libsamplerate0`, `libsndfile1` | `apt-get install` |
| macOS | `libsamplerate` | `brew install` |
| Windows | (none required) | N/A |

**Sources**: [.github/workflows/ci.yml:40-50]()

### Test Execution Strategy

The CI workflow executes tests in this order:

1. **Linting** ([.github/workflows/ci.yml:65-67]()): `pysen run lint` validates code style
2. **Unit Tests** ([.github/workflows/ci.yml:69-72]()): `pytest --cov=./ --cov-report=xml`
3. **Coverage Upload** ([.github/workflows/ci.yml:73-77]()): `codecov/codecov-action@v3`
4. **Recipe Tests** ([.github/workflows/ci.yml:78-85]()): `./tests/test_recipes.sh` (Linux only)

Recipe tests run **only on Linux** due to their computational cost and to avoid redundant testing across platforms.

**Sources**: [.github/workflows/ci.yml:65-85]()

---

## Code Quality Standards

NNSVS enforces consistent code quality using **pysen**, which orchestrates multiple linting and formatting tools.

### Code Quality Toolchain

```mermaid
graph LR
    subgraph "Developer Tools"
        pysen["pysen<br/>Unified interface"]
    end
    
    subgraph "Formatting Tools"
        black["black<br/>Code formatter<br/>Version: 19.19b0-20.8"]
        isort["isort<br/>Import sorter<br/>Version: 4.3-5.2.0"]
    end
    
    subgraph "Linting Tools"
        flake8["flake8<br/>Style checker<br/>Version: 3.7-4"]
        flake8_bugbear["flake8-bugbear<br/>Bug detector"]
        mypy["mypy<br/>Type checker<br/>Version: <=0.910"]
    end
    
    subgraph "Commands"
        format_cmd["pysen run format"]
        lint_cmd["pysen run lint"]
    end
    
    pysen --> black
    pysen --> isort
    pysen --> flake8
    pysen --> flake8_bugbear
    pysen --> mypy
    
    format_cmd --> black
    format_cmd --> isort
    
    lint_cmd --> flake8
    lint_cmd --> flake8_bugbear
    lint_cmd --> mypy
```

**Sources**: [setup.py:64-74](), [docs/devdocs.rst:36-53]()

### Formatting Code

Apply automatic code formatting before committing:

```bash
pysen run format
```

This command:
- Runs **black** to reformat Python code to consistent style
- Runs **isort** to sort and organize import statements

**Sources**: [docs/devdocs.rst:39-46]()

### Linting Code

Validate code quality without modifying files:

```bash
pysen run lint
```

This command executes:
- **flake8**: Checks PEP 8 style guide compliance
- **flake8-bugbear**: Detects common bugs and design problems
- **mypy**: Performs static type checking

All linting must pass before submitting a pull request.

**Sources**: [docs/devdocs.rst:48-53](), [.github/workflows/ci.yml:65-67]()

### Docstring Style

NNSVS follows **Google's docstring style** for all Python documentation. Example:

```python
def example_function(param1: int, param2: str) -> bool:
    """Brief description of function.
    
    Longer description if needed.
    
    Args:
        param1: Description of param1.
        param2: Description of param2.
        
    Returns:
        Description of return value.
        
    Raises:
        ValueError: Description of when this is raised.
    """
```

**Sources**: [docs/devdocs.rst:30-34]()

---

## Development Workflow

### Contribution Process

```mermaid
graph TB
    subgraph "Setup Phase"
        fork["Fork Repository"]
        clone["git clone"]
        install["pip install -e .[dev,lint,test]"]
    end
    
    subgraph "Development Phase"
        branch["Create Feature Branch"]
        code["Write Code"]
        test_local["Run Local Tests<br/>pytest -v -s"]
        format["pysen run format"]
        lint["pysen run lint"]
    end
    
    subgraph "Validation Phase"
        commit["git commit"]
        push["git push"]
        pr["Create Pull Request"]
        ci_run["CI Tests Run<br/>Multi-platform"]
        review["Code Review"]
    end
    
    subgraph "Integration Phase"
        approval["Approval"]
        merge["Merge to master"]
        deploy["Package Released<br/>PyPI"]
    end
    
    fork --> clone
    clone --> install
    install --> branch
    branch --> code
    code --> test_local
    test_local --> format
    format --> lint
    lint --> commit
    commit --> push
    push --> pr
    pr --> ci_run
    ci_run --> review
    review --> approval
    approval --> merge
    merge --> deploy
```

**Sources**: [docs/devdocs.rst:1-75](), [.github/workflows/ci.yml:1-86]()

### Pre-commit Checklist

Before submitting a pull request, ensure:

1. **Tests pass locally**: `pytest -v -s`
2. **Code is formatted**: `pysen run format`
3. **Linting passes**: `pysen run lint`
4. **Recipe tests pass** (if modifying core training logic): `./tests/test_recipes.sh`
5. **Documentation updated** (if adding new features)
6. **Docstrings added** (following Google style)

**Sources**: [docs/devdocs.rst:56-65]()

### Building Documentation Locally

To preview documentation changes:

```bash
pip install -e ".[docs]"
sphinx-autobuild docs docs/_build/html/
```

This starts a local server with auto-reload on file changes, typically at `http://localhost:8000`.

**Sources**: [docs/devdocs.rst:67-74]()

---

## Advanced Development Topics

### Adding New Models

When implementing a new model architecture:

1. **Inherit from `BaseModel`**: All models must extend the class defined in `nnsvs/base.py`
2. **Implement required methods**: `forward()`, `inference()`, `prediction_type()`
3. **Add Hydra config**: Create corresponding YAML in `recipes/*/conf/model/`
4. **Write unit tests**: Add tests covering forward/inference passes
5. **Update documentation**: Add model to relevant wiki pages

**Sources**: [nnsvs/base.py]() (implied from architecture diagrams)

### Modifying Training Infrastructure

Changes to `nnsvs/train_util.py` may affect:
- All training scripts (`nnsvs-train`, `nnsvs-train-acoustic`, `nnsvs-train-postfilter`)
- Recipe workflows across all datasets
- Checkpoint format and backward compatibility

Ensure thorough testing with `./tests/test_recipes.sh` before submitting.

**Sources**: [tests/test_recipes.sh:1-205]()

### Versioning and Compatibility

NNSVS version is defined in `nnsvs/version.py` and imported by [setup.py:6]():

```python
version = SourceFileLoader("nnsvs.version", "nnsvs/version.py").load_module().version
```

Breaking changes should be documented in release notes and may require:
- Migration scripts for old checkpoints
- Updated recipe configurations
- Documentation of deprecated features

**Sources**: [setup.py:6]()

---

## Summary

This development guide has covered:

- **Repository structure** with clear separation of library, recipes, tests, and documentation
- **Development setup** using editable install with all dependency groups
- **Testing infrastructure** combining pytest unit tests and recipe integration tests
- **CI/CD pipeline** with multi-platform GitHub Actions workflows
- **Code quality standards** enforced via pysen (black, isort, flake8, mypy)
- **Contribution workflow** from fork to merge

For specific topics:
- **Training models**: See [Recipe System](#6)
- **Model architectures**: See [Core Architecture](#2) and [Model Types Overview](#2.2)
- **Deployment**: See [Deployment and Inference Architecture](#5)

**Sources**: [docs/devdocs.rst:1-75](), [setup.py:1-93](), [.github/workflows/ci.yml:1-86](), [tests/test_recipes.sh:1-205]()

---

