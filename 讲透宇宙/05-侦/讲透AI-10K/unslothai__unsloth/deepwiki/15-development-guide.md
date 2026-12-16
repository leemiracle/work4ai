<!-- source: DeepWiki mcp.deepwiki.com · repo unslothai/unsloth · page 15 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [scripts/enforce_kwargs_spacing.py](scripts/enforce_kwargs_spacing.py)
- [scripts/run_ruff_format.py](scripts/run_ruff_format.py)
- [scripts/stamp_studio_release.py](scripts/stamp_studio_release.py)
- [scripts/sync_allow_scripts_pins.py](scripts/sync_allow_scripts_pins.py)
- [tests/studio/test_sync_allow_scripts_pins.py](tests/studio/test_sync_allow_scripts_pins.py)
- [tests/test_enforce_kwargs_spacing.py](tests/test_enforce_kwargs_spacing.py)
- [tests/test_enforce_kwargs_spacing_residual.py](tests/test_enforce_kwargs_spacing_residual.py)
- [tests/test_formatter_fixed_point.py](tests/test_formatter_fixed_point.py)
- [tests/test_run_ruff_format_jobs.py](tests/test_run_ruff_format_jobs.py)
- [tests/test_run_ruff_format_pin.py](tests/test_run_ruff_format_pin.py)
- [tests/test_scripts_write_lf.py](tests/test_scripts_write_lf.py)

</details>



This page provides a high-level overview for developers aiming to extend the Unsloth codebase or contribute patches. It outlines how dependencies are managed, the architectural pattern for supporting diverse model families with custom runtime patches, the subprocess worker pattern for backend isolation, code quality enforcement via custom formatters, and testing infrastructure. For detailed instructions, refer to the child pages below.

---

## Dependency Management and Setup

Unsloth uses `pyproject.toml` to define a system of optional dependency groups (`[project.optional-dependencies]`), capturing platform-specific variants and version isolation across CUDA, ROCm, and PyTorch versions. Installation scripts like `setup.sh` and `install.ps1` bootstrap environments by invoking these extras, deploying matching sets of `transformers`, `bitsandbytes`, `xformers`, and other libraries tuned for specific CUDA toolkits and PyTorch builds.

For details on environment bootstrapping, Docker images, transformers version isolation, and build requirements, see [Dependency Management and Setup](#15.1).

```mermaid
graph TD
    pyproject["pyproject.toml"] --> setup_sh["setup.sh / install.ps1"]
    setup_sh --> conda_env["conda environment activation"]
    conda_env --> transformers_venv["transformers version isolation directories (.venv_t5)"]
    transformers_venv --> docker_image["Docker images with pinned dependencies"]
    docker_image --> runtime_libs["runtime libraries: torch, xformers, bitsandbytes"]

    classDef file fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: `pyproject.toml`, `studio/install_python_stack.py`, `studio/install_llama_prebuilt.py`

---

## Extending Model Support

Unsloth supports multiple model architectures through a consistent **pre_patch / post_patch** pattern that integrates custom runtime behavior and optimizations into HuggingFace transformers classes. When loading a model via `FastLanguageModel.from_pretrained()`, the architecture is inspected to select the appropriate model class, apply `pre_patch()` monkeypatches to attention and decoder layers, and execute `post_patch()` adjustments.

For a step-by-step tutorial on adding new architectures, see [Extending Model Support](#15.2).

```mermaid
flowchart LR
    A["FastLanguageModel.from_pretrained()"] -->|detect| B["ModelMeta registry"]
    B -->|pre_patch| C["pre_patch() methods"]
    C -->|patch forward()| D["transformers Attention, DecoderLayer"]
    D -->|load weights| E["AutoModelForCausalLM.from_pretrained"]
    E -->|post_patch| F["post_patch() adjustments"]
    F --> G["FastLanguageModel instance"]
```

Sources: `unsloth/models/gemma.py`, `unsloth/models/gemma2.py`, `unsloth/models/qwen3.py`, `unsloth/models/granite.py`

---

## Subprocess Worker Pattern

Studio backend isolates training, inference, and export tasks into subprocesses spawned via `worker.py`. The main FastAPI process manages orchestrators that communicate with subprocess workers using multiprocessing queues. Each worker handles environment activation, such as setting up specific transformers version environments, and executes a command loop for tasks.

For full details on the worker loop, environment activation logic, and inter-process communication, see [Subprocess Worker Pattern](#15.3).

Sources: `studio/backend/worker.py`

---

## Code Quality and Contributing

Unsloth maintains strict code quality and consistency via `ruff` linting and automated pre-commit hooks configured in `.pre-commit-config.yaml` [/.pre-commit-config.yaml:1-61](). Custom code formatting is managed by `scripts/run_ruff_format.py` [/\scripts/run_ruff_format.py:1-158]() working in tandem with `scripts/enforce_kwargs_spacing.py` [/\scripts/enforce_kwargs_spacing.py:1-174]() to enforce keyword argument spacing, import blank line adjustments, and AST-preserving rewrite rules. Additional scripts like `scripts/sync_allow_scripts_pins.py` [/\scripts/sync_allow_scripts_pins.py:1-146]() and `scripts/stamp_studio_release.py` [/\scripts/stamp_studio_release.py:1-205]() manage dependency script approvals and release version stamping.

For detailed policies on contribution guidelines, linting hooks, and security scanning, see [Code Quality and Contributing](#15.4).

```mermaid
graph TD
    precommit[".pre-commit-config.yaml"] --> ruffhook["ruff linter"]
    precommit --> customfmt["scripts/run_ruff_format.py"]
    customfmt --> spacing["scripts/enforce_kwargs_spacing.py"]
    spacing --> astpass["AST-preserving keyword & import formatting"]
    precommit --> syncpins["scripts/sync_allow_scripts_pins.py"]
```

Sources: `.pre-commit-config.yaml`, `scripts/run_ruff_format.py`, `scripts/enforce_kwargs_spacing.py`, `scripts/sync_allow_scripts_pins.py`, `scripts/stamp_studio_release.py`

---

## CI/CD and Test Infrastructure

The testing suite relies on `pytest` covering unit tests, formatting fixed-point verifications (`tests/test_formatter_fixed_point.py` [/\tests/test_formatter_fixed_point.py:1-172](), `tests/test_run_ruff_format_pin.py` [/\tests/test_run_ruff_format_pin.py:1-172]()), and subprocess chunking logic (`tests/test_run_ruff_format_jobs.py` [/\tests/test_run_ruff_format_jobs.py:1-188]()). GitHub Actions workflows orchestrate backend/frontend CI, smoke tests, cross-platform parity, and GPU-enabled runs.

For comprehensive test layout, Playwright harnesses, and CI workflows, see [CI/CD and Test Infrastructure](#15.5).

Sources: `tests/test_formatter_fixed_point.py`, `tests/test_run_ruff_format_pin.py`, `tests/test_run_ruff_format_jobs.py`, `tests/test_scripts_write_lf.py`

---

For detailed technical instructions and code examples, please consult the child pages:

- [Dependency Management and Setup](#15.1)
- [Extending Model Support](#15.2)
- [Subprocess Worker Pattern](#15.3)
- [Code Quality and Contributing](#15.4)
- [CI/CD and Test Infrastructure](#15.5)

---

