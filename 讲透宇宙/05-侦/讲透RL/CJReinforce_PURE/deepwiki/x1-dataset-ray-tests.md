<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page Dataset & Ray Tests · fetched 2026-12-07 -->

# Dataset & Ray Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/dataset.yml](.github/workflows/dataset.yml)
- [.github/workflows/ray_test.yml](.github/workflows/ray_test.yml)

</details>



## Purpose and Scope

This document covers the component-level unit tests that validate dataset preparation and Ray distributed computing functionality. These tests run as part of the CI/CD pipeline to ensure data processing correctness and distributed execution reliability before proceeding to end-to-end training tests.

The dataset tests validate data loading, preprocessing, and formatting in the `tests/verl` directory. The Ray tests verify distributed computing primitives, GPU communication, and worker management in the `tests/ray` directory.

For information about end-to-end training tests that use these validated components, see [End-to-End Training Tests](#4.2). For other component tests including model compatibility and vLLM integration, see [Model Compatibility Tests](#4.3.2) and [vLLM Integration Tests](#4.3.3).

## Test Architecture Overview

The dataset and Ray tests operate at different levels of the testing hierarchy, validating foundational components before E2E tests run:

```mermaid
graph TB
    subgraph "Pre-Commit Validation"
        FORMAT["Code Format<br/>yapf_format.yml"]
        SANITY["Sanity Tests<br/>sanity.yml"]
    end
    
    subgraph "Component Unit Tests"
        DATASET_WF["Dataset Tests<br/>.github/workflows/dataset.yml"]
        RAY_WF["Ray Tests<br/>.github/workflows/ray_test.yml"]
    end
    
    subgraph "Test Targets"
        VERL_TESTS["tests/verl/<br/>Dataset loading & formatting"]
        RAY_RVDZ["tests/ray/test_rvdz.py<br/>CuPy-based validation"]
        RAY_MULTI["tests/ray/<br/>8-GPU distributed tests"]
    end
    
    subgraph "E2E Tests"
        E2E_GSM8K["GSM8K E2E Tests"]
        E2E_SFT["SFT E2E Tests"]
    end
    
    FORMAT --> SANITY
    SANITY --> DATASET_WF
    SANITY --> RAY_WF
    
    DATASET_WF --> VERL_TESTS
    DATASET_WF --> RAY_RVDZ
    RAY_WF --> RAY_MULTI
    
    VERL_TESTS --> E2E_GSM8K
    RAY_MULTI --> E2E_GSM8K
    RAY_MULTI --> E2E_SFT
```

**Dataset Tests Workflow Execution Flow**

Sources: [.github/workflows/dataset.yml:1-43]()

The dataset and Ray tests serve as gatekeepers for the CI/CD pipeline, ensuring basic functionality before expensive E2E tests execute.

## Dataset Tests

### Overview

Dataset tests validate the data loading and preprocessing pipeline used throughout the training system. These tests ensure that datasets are correctly formatted for PRM training, supervised fine-tuning, and reinforcement learning workflows.

```mermaid
graph LR
    subgraph "Workflow Trigger"
        PUSH["Push/PR to main or v0.2.x<br/>*.py files changed"]
    end
    
    subgraph "Test Execution"
        CLONE["Clone verl-data repo<br/>~/verl-data"]
        INSTALL["pip install -e .[test]"]
        PYTEST_VERL["pytest -s -x tests/verl"]
        PYTEST_RVDZ["pytest -s -x test_rvdz.py"]
    end
    
    subgraph "Test Environment"
        RUNNER["self-hosted GPU runner"]
        NATIVE["Native environment<br/>no container"]
    end
    
    PUSH --> CLONE
    CLONE --> INSTALL
    INSTALL --> PYTEST_VERL
    PYTEST_VERL --> PYTEST_RVDZ
    
    RUNNER -.runs on.-> INSTALL
    NATIVE -.environment.-> INSTALL
```

**Dataset Test Workflow Structure**

Sources: [.github/workflows/dataset.yml:25-43]()

### Workflow Configuration

The dataset test workflow is defined in `.github/workflows/dataset.yml` with the following characteristics:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Workflow Name** | `dataset` | Identifies the workflow in GitHub Actions |
| **Trigger Branches** | `main`, `v0.2.x` | Validates changes to release branches |
| **Trigger Paths** | `**/*.py`, `.github/workflows/dataset.yml` | Runs only when Python code or workflow changes |
| **Runner** | `[self-hosted, gpu]` | Requires GPU-enabled runner |
| **Container** | None | Runs in native environment |
| **Permissions** | `contents: read` | Read-only access for security |

Sources: [.github/workflows/dataset.yml:1-27]()

### Test Execution Steps

The workflow executes tests in two phases:

**Phase 1: Dataset Validation**

1. **Repository checkout** - Uses `actions/checkout@v4.2.2` with full history (`fetch-depth: 0`)
2. **Dependency installation** - Runs `pip install -e .[test] --user` to install the repository with test dependencies
3. **Data repository setup** - Clones `https://github.com/eric-haibin-lin/verl-data` to `~/verl-data` if not already present
4. **Dataset tests** - Executes `pytest -s -x tests/verl` to validate dataset loading and preprocessing

Sources: [.github/workflows/dataset.yml:29-38]()

**Phase 2: Ray RVDZ Test**

After dataset validation, the workflow runs a CuPy-based Ray test:

1. Changes to `tests/ray` directory
2. Executes `pytest -s -x test_rvdz.py` to validate Ray distributed computing with CuPy

This test is currently run on the GPU runner but includes a note that it should be moved to L20 runners when the Dockerfile is ready.

Sources: [.github/workflows/dataset.yml:39-42]()

### Pytest Flags

Both test phases use the following pytest flags:

- `-s` - Disables output capture, showing print statements and logs
- `-x` - Stops on first test failure (fail-fast mode)

These flags ensure quick feedback during development and make debugging easier when tests fail.

## Ray Tests

### Overview

Ray tests validate the distributed computing infrastructure that enables multi-GPU training. These tests verify GPU communication, worker management, and distributed primitives required for large-scale training workflows.

```mermaid
graph TB
    subgraph "Workflow Configuration"
        TRIGGER["Push/PR to main or v0.2.x<br/>*.py or ray_test.yml changed"]
        RUNNER["self-hosted l20-0<br/>8x L20 GPUs"]
        CONTAINER["verlai/verl container<br/>PyTorch 2.4.0, CUDA 12.4<br/>vLLM 0.6.3, Ray 2.10"]
    end
    
    subgraph "Environment Setup"
        PROXY["Proxy configuration<br/>HTTP_PROXY, HTTPS_PROXY"]
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1"]
        INSTALL["Install dependencies<br/>hf_transfer, repo, ray>=2.40.0"]
    end
    
    subgraph "Test Execution"
        CD["cd tests/ray"]
        PYTEST["pytest -s -x<br/>--ignore=test_check_worker_alive.py<br/>--ignore=test_rvdz.py"]
    end
    
    subgraph "Tests Included"
        GPU8["8-GPU distributed tests"]
        WORKER["Worker management tests"]
        COMM["GPU communication tests"]
    end
    
    TRIGGER --> RUNNER
    RUNNER --> CONTAINER
    CONTAINER --> PROXY
    PROXY --> HF_TRANSFER
    HF_TRANSFER --> INSTALL
    INSTALL --> CD
    CD --> PYTEST
    PYTEST --> GPU8
    PYTEST --> WORKER
    PYTEST --> COMM
```

**Ray Test Workflow Architecture**

Sources: [.github/workflows/ray_test.yml:1-49]()

### Workflow Configuration

The Ray test workflow requires a more sophisticated environment than dataset tests:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| **Workflow Name** | `ray` | Identifies the workflow in GitHub Actions |
| **Trigger Branches** | `main`, `v0.2.x` | Validates changes to release branches |
| **Trigger Paths** | `**/*.py`, `.github/workflows/ray_test.yml` | Runs only when Python code or workflow changes |
| **Runner** | `[self-hosted, l20-0]` | Requires specific L20 GPU pool with 8 GPUs |
| **Container** | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` | Full ML stack with Ray 2.10 |
| **Container Options** | `--gpus all --shm-size=10g` | All GPUs accessible, 10GB shared memory |
| **Permissions** | `contents: read` | Read-only access for security |

Sources: [.github/workflows/ray_test.yml:1-35]()

### Environment Variables

The Ray tests require specific environment configuration for external service access:

```mermaid
graph LR
    subgraph "Network Configuration"
        HTTP["HTTP_PROXY"]
        HTTPS["HTTPS_PROXY"]
        NO["NO_PROXY<br/>localhost,127.0.0.1"]
    end
    
    subgraph "Hugging Face Optimization"
        HF_TRANSFER["HF_HUB_ENABLE_HF_TRANSFER=1<br/>Fast model downloads"]
    end
    
    HTTP --> HF_TRANSFER
    HTTPS --> HF_TRANSFER
    NO --> HF_TRANSFER
```

**Environment Variable Configuration**

Sources: [.github/workflows/ray_test.yml:28-32]()

The proxy configuration is stored as GitHub secrets (`PROXY_HTTP`, `PROXY_HTTPS`) and enables access to external services like Hugging Face Hub from behind corporate networks.

### Test Execution Steps

The Ray workflow follows this execution sequence:

1. **Repository checkout** - Uses `actions/checkout@v4.2.2` with full history
2. **Dependency installation**:
   - Installs `hf_transfer` for optimized Hugging Face downloads
   - Installs repository with test dependencies: `pip install -e .[test]`
   - Upgrades Ray: `pip install --upgrade "ray>=2.40.0"`
3. **Test execution**:
   - Changes to `tests/ray` directory
   - Runs `pytest -s -x --ignore=test_check_worker_alive.py --ignore=test_rvdz.py .`

Sources: [.github/workflows/ray_test.yml:36-48]()

### Test Exclusions

The Ray workflow explicitly excludes two test files:

| Excluded File | Reason |
|--------------|--------|
| `test_check_worker_alive.py` | Worker lifecycle test, run separately or under different conditions |
| `test_rvdz.py` | CuPy-based test already run in dataset workflow |

This separation allows the Ray workflow to focus on multi-GPU distributed tests that require the full 8-GPU L20 environment.

Sources: [.github/workflows/ray_test.yml:45-48]()

## Test Environment Comparison

The dataset and Ray tests use different execution environments suited to their validation requirements:

| Aspect | Dataset Tests | Ray Tests |
|--------|--------------|-----------|
| **Runner** | `[self-hosted, gpu]` | `[self-hosted, l20-0]` |
| **GPU Count** | Not specified (likely 1-2) | 8x L20 GPUs |
| **Container** | None (native) | `verlai/verl` with full ML stack |
| **Shared Memory** | Default | 10GB |
| **Proxy Config** | Not configured | HTTP/HTTPS proxy via secrets |
| **HF Transfer** | Not enabled | Enabled (`HF_HUB_ENABLE_HF_TRANSFER=1`) |
| **Ray Version** | Pre-installed | Upgraded to >=2.40.0 |
| **Test Scope** | Data loading, basic Ray | Multi-GPU distributed operations |
| **Test Directory** | `tests/verl` + single Ray test | `tests/ray` (excluding 2 files) |

Sources: [.github/workflows/dataset.yml:27-42](), [.github/workflows/ray_test.yml:27-48]()

The dataset tests run in a lightweight native environment for quick validation, while Ray tests require a containerized environment with multiple GPUs to properly test distributed computing primitives.

## CI/CD Pipeline Integration

The dataset and Ray tests integrate into the broader CI/CD pipeline as validation gates:

```mermaid
graph TB
    subgraph "Code Changes"
        COMMIT["Python code modified<br/>Push or PR"]
    end
    
    subgraph "Pre-Flight Checks"
        FORMAT["yapf_format.yml<br/>Code formatting"]
        SANITY["sanity.yml<br/>Basic sanity tests"]
    end
    
    subgraph "Component Tests"
        DATASET["dataset.yml<br/>tests/verl/<br/>test_rvdz.py"]
        RAY["ray_test.yml<br/>tests/ray/<br/>8-GPU validation"]
        MODEL["model.yml<br/>Model compatibility"]
        VLLM["vllm.yml<br/>Inference tests"]
    end
    
    subgraph "Integration Tests"
        SFT_E2E["e2e_sft.yml<br/>8 L20 GPUs"]
        GSM8K_E2E["e2e_gsm8k.yml<br/>9 configurations"]
        LORA_E2E["e2e_lora.yml<br/>PEFT validation"]
    end
    
    COMMIT --> FORMAT
    FORMAT --> SANITY
    SANITY --> DATASET
    SANITY --> RAY
    SANITY --> MODEL
    SANITY --> VLLM
    
    DATASET --> SFT_E2E
    RAY --> SFT_E2E
    RAY --> GSM8K_E2E
    MODEL --> GSM8K_E2E
    VLLM --> GSM8K_E2E
    
    DATASET --> LORA_E2E
    RAY --> LORA_E2E
```

**CI/CD Testing Flow with Dataset and Ray Tests**

Sources: [.github/workflows/dataset.yml:1-43](), [.github/workflows/ray_test.yml:1-49]()

The dataset and Ray tests must pass before expensive E2E tests execute, preventing wasted compute resources on runs that would fail due to basic component issues.

## Test Data Requirements

The dataset tests depend on an external data repository:

```mermaid
graph LR
    subgraph "Test Execution"
        CHECK["Check for ~/verl-data"]
        CLONE["git clone --depth 1<br/>eric-haibin-lin/verl-data"]
        USE["pytest -s -x tests/verl<br/>Uses data from ~/verl-data"]
    end
    
    CHECK -->|"not exists"| CLONE
    CHECK -->|"exists"| USE
    CLONE --> USE
```

**Dataset Repository Management**

Sources: [.github/workflows/dataset.yml:37-38]()

The workflow clones the `verl-data` repository with `--depth 1` (shallow clone) to minimize clone time. Once cloned, the data persists on the self-hosted runner for subsequent test runs, avoiding repeated clones.

## Key Testing Patterns

Both workflows follow consistent patterns that ensure reliable validation:

**Fail-Fast Execution**

Both workflows use `pytest -s -x` flags:
- Tests stop at first failure (`-x`)
- Output is not captured (`-s`), enabling real-time debugging
- Reduces wasted compute on cascading failures

Sources: [.github/workflows/dataset.yml:38,42](), [.github/workflows/ray_test.yml:48]()

**Branch Protection**

Both workflows trigger on the same branches:
- `main` - Primary development branch
- `v0.2.x` - Release maintenance branch

This ensures consistent validation across development and release workflows.

Sources: [.github/workflows/dataset.yml:7-9,14-16](), [.github/workflows/ray_test.yml:7-9,14-16]()

**Path-Based Triggering**

Both workflows trigger only when relevant files change:
- Any Python file (`**/*.py`)
- The workflow definition itself

This selective triggering reduces unnecessary test runs while ensuring comprehensive validation when code changes.

Sources: [.github/workflows/dataset.yml:10-19](), [.github/workflows/ray_test.yml:10-19]()

## Summary

The dataset and Ray tests provide foundational validation for the PURE training system:

- **Dataset tests** validate data loading and preprocessing in `tests/verl`, running in a lightweight native environment
- **Ray tests** validate distributed computing with 8 GPUs in `tests/ray`, running in a full containerized ML stack
- Both tests use fail-fast execution (`pytest -s -x`) for quick feedback
- Tests serve as gates before expensive E2E training tests execute
- The `test_rvdz.py` Ray test runs in the dataset workflow due to environment constraints, with a note to migrate it to L20 runners

These tests ensure that data pipelines and distributed computing infrastructure are functioning correctly before the system attempts multi-hour training runs.

Sources: [.github/workflows/dataset.yml:1-43](), [.github/workflows/ray_test.yml:1-49]()

---

