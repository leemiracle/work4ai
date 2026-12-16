<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/LlamaFactory · page 11 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [pyproject.toml](pyproject.toml)
- [src/llamafactory/v1/plugins/model_plugins/initialization.py](src/llamafactory/v1/plugins/model_plugins/initialization.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/data/test_collator.py](tests/data/test_collator.py)
- [tests/version.txt](tests/version.txt)
- [tests_v1/conftest.py](tests_v1/conftest.py)
- [tests_v1/plugins/model_plugins/test_kernel_plugin.py](tests_v1/plugins/model_plugins/test_kernel_plugin.py)

</details>



This page provides a high-level overview of the testing infrastructure and development workflows used in LlamaFactory. It covers the organization of test suites for both v0 and v1 architectures, the CI/CD pipelines for automated validation, and the tools used to maintain code quality.

## Test Infrastructure

LlamaFactory maintains two parallel test suites to support its evolving architecture. The standard tests for the stable v0 architecture are located in `tests/`, while the experimental v1 architecture tests reside in `tests_v1/` [[Makefile:3-28]]().

### Test Suite Organization
The testing framework is built on `pytest` and utilizes specialized markers to manage hardware requirements and execution speed:
- **`runs_on`**: Restricts tests to specific hardware backends like `cpu`, `cuda`, `mps`, or `npu` [[tests/conftest.py:41-44]]().
- **`require_distributed`**: Identifies tests that need multi-device environments, often defaulting to 2 devices [[tests/conftest.py:45-48]]().
- **`slow`**: Marks long-running integration tests that can be skipped by default to speed up development cycles [[tests/conftest.py:37-40]]().

### Shared Fixtures and Utilities
Common testing logic is managed through `conftest.py` files. The project uses `uv` for fast dependency management in CI environments [[.github/workflows/tests.yml:60-72]](). Configuration includes:
- **Environment Management**: `tests/conftest.py` manages distributed process group cleanup [[tests/conftest.py:122-128]]() and patches hardware visibility based on markers [[tests/conftest.py:130-163]]().
- **V1 Compatibility**: `tests_v1/conftest.py` includes logic to skip v1 tests if the `transformers` version is below 4.57.0 [[tests_v1/conftest.py:112-116]]().
- **Mocking**: Tests for v1 kernels use `unittest.mock` to simulate NPU environments and verify fused kernel application [[tests_v1/plugins/model_plugins/test_kernel_plugin.py:22-42]]().

For details on running tests and configuring the environment, see [Test Infrastructure](#11.1).

### Test Component Mapping
The following diagram associates natural language testing concepts with their corresponding code entities.

**Testing Entity Relationship**
```mermaid
graph TD
    subgraph "Test_Execution"
        ["pytest"] -- "uses" --> ["tests/conftest.py"]
        ["Makefile"] -- "invokes" --> ["pytest"]
    end

    subgraph "v0_Test_Suite_(tests/)"
        ["tests/data/test_collator.py"]
        ["tests/model/test_lora.py"]
    end

    subgraph "v1_Test_Suite_(tests_v1/)"
        ["tests_v1/conftest.py"]
        ["tests_v1/plugins/model_plugins/test_kernel_plugin.py"]
    end

    subgraph "v1_Entities"
        ["tests_v1/plugins/model_plugins/test_kernel_plugin.py"] -- "tests" --> ["apply_default_kernels"]
        ["tests_v1/conftest.py"] -- "uses" --> ["get_current_accelerator"]
    end

    ["tests/conftest.py"] -- "defines" --> ["runs_on_marker"]
    ["tests/conftest.py"] -- "defines" --> ["require_distributed_marker"]
```
Sources: [[Makefile:27-28]](), [[tests/conftest.py:35-49]](), [[tests/data/test_collator.py:24-29]](), [[tests_v1/conftest.py:28-33]](), [[tests_v1/plugins/model_plugins/test_kernel_plugin.py:33-41]]().

---

## Code Quality and CI/CD

LlamaFactory uses GitHub Actions and a standardized `Makefile` to enforce code quality across all contributions.

### Automated Workflows
The CI/CD pipeline consists of several specialized workflows:
- **`tests.yml`**: Validates cross-platform compatibility across Ubuntu, Windows, and macOS for Python versions 3.11 to 3.13 [[.github/workflows/tests.yml:22-34]](). It also tests backward compatibility with specific `transformers` versions like 4.55.0 [[.github/workflows/tests.yml:37-43]]().
- **Hardware Workflows**: Specific workflows (e.g., `tests_cuda.yml`) run hardware-accelerated tests on specialized runners.
- **Docker/Publishing**: Automated builds for Docker images and package publishing to PyPI are handled via dedicated actions.

### Quality Control Tools
The project utilizes `ruff` for linting and formatting, configured in `pyproject.toml` with a line length of 119 and Google-style docstring conventions [[pyproject.toml:93-143]](). Developers use the `Makefile` to run these checks locally:
- `make style`: Auto-fixes linting issues and formats code using `ruff check --fix` and `ruff format` [[Makefile:23-25]]().
- `make quality`: Checks for violations without modifying files [[Makefile:19-21]]().
- `make license`: Ensures all source files contain the Apache-2.0 license headers [[Makefile:16-17]]().
- `make build`: Packages the project using `uv build` or `python -m build` [[Makefile:9-10]]().

For details on contribution guidelines and CI configuration, see [Code Quality and CI/CD](#11.2).

### CI/CD Workflow Mapping
The following diagram bridges the high-level CI/CD stages to the specific files and tools involved.

**CI/CD Pipeline Architecture**
```mermaid
graph LR
    subgraph "Local_Dev"
        ["Makefile"] -- "calls" --> ["ruff"]
        ["Makefile"] -- "calls" --> ["pytest"]
        ["Makefile"] -- "calls" --> ["check_license.py"]
    end

    subgraph "GitHub_Actions"
        [".github/workflows/tests.yml"] -- "matrix" --> ["Python_3.11-3.13"]
        [".github/workflows/tests.yml"] -- "uses" --> ["uv"]
    end

    ["ruff"] -- "config" --> ["pyproject.toml"]
    ["pyproject.toml"] -- "defines" --> ["project.dependencies"]
    ["tests.yml"] -- "checks" --> ["make_style"]
    ["tests.yml"] -- "checks" --> ["make_test"]
```
Sources: [[Makefile:1-28]](), [[.github/workflows/tests.yml:27-34]](), [[.github/workflows/tests.yml:86-100]](), [[pyproject.toml:38-76]](), [[pyproject.toml:93-125]]().

---

## Environment Inspection

For debugging and development, LlamaFactory provides environment inspection utilities. The version of the codebase is dynamically tracked via `src/llamafactory/extras/env.py` [[pyproject.toml:89-91]](). 

Testing cache validity is managed via `tests/version.txt`, which triggers cache invalidation in CI when the version string is updated [[.github/workflows/tests.yml:84]](), [[tests/version.txt:1-2]]().

Sources: [[pyproject.toml:89-91]](), [[.github/workflows/tests.yml:79-85]](), [[tests/version.txt:1-3]]().

---

