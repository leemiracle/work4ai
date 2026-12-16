<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LLaMA-Factory · page 11 Development · fetched 2026-11-26 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/data/processor/supervised.py](src/llamafactory/data/processor/supervised.py)
- [src/llamafactory/extras/env.py](src/llamafactory/extras/env.py)
- [src/llamafactory/model/model_utils/embedding.py](src/llamafactory/model/model_utils/embedding.py)
- [src/llamafactory/train/hyper_parallel/__init__.py](src/llamafactory/train/hyper_parallel/__init__.py)
- [src/llamafactory/train/hyper_parallel/trainer.py](src/llamafactory/train/hyper_parallel/trainer.py)
- [src/llamafactory/train/hyper_parallel/workflow.py](src/llamafactory/train/hyper_parallel/workflow.py)
- [src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py](src/llamafactory/v1/plugins/trainer_plugins/optimizers/optimizer.py)
- [src/llamafactory/webui/components/eval.py](src/llamafactory/webui/components/eval.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)

</details>



This page provides technical guidance for developers contributing to or extending the LLaMA Factory framework. It covers the testing infrastructure, code quality tooling, CI/CD workflows, and extension points for adding new functionality.

For information about deploying LLaMA Factory, see [Deployment](#10). For configuration and usage, see [Getting Started](#2) and [Configuration System](#4).

---

## Development Environment Setup

### Installing Development Dependencies

LLaMA Factory uses `pyproject.toml` (with `hatchling` as the build backend) for package metadata and dependency management. The recommended approach in CI and local development is to use [`uv`](https://github.com/astral-sh/uv) for fast, reproducible installs.

```bash
# Create virtual environment and install package (editable) plus CPU-only torch
uv venv
uv pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
uv pip install -e .
uv pip install -r requirements/dev.txt
```

Core package dependencies and version bounds are declared in [pyproject.toml:38-76](). The package version is read dynamically by hatchling from the `VERSION` constant in [src/llamafactory/extras/env.py:22]().

**Sources:** [pyproject.toml:1-91](), [src/llamafactory/extras/env.py:22](), [.github/workflows/tests.yml:67-73]()

### Environment Inspection

The `print_env()` function provides a standardized way to report the development environment, including versions of PyTorch, Transformers, Datasets, PEFT, and hardware-specific info (CUDA/NPU).

[src/llamafactory/extras/env.py:25-102]()

| Component | Detection Method |
|-----------|------------------|
| `llamafactory` version | Constant `VERSION` [src/llamafactory/extras/env.py:22]() |
| Hardware | `is_torch_cuda_available`, `is_torch_npu_available` [src/llamafactory/extras/env.py:34]() |
| Git Commit | `git rev-parse HEAD` [src/llamafactory/extras/env.py:91]() |

**Sources:** [src/llamafactory/extras/env.py:1-103]()

---

## Testing Framework

The LLaMA Factory test suite is organized into unit and integration tests, with specialized utilities for model comparison and dataset validation.

For deep technical details on the testing infrastructure, fixtures, and model loading helpers, see [Testing Framework](#11.1).

### Test Organization

Tests are organized by subsystem under the `tests/` directory, with a parallel `tests_v1/` directory for the experimental engine. Both are included in the default `make test` invocation [Makefile:31]().

The [tests/version.txt:2]() file controls cache invalidation in CI workflows; update its content when tests require fresh model downloads.

**Sources:** [Makefile:3](), [Makefile:31](), [tests/version.txt:1-3]()

### Test Utilities

The `test_utils` module provides reusable components for model testing, such as `compare_model` to verify state dictionaries and `check_lora_model` to validate adapter configurations.

```mermaid
graph LR
    subgraph "test_utils.py"
        LoadTrain["load_train_model()"]
        LoadInfer["load_infer_model()"]
        Compare["compare_model()"]
        CheckLora["check_lora_model()"]
    end
    
    subgraph "Test Cases"
        CollatorTest["test_collator.py"]
        LoraTest["test_lora.py"]
    end
    
    LoadTrain --> Compare
    LoadInfer --> Compare
    Compare --> LoraTest
    CheckLora --> LoraTest
```

**Sources:** [tests/data/test_collator.py:24-30]()

---

## Code Quality and CI/CD

LLaMA Factory maintains high code quality through automated linting, formatting, and a robust CI/CD pipeline. For details on GitHub Actions workflows and the release process, see [Code Quality and CI/CD](#11.2).

### Makefile and Tooling

The project uses a `Makefile` to standardize development tasks. It auto-detects `uv` for execution [Makefile:7-10]().

| Command | Action |
|---------|--------|
| `make style` | Fixes linting and formatting issues using `ruff` [Makefile:26-28]() |
| `make quality` | Checks linting and formatting without applying fixes [Makefile:22-24]() |
| `make license` | Verifies Apache-2.0 headers via `tests/check_license.py` [Makefile:19-20]() |
| `make test` | Runs `pytest` with `WANDB_DISABLED=true` [Makefile:30-31]() |

### CI/CD Workflows

The main `tests` workflow [.github/workflows/tests.yml:1-104]() runs on every push and PR to `main`.

```mermaid
graph TB
    subgraph "GitHub Actions: tests.yml"
        Trigger["Push / PR to main"]
        Matrix["Matrix: OS (Ubuntu, Win, Mac) x Python (3.11-3.13)"]
        Steps["Steps"]
        
        Setup["Install uv & deps"]
        Quality["make quality & make license"]
        Build["make build"]
        Test["make test"]
    end
    
    Trigger --> Matrix
    Matrix --> Steps
    Steps --> Setup --> Quality --> Build --> Test
```

**Sources:** [Makefile:1-32](), [.github/workflows/tests.yml:1-104](), [.github/workflows/publish.yml:1-38]()

---

## Extending LLaMA Factory

LLaMA Factory is designed to be modular. For a step-by-step guide on adding new templates, tools, multimodal plugins, or hardware kernels, see [Extending LLaMA Factory](#11.3).

### Key Extension Points

*   **Data Processing:** New data formats can be added by implementing a `DataConverterPlugin` or extending the `DatasetProcessor` hierarchy [src/llamafactory/data/processor/supervised.py:51]().
*   **Model Initialization:** Custom embedding initialization (e.g., description-based) can be added to the embedding module [src/llamafactory/model/model_utils/embedding.py:132]().
*   **Training Engines:** The `hyper_parallel` integration demonstrates how to extend the trainer for specialized distributed strategies like Context Parallelism (CP) [src/llamafactory/train/hyper_parallel/trainer.py:135]().

### Example: HyperParallel Integration

The `HyperParallelTrainer` extends `CustomSeq2SeqTrainer` to replace Accelerate's FSDP2 with a specialized implementation supporting `cp_size` for sequence parallelism.

```mermaid
graph TD
    subgraph "Training Extension Space"
        CustomSeq2SeqTrainer["CustomSeq2SeqTrainer<br/>(sft/trainer.py)"]
        HyperParallelTrainer["HyperParallelTrainer<br/>(hyper_parallel/trainer.py)"]
        HSDPModule["HSDPModule<br/>(hyper_parallel.integration)"]
    end

    CustomSeq2SeqTrainer -- inherits --> HyperParallelTrainer
    HyperParallelTrainer -- uses --> HSDPModule
    
    subgraph "Logic Association"
        RunSFT["run_sft()<br/>(hyper_parallel/workflow.py)"]
        PrepareHP["_prepare_hp_args()"]
    end

    RunSFT --> PrepareHP
    PrepareHP --> HyperParallelTrainer
```

**Sources:** [src/llamafactory/train/hyper_parallel/trainer.py:135-150](), [src/llamafactory/train/hyper_parallel/workflow.py:41-59](), [src/llamafactory/data/processor/supervised.py:34-49]()

---

