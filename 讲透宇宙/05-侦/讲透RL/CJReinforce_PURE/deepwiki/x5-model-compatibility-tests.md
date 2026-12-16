<!-- source: DeepWiki mcp.deepwiki.com · repo CJReinforce/PURE · extra page Model Compatibility Tests · fetched 2026-12-07 -->

# Model Compatibility Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/model.yml](.github/workflows/model.yml)

</details>



## Purpose and Scope

This document describes the model compatibility testing workflow that validates the PURE system's compatibility with multiple versions of critical dependencies, particularly `transformers` and `flash_attn` libraries. The workflow ensures that the codebase remains functional across a range of library versions, including both specific pinned versions and the latest releases.

For information about other component tests, see [Dataset & Ray Tests](#4.3.1) and [vLLM Integration Tests](#4.3.3). For E2E training tests that validate complete pipelines, see [End-to-End Training Tests](#4.2).

**Sources:** [.github/workflows/model.yml:1-74]()

---

## Workflow Overview

The model compatibility tests are implemented in the `model_rmpad` workflow, which runs on self-hosted L20 GPU runners. The workflow is triggered on push or pull request to `main` or `v0.2.x` branches when Python files or the workflow file itself are modified.

```mermaid
graph TB
    Trigger["Workflow Trigger<br/>(model.yml)"]
    Setup["Environment Setup<br/>verlai/verl container<br/>8x L20 GPUs"]
    
    RmpadFA258["rmpad Tests<br/>flash_attn 2.5.8"]
    RmpadLatest["rmpad Tests<br/>latest flash_attn"]
    FSDP["FSDP Checkpoint Test<br/>8 GPUs distributed"]
    
    UlyssesLatest["Ulysses Tests<br/>latest transformers"]
    Ulysses448["Ulysses Tests<br/>transformers 4.48.0"]
    Ulysses447["Ulysses Tests<br/>transformers 4.47.0"]
    Ulysses446["Ulysses Tests<br/>transformers 4.46.0"]
    Ulysses445["Ulysses Tests<br/>transformers 4.45.0"]
    
    Trigger --> Setup
    Setup --> RmpadFA258
    RmpadFA258 --> RmpadLatest
    RmpadLatest --> FSDP
    FSDP --> UlyssesLatest
    UlyssesLatest --> Ulysses448
    Ulysses448 --> Ulysses447
    Ulysses447 --> Ulysses446
    Ulysses446 --> Ulysses445
```

**Workflow Structure: Sequential execution of compatibility tests across library versions**

**Sources:** [.github/workflows/model.yml:25-74]()

---

## Test Environment Configuration

The workflow runs in a containerized environment with specific resource allocations and network configurations:

| Configuration | Value |
|--------------|-------|
| Runner | `self-hosted, l20-1` |
| Container Image | `verlai/verl:vemlp-th2.4.0-cu124-vllm0.6.3-ray2.10-te1.7-v0.0.3` |
| GPU Access | All GPUs available (`--gpus all`) |
| Shared Memory | 10GB (`--shm-size=10g`) |
| Network | HTTP/HTTPS proxy enabled with `NO_PROXY` for localhost |
| HF Transfer | Enabled (`HF_HUB_ENABLE_HF_TRANSFER: 1`) |

**Sources:** [.github/workflows/model.yml:27-35]()

---

## Test Stages

### Stage 1: Repository Installation and Base Setup

The workflow begins by checking out the repository and installing the current version with test dependencies, then upgrading to the latest `transformers` library:

```mermaid
graph LR
    Checkout["actions/checkout@v4.2.2<br/>fetch-depth: 0"]
    Install["pip install -e .[test]"]
    Upgrade["pip install --upgrade<br/>transformers"]
    
    Checkout --> Install
    Install --> Upgrade
```

**Installation Steps: Preparing the environment for compatibility testing**

**Sources:** [.github/workflows/model.yml:37-43]()

### Stage 2: RMPad Model Tests with Flash Attention

The workflow tests the `rmpad` (remove padding) model implementation across different versions of the `flash_attn` library:

```mermaid
graph TD
    BaseFA["Test with flash_attn 2.5.8<br/>pytest tests/model/test_transformer.py"]
    UpgradeFA["Upgrade to latest flash_attn<br/>pip install --upgrade flash_attn"]
    LatestFA["Test with latest flash_attn<br/>pytest tests/model/test_transformer.py"]
    
    BaseFA --> UpgradeFA
    UpgradeFA --> LatestFA
```

**Flash Attention Compatibility Matrix: Testing rmpad with pinned and latest versions**

| Test Phase | flash_attn Version | Test File |
|------------|-------------------|-----------|
| Phase 1 | 2.5.8 (base container version) | `tests/model/test_transformer.py` |
| Phase 2 | Latest (upgraded) | `tests/model/test_transformer.py` |

**Sources:** [.github/workflows/model.yml:44-50]()

### Stage 3: FSDP Checkpoint Tests

After validating flash attention compatibility, the workflow tests Fully Sharded Data Parallel (FSDP) checkpoint functionality using distributed execution across 8 GPUs:

```mermaid
graph LR
    HFTransfer["Install hf_transfer<br/>pip install hf_transfer"]
    TorchRun["torchrun --nproc_per_node=8<br/>tests/checkpoint/test_fsdp_ckpt.py"]
    
    HFTransfer --> TorchRun
```

**FSDP Checkpoint Test: Distributed execution with 8 processes**

**Sources:** [.github/workflows/model.yml:51-54]()

### Stage 4: Transformers Ulysses Sequence Parallelism Tests

The most comprehensive test stage validates Ulysses sequence parallelism implementation across five different versions of the `transformers` library:

```mermaid
graph TB
    Latest["transformers: latest<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V448["transformers: 4.48.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V447["transformers: 4.47.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V446["transformers: 4.46.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    V445["transformers: 4.45.0<br/>torchrun -m pytest<br/>test_transformers_ulysses.py"]
    
    Latest --> V448
    V448 --> V447
    V447 --> V446
    V446 --> V445
```

**Ulysses Test Version Matrix: Sequential validation across transformers releases**

All Ulysses tests execute with distributed configuration:
- Command: `torchrun --nproc_per_node=8 -m pytest tests/model/test_transformers_ulysses.py`
- Processes: 8 (one per GPU)
- Test File: `tests/model/test_transformers_ulysses.py`

**Sources:** [.github/workflows/model.yml:55-73]()

---

## Version Compatibility Matrix

The following table summarizes all library versions tested in this workflow:

| Component | Versions Tested | Installation Method |
|-----------|----------------|---------------------|
| `flash_attn` | 2.5.8 (base), latest | `pip install --upgrade flash_attn --no-build-isolation` |
| `transformers` | latest, 4.48.0, 4.47.0, 4.46.0, 4.45.0 | `pip install transformers==<version>` |
| `hf_transfer` | latest | `pip install hf_transfer` (for FSDP tests) |

This matrix ensures backward compatibility with at least 5 recent versions of `transformers` and validates both pinned and latest versions of `flash_attn`.

**Sources:** [.github/workflows/model.yml:40-73]()

---

## Test Execution Details

### Test File Mapping

The workflow executes three distinct test files, each validating different aspects of model compatibility:

```mermaid
graph TB
    TestSuite["Model Compatibility Test Suite"]
    
    Transformer["tests/model/test_transformer.py<br/>rmpad model implementation<br/>flash_attn compatibility"]
    
    FSDP["tests/checkpoint/test_fsdp_ckpt.py<br/>FSDP checkpointing<br/>distributed 8-GPU execution"]
    
    Ulysses["tests/model/test_transformers_ulysses.py<br/>Ulysses sequence parallelism<br/>transformers compatibility"]
    
    TestSuite --> Transformer
    TestSuite --> FSDP
    TestSuite --> Ulysses
```

**Test File Organization: Three specialized test modules for different compatibility aspects**

### Distributed Execution Pattern

Both FSDP and Ulysses tests use PyTorch distributed execution:

| Test | Execution Command | Parallelism Level |
|------|------------------|-------------------|
| rmpad tests | `pytest -s tests/model/test_transformer.py` | Single-process (GPU selection handled by pytest) |
| FSDP checkpoint | `torchrun --nproc_per_node=8 tests/checkpoint/test_fsdp_ckpt.py` | 8 processes across 8 GPUs |
| Ulysses tests | `torchrun --nproc_per_node=8 -m pytest tests/model/test_transformers_ulysses.py` | 8 processes across 8 GPUs |

**Sources:** [.github/workflows/model.yml:44-73]()

---

## Trigger Conditions

The workflow is triggered under the following conditions:

```mermaid
graph LR
    PushMain["Push to main branch"]
    PushV02["Push to v0.2.x branch"]
    PRMain["Pull Request to main"]
    PRV02["Pull Request to v0.2.x"]
    
    PathPy["Modified Path:<br/>**/*.py"]
    PathWorkflow["Modified Path:<br/>model.yml"]
    
    PushMain --> PathPy
    PushMain --> PathWorkflow
    PushV02 --> PathPy
    PushV02 --> PathWorkflow
    PRMain --> PathPy
    PRMain --> PathWorkflow
    PRV02 --> PathPy
    PRV02 --> PathWorkflow
```

**Workflow Trigger Logic: Activates on Python file or workflow changes to protected branches**

The workflow only runs when Python files (`**/*.py`) or the workflow file itself (`.github/workflows/model.yml`) are modified, preventing unnecessary test runs for documentation or configuration-only changes.

**Sources:** [.github/workflows/model.yml:3-19]()

---

## Security Considerations

The workflow operates with read-only content permissions:

```yaml
permissions: 
  contents: read
```

This follows the principle of least privilege, ensuring the workflow cannot modify repository content even if compromised.

**Sources:** [.github/workflows/model.yml:21-23]()

---

## Integration with CI/CD Pipeline

The model compatibility tests fit into the broader CI/CD testing hierarchy as component-level tests:

```mermaid
graph TB
    PreCommit["Pre-Commit Checks<br/>sanity.yml, yapf_format.yml"]
    
    Component["Component Tests<br/>model.yml (THIS PAGE)<br/>dataset.yml<br/>ray_test.yml<br/>vllm.yml"]
    
    E2E["E2E Tests<br/>e2e_gsm8k.yml<br/>e2e_sft.yml<br/>e2e_lora.yml"]
    
    PreCommit --> Component
    Component --> E2E
```

**Testing Hierarchy Position: Component tests validate individual subsystems before E2E validation**

Model compatibility tests run after pre-commit checks but before comprehensive E2E training tests, ensuring that model implementations work correctly with various library versions before validating complete training pipelines.

**Sources:** [.github/workflows/model.yml:1-74]()

---

