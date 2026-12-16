<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/open_clip · page 6 Development and Contributing · fetched 2026-11-19 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [pyproject.toml](pyproject.toml)
- [requirements-test.txt](requirements-test.txt)
- [requirements-training.txt](requirements-training.txt)
- [requirements.txt](requirements.txt)
- [tests/test_inference_simple.py](tests/test_inference_simple.py)
- [tests/test_training_simple.py](tests/test_training_simple.py)

</details>



This document provides information for developers who want to contribute to the OpenCLIP project. It covers the development environment setup, repository structure, contributing guidelines, and provides an overview of the testing infrastructure. For more detailed information on specific topics, see the related pages: [Testing](#6.1), [CI/CD Pipeline](#6.2), and [Adding New Models](#6.3).

## Development Environment Setup

Setting up a proper development environment is essential for working with OpenCLIP. The repository defines its dependencies and build system in `pyproject.toml` [pyproject.toml:1-44]().

### Local Development Environment

The recommended approach is to set up a virtual environment and install OpenCLIP in development mode:

1. Create and activate a Python virtual environment:

```bash
python3 -m venv .env
source .env/bin/activate
```

2. Install the package in development mode:

```bash
# Install directly with pip in editable mode
pip install -e .
```

### Installing Development Dependencies

Depending on your development focus, you may need additional dependencies defined in `pyproject.toml` under `optional-dependencies` [pyproject.toml:47-61]():

```bash
# For training-related development (includes webdataset, pandas, transformers)
pip install -e .[training]
```

```bash
# For test-related development (includes pytest, pytest-split, and training deps)
pip install -e .[test]
```

Sources: [pyproject.toml:35-61](), [requirements.txt:1-9](), [requirements-training.txt:1-13](), [requirements-test.txt:1-6]()

## Repository Structure

The OpenCLIP repository is structured to separate core components from training infrastructure. The build system includes both `src/open_clip` and `src/open_clip_train` in the package [pyproject.toml:71-74]().

### Repository Organization Diagram

```mermaid
graph TD
    subgraph "Repository_Root"
        PT["pyproject.toml"]
        SRC["src/"]
        TESTS["tests/"]
        GITHUB[".github/"]
    end
    
    subgraph "Source_Code_Entity_Space"
        SRC --> OPEN_CLIP["open_clip/"]
        SRC --> TRAIN["open_clip_train/"]
        
        OPEN_CLIP --> MODELS["models/"]
        OPEN_CLIP --> TOKENIZER["tokenizer.py"]
        OPEN_CLIP --> FACTORY["factory.py"]
        OPEN_CLIP --> LOSS["loss.py"]
        OPEN_CLIP --> MODEL_CFG["model_configs/"]
        
        TRAIN --> MAIN["open_clip_train/main.py"]
        TRAIN --> DATA["open_clip_train/data.py"]
        TRAIN --> DIST["open_clip_train/distributed.py"]
        TRAIN --> SCHEDULER["open_clip_train/scheduler.py"]
    end
    
    subgraph "Testing_Infrastructure"
        TESTS --> TEST_INF["test_inference_simple.py"]
        TESTS --> TEST_TRAIN["test_training_simple.py"]
        TESTS --> TEST_UTIL["util_test.py"]
    end
    
    subgraph "CI_CD_Workflows"
        GITHUB --> WORKFLOWS["workflows/"]
        WORKFLOWS --> CI["ci.yml"]
    end
```

The repository consists of two main Python packages:

1. `open_clip` - Core models and inference functionality.
2. `open_clip_train` - Training infrastructure, orchestrated primarily via `main.py` [tests/test_training_simple.py:6-6]().

Sources: [pyproject.toml:71-74](), [tests/test_training_simple.py:6-6]()

## Development Workflow

### Making Changes to OpenCLIP

When contributing to OpenCLIP, follow these general steps:

1. **Fork the repository**: Create a fork of the OpenCLIP repository on GitHub.
2. **Create a branch**: Make a branch for your changes.
3. **Implement changes**: Make your code changes, including appropriate tests.
4. **Run tests locally**: Ensure all tests pass using `pytest`.
5. **Submit a pull request**: Create a PR to merge your changes into the `main` branch.

### Pull Request Process Diagram

```mermaid
flowchart TD
    start["Start Development"]
    fork["Fork Repository"]
    branch["Create Branch"]
    develop["Implement Changes"]
    test["Run Tests Locally"]
    pr["Create Pull Request"]
    review["Code Review"]
    ci["CI Checks Run"]
    merge["Merge to Main"]
    
    start --> fork
    fork --> branch
    branch --> develop
    develop --> test
    test --> |"Tests Pass"| pr
    test --> |"Tests Fail"| develop
    pr --> review
    pr --> ci
    review --> |"Approved"| merge
    ci --> |"Checks Pass"| merge
    ci --> |"Checks Fail"| develop
    review --> |"Changes Requested"| develop
```

Sources: [.github/workflows/ci.yml:3-15]()

## Testing Framework

OpenCLIP uses `pytest` for its testing suite [pyproject.toml:76-80](). Tests are located in the `tests/` directory and cover inference, training, and regression.

### Running Tests Locally

To run the tests locally:

```bash
# Run all tests except regression tests
python -m pytest -m "not regression_test" tests

# Run a specific training test (e.g., CoCa)
python -m pytest tests/test_training_simple.py -k "test_training_coca"
```

The suite includes:
- **Inference Tests**: Verify model outputs for specific pretrained weights [tests/test_inference_simple.py:17-27]().
- **Training Tests**: Use `dataset-type synthetic` to verify the training loop in `open_clip_train.main` [tests/test_training_simple.py:12-25]().
- **Regression Tests**: Compare current model behavior against a reference git revision using `util_test.py` [.github/workflows/ci.yml:87-90]().

For details, see [Testing](#6.1).

Sources: [pyproject.toml:76-80](), [tests/test_training_simple.py:12-80](), [tests/test_inference_simple.py:9-14](), [.github/workflows/ci.yml:109-115]()

## Continuous Integration Pipeline

OpenCLIP uses GitHub Actions for CI, defined in `.github/workflows/ci.yml`. The pipeline triggers on pushes and PRs to `main` [.github/workflows/ci.yml:3-15]().

### CI Workflow Diagram

```mermaid
flowchart TD
    push["Push to Branch/PR"]
    trigger["CI Workflow Triggered"]
    setup["Set Up Python Environment"]
    cache["Venv & Duration Cache"]
    testdata["Prepare Regression Data"]
    unittests["Run Unit Tests (pytest-split)"]
    regtests["Run Regression Tests"]
    artifact["Upload Test Durations"]
    complete["CI Complete"]
    
    push --> trigger
    trigger --> setup
    setup --> cache
    cache --> testdata
    testdata --> unittests
    unittests --> regtests
    regtests --> artifact
    artifact --> complete
```

The CI utilizes `pytest-split` to parallelize tests across multiple jobs by tracking execution durations [.github/workflows/ci.yml:37-42](), [.github/workflows/ci.yml:99-108]().

For details, see [CI/CD Pipeline](#6.2).

Sources: [.github/workflows/ci.yml:1-122](), [requirements-test.txt:1-1]()

## Model Configuration

OpenCLIP is extensible via JSON configuration files. These files define the architecture of the vision and text towers.

### Model Configuration Logic Diagram

```mermaid
graph LR
    subgraph "Code_Entity_Space"
        FACTORY["open_clip.create_model_and_transforms"]
        REGISTRY["open_clip.add_model_config"]
        JSON["src/open_clip/model_configs/*.json"]
    end

    JSON -->|Loaded by| REGISTRY
    REGISTRY -->|Used by| FACTORY
    FACTORY -->|Instantiates| CLIP["CLIP / CustomTextCLIP"]
```

Configurations include parameters like `embed_dim`, `vision_cfg`, and `text_cfg`. For example, a config might specify a `timm_model_name` for the vision tower or a `hf_tokenizer_name` for the text tower.

For details, see [Adding New Models](#6.3).

Sources: [tests/test_inference_simple.py:23-27](), [tests/test_training_simple.py:56-59]()

---

